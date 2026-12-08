"""Fluxo independente de pré-matrícula. Nenhum aluno é criado na inscrição."""
import os, re, json, secrets, unicodedata
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse
from contextlib import contextmanager
from flask import Blueprint, request, session, render_template, redirect, url_for, abort, make_response, flash
from werkzeug.security import generate_password_hash
from markupsafe import escape
import r2_storage as storage

PACOTE = (("Semiologia",40),("Bases Técnicas II",80),("Enfermagem Obstétrica II",40),("Urgência e Emergência",40))
PRECO = 59900
WHATS = "https://wa.me/5521990020262"
CAMPOS = ("nome","cpf","rg","rg_orgao","rg_uf","nome_mae","nome_pai","email","telefone","cep","endereco","cidade","estado","curso_referencia")
SCHEMA = """
CREATE TABLE IF NOT EXISTS pre_catalogo (
 id SERIAL PRIMARY KEY, nome TEXT NOT NULL, carga INTEGER NOT NULL, disciplina_id INTEGER,
 ativo BOOLEAN NOT NULL DEFAULT TRUE, UNIQUE(nome,carga)
);
CREATE TABLE IF NOT EXISTS pre_cupons (
 codigo TEXT PRIMARY KEY, modalidade TEXT NOT NULL CHECK(modalidade IN ('pix','cartao','ambos')),
 tipo TEXT NOT NULL CHECK(tipo IN ('unitario','total')), valor_centavos INTEGER NOT NULL CHECK(valor_centavos>0),
 escopo TEXT NOT NULL DEFAULT 'todos', ativo BOOLEAN NOT NULL DEFAULT TRUE,
 limite INTEGER, usos INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS pre_pedidos (
 id SERIAL PRIMARY KEY, token TEXT UNIQUE NOT NULL, protocolo TEXT UNIQUE NOT NULL,
 status TEXT NOT NULL DEFAULT 'em_analise', dados JSONB NOT NULL, documentos JSONB NOT NULL,
 itens JSONB NOT NULL, metodo TEXT NOT NULL, cupom TEXT, total_centavos INTEGER NOT NULL,
 criado TIMESTAMPTZ NOT NULL DEFAULT now(), aprovado TIMESTAMPTZ, pago TIMESTAMPTZ,
 aluno_id INTEGER, referencia_pagamento TEXT, pix_codigo TEXT, pix_key TEXT, cartao_url TEXT,
 email_enviado BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX IF NOT EXISTS pre_pedidos_status_idx ON pre_pedidos(status,criado);
CREATE UNIQUE INDEX IF NOT EXISTS pre_pedidos_pagamento_unico ON pre_pedidos(metodo,referencia_pagamento) WHERE referencia_pagamento IS NOT NULL;
ALTER TABLE dados_pessoais ADD COLUMN IF NOT EXISTS rg_orgao TEXT;
ALTER TABLE dados_pessoais ADD COLUMN IF NOT EXISTS rg_uf TEXT;
"""
def migrar(cur):
    cur.execute(SCHEMA)
    # Importa as nomenclaturas reais da base acadêmica, sem duplicar matrículas.
    cur.execute("""INSERT INTO pre_catalogo(nome,carga,disciplina_id)
      SELECT trim(d.nome),v.carga,min(CASE WHEN COALESCE(d.carga_horaria,80)=v.carga THEN d.id END)
      FROM disciplinas d CROSS JOIN (VALUES (60),(80),(120)) v(carga)
      WHERE d.nome IS NOT NULL AND trim(d.nome)<>''
      GROUP BY trim(d.nome),v.carga ON CONFLICT(nome,carga) DO UPDATE
      SET disciplina_id=COALESCE(pre_catalogo.disciplina_id,EXCLUDED.disciplina_id)""")
    for nome,carga in PACOTE:
        cur.execute("""INSERT INTO pre_catalogo(nome,carga,disciplina_id)
          VALUES(%s,%s,(SELECT min(id) FROM disciplinas WHERE lower(trim(nome))=lower(%s) AND COALESCE(carga_horaria,80)=%s))
          ON CONFLICT(nome,carga) DO UPDATE SET disciplina_id=COALESCE(pre_catalogo.disciplina_id,EXCLUDED.disciplina_id)""",
          (nome,carga,nome,carga))
    cur.execute("SELECT count(*) AS opcoes,count(DISTINCT nome) AS nomes FROM pre_catalogo WHERE ativo")
    contagem=cur.fetchone()
    print("[SIGEU PRE CATALOGO] nomes=%s opcoes=%s" % (contagem["nomes"],contagem["opcoes"]),flush=True)
    # Cupom aleatório, visível somente ao administrador, não publicado no código.
    cur.execute("SELECT pg_advisory_xact_lock(834729152)")
    codigo_configurado=os.getenv("SIGEU_PRE_CUPOM_ENFERMAGEM","").strip().upper()
    if codigo_configurado:
        if not re.fullmatch(r"ENF-[A-Z0-9]{8,32}",codigo_configurado):
            raise ValueError("Código promocional configurado inválido.")
        cur.execute("""INSERT INTO pre_cupons(codigo,modalidade,tipo,valor_centavos,escopo,limite)
          VALUES(%s,'pix','unitario',29900,'enfermagem4',1) ON CONFLICT(codigo) DO NOTHING""",(codigo_configurado,))
        cur.execute("SELECT 1 FROM pre_cupons WHERE codigo=%s AND modalidade='pix' AND tipo='unitario' AND valor_centavos=29900 AND escopo='enfermagem4' AND limite=1 AND ativo AND usos=0",(codigo_configurado,))
        print("[SIGEU PRE CUPOM CONFIGURADO] disponivel=%s" % bool(cur.fetchone()),flush=True)
        return
    cur.execute("SELECT 1 FROM pre_cupons WHERE escopo='enfermagem4' AND tipo='unitario' AND valor_centavos=29900 AND modalidade='pix' AND ativo")
    if not cur.fetchone():
        cur.execute("INSERT INTO pre_cupons(codigo,modalidade,tipo,valor_centavos,escopo,limite) VALUES(%s,'pix','unitario',29900,'enfermagem4',1)",
          ("ENF-"+secrets.token_hex(5).upper(),))

