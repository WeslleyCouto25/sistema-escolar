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
    campos = {k: _texto(dados.get(k), 2200 if k.startswith("bibliografia") else 1400) for k in CAMPOS}
    unidades = dados.get("unidades")
    if not isinstance(unidades, list) or not 4 <= len(unidades) <= 8:
        raise ValueError("Informe de quatro a oito unidades programáticas.")
    limpas = []
    for u in unidades:
        if not isinstance(u, dict):
            raise ValueError("Unidade inválida.")
        titulo = _texto(u.get("titulo"), 120)
        topicos = u.get("topicos")
        if not isinstance(topicos, list) or not 2 <= len(topicos) <= 8:
            raise ValueError("Cada unidade precisa de dois a oito tópicos.")
        topicos = [_texto(t, 120) for t in topicos]
        if sum(map(len, topicos)) + len(titulo) > 650:
            raise ValueError("Unidade acima do limite de paginação institucional.")
        limpas.append({"titulo": titulo, "topicos": topicos})
    if sum(len(campos[k]) for k in ("ementa","objetivo_geral","objetivos_especificos","habilidades")) > 2600:
        raise ValueError("Ementa e objetivos excedem a capacidade da página de identificação.")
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
    from documentos_institucionais import build_plan, _signature
    c = row["conteudo"]
    def plain(k):
        return "<p>" + escape(c[k]).replace("\n", "<br>") + "</p>"
    html = build_plan(disciplina=row["nome"],codigo=codigo,hash_documento=digest,
        carga_horaria=f'{row["carga_horaria"]} horas',modalidade="EaD",
        docente=row["docente"] or "A designar pela coordenação acadêmica",
        data_formatada=agora.strftime("%d/%m/%Y"),qr_code=qr,
        ementa=plain("ementa"),objetivo_geral=plain("objetivo_geral"),
        objetivos_especificos=plain("objetivos_especificos"),habilidades=plain("habilidades"),
        pre_requisitos=c["pre_requisitos"],enquadramento_curricular=c["enquadramento_curricular"],
        metodologia_html=plain("metodologia"),avaliacao_html=plain("avaliacao"),
        bibliografia_basica=c["bibliografia_basica"],
        bibliografia_complementar=c["bibliografia_complementar"],
        unidades=c["unidades"],numero_unidades=len(c["unidades"]))
    assinatura = _signature(codigo)
    if assinatura not in html:
        raise ValueError("Bloco institucional não localizado; emissão interrompida.")
    html = html.replace(assinatura, '''<div class="signature">
      <strong>Secretaria do Instituto de Educação Integrada SIGEU</strong>
      <span class="role">Secretaria institucional • SIGEU Educacional</span>
      <span class="electronic">Documento emitido e autenticado eletronicamente pelo SIGEU Educacional.</span>
    </div>''')
    html = re.sub(r'<div class="cert-box">.*?</div>', '<div class="cert-box"><b>DOCUMENTO CURRICULAR</b><strong>SIGEU EDUCACIONAL</strong>Plano de ensino para análise de equivalência</div>', html, flags=re.S)
    html = html.replace("SIGEU Educacional / FACOP Certificadora", "SIGEU Educacional")
    html = html.replace("FACOP Certificadora e SIGEU Educacional", "SIGEU Educacional")
    html = html.replace("Grupo Educacional Unificado / Faculdade do Centro Oeste Paulista LTDA - Certificadora", "Instituto de Educação Integrada SIGEU")
    html = html.replace("SIGEU EDUCACIONAL / FACOP CERTIFICADORA • GRUPO EDUCACIONAL UNIFICADO / FACULDADE DO CENTRO OESTE PAULISTA LTDA - CERTIFICADORA", "SIGEU EDUCACIONAL • INSTITUTO DE EDUCAÇÃO INTEGRADA")
    html = re.sub(r'Plano emitido em .*?Código de autenticação, QR Code e hash permitem a conferência eletrônica do documento\.', escape(FINALIDADE), html, count=1, flags=re.S)
    html = re.sub(r'Emissão: \d{2}/\d{2}/\d{4} \d{2}:\d{2}', "Emissão: " + agora.strftime("%d/%m/%Y %H:%M"), html, count=1)
    link = f"{BASE}/planos-de-ensino/{codigo}/validar"
    html = html.replace('<div class="hash">SHA-256:', f'<div>Validação: <a href="{link}">{link}</a></div><div class="hash">SHA-256:',1)
    if FINALIDADE not in html or link not in html or codigo not in html or digest not in html:
        raise ValueError("Não foi possível conferir os campos de autenticidade.")
    return html

