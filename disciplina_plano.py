"""Catálogo independente de planos de ensino SIGEU. Nenhuma matrícula automática."""
from __future__ import annotations
import hashlib
import hmac
import json
import secrets
import re
from datetime import datetime
from decimal import Decimal
from html import escape
from zoneinfo import ZoneInfo
from io import BytesIO

from flask import abort, redirect, render_template_string, request, session, send_file, url_for

DOCENTES = (
    "Heloísa S. Ramos", "Rosália R. de Almeida", "Jair L. da Silva",
    "Ana P. C. Pinto", "Maria F. S. A. Henrique", "Nilza D. da Silva",
    "Lucinéia R. de Oliveira", "Maria I. S. Inácio", "Vilma G. Macedo",
    "Patrícia T. Muniz", "Lucimara F. do N. da Silva", "Fernanda C. de Sousa",
    "Flávio L. S. dos Santos", "Maria R. F. da Silva", "Roselina S. Pinheiro",
    "Carmem M. Costa", "Sebastiana P. dos S. Leite", "Claudete da Silva",
    "Daniela A. de S. Fontes", "Sandra E. da Cruz", "Rosa M. M. da Silva",
    "Maria A. B. de Abreu", "Leila M. dos Reis", "Lúcia H. R. Ribeiro",
    "Edson B. Ramos",
)
BASE = "https://sigeueducacional.com.br"
VIDEO = "https://www.video.com"
PDF = "https://www.pdf.com"
FINALIDADE = ("Plano de ensino autenticado para validação de carga horária, ementa, "
             "metodologia e avaliação da aprendizagem. Documento curricular de referência; "
             "não comprova matrícula, frequência, aprovação, integralização ou conclusão de disciplina. "
             "O aproveitamento de estudos depende da análise da instituição de destino.")
CAMPOS = ("ementa", "objetivo_geral", "objetivos_especificos", "habilidades",
          "pre_requisitos", "enquadramento_curricular", "metodologia",
          "avaliacao", "bibliografia_basica", "bibliografia_complementar")