def moeda(c):
    return "R$ "+f"{int(c)/100:,.2f}".replace(",","_").replace(".",",").replace("_",".")

def normal(s):
    return "".join(x for x in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(x))

def cpf_valido(c):
    if len(c)!=11 or not c.isdigit() or len(set(c))==1: return False
    for n in (9,10):
        if (sum(int(c[i])*(n+1-i) for i in range(n))*10%11)%10!=int(c[n]): return False
    return True

def precificar(itens,cupom,metodo,especial=False):
    n=len(itens)
    if not 1<=n<=20 or len({i["id"] for i in itens})!=n: raise ValueError("Seleção inválida.")
    if metodo not in ("pix","cartao"): raise ValueError("Selecione a forma de pagamento.")
    if especial and (metodo!="pix" or not cupom or cupom["escopo"]!="enfermagem4"):
        raise ValueError("Este pacote exige Pix e o cupom informado pelo atendimento.")
    if not cupom: return n*PRECO
    if not cupom["ativo"] or cupom["modalidade"] not in (metodo,"ambos") or (cupom["limite"] is not None and cupom["usos"]>=cupom["limite"]):
        raise ValueError("Cupom indisponível para esta forma de pagamento.")
    if cupom["escopo"]=="enfermagem4":
        # Aplica o desconto às quatro disciplinas específicas; adicionais permanecem no preço padrão.
        if not set(PACOTE).issubset({(i["nome"],i["carga"]) for i in itens}): raise ValueError("Cupom exclusivo do pacote de Enfermagem.")
        if cupom["tipo"]!="unitario": raise ValueError("Cupom do pacote inválido.")
        total=4*cupom["valor_centavos"]+(n-4)*PRECO
    else:
        total=cupom["valor_centavos"]*n if cupom["tipo"]=="unitario" else cupom["valor_centavos"]
    if not 0<total<=n*PRECO: raise ValueError("Valor do cupom inválido.")
    return total

def validar_arquivo(f,imagem=False):
    raw=f.stream.read(8*1024*1024+1)
    if not raw or len(raw)>8*1024*1024: raise ValueError("Cada documento deve ter até 8 MB.")
    if raw.startswith(b"%PDF-") and not imagem: mime="application/pdf"; ext=".pdf"
    elif raw.startswith(b"\xff\xd8\xff"): mime="image/jpeg"; ext=".jpg"
    elif raw.startswith(b"\x89PNG\r\n\x1a\n"): mime="image/png"; ext=".png"
    elif raw[:4]==b"RIFF" and raw[8:12]==b"WEBP": mime="image/webp"; ext=".webp"
    else: raise ValueError("Envie PDF, JPG, PNG ou WEBP válidos.")
    return raw,mime,ext

