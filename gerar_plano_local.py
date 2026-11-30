"""SiGEU: cadastro curricular e publicação administrativa a partir de JSON local.
Não chama APIs de IA. Executar somente em terminal administrativo autorizado.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = "https://sigeueducacional.com.br"

def norm(s):
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in unicodedata.normalize("NFKD", str(s).casefold()) if not unicodedata.combining(c))))

def load(path):
    return validar(json.loads(Path(path).read_text(encoding="utf-8")))

def validar(data):
    name = str(data["disciplina"]).strip()
    raw = dict(data["campos_plano"])
    allowed = ("objetivo_geral","objetivos_especificos","ementa_expandida","habilidades","bibliografia_basica","bibliografia_complementar","enquadramento_curricular","pre_requisitos","modalidade","conteudo_programatico_estruturado","numero_unidades")
    p = {k: raw[k] for k in allowed if k in raw}
    for k in allowed:
        if k not in p or k in ("conteudo_programatico_estruturado","numero_unidades"):
            continue
        if not isinstance(p[k], str):
            raise ValueError("Campo deve ser texto: " + k)
        if k.startswith("bibliografia_"):
            p[k] = re.sub(r"<br\s*/?>", "\n", p[k], flags=re.I)
        if "<" in p[k] or ">" in p[k]:
            raise ValueError("Use texto simples, sem HTML: " + k)
    required = ("objetivo_geral","objetivos_especificos","ementa_expandida","habilidades","bibliografia_basica","bibliografia_complementar","enquadramento_curricular")
    if not name or any(not str(p.get(k) or "").strip() for k in required):
        raise ValueError("Campos curriculares obrigatórios ausentes.")
    units = p["conteudo_programatico_estruturado"]
    if not isinstance(units,list) or not 1 <= len(units) <= 12:
        raise ValueError("O modelo institucional atual suporta de 1 a 12 unidades por plano.")
    for u in units:
        if not str(u.get("titulo") or "").strip() or not isinstance(u.get("topicos"),list) or not u["topicos"] or any(not isinstance(t,str) or not t.strip() for t in u["topicos"]):
            raise ValueError("Unidade ou tópico inválido.")
        if len(u["titulo"]) + sum(map(len,u["topicos"])) > 760:
            raise ValueError("Unidade excede a capacidade visual do modelo: "+u["titulo"])
    if p.get("numero_unidades") not in (None, len(units)):
        raise ValueError("Quantidade de unidades não corresponde ao JSON.")
    p["numero_unidades"] = len(units)
    return name,p

def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("json")
    a.add_argument("--carga",type=int)
    a.add_argument("--docente-id",type=int)
    a.add_argument("--docente-nome")
    a.add_argument("--docente-titulo")
    a.add_argument("--modalidade",choices=["EaD","Híbrido","Presencial"])
    a.add_argument("--pre-requisitos")
    a.add_argument("--publicar",action="store_true",help="Publica currículo aprovado, usando o emissor existente.")
    args=a.parse_args()
    data = json.loads(Path(args.json).read_text(encoding="utf-8"))
    academic = data.get("dados_academicos") or {}
    p = data.get("campos_plano") or {}
    defaults = {
        "carga": academic.get("carga_horaria"),
        "docente_id": academic.get("docente_id"),
        "docente_nome": academic.get("docente_nome"),
        "docente_titulo": academic.get("docente_titulo"),
        "modalidade": academic.get("modalidade", p.get("modalidade")),
        "pre_requisitos": academic.get("pre_requisitos", p.get("pre_requisitos")),
    }
    for k,v in defaults.items():
        if getattr(args,k,None) is None and v is not None:
            setattr(args,k,int(v) if k in ("carga","docente_id") else str(v))
    if args.publicar and args.modalidade not in ("EaD","Híbrido","Presencial"):
        a.error("Informe a modalidade real da disciplina.")
    print(json.dumps(processar(data,args),ensure_ascii=False))

def processar(data,args,servico=None):
    name,p=validar(data)
    if servico is None:
        import app as servico
    from documentos_institucionais import build_plan
    from api_planos import METODOLOGIA_FIXA, SISTEMA_AVALIACAO_FIXO
    get_db_connection=servico.get_db_connection
    gerar_codigo_simples=servico.gerar_codigo_simples
    gerar_hash_documento=servico.gerar_hash_documento
    gerar_qrcode_base64=servico.gerar_qrcode_base64
    criar_metadados_documento=servico.criar_metadados_documento
    conn=get_db_connection()
    try:
        cur=conn.cursor()
        cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",("sigeu-plano:"+norm(name),))
        cur.execute("SELECT id,nome,carga_horaria FROM disciplinas ORDER BY id")
        matches=[dict(r) for r in cur.fetchall() if norm(r["nome"])==norm(name)]
        if len(matches)>1:
            raise ValueError("Mais de um cadastro com este nome; resolva duplicidades.")
        if matches:
            disc=matches[0]
            carga=int(disc["carga_horaria"] or 0)
            if not carga or (args.carga is not None and args.carga!=carga):
                raise ValueError("Carga cadastrada ausente ou diferente da solicitada.")
        else:
            carga=args.carga
            if not carga or carga<1:
                raise ValueError("Nova disciplina: informe --carga com a carga horária aprovada.")
            cur.execute("INSERT INTO disciplinas(nome,carga_horaria) VALUES(%s,%s) RETURNING id",(name,carga))
            disc={"id":cur.fetchone()["id"],"nome":name,"carga_horaria":carga}
        did=disc["id"]
        cur.execute("""SELECT doc.id,doc.nome,doc.titulacao FROM disciplina_docente dd
            JOIN docentes doc ON doc.id=dd.docente_id WHERE dd.disciplina_id=%s
            AND COALESCE(doc.ativo,1)=1 ORDER BY dd.id DESC""",(did,))
        linked={r["id"]:dict(r) for r in cur.fetchall()}
        if not args.publicar:
            conn.commit()
            return {"disciplina_id":did,"nome":disc["nome"],"carga":carga,"docentes_vinculados":list(linked.values()),"publicado":False}
        if not args.modalidade or args.pre_requisitos is None:
            raise ValueError("Informe modalidade e pré-requisitos aprovados.")
        if args.docente_id is not None:
            cur.execute("SELECT id,nome,titulacao FROM docentes WHERE id=%s AND COALESCE(ativo,1)=1",(args.docente_id,))
            teacher=cur.fetchone()
            if not teacher:
                raise ValueError("Docente inexistente ou inativo.")
            teacher=dict(teacher)
        elif getattr(args,"docente_nome",None):
            dn=str(args.docente_nome).strip()
            dt=str(getattr(args,"docente_titulo","") or "").strip()
            if not dn or not dt:
                raise ValueError("Informe nome e titulação reais do docente autorizado.")
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",("sigeu-docente:"+norm(dn),))
            cur.execute("SELECT id,nome,titulacao,ativo FROM docentes ORDER BY id")
            candidates=[dict(t) for t in cur.fetchall() if norm(t["nome"])==norm(dn)]
            if len(candidates)>1:
                raise ValueError("Docentes homônimos: utilize o ID cadastrado.")
            if candidates:
                teacher=candidates[0]
                if teacher["ativo"] not in (None,1) or norm(teacher["titulacao"] or "")!=norm(dt):
                    raise ValueError("Docente existente com titulação divergente ou inativo; confira o cadastro.")
            else:
                cur.execute("INSERT INTO docentes(nome,titulacao,ativo) VALUES(%s,%s,1) RETURNING id,nome,titulacao",(dn,dt))
                teacher=dict(cur.fetchone())
        elif len(linked)==1:
            teacher=next(iter(linked.values()))
        else:
            cur.execute("SELECT id,nome,titulacao FROM docentes WHERE COALESCE(ativo,1)=1 ORDER BY nome")
            for t in cur.fetchall(): print(t["id"],t["nome"],t["titulacao"] or "")
            raise ValueError("Informe --docente-id com o responsável acadêmico autorizado.")
        if not str(teacher["nome"] or "").strip():
            raise ValueError("Docente sem nome cadastrado.")
        docente=teacher["nome"] + (f" ({teacher['titulacao']})" if teacher.get("titulacao") else "")
        p["pre_requisitos"]=args.pre_requisitos
        p["modalidade"]=args.modalidade
        serialized=json.dumps({"disciplina_id":did,"nome":disc["nome"],"carga":carga,"docente_id":teacher["id"],"plano":p},ensure_ascii=False,sort_keys=True)
        fingerprint=hashlib.sha256(serialized.encode()).hexdigest()
        cur.execute("""SELECT id,COALESCE(codigo,codigo_autenticacao) AS codigo,metadados
            FROM documentos_autenticados WHERE disciplina_id=%s AND COALESCE(tipo,tipo_documento)='plano_ensino'
            ORDER BY id DESC LIMIT 1""",(did,))
        old=cur.fetchone()
        if old:
            meta=old["metadados"] or {}
            if isinstance(meta,str):
                try: meta=json.loads(meta)
                except ValueError: meta={}
            if isinstance(meta,dict) and meta.get("conteudo_sha256")==fingerprint:
                conn.rollback()
                return {"publicado":True,"ja_existente":True,"documento_id":old["id"],"codigo":old["codigo"],"url":BASE+"/ver-documento/"+old["codigo"]}
            raise ValueError("Já existe plano desta disciplina; não será sobrescrito automaticamente.")
        if teacher["id"] not in linked:
            cur.execute("INSERT INTO disciplina_docente(disciplina_id,docente_id,ano_semestre) VALUES(%s,%s,%s)",(did,teacher["id"],datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%Y.%m")))
        cur.execute("UPDATE disciplinas SET docente_documental=%s WHERE id=%s",(docente,did))
        now=datetime.now(ZoneInfo("America/Sao_Paulo"))
        stamp=now.strftime("%d/%m/%Y %H:%M")
        for _ in range(20):
            code=gerar_codigo_simples()
            cur.execute("SELECT 1 FROM documentos_autenticados WHERE codigo=%s OR codigo_autenticacao=%s",(code,code))
            if not cur.fetchone(): break
        else: raise RuntimeError("Código único indisponível.")
        digest=gerar_hash_documento(serialized+"|"+code,"ADMIN",now.isoformat())
        qr=gerar_qrcode_base64(BASE+"/validar-documento/"+code)
        if not qr: raise RuntimeError("QR Code indisponível.")
        html=build_plan(disciplina=disc["nome"],codigo=code,hash_documento=digest,carga_horaria=f"{carga} horas",modalidade=args.modalidade,docente=docente,data_formatada=now.strftime("%d/%m/%Y"),qr_code=qr,
            objetivo_geral=p["objetivo_geral"],objetivos_especificos=p["objetivos_especificos"],ementa=p["ementa_expandida"],habilidades=p["habilidades"],pre_requisitos=p["pre_requisitos"],enquadramento_curricular=p["enquadramento_curricular"],
            metodologia_html=METODOLOGIA_FIXA,avaliacao_html=SISTEMA_AVALIACAO_FIXO,bibliografia_basica=p["bibliografia_basica"],bibliografia_complementar=p["bibliografia_complementar"],unidades=p["conteudo_programatico_estruturado"],numero_unidades=p["numero_unidades"])
        html,n=re.subn(r"Emissão: \d{2}/\d{2}/\d{4} \d{2}:\d{2}",lambda _: "Emissão: "+stamp,html)
        if n!=1 or any(x not in html for x in (code,digest,qr)):
            raise RuntimeError("Validação do HTML institucional falhou.")
        validity=(now+timedelta(days=365*5)).strftime("%d/%m/%Y")
        metadata=json.loads(criar_metadados_documento(None,"plano_ensino",code,digest))
        metadata.update(origem="plano_local_administrativo",conteudo_sha256=fingerprint,docente_id=teacher["id"],data_emissao=stamp,data_validade=validity,sem_api_ia=(getattr(args,"origem","json")=="json"))
        cur.execute("""INSERT INTO documentos_autenticados
          (codigo,codigo_autenticacao,aluno_id,aluno_nome,aluno_ra,tipo,tipo_documento,conteudo_html,data_geracao,qr_code,hash_documento,data_emissao,data_validade,metadados,disciplina_id)
          VALUES(%s,%s,NULL,'ADMIN - MEW','ADMIN','plano_ensino','plano_ensino',%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",(code,code,html,stamp,qr,digest,stamp,validity,json.dumps(metadata,ensure_ascii=False),did))
        doc_id=cur.fetchone()["id"]
        conn.commit()
        return {"disciplina_id":did,"documento_id":doc_id,"codigo":code,"unidades":len(p["conteudo_programatico_estruturado"]),"publicado":True,"url":BASE+"/ver-documento/"+code,"meus_planos":BASE+"/mew/planos-ensino"}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__=="__main__":
    main()