def migrar(get_db):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS disciplina_plano (
            id SERIAL PRIMARY KEY,
            codigo TEXT NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            carga_horaria INTEGER NOT NULL DEFAULT 80 CHECK(carga_horaria > 0),
            valor NUMERIC(12,2) NOT NULL DEFAULT 799.90 CHECK(valor >= 0),
            docente TEXT,
            conteudo JSONB NOT NULL,
            video_url TEXT NOT NULL DEFAULT 'https://www.video.com',
            pdf_url TEXT NOT NULL DEFAULT 'https://www.pdf.com',
            status TEXT NOT NULL DEFAULT 'rascunho' CHECK(status IN ('rascunho','publicado','retirado')),
            documento_pdf BYTEA,
            hash_conteudo TEXT,
            hash_pdf TEXT,
            emitido_em TIMESTAMPTZ,
            disciplina_id INTEGER REFERENCES disciplinas(id),
            criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
        )""")
        cur.execute("""
        CREATE TABLE IF NOT EXISTS disciplina_plano_docentes (
            nome TEXT PRIMARY KEY,
            confirmado BOOLEAN NOT NULL DEFAULT FALSE
        )""")
        for nome in DOCENTES:
            cur.execute("INSERT INTO disciplina_plano_docentes(nome) VALUES(%s) ON CONFLICT DO NOTHING", (nome,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def _texto(valor, limite):
    if not isinstance(valor, str) or not valor.strip() or len(valor.strip()) > limite:
        raise ValueError("Campo textual obrigatório ou acima do limite de tamanho.")
    return valor.strip()

def _carga_unidade(unidade):
    titulo = str(unidade.get("titulo") or "")
    sufixo = re.search(r"\s+[—–-]\s*(\d+)\s*h\s*$", titulo, re.I)
    carga = unidade.get("carga_horaria")
    if carga is None:
        if not sufixo:
            raise ValueError("Informe a carga horária de cada unidade temática.")
        carga = int(sufixo.group(1))
    if isinstance(carga, bool) or not isinstance(carga, int) or carga <= 0:
        raise ValueError("A carga horária de cada unidade deve ser um inteiro positivo.")
    if sufixo and int(sufixo.group(1)) != carga:
        raise ValueError("A carga horária do título diverge da carga informada.")
    return carga

def validar(dados):
    if not isinstance(dados, dict):
        raise ValueError("Informe um objeto JSON.")
    nome = _texto(dados.get("nome"), 180)
    carga = int(dados.get("carga_horaria", 80))
    valor = Decimal(str(dados.get("valor", "799.90")))
    if not 1 <= carga <= 1000 or not valor.is_finite() or not 0 <= valor <= 100000 or valor != valor.quantize(Decimal("0.01")):
        raise ValueError("Carga horária ou preço inválido.")
    docente = str(dados.get("docente") or "").strip()
    if len(docente) > 150:
        raise ValueError("Nome docente muito longo.")
    campos = {k: _texto(dados.get(k), 2200 if k.startswith("bibliografia") else 1800) for k in CAMPOS}
    unidades = dados.get("unidades")
    if not isinstance(unidades, list) or not 4 <= len(unidades) <= 10:
        raise ValueError("Informe de quatro a dez unidades programáticas.")
    limpas = []
    for u in unidades:
        if not isinstance(u, dict):
            raise ValueError("Unidade inválida.")
        titulo = _texto(u.get("titulo"), 120)
        topicos = u.get("topicos")
        if not isinstance(topicos, list) or not 5 <= len(topicos) <= 8:
            raise ValueError("Cada unidade precisa de cinco a oito tópicos.")
        topicos = [_texto(t, 120) for t in topicos]
        if sum(map(len, topicos)) + len(titulo) > 650:
            raise ValueError("Unidade acima do limite de paginação institucional.")
        horas = _carga_unidade(u)
        if not re.search(r"\s+[—–-]\s*\d+\s*h\s*$",titulo,re.I):
            titulo += f" — {horas}h"
        limpas.append({"titulo": titulo, "topicos": topicos, "carga_horaria": horas})
    if sum(u["carga_horaria"] for u in limpas) != carga:
        raise ValueError("A soma das cargas horárias das unidades precisa coincidir com a carga total.")
    if sum(len(campos[k]) for k in ("ementa","objetivo_geral","objetivos_especificos","habilidades")) > 4800:
        raise ValueError("Ementa e objetivos excedem a capacidade da página de identificação.")
    for k in ("bibliografia_basica","bibliografia_complementar"):
        refs = [x.strip() for x in campos[k].splitlines() if x.strip()]
        if len(refs) != 5 or any(not re.search(r"\*\*[^*]+\*\*",x) for x in refs):
            raise ValueError("Informe cinco livros por bibliografia, um por linha, com título entre **.")
    campos["unidades"] = limpas
    return nome, carga, valor, docente, campos

def criar(get_db, dados):
    nome, carga, valor, docente, campos = validar(dados)
    conn = get_db()
    try:
        cur = conn.cursor()
        codigo = "PE-" + secrets.token_hex(12).upper()
        cur.execute("""INSERT INTO disciplina_plano(codigo,nome,carga_horaria,valor,docente,conteudo)
                    VALUES(%s,%s,%s,%s,%s,%s::jsonb) RETURNING codigo""",
                    (codigo,nome,carga,valor,docente or None,json.dumps(campos,ensure_ascii=False)))
        codigo = cur.fetchone()["codigo"]
        conn.commit()
        return codigo
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def _html_documento(row, codigo, digest, qr, agora):
    from disciplina_plano_layout import build_catalog_plan
    return build_catalog_plan(row,codigo,digest,qr,agora,BASE,FINALIDADE)


def publicar(servico, codigo):
    from disciplina_plano_render import render_catalog_pdf
    from pypdf import PdfReader
    # A geração do PDF pode exceder idle_in_transaction_session_timeout.
    # Encerra a leitura antes da renderização e reabre a transação para persistir.
    conn = servico.get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM disciplina_plano WHERE codigo=%s",(codigo,))
        row = cur.fetchone()
        if not row or row["status"] != "rascunho":
            raise ValueError("Somente rascunhos podem ser emitidos.")
        row = dict(row)
        if row["docente"]:
            cur.execute("SELECT 1 FROM disciplina_plano_docentes WHERE nome=%s AND confirmado=TRUE",(row["docente"],))
            if not cur.fetchone():
                raise ValueError("Confirme a autorização do docente no cadastro de referência ou deixe o campo vazio.")
        conn.commit()
    finally:
        conn.close()

    if sum(_carga_unidade(u) for u in row["conteudo"]["unidades"]) != row["carga_horaria"]:
        raise ValueError("A soma das cargas horárias das unidades diverge da carga total.")
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    material = {"codigo":codigo,"nome":row["nome"],"carga_horaria":row["carga_horaria"],
                "docente":row["docente"],"conteudo":row["conteudo"],"emissao":agora.isoformat()}
    digest = hashlib.sha256(json.dumps(material,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    qr = servico.gerar_qrcode_base64(f"{BASE}/planos-de-ensino/{codigo}/validar")
    if not qr:
        raise ValueError("QR Code não gerado.")
    html = _html_documento(row,codigo,digest,qr,agora)
    pdf = render_catalog_pdf(html,base_url=BASE)
    reader = PdfReader(BytesIO(pdf))
    if len(reader.pages) != 3:
        raise ValueError(f"O modelo requer três páginas; PDF gerou {len(reader.pages)}.")
    import unicodedata
    def normal(s):
        # Quebras de linha dentro de títulos hifenizados e espaços entre
        # fontes regulares/negrito são artefatos da extração, não do conteúdo.
        return "".join(ch for ch in unicodedata.normalize("NFKC",s.replace("**",""))
                       if not ch.isspace() and unicodedata.category(ch) != "Cf")
    textos = [normal(page.extract_text() or "") for page in reader.pages]
    def conferir(pagina, item):
        if normal(item) not in textos[pagina]:
            raise ValueError("Falha de conferência na página " + str(pagina+1) + ": " + item[:90])
    for k in ("ementa","objetivo_geral","objetivos_especificos","habilidades"):
        conferir(0,row["conteudo"][k])
    for u in row["conteudo"]["unidades"]:
        for item in [u["titulo"], *u["topicos"]]:
            conferir(1,item)
    for k in ("metodologia","avaliacao"):
        conferir(1,row["conteudo"][k])
    for k in ("bibliografia_basica","bibliografia_complementar"):
        for item in row["conteudo"][k].splitlines():
            if item.strip():
                conferir(2,item)
    if normal(codigo) not in textos[2] or normal(digest) not in textos[2]:
        raise ValueError("Autenticação ausente no PDF.")
    pdf_sha = hashlib.sha256(pdf).hexdigest()

    conn = servico.get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM disciplina_plano WHERE codigo=%s FOR UPDATE",(codigo,))
        atual = cur.fetchone()
        if not atual or atual["status"] != "rascunho":
            raise ValueError("O estado do plano mudou durante a geração; nenhuma versão foi sobrescrita.")
        if any(atual[k] != row[k] for k in ("nome","carga_horaria","docente","conteudo","valor")):
            raise ValueError("O conteúdo mudou durante a geração; emita novamente.")
        if atual["docente"]:
            cur.execute("SELECT 1 FROM disciplina_plano_docentes WHERE nome=%s AND confirmado=TRUE",(atual["docente"],))
            if not cur.fetchone():
                raise ValueError("A autorização docente mudou durante a geração.")
        cur.execute("""UPDATE disciplina_plano SET status='publicado',documento_pdf=%s,
                    hash_conteudo=%s,hash_pdf=%s,emitido_em=%s WHERE codigo=%s AND status='rascunho'""",
                    (pdf,digest,pdf_sha,agora,codigo))
        if cur.rowcount != 1:
            raise ValueError("Publicação concorrente; nenhuma versão foi sobrescrita.")
        conn.commit()
    except Exception:
        if not conn.closed:
            conn.rollback()
        raise
    finally:
        conn.close()


def atrelar_plano(get_db, codigo, disciplina_id):
    """Vincula documento publicado a cadastro existente, sem criar registros acadêmicos."""
    import unicodedata
    def norm(v):
        return " ".join("".join(c for c in unicodedata.normalize("NFKD",str(v).casefold()) if not unicodedata.combining(c)).split())
    if not isinstance(disciplina_id,int) or disciplina_id < 1:
        raise ValueError("Selecione uma disciplina existente.")
    conn=get_db()
    try:
        cur=conn.cursor()
        cur.execute("SELECT id,nome,carga_horaria FROM disciplinas WHERE id=%s FOR UPDATE",(disciplina_id,))
        disc=cur.fetchone()
        if not disc:
            raise ValueError("Disciplina inexistente.")
        cur.execute("SELECT codigo,nome,carga_horaria,status,disciplina_id,documento_pdf,hash_pdf FROM disciplina_plano WHERE codigo=%s FOR UPDATE",(codigo,))
        plano=cur.fetchone()
        if not plano or plano["status"]!="publicado" or not plano["documento_pdf"] or not plano["hash_pdf"]:
            raise ValueError("Selecione um plano publicado e íntegro.")
        if not hmac.compare_digest(hashlib.sha256(bytes(plano["documento_pdf"])).hexdigest(),plano["hash_pdf"]):
            raise ValueError("Falha de integridade do PDF.")
        if norm(plano["nome"])!=norm(disc["nome"]):
            raise ValueError("Os títulos da disciplina e do plano são diferentes. Confira a correspondência curricular; não será feito um vínculo incorreto.")
        if plano["carga_horaria"]!=disc["carga_horaria"]:
            raise ValueError("As cargas horárias não coincidem.")
        if plano["disciplina_id"] not in (None,disciplina_id):
            raise ValueError("Este plano está associado a outra disciplina.")
        cur.execute("UPDATE disciplina_plano SET disciplina_id=NULL WHERE disciplina_id=%s AND codigo<>%s AND status='publicado'",(disciplina_id,codigo))
        cur.execute("UPDATE disciplina_plano SET disciplina_id=%s WHERE codigo=%s",(disciplina_id,codigo))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def efetivar(get_db, codigo):
    """Ação administrativa explícita: cadastro acadêmico, sem matrícula nem provas fictícias."""
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM disciplina_plano WHERE codigo=%s FOR UPDATE",(codigo,))
        row = cur.fetchone()
        if not row or row["status"] != "publicado":
            raise ValueError("Publique o plano antes da efetivação.")
        if row["disciplina_id"]:
            raise ValueError("Este plano já está associado a uma disciplina.")
        cur.execute("SELECT id FROM disciplinas WHERE lower(trim(nome))=lower(trim(%s))",(row["nome"],))
        if cur.fetchone():
            raise ValueError("Já existe uma disciplina com este nome; não será duplicada.")
        cur.execute("INSERT INTO disciplinas(nome,carga_horaria) VALUES(%s,%s) RETURNING id",(row["nome"],row["carga_horaria"]))
        did = cur.fetchone()["id"]
        unidades = row["conteudo"]["unidades"]
        # O sistema legado opera com quatro capítulos avaliativos.
        for i in range(4):
            titulos = [u["titulo"] for u in unidades[i*len(unidades)//4:(i+1)*len(unidades)//4]]
            cur.execute("INSERT INTO capitulos(disciplina_id,titulo,video_url,pdf_url) VALUES(%s,%s,%s,%s) RETURNING id",
                        (did," / ".join(titulos),"",""))
            cid = cur.fetchone()["id"]
            cur.execute("INSERT INTO provas(capitulo_id,questoes_json) VALUES(%s,'[]')",(cid,))
        cur.execute("UPDATE disciplina_plano SET disciplina_id=%s WHERE codigo=%s",(did,codigo))
        conn.commit()
        return did
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

ESTILO = """<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f8;color:#28323d;font:16px Arial,sans-serif}
header{background:#25384b;color:#fff;padding:22px 5%;display:flex;align-items:center;gap:15px}
header img{width:55px;max-height:55px;object-fit:contain}header a{color:white;text-decoration:none}
main{max-width:1160px;margin:32px auto;padding:0 18px}section,article{background:#fff;border:1px solid #dce3e9;padding:25px;border-radius:9px;margin:16px 0}
h1{font-size:30px;margin:10px 0}h2{font-size:21px}p{line-height:1.55}.oferta{color:#187647;background:#e8f5ed;font-size:12px;padding:7px 12px;display:inline-block;border-radius:4px;font-weight:bold;letter-spacing:1px}.preco{font-weight:700;font-size:32px;color:#187647}
a{color:#234c74}button,.btn{background:#25384b;color:white;padding:10px 15px;display:inline-block;border:none;border-radius:4px;text-decoration:none;cursor:pointer;font-weight:bold}
button{margin:5px 0}textarea{display:block;width:100%;min-height:260px;font:14px monospace;padding:12px}input,select{padding:8px;max-width:100%}
small,.muted{color:#586776}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}.grid article{margin:0}iframe{width:100%;height:950px;border:1px solid #dce3e9}.erro{color:#a32a29}.ok{color:#187647}
@media(max-width:680px){iframe{height:650px}h1{font-size:23px}section{padding:15px}}
</style>"""
CAB = """<header><img src="/static/img/logo_declaracao.png" alt="SIGEU"><div><b>SIGEU Educacional</b><br><small style="color:white">Instituto de Educação Integrada</small></div></header>"""
PUBLIC_STYLE = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Planos de ensino | Instituto SIGEduc</title><link rel="icon" href="{{url_for('static',filename='img/favicon.ico')}}"><link rel="stylesheet" href="{{url_for('static',filename='css/public_polish.css')}}"><style>
body{margin:0;font:15px Arial,Helvetica,sans-serif;color:#20262a;background:#eef1f3}
.catalog-shell{max-width:1240px;margin:auto;padding:28px 20px 12px;min-height:65vh}
.catalog-path{font-size:12px;color:#657078;margin:0 0 17px}
.catalog-path a{color:#46545b;text-decoration:none}
.catalog-hero{background:#fff;border:1px solid #d7dde1;border-radius:20px 5px 20px 5px;overflow:hidden;box-shadow:0 12px 35px rgba(31,39,44,.07)}
.catalog-accent{height:5px;background:linear-gradient(90deg,#ef5777,#9f285d,#5c3b8c,#3157b7,#0ba6b5,#ef7627)}
.catalog-summary{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:28px;padding:30px 32px}
.catalog-kicker{font-size:11px;font-weight:800;letter-spacing:1px;color:#197044;background:#e7f6ee;padding:7px 12px;display:inline-block;border-radius:8px 3px}
.catalog-summary h1{font-size:clamp(23px,3vw,32px);line-height:1.18;margin:13px 0;color:#30363a}
.catalog-facts{display:flex;gap:9px;flex-wrap:wrap;margin:15px 0}
.catalog-facts span{background:#f2f4f5;border:1px solid #e1e5e8;border-radius:8px 3px;padding:8px 11px;font-size:12px;font-weight:700}
.catalog-summary p{font-size:13px;line-height:1.5;color:#58656c;margin:8px 0}
.catalog-price{border-left:1px solid #d7dde1;padding-left:24px;display:flex;flex-direction:column;justify-content:center;gap:9px}
.catalog-price small{color:#657078;font-size:12px}.catalog-price strong{font-size:32px;color:#187647;line-height:1.15}
.catalog-action{display:inline-flex;align-items:center;justify-content:center;text-decoration:none;background:#30363a;color:#fff;font-weight:800;padding:11px 15px;border-radius:9px 3px;font-size:13px}
.catalog-action.green{background:#15834d}.catalog-action.outline{background:#fff;color:#30363a;border:1px solid #d7dde1}
.catalog-document{margin-top:20px;background:white;border:1px solid #d7dde1;border-radius:16px 4px;overflow:hidden}
.catalog-document-head{padding:20px 25px;background:#f8f9fa;border-bottom:1px solid #d7dde1;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.catalog-document-head h2{font-size:18px;margin:0 0 5px}.catalog-document-head p{font-size:12px;color:#657078;margin:0}
.catalog-frame{display:block;width:100%;height:1080px;border:0;background:#eef1f3}
.catalog-note{font-size:12px;color:#657078;line-height:1.55;margin:0;padding:15px 25px;border-top:1px solid #d7dde1}
.catalog-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin-top:20px}
.catalog-list article{background:white;border:1px solid #d7dde1;padding:24px;border-radius:16px 4px}
.catalog-list h2{font-size:19px;line-height:1.3}
@media(max-width:700px){.catalog-shell{padding:18px 12px}.catalog-summary{grid-template-columns:1fr;padding:20px;gap:14px}.catalog-price{border-left:0;border-top:1px solid #d7dde1;padding:14px 0 0}.catalog-frame{height:720px}.catalog-document-head{padding:16px}.catalog-note{padding:14px}}
</style></head><body>{% include '_public_header.html' %}"""
PUBLIC_FOOT = """{% include '_public_footer.html' %}</body></html>"""

def moeda(v):
    return "R$ " + f"{v:,.2f}".replace(",","X").replace(".",",").replace("X",".")

def registrar(app, servico):
    def consulta(sql, args=(), all=False):
        conn = servico.get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute(sql,args)
            return cur.fetchall() if all else cur.fetchone()
        finally:
            conn.close()
    def admin():
        return bool(session.get("mew_admin"))
    def token():
        if not session.get("disciplina_plano_csrf"):
            session["disciplina_plano_csrf"] = secrets.token_urlsafe(32)
        return session["disciplina_plano_csrf"]
    def auth_post():
        if not hmac.compare_digest(str(request.form.get("csrf","")),token()):
            abort(403)

    @app.get("/planos-de-ensino")
    def disciplina_plano_index():
        rows=consulta("SELECT codigo,nome,carga_horaria,valor FROM disciplina_plano WHERE status='publicado' ORDER BY nome",all=True)
        return render_template_string(PUBLIC_STYLE+"""<main class="catalog-shell"><div class="catalog-path"><a href="/">Início</a> / Disciplinas isoladas / Planos de ensino</div><div class="catalog-hero"><div class="catalog-accent"></div><div class="catalog-summary"><div><span class="catalog-kicker">CATÁLOGO ACADÊMICO</span><h1>Planos de ensino | Disciplinas isoladas</h1><p>Consulte o conteúdo curricular, carga horária e documentação institucional antes da contratação.</p></div></div></div><div class="catalog-list">{% for r in rows %}<article><span class="catalog-kicker">DISCIPLINA EM OFERTA</span><h2>{{r.nome}}</h2><p>{{r.carga_horaria}} horas · EaD</p><p><strong>{{moeda(r.valor)}}</strong></p><a class="catalog-action" href="{{url_for('disciplina_plano_publico',codigo=r.codigo)}}">Consultar plano de ensino</a></article>{% else %}<article>Nenhum plano publicado no momento.</article>{% endfor %}</div></main>"""+PUBLIC_FOOT,rows=rows,moeda=moeda)

    @app.get("/planos-de-ensino/<codigo>")
    def disciplina_plano_publico(codigo):
        r=consulta("SELECT codigo,nome,carga_horaria,valor,status FROM disciplina_plano WHERE codigo=%s",(codigo,))
        if r and r["status"]=="retirado" and codigo in ("PE-POO-I-80H-20261211","PE-POO-I-80H-20261211-V2","PE-POO-I-80H-20261211-V3"):
            novo=consulta("SELECT codigo FROM disciplina_plano WHERE codigo=%s AND status='publicado'",("PE-POO-I-80H-20261211-V4",))
            if novo: return redirect(url_for("disciplina_plano_publico",codigo=novo["codigo"]),302)
        if not r or r["status"]!="publicado": abort(404)
        return render_template_string(PUBLIC_STYLE+"""<main class="catalog-shell"><div class="catalog-path"><a href="/">Início</a> / <a href="/planos-de-ensino">Catálogo de planos de ensino</a> / Disciplina</div>
        <div class="catalog-hero"><div class="catalog-accent"></div><div class="catalog-summary"><div><span class="catalog-kicker">DISCIPLINA EM OFERTA</span><h1>{{r.nome}}</h1><div class="catalog-facts"><span>{{r.carga_horaria}} HORAS</span><span>EDUCAÇÃO A DISTÂNCIA</span><span>PLANO AUTENTICADO</span></div><p>Consulte o plano de ensino e encaminhe-o à coordenação de sua instituição para análise de equivalência curricular antes da contratação.</p></div><aside class="catalog-price"><small>Valor ofertado por disciplina</small><strong>{{moeda(r.valor)}}</strong><a class="catalog-action green" href="https://wa.me/5521990020262?text={{('Olá! Gostaria de informações sobre a disciplina '+r.nome)|urlencode}}" target="_blank" rel="noopener">CONSULTAR CONTRATAÇÃO</a><a class="catalog-action outline" href="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}" target="_blank" rel="noopener">ABRIR PLANO EM PDF</a></aside></div></div>
        <div class="catalog-document"><div class="catalog-document-head"><div><h2>Plano de ensino institucional</h2><p>Documento curricular · PDF institucional · QR Code de validação</p></div><a class="catalog-action outline" href="{{url_for('disciplina_plano_validar',codigo=r.codigo)}}">Verificar autenticidade</a></div><iframe class="catalog-frame" title="Plano de ensino em PDF" src="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}#view=FitH"></iframe><p class="catalog-note">{{finalidade}}</p></div></main>"""+PUBLIC_FOOT,r=r,moeda=moeda,finalidade=FINALIDADE)

    @app.get("/planos-de-ensino/<codigo>/pdf")
    def disciplina_plano_pdf(codigo):
        r=consulta("SELECT documento_pdf,hash_pdf FROM disciplina_plano WHERE codigo=%s AND status='publicado'",(codigo,))
        if not r or not r["documento_pdf"]: abort(404)
        data=bytes(r["documento_pdf"])
        if not hmac.compare_digest(hashlib.sha256(data).hexdigest(),r["hash_pdf"]): abort(409)
        return send_file(BytesIO(data),mimetype="application/pdf",download_name=f"plano-{codigo}.pdf",max_age=0)

    @app.get("/planos-de-ensino/<codigo>/validar")
    def disciplina_plano_validar(codigo):
        r=consulta("SELECT nome,codigo,carga_horaria,status,emitido_em,hash_conteudo,hash_pdf,documento_pdf FROM disciplina_plano WHERE codigo=%s",(codigo,))
        if not r or r["status"]=="rascunho": abort(404)
        valido=bool(r["status"]=="publicado" and r["documento_pdf"] and hmac.compare_digest(hashlib.sha256(bytes(r["documento_pdf"])).hexdigest(),r["hash_pdf"]))
        return render_template_string(PUBLIC_STYLE+"""<main class="catalog-shell"><div class="catalog-document"><div style="padding:25px"><h1>Validação de plano de ensino</h1><h2 class="{{'ok' if valido else 'erro'}}">{{'Registro institucional localizado e PDF íntegro' if valido else 'Documento indisponível ou retirado'}}</h2><p>{{r.nome}} · {{r.carga_horaria}} horas</p><p>Protocolo: {{r.codigo}}<br>Emissão: {{r.emitido_em}}</p><p style="overflow-wrap:anywhere">SHA-256 do conteúdo: {{r.hash_conteudo}}<br>SHA-256 do PDF: {{r.hash_pdf}}</p><p>{{finalidade}}</p><p>Autenticação por registro institucional, código e conferência de integridade; não equivale a assinatura digital qualificada ICP-Brasil.</p>{% if valido %}<a class="catalog-action" href="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}">Conferir documento original</a>{% endif %}</div></div></main>"""+PUBLIC_FOOT,r=r,valido=valido,finalidade=FINALIDADE),200 if valido else 410

    @app.route("/mew/disciplinas-plano",methods=["GET","POST"])
    def disciplina_plano_admin():
        if not admin(): return redirect("/mew/login")
        erro=None
        if request.method=="POST":
            auth_post()
            try:
                acao=request.form.get("acao")
                codigo=request.form.get("codigo","")
                if acao=="criar":
                    raw=request.form.get("json","")
                    if len(raw)>100000: raise ValueError("JSON acima de 100 KB.")
                    criar(servico.get_db_connection,json.loads(raw))
                elif acao=="publicar":
                    if request.form.get("confirmacao")!="1": raise ValueError("Confirme a revisão e autorização.")
                    publicar(servico,codigo)
                elif acao=="atrelar":
                    atrelar_plano(servico.get_db_connection,codigo,request.form.get("disciplina_id",type=int))
                    return redirect(url_for("disciplina_plano_admin",vinculado=1)+"#atrelar-plano")
                elif acao=="efetivar":
                    if request.form.get("confirmacao")!="1": raise ValueError("Confirme a efetivação.")
                    efetivar(servico.get_db_connection,codigo)
                elif acao in ("retirar","confirmar_docente"):
                    conn=servico.get_db_connection()
                    try:
                        cur=conn.cursor()
                        if acao=="retirar":
                            cur.execute("UPDATE disciplina_plano SET status='retirado' WHERE codigo=%s AND status='publicado'",(codigo,))
                        else:
                            if request.form.get("confirmacao")!="1": raise ValueError("Confirme a autorização docente.")
                            cur.execute("UPDATE disciplina_plano_docentes SET confirmado=TRUE WHERE nome=%s",(request.form.get("docente",""),))
                        conn.commit()
                    except Exception:
                        conn.rollback()
                        raise
                    finally:
                        conn.close()
                else: raise ValueError("Ação desconhecida.")
                return redirect(url_for("disciplina_plano_admin"))
            except (ValueError,TypeError,ArithmeticError) as e:
                erro=str(e)
            except Exception:
                app.logger.exception("Falha no catálogo de planos")
                erro="Operação interrompida; consulte os logs. Nenhuma alteração parcial confirmada."
        rows=consulta("SELECT codigo,nome,carga_horaria,valor,docente,status,disciplina_id,conteudo FROM disciplina_plano ORDER BY id DESC",all=True)
        docentes=consulta("SELECT nome,confirmado FROM disciplina_plano_docentes ORDER BY nome",all=True)
        disciplinas=consulta("SELECT id,nome,carga_horaria FROM disciplinas ORDER BY nome,id",all=True)
        modelo={"nome":"","carga_horaria":80,"valor":"799.90","docente":"","ementa":"","objetivo_geral":"","objetivos_especificos":"","habilidades":"","pre_requisitos":"Nenhum","enquadramento_curricular":"","metodologia":"","avaliacao":"","bibliografia_basica":"","bibliografia_complementar":"","unidades":[{"titulo":"","carga_horaria":8,"topicos":["","","","","",""]} for _ in range(10)]}
        return render_template_string(ESTILO+CAB+"""<main><a href="/mew/dashboard">← Painel MEW</a><h1>Disciplinas com plano de ensino</h1><p>Catálogo independente. Publicar um plano não cria disciplina, vínculo docente ou matrícula.</p><p><a href="/planos-de-ensino" target="_blank">Abrir catálogo público</a></p>{% if erro %}<section class="erro">{{erro}}</section>{% endif %}
        <section><h2>CRIAR PLANO DE DISCIPLINA SIGEU</h2><p>Cole o conteúdo revisado em JSON. Não utiliza API paga. Os links provisórios são armazenados somente no catálogo.</p><form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="criar"><textarea name="json" required>{{modelo}}</textarea><button>Salvar rascunho</button></form></section>
        <section id="atrelar-plano"><h2>Atrelar plano a disciplina existente</h2><p>Selecione uma disciplina cadastrada e um plano publicado. O novo vínculo substitui o plano de catálogo anterior sem alterar matrícula, capítulos ou notas.</p>
        {% if vinculado %}<p class="ok" role="status">Plano vinculado com sucesso.</p>{% endif %}
        <form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="atrelar">
        <p><label for="disciplina_id">Disciplina cadastrada</label><br><select id="disciplina_id" name="disciplina_id" required><option value="">Selecione...</option>{% for d in disciplinas %}<option value="{{d.id}}">{{d.nome}} — {{d.carga_horaria}}h (#{{d.id}})</option>{% endfor %}</select></p>
        <p><label for="codigo_plano">Plano publicado</label><br><select id="codigo_plano" name="codigo" required><option value="">Selecione...</option>{% for r in rows if r.status=='publicado' %}<option value="{{r.codigo}}">{{r.nome}} — {{r.carga_horaria}}h · {{r.codigo}}{% if r.disciplina_id %} (vinculado #{{r.disciplina_id}}){% endif %}</option>{% endfor %}</select></p>
        <button>Atrelar plano</button></form></section>
        <section><h2>Planos cadastrados</h2>{% for r in rows %}<article><b>{{r.nome}}</b> · {{r.carga_horaria}}h · {{moeda(r.valor)}} · {{r.status}}<p>Docente: {{r.docente or 'A designar'}} · {{r.codigo}}</p>
        {% if r.status=='rascunho' %}<details><summary>Conferir conteúdo curricular antes da publicação</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{{r.conteudo|tojson(indent=2)}}</pre></details><form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="codigo" value="{{r.codigo}}"><input type="hidden" name="acao" value="publicar"><label><input type="checkbox" name="confirmacao" value="1" required> Revisei conteúdo, bibliografia e autorizo a emissão institucional.</label><br><button>Publicar plano autenticado</button></form>
        {% elif r.status=='publicado' %}<p><a href="{{url_for('disciplina_plano_publico',codigo=r.codigo)}}" target="_blank">Link público</a> · <a href="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}" target="_blank">PDF</a></p>
        {% if not r.disciplina_id %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="codigo" value="{{r.codigo}}"><input type="hidden" name="acao" value="efetivar"><label><input type="checkbox" required name="confirmacao" value="1"> Autorizo criar o cadastro acadêmico sem matrícula; materiais e avaliações ainda precisam ser cadastrados.</label><br><button>Efetivar disciplina</button></form>{% else %}<p class="ok">Vinculado à disciplina acadêmica #{{r.disciplina_id}}.</p>{% endif %}
        <form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="codigo" value="{{r.codigo}}"><input type="hidden" name="acao" value="retirar"><button onclick="return confirm('Retirar este plano do catálogo?')">Retirar oferta</button></form>{% endif %}</article>{% else %}<p>Nenhum plano cadastrado.</p>{% endfor %}</section>
        <section><h2>Cadastro docente de referência ({{docentes|length}})</h2><p>Lista interna de possíveis docentes. Confirme a autorização real antes de atribuir o nome a qualquer plano.</p>{% for d in docentes %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="confirmar_docente"><input type="hidden" name="docente" value="{{d.nome}}"><b>{{d.nome}}</b> {% if d.confirmado %}<span class="ok">Autorização confirmada</span>{% else %}<label><input type="checkbox" name="confirmacao" value="1" required> Autorização verificada</label> <button>Confirmar</button>{% endif %}</form>{% endfor %}</section></main>""",rows=rows,docentes=docentes,disciplinas=disciplinas,vinculado=request.args.get("vinculado")=="1",csrf=token(),erro=erro,modelo=json.dumps(modelo,ensure_ascii=False,indent=2),moeda=moeda)