def privado(key):
    return storage.get_client().generate_presigned_url("get_object",Params={"Bucket":storage.bucket_name(),"Key":key},ExpiresIn=300)

def registrar(app,core):
    bp=Blueprint("pre",__name__)
    @contextmanager
    def banco():
        c=core.get_db_connection()
        try:
            yield c.cursor()
            c.commit()
        except BaseException:
            c.rollback(); raise
        finally: c.close()
    def csrf():
        if "pre_csrf" not in session: session["pre_csrf"]=secrets.token_urlsafe(32)
        return session["pre_csrf"]
    def checar():
        if not secrets.compare_digest(request.form.get("csrf","").encode(),session.get("pre_csrf","!").encode()): abort(403)
    def admin():
        if not session.get("mew_admin"): abort(403)
    def tela(modo,**kw):
        res=make_response(render_template("pre_matricula.html",modo=modo,csrf=csrf(),moeda=moeda,preco=PRECO,whats=WHATS,**kw))
        res.headers["Cache-Control"]="private, no-store"
        res.headers["X-Robots-Tag"]="noindex, nofollow"
        res.headers["Referrer-Policy"]="no-referrer"
        return res
    def catalogo(cur):
        cur.execute("SELECT id,nome,carga,disciplina_id FROM pre_catalogo WHERE ativo ORDER BY nome,carga")
        return [dict(x) for x in cur.fetchall()]
    def pedido(cur,id,lock=False):
        cur.execute("SELECT * FROM pre_pedidos WHERE id=%s"+(" FOR UPDATE" if lock else ""),(id,))
        p=cur.fetchone()
        if not p: abort(404)
        return dict(p)
    def getcupom(cur,codigo,lock=False):
        if not codigo: return None
        cur.execute("SELECT * FROM pre_cupons WHERE codigo=%s"+(" FOR UPDATE" if lock else ""),(codigo,))
        c=cur.fetchone()
        if not c: raise ValueError("Cupom não encontrado.")
        return dict(c)
    def selecionados(cur,ids):
        try: ids=[int(x) for x in ids]
        except (ValueError,TypeError): raise ValueError("Seleção inválida.")
        if len(ids)!=len(set(ids)): raise ValueError("Disciplina duplicada.")
        cur.execute("SELECT id,nome,carga,disciplina_id FROM pre_catalogo WHERE ativo AND id=ANY(%s)",(ids,))
        rows=[dict(x) for x in cur.fetchall()]
        if len(rows)!=len(ids): raise ValueError("Disciplina indisponível.")
        return sorted(rows,key=lambda x:ids.index(x["id"]))
    @bp.get("/pre-matricula/enfermagem")
    @bp.get("/pre-matricula")
    def inicio():
        especial=request.path.endswith("/enfermagem")
        q=request.args.get("q","")[:180]
        with banco() as cur:
            itens=catalogo(cur)
        pre=[i["id"] for i in itens if (i["nome"],i["carga"]) in PACOTE] if especial else []
        return tela("catalogo",itens=itens,pre=pre,especial=especial,q=q)
    @bp.post("/pre-matricula/cotacao")
    def cotacao():
        checar()
        try:
            with banco() as cur:
                itens=selecionados(cur,request.form.getlist("itens"))
                especial=request.form.get("especial")=="1"
                c=getcupom(cur,request.form.get("cupom","").strip().upper())
                total=precificar(itens,c,request.form.get("metodo"),especial)
            return {"total":total,"texto":moeda(total)}
        except ValueError as exc: return {"erro":str(exc)},400
    @bp.post("/pre-matricula/enviar")
    def enviar():
        if request.content_length and request.content_length>50*1024*1024: abort(413)
        checar()
        especial=request.form.get("especial")=="1"
        uploaded=[]
        try:
            dados={k:request.form.get(k,"").strip()[:250] for k in CAMPOS}
            dados["cpf"]=re.sub(r"\D","",dados["cpf"])
            dados["email"]=dados["email"].lower()
            dados["estado"]=dados["estado"].upper()
            dados["rg_uf"]=dados["rg_uf"].upper()
            if not all(dados[k] for k in CAMPOS if k not in ("nome_pai","nome_mae")) or not cpf_valido(dados["cpf"]) or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",dados["email"]) or len(dados["estado"])!=2 or len(dados["rg_uf"])!=2 or len(re.sub(r"\D","",dados["cep"]))!=8 or len(re.sub(r"\D","",dados["telefone"])) not in (10,11,12,13):
                raise ValueError("Confira os dados obrigatórios, CPF, e-mail, CEP e telefone.")
            if request.form.get("aceite")!="1": raise ValueError("Confirme a leitura das condições de pré-inscrição.")
            files=[f for f in request.files.getlist("documentos") if f.filename]
            if not 1<=len(files)<=6: raise ValueError("Anexe de 1 a 6 documentos.")
            if not storage.is_configured(): raise ValueError("Envio de documentos temporariamente indisponível.")
            token=secrets.token_urlsafe(32); protocolo="PRE-"+secrets.token_hex(6).upper()
            metodo=request.form.get("metodo"); codigo=request.form.get("cupom","").strip().upper()
            # Valida os arquivos antes de gravar, sem registrar CPF no nome/chave.
            validos=[validar_arquivo(f) for f in files]
            with banco() as cur:
                itens=selecionados(cur,request.form.getlist("itens"))
                c=getcupom(cur,codigo,True); total=precificar(itens,c,metodo,especial)
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(dados["cpf"],))
                cur.execute("SELECT 1 FROM pre_pedidos WHERE dados->>'cpf'=%s AND status IN ('em_analise','aguardando_pagamento') LIMIT 1",(dados["cpf"],))
                if cur.fetchone(): raise ValueError("Já existe uma pré-inscrição pendente para este CPF. Procure o atendimento.")
                for ix,(raw,mime,ext) in enumerate(validos,1):
                    key="pre-matricula/"+token+"/documento-"+str(ix)+ext
                    storage.upload_bytes(raw,key,mime); uploaded.append({"key":key,"nome":"Documento "+str(ix)})
                cur.execute("""INSERT INTO pre_pedidos(token,protocolo,dados,documentos,itens,metodo,cupom,total_centavos)
                VALUES(%s,%s,%s::jsonb,%s::jsonb,%s::jsonb,%s,%s,%s)""",
                (token,protocolo,json.dumps(dados),json.dumps(uploaded),json.dumps(itens),metodo,codigo or None,total))
                if c: cur.execute("UPDATE pre_cupons SET usos=usos+1 WHERE codigo=%s",(codigo,))
        except Exception as exc:
            for d in uploaded:
                try: storage.delete_object(d["key"])
                except Exception: pass
            msg=str(exc) if isinstance(exc,ValueError) else "Não foi possível registrar. Nenhuma matrícula foi criada."
            return tela("erro",erro=msg),400
        try:
            core._smtp_enviar(os.getenv("SIGEU_ADMIN_NOTIFICATION_EMAIL","claroevandro95@gmail.com"),"SIGEU | Nova pré-inscrição "+protocolo,
                "<p>Nova pré-inscrição para conferência no MEW.</p><p>"+str(escape(protocolo))+"</p>")
        except Exception: pass
        return tela("confirmado",protocolo=protocolo)
    @bp.get("/mew/pre-matriculas")
    def painel():
        admin()
        with banco() as cur:
            cur.execute("SELECT * FROM pre_pedidos ORDER BY id DESC LIMIT 100")
            pedidos=[dict(x) for x in cur.fetchall()]
            cur.execute("SELECT * FROM pre_cupons ORDER BY codigo")
            cupons=[dict(x) for x in cur.fetchall()]
            cur.execute("SELECT count(*) AS n,count(DISTINCT nome) AS nomes FROM pre_catalogo WHERE ativo")
            count=dict(cur.fetchone())
        return tela("admin",pedidos=pedidos,cupons=cupons,count=count)
    @bp.post("/mew/pre-matriculas/cupom")
    def cupom():
        admin(); checar()
        try:
            bruto=request.form.get("valor_reais","").strip().replace(",",".")
            if not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?",bruto): raise ValueError()
            valor=int(Decimal(bruto)*100)
            tipo=request.form.get("tipo"); modalidade=request.form.get("modalidade")
            if not 0<valor<=20*PRECO or tipo not in ("unitario","total") or modalidade not in ("pix","cartao","ambos"): raise ValueError()
            with banco() as cur:
                cur.execute("INSERT INTO pre_cupons(codigo,modalidade,tipo,valor_centavos) VALUES(%s,%s,%s,%s)",
                    ("SIG-"+secrets.token_hex(6).upper(),modalidade,tipo,valor))
        except ValueError: abort(400)
        return redirect(url_for("pre.painel"))
    @bp.get("/mew/pre-matriculas/<int:id>/documento/<int:ix>")
    def documento(id,ix):
        admin()
        with banco() as cur: p=pedido(cur,id)
        if ix<0 or ix>=len(p["documentos"]): abort(404)
        response=redirect(privado(p["documentos"][ix]["key"]))
        response.headers["Cache-Control"]="no-store"
        return response
    def disciplinas_prontas(cur,p):
        # Confirma somente disciplinas reais, sem cadastrar links fictícios nem prometer conteúdo inexistente.
        ids=[]
        for item in p["itens"]:
            cur.execute("""SELECT d.id FROM disciplinas d WHERE lower(trim(d.nome))=lower(trim(%s))
              AND COALESCE(d.carga_horaria,80)=%s AND EXISTS(SELECT 1 FROM capitulos c WHERE c.disciplina_id=d.id
                AND COALESCE(trim(c.video_url),'')<>'' AND COALESCE(trim(c.pdf_url),'')<>'')
              ORDER BY d.id LIMIT 2""",(item["nome"],item["carga"]))
            rows=cur.fetchall()
            if len(rows)!=1: raise ValueError("Prepare e confira a disciplina no MEW antes da cobrança: "+item["nome"]+" ("+str(item["carga"])+"h).")
            ids.append(rows[0]["id"])
        return ids
    @bp.post("/mew/pre-matriculas/<int:id>/cancelar")
    def cancelar(id):
        admin(); checar()
        with banco() as cur:
            p=pedido(cur,id,True)
            if p["status"] not in ("em_analise","aguardando_pagamento"): abort(409)
            if request.form.get("cancelar")!="1": abort(400)
            cur.execute("UPDATE pre_pedidos SET status='cancelado' WHERE id=%s",(id,))
            if p["cupom"]: cur.execute("UPDATE pre_cupons SET usos=GREATEST(0,usos-1) WHERE codigo=%s",(p["cupom"],))
        return redirect(url_for("pre.painel"))
    @bp.post("/mew/pre-matriculas/<int:id>/aprovar")
    def aprovar(id):
        admin(); checar()
        key=None
        try:
            with banco() as cur:
                p=pedido(cur,id,True)
                if p["status"]!="em_analise": raise ValueError("Pedido já analisado.")
                if request.form.get("conferido")!="1": raise ValueError("Confirme os documentos e a disponibilidade acadêmica.")
                disciplinas_prontas(cur,p)
                pix=request.form.get("pix_codigo","").strip()[:1500]
                link=request.form.get("cartao_url","").strip()[:1500]
                if p["metodo"]=="pix":
                    if not pix: raise ValueError("Informe o Pix copia e cola correspondente ao valor.")
                    f=request.files.get("pix_img")
                    if f and f.filename:
                        raw,mime,ext=validar_arquivo(f,True)
                        key="pre-matricula/"+p["token"]+"/pix"+ext
                        storage.upload_bytes(raw,key,mime)
                elif urlparse(link).scheme!="https" or not urlparse(link).hostname or urlparse(link).username or urlparse(link).password:
                    raise ValueError("Informe o link HTTPS do provedor de cartão.")
                cur.execute("""UPDATE pre_pedidos SET status='aguardando_pagamento',aprovado=now(),pix_codigo=%s,pix_key=%s,cartao_url=%s WHERE id=%s""",
                    (pix if p["metodo"]=="pix" else None,key,link if p["metodo"]=="cartao" else None,id))
        except Exception as exc:
            if key:
                try: storage.delete_object(key)
                except Exception: pass
            return tela("erro",erro=str(exc) if isinstance(exc,ValueError) else "Falha na aprovação."),400
        return redirect(url_for("pre.painel"))
    @bp.post("/mew/pre-matriculas/<int:id>/email")
    def email(id):
        admin(); checar()
        with banco() as cur: p=pedido(cur,id)
        if p["status"]!="aguardando_pagamento": abort(409)
        link="https://sigeueducacional.com.br"+url_for("pre.pagamento",token=p["token"])
        try: ok=core._smtp_enviar(p["dados"]["email"],"SIGEU | Link de pagamento "+p["protocolo"],"<p>Documentação validada. Confira o pedido e pague pelo link:</p><p><a href='"+str(escape(link))+"'>Acessar pagamento</a></p>")
        except Exception: ok=False
        if not ok: return tela("erro",erro="E-mail não enviado. Copie o link privado no painel e envie manualmente."),502
        with banco() as cur: cur.execute("UPDATE pre_pedidos SET email_enviado=TRUE WHERE id=%s",(id,))
        return redirect(url_for("pre.painel"))
    @bp.get("/pre-matricula/pagamento/<token>")
    def pagamento(token):
        with banco() as cur:
            cur.execute("SELECT * FROM pre_pedidos WHERE token=%s AND status IN ('aguardando_pagamento','matriculado')",(token,))
            p=cur.fetchone()
        if not p: abort(404)
        p=dict(p)
        return tela("pagamento",p=p,qr=privado(p["pix_key"]) if p["pix_key"] and p["status"]=="aguardando_pagamento" else None)
    @bp.post("/mew/pre-matriculas/<int:id>/confirmar")
    def confirmar(id):
        admin(); checar()
        try:
            with banco() as cur:
                p=pedido(cur,id,True)
                if p["status"]=="matriculado": return redirect(url_for("pre.painel"))
                if p["status"]!="aguardando_pagamento" or request.form.get("confirmacao")!="1": raise ValueError("Valide a documentação e confirme o pagamento recebido.")
                ref=request.form.get("referencia","").strip()[:200]
                if not ref: raise ValueError("Informe a referência do pagamento conferido.")
                cur.execute("SELECT 1 FROM pre_pedidos WHERE metodo=%s AND referencia_pagamento=%s AND id<>%s",(p["metodo"],ref,id))
                if cur.fetchone(): raise ValueError("Esta referência de pagamento já foi utilizada.")
                d=p["dados"]
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(d["cpf"],))
                cur.execute("SELECT 1 FROM dados_pessoais WHERE regexp_replace(COALESCE(cpf,''),'[^0-9]','','g')=%s",(d["cpf"],))
                if cur.fetchone(): raise ValueError("CPF já cadastrado. Trate este pedido no atendimento para evitar duplicidade.")
                ids=disciplinas_prontas(cur,p)
                while True:
                    ra=core.gerar_ra()
                    cur.execute("SELECT 1 FROM alunos WHERE ra=%s",(ra,))
                    if not cur.fetchone(): break
                cur.execute("INSERT INTO alunos(nome,email,ra,senha) VALUES(%s,%s,%s,%s) RETURNING id",(d["nome"],d["email"],ra,generate_password_hash(d["cpf"])))
                aluno=cur.fetchone()["id"]
                campos=("cpf","rg","rg_orgao","rg_uf","telefone","endereco","cidade","estado","cep","curso_referencia","nome_mae","nome_pai")
                cur.execute("INSERT INTO dados_pessoais(aluno_id,"+",".join(campos)+") VALUES("+",".join(["%s"]*(len(campos)+1))+")",(aluno,*[d[k] for k in campos]))
                cur.execute("INSERT INTO situacao_financeira(aluno_id,forma_pagamento,status,parcelas_total,parcelas_pagas,valor_total) VALUES(%s,%s,'pago',1,1,%s)",
                    (aluno,"avista" if p["metodo"]=="pix" else "cartao",p["total_centavos"]/100))
                inicio=datetime.now()+timedelta(days=1); fim=inicio+timedelta(days=int(os.getenv("DISCIPLINA_PRAZO_DIAS","60")))
                for disc in ids:
                    cur.execute("INSERT INTO aluno_disciplina(aluno_id,disciplina_id) VALUES(%s,%s) ON CONFLICT DO NOTHING",(aluno,disc))
                    cur.execute("INSERT INTO aluno_disciplina_datas(aluno_id,disciplina_id,data_inicio,data_fim_previsto) VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING",(aluno,disc,inicio.strftime("%d/%m/%Y"),fim.strftime("%d/%m/%Y")))
                cur.execute("UPDATE pre_pedidos SET status='matriculado',aluno_id=%s,pago=now(),referencia_pagamento=%s WHERE id=%s",(aluno,ref,id))
        except Exception as exc: return tela("erro",erro=str(exc) if isinstance(exc,ValueError) else "Não foi possível efetivar a matrícula. Nenhum cadastro parcial foi confirmado."),400
        try: core.criar_contrato_aluno(aluno)
        except Exception: return tela("erro",erro="Matrícula criada. Confira a geração do contrato no MEW antes de enviar acesso."),502
        try:
            core.enviar_boas_vindas_titan(aluno,referencia="pre-matricula:"+p["protocolo"],pagamento_id=ref)
        except Exception: pass
        return redirect(url_for("pre.painel"))
    app.register_blueprint(bp)