def publicar(servico, codigo):
    from pdf_tools import render_html_to_pdf_bytes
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

    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    material = {"codigo":codigo,"nome":row["nome"],"carga_horaria":row["carga_horaria"],
                "docente":row["docente"],"conteudo":row["conteudo"],"emissao":agora.isoformat()}
    digest = hashlib.sha256(json.dumps(material,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    qr = servico.gerar_qrcode_base64(f"{BASE}/planos-de-ensino/{codigo}/validar")
    if not qr:
        raise ValueError("QR Code não gerado.")
    html = _html_documento(row,codigo,digest,qr,agora)
    pdf = render_html_to_pdf_bytes(html,base_url=BASE)
    reader = PdfReader(BytesIO(pdf))
    if len(reader.pages) != 4:
        raise ValueError(f"O modelo requer quatro páginas; PDF gerou {len(reader.pages)}.")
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
        return render_template_string(ESTILO+CAB+"""<main><section><h1>Planos de ensino | Disciplinas isoladas</h1><p>Consulte as propostas curriculares disponíveis para análise de equivalência acadêmica.</p></section>
        <div class="grid">{% for r in rows %}<article><span class="oferta">DISCIPLINA EM OFERTA</span><h2>{{r.nome}}</h2><p>{{r.carga_horaria}} horas · EaD</p><p class="preco">{{moeda(r.valor)}}</p><a class="btn" href="{{url_for('disciplina_plano_publico',codigo=r.codigo)}}">Consultar plano</a></article>{% else %}<article>Nenhum plano publicado no momento.</article>{% endfor %}</div></main>""",rows=rows,moeda=moeda)

    @app.get("/planos-de-ensino/<codigo>")
    def disciplina_plano_publico(codigo):
        r=consulta("SELECT codigo,nome,carga_horaria,valor,status FROM disciplina_plano WHERE codigo=%s",(codigo,))
        if not r or r["status"]!="publicado": abort(404)
        return render_template_string(ESTILO+CAB+"""<main><a href="/planos-de-ensino">← Catálogo de planos</a><section><span class="oferta">DISCIPLINA EM OFERTA</span><h1>{{r.nome}}</h1><p><b>{{r.carga_horaria}} horas</b> · Educação a distância · Plano curricular autenticado</p><p class="preco">{{moeda(r.valor)}}</p><p>Valor ofertado por disciplina. Consulte as condições de contratação e confirme previamente o aproveitamento junto à sua instituição de ensino. A oferta não garante equivalência ou antecipação de períodos.</p><a class="btn" href="/disciplinas-isoladas">Consultar contratação</a> <a class="btn" href="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}">Abrir PDF</a></section>
        <section><h2>Plano de ensino institucional</h2><p>{{finalidade}}</p><p><a href="{{url_for('disciplina_plano_validar',codigo=r.codigo)}}">Verificar autenticidade</a></p><iframe title="Plano de ensino em PDF" src="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}"></iframe></section></main>""",r=r,moeda=moeda,finalidade=FINALIDADE)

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
        return render_template_string(ESTILO+CAB+"""<main><section><h1>Validação de plano de ensino</h1><h2 class="{{'ok' if valido else 'erro'}}">{{'Registro institucional localizado e PDF íntegro' if valido else 'Documento indisponível ou retirado'}}</h2><p>{{r.nome}} · {{r.carga_horaria}} horas</p><p>Protocolo: {{r.codigo}}<br>Emissão: {{r.emitido_em}}</p><p style="overflow-wrap:anywhere">SHA-256 do conteúdo: {{r.hash_conteudo}}<br>SHA-256 do PDF: {{r.hash_pdf}}</p><p>{{finalidade}}</p><p>Autenticação por registro institucional, código e conferência de integridade; não equivale a assinatura digital qualificada ICP-Brasil.</p>{% if valido %}<a class="btn" href="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}">Conferir documento original</a>{% endif %}</section></main>""",r=r,valido=valido,finalidade=FINALIDADE),200 if valido else 410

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
        modelo={"nome":"","carga_horaria":80,"valor":"799.90","docente":"","ementa":"","objetivo_geral":"","objetivos_especificos":"","habilidades":"","pre_requisitos":"Nenhum","enquadramento_curricular":"","metodologia":"","avaliacao":"","bibliografia_basica":"","bibliografia_complementar":"","unidades":[{"titulo":"","topicos":["",""]} for _ in range(8)]}
        return render_template_string(ESTILO+CAB+"""<main><a href="/mew/dashboard">← Painel MEW</a><h1>Disciplinas com plano de ensino</h1><p>Catálogo independente. Publicar um plano não cria disciplina, vínculo docente ou matrícula.</p><p><a href="/planos-de-ensino" target="_blank">Abrir catálogo público</a></p>{% if erro %}<section class="erro">{{erro}}</section>{% endif %}
        <section><h2>CRIAR PLANO DE DISCIPLINA SIGEU</h2><p>Cole o conteúdo revisado em JSON. Não utiliza API paga. Os links provisórios são armazenados somente no catálogo.</p><form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="criar"><textarea name="json" required>{{modelo}}</textarea><button>Salvar rascunho</button></form></section>
        <section><h2>Planos cadastrados</h2>{% for r in rows %}<article><b>{{r.nome}}</b> · {{r.carga_horaria}}h · {{moeda(r.valor)}} · {{r.status}}<p>Docente: {{r.docente or 'A designar'}} · {{r.codigo}}</p>
        {% if r.status=='rascunho' %}<details><summary>Conferir conteúdo curricular antes da publicação</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{{r.conteudo|tojson(indent=2)}}</pre></details><form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="codigo" value="{{r.codigo}}"><input type="hidden" name="acao" value="publicar"><label><input type="checkbox" name="confirmacao" value="1" required> Revisei conteúdo, bibliografia e autorizo a emissão institucional.</label><br><button>Publicar plano autenticado</button></form>
        {% elif r.status=='publicado' %}<p><a href="{{url_for('disciplina_plano_publico',codigo=r.codigo)}}" target="_blank">Link público</a> · <a href="{{url_for('disciplina_plano_pdf',codigo=r.codigo)}}" target="_blank">PDF</a></p>
        {% if not r.disciplina_id %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="codigo" value="{{r.codigo}}"><input type="hidden" name="acao" value="efetivar"><label><input type="checkbox" required name="confirmacao" value="1"> Autorizo criar o cadastro acadêmico sem matrícula; materiais e avaliações ainda precisam ser cadastrados.</label><br><button>Efetivar disciplina</button></form>{% else %}<p class="ok">Disciplina acadêmica #{{r.disciplina_id}} criada.</p>{% endif %}
        <form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="codigo" value="{{r.codigo}}"><input type="hidden" name="acao" value="retirar"><button onclick="return confirm('Retirar este plano do catálogo?')">Retirar oferta</button></form>{% endif %}</article>{% else %}<p>Nenhum plano cadastrado.</p>{% endfor %}</section>
        <section><h2>Cadastro docente de referência ({{docentes|length}})</h2><p>Lista interna de possíveis docentes. Confirme a autorização real antes de atribuir o nome a qualquer plano.</p>{% for d in docentes %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="confirmar_docente"><input type="hidden" name="docente" value="{{d.nome}}"><b>{{d.nome}}</b> {% if d.confirmado %}<span class="ok">Autorização confirmada</span>{% else %}<label><input type="checkbox" name="confirmacao" value="1" required> Autorização verificada</label> <button>Confirmar</button>{% endif %}</form>{% endfor %}</section></main>""",rows=rows,docentes=docentes,csrf=token(),erro=erro,modelo=json.dumps(modelo,ensure_ascii=False,indent=2),moeda=moeda)
