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
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    name = str(data["disciplina"]).strip()
    p = dict(data["campos_plano"])
    required = ("objetivo_geral","objetivos_especificos","ementa_expandida","habilidades","bibliografia_basica","bibliografia_complementar","enquadramento_curricular")
    if not name or any(not str(p.get(k) or "").strip() for k in required):
        raise ValueError("Campos curriculares obrigatórios ausentes.")
    units = p["conteudo_programatico_estruturado"]
    if not isinstance(units,list) or not 1 <= len(units) <= 8:
        raise ValueError("O modelo institucional atual suporta de 1 a 8 unidades por plano.")
    for u in units:
        if not str(u.get("titulo") or "").strip() or not isinstance(u.get("topicos"),list) or not u["topicos"] or any(not isinstance(t,str) or not t.strip() for t in u["topicos"]):
            raise ValueError("Unidade ou tópico inválido.")
        if len(u["titulo"]) + sum(map(len,u["topicos"])) > 760:
            raise ValueError("Unidade excede a capacidade visual do modelo: "+u["titulo"])
    p["numero_unidades"] = len(units)
    return name,p

def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("json")
    a.add_argument("--carga",type=int)
    a.add_argument("--docente-id",type=int)
    a.add_argument("--modalidade",choices=["EaD","Híbrido","Presencial"])
    a.add_argument("--pre-requisitos")
    a.add_argument("--publicar",action="store_true",help="Publica currículo aprovado, usando o emissor existente.")
    args=a.parse_args()
    name,p=load(args.json)
    from app import get_db_connection, gerar_html_plano_ensino, gerar_codigo_simples, gerar_hash_documento, gerar_qrcode_base64, criar_metadados_documento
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
            print(json.dumps({"disciplina_id":did,"nome":disc["nome"],"carga":carga,"docentes_vinculados":list(linked.values()),"publicado":False},ensure_ascii=False))
            print("Cadastro curricular salvo; sem emissão. "+BASE+"/mew/disciplinas")
            return
        if not args.modalidade or args.pre_requisitos is None:
            raise ValueError("Informe modalidade e pré-requisitos aprovados.")
        if args.docente_id is not None:
            cur.execute("SELECT id,nome,titulacao FROM docentes WHERE id=%s AND COALESCE(ativo,1)=1",(args.docente_id,))
            teacher=cur.fetchone()
            if not teacher:
                raise ValueError("Docente inexistente ou inativo.")
            teacher=dict(teacher)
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
                print("Plano já publicado:",BASE+"/ver-documento/"+old["codigo"])
                return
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
        kwargs=dict(p); kwargs.pop("modalidade",None)
        html=gerar_html_plano_ensino(disciplina=disc["nome"],codigo=code,hash_completa=digest,carga_horaria=f"{carga} horas",modalidade=args.modalidade,docente=docente,data_formatada=now.strftime("%d/%m/%Y"),qr_code_base64=qr,**kwargs)
        html,n=re.subn(r"Emissão: \d{2}/\d{2}/\d{4} \d{2}:\d{2}",lambda _: "Emissão: "+stamp,html)
        if n!=1 or any(x not in html for x in (code,digest,qr)):
            raise RuntimeError("Validação do HTML institucional falhou.")
        validity=(now+timedelta(days=365*5)).strftime("%d/%m/%Y")
        metadata=json.loads(criar_metadados_documento(None,"plano_ensino",code,digest))
        metadata.update(origem="plano_local_administrativo",conteudo_sha256=fingerprint,docente_id=teacher["id"],data_emissao=stamp,data_validade=validity,sem_api_ia=True)
        cur.execute("""INSERT INTO documentos_autenticados
          (codigo,codigo_autenticacao,aluno_id,aluno_nome,aluno_ra,tipo,tipo_documento,conteudo_html,data_geracao,qr_code,hash_documento,data_emissao,data_validade,metadados,disciplina_id)
          VALUES(%s,%s,NULL,'ADMIN - MEW','ADMIN','plano_ensino','plano_ensino',%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",(code,code,html,stamp,qr,digest,stamp,validity,json.dumps(metadata,ensure_ascii=False),did))
        doc_id=cur.fetchone()["id"]
        conn.commit()
        print(json.dumps({"disciplina_id":did,"documento_id":doc_id,"codigo":code,"unidades":len(p["conteudo_programatico_estruturado"]),"publicado":True,"url":BASE+"/ver-documento/"+code,"meus_planos":BASE+"/mew/planos-ensino"},ensure_ascii=False))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__=="__main__":
    main()
