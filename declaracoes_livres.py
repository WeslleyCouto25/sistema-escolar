"""Declarações livres: rascunho privado, aprovação nominal e validação existente."""
import hashlib
import json
import os
import re
import secrets
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from flask import abort, redirect, render_template_string, request, session, url_for
from markupsafe import escape
from werkzeug.security import check_password_hash

TIPO = "declaracao"
BASE = "https://sigeueducacional.com.br"
RESPONSAVEL = "Tatiane R. L. Costa"
CARGO = "Coordenação Acadêmica e Secretaria Geral — SIGEU Educacional"
MODELOS = {"extensao": ("Pesquisa e extensão", "#204d70", RESPONSAVEL), "estagio": ("Estágio não obrigatório", "#27624d", "Natalia Nunes de Couto"), "social": ("Atividades sociais", "#68446e", RESPONSAVEL)}

def modelo(d):
    return MODELOS.get(d.get("modelo"), MODELOS["extensao"])

def credencial_modelo(d):
    return os.environ.get("SIGEU_DECLARACAO_NATALIA_HASH" if d.get("modelo") == "estagio" else "SIGEU_DECLARACAO_RESPONSAVEL_HASH", "")

def init_declaracoes_livres(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS declaracoes_livres (
            id BIGSERIAL PRIMARY KEY,
            nome TEXT NOT NULL,
            cpf TEXT NOT NULL,
            titulo TEXT NOT NULL,
            corpo TEXT NOT NULL,
            data_referencia DATE NOT NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            aprovado_em TIMESTAMPTZ,
            aprovado_por TEXT,
            codigo TEXT UNIQUE
        )
    """)
    cur.execute("ALTER TABLE declaracoes_livres ADD COLUMN IF NOT EXISTS modelo TEXT NOT NULL DEFAULT 'extensao'")
    cur.close()
    from documentos_aceite_aluno import init as init_aceite_aluno
    init_aceite_aluno(conn)

def cpf_valido(cpf):
    if not re.fullmatch(r"[0-9]{11}", cpf) or len(set(cpf)) == 1:
        return False
    for n in (9, 10):
        resto = sum(int(v) * peso for v, peso in zip(cpf[:n], range(n + 1, 1, -1))) % 11
        if int(cpf[n]) != (0 if resto < 2 else 11 - resto):
            return False
    return True

FORM = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Declarações — MEW</title><style>
body{font:16px Arial;max-width:850px;margin:30px auto;padding:20px;color:#202124}
label{display:block;margin:14px 0}input,textarea{display:block;width:100%;box-sizing:border-box;padding:10px;font:inherit}
button{padding:11px 18px;background:#353b40;color:white;border:0;cursor:pointer}a{color:#354b60}
article{border:1px solid #d0d5da;padding:20px;margin:12px 0;border-radius:8px}small{color:#555}nav{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0;border-bottom:1px solid #d0d5da;padding-bottom:14px}nav a{padding:10px 14px;text-decoration:none;border:1px solid #d0d5da;border-radius:6px}nav a[aria-current="page"]{background:#353b40;color:white}
</style><a href="/mew/dashboard">Painel MEW</a>
<h1>Declarações livres</h1><p><a href="/mew/documentos-assinatura">Documentos para assinatura do aluno</a></p><p>Rascunhos privados não geram validação pública. A aprovação nominal é registrada na data real.</p>
<nav aria-label="Seções de declarações">{% for chave,rotulo in [("nova","Nova declaração"),("importar","Importar rascunhos"),("pendencias","Pendências (" ~ pendentes ~ ")"),("emitidas","Emitidas (" ~ emitidas ~ ")")] %}<a href="{{url_for('declaracoes_livres', aba=chave)}}" {% if aba == chave %}aria-current="page"{% endif %}>{{rotulo}}</a>{% endfor %}</nav>
{% if aba == "importar" %}
<h2>Importar rascunhos</h2><p>Envie um arquivo JSON com até 50 declarações. O sistema valida os campos e grava somente rascunhos privados, sem emitir ou assinar documentos.</p>
<form method="post" enctype="multipart/form-data">
<input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="importar">
<label>Arquivo JSON<input type="file" name="arquivo" accept=".json,application/json" required></label>
<label><input style="display:inline;width:auto" type="checkbox" name="conferido" required> Conferi o conteúdo e autorizo o cadastro privado dos rascunhos.</label>
<button>Importar para pendências</button></form>
{% elif aba == "nova" %}<form method="post">
<input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="criar">
<label>Modelo<select name="modelo" required>{% for k,v in modelos.items() %}<option value="{{k}}">{{v[0]}}</option>{% endfor %}</select></label>
<label>Nome completo<input name="nome" maxlength="200" required></label>
<label>CPF (armazenado somente no registro privado)<input name="cpf" maxlength="14" required></label>
<label>Título da declaração<input name="titulo" maxlength="180" required></label>
<label>Data de referência da atividade<input type="date" name="data_referencia" required></label>
<label>Texto da declaração (não inclua CPF ou outros dados privados no corpo)<textarea name="corpo" rows="7" maxlength="1800" required></textarea></label>
<button>Enviar para pendências</button></form>{% else %}
<h2>{{"Pendências de aprovação" if aba == "pendencias" else "Declarações emitidas"}}</h2>{% for d in docs %}<article><b>{{d.titulo}}</b><p>{{d.nome}} · {{d.data_referencia}}</p>
{% if d.codigo %}<p>Emitida: {{d.aprovado_em}}</p><a href="/validar-documento/{{d.codigo}}">Validar</a> · <a href="/ver-documento/{{d.codigo}}">Documento / imprimir PDF</a>
{% else %}<p style="white-space:pre-wrap">{{d.corpo}}</p><p>Pendente de aprovação.</p>
<p>Responsável indicada: {{modelos[d.modelo][2]}}</p>{% if habilitados[d.modelo] %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="aprovar"><input type="hidden" name="id" value="{{d.id}}">
<label><input style="display:inline;width:auto" type="checkbox" name="confirmar" required> Confirmo que revisei o conteúdo, tenho autoridade para aprovar e autorizo a divulgação do nome e do texto com CPF mascarado.</label>
<label>Credencial pessoal da responsável (não compartilhada)<input type="password" name="credencial" required autocomplete="current-password"></label>
<button>Aprovar e emitir</button></form>{% else %}<small>Emissão desabilitada até a configuração da credencial da responsável.</small>{% endif %}
{% endif %}</article>{% else %}<p>Nenhuma declaração nesta seção.</p>{% endfor %}{% endif %}</html>"""

def render_doc(d, codigo, qr, digest, agora):
    from documentos_institucionais import _document_start, _document_end, _logo_data_uri
    categoria, cor, responsavel = modelo(d)
    nome = escape(d["nome"])
    titulo = escape(d["titulo"])
    corpo = "<br>".join(str(escape(x)) for x in d["corpo"].splitlines())
    cpf = "***.***.***-" + d["cpf"][-2:]
    referencia = d["data_referencia"].strftime("%d/%m/%Y")
    emissao = agora.strftime("%d/%m/%Y %H:%M:%S %Z")
    return _document_start(codigo) + f"""
    <section class="sheet"><div class="content">
      <div class="doc-header" style="border-bottom:3px solid {cor}"><img class="doc-logo" src="{_logo_data_uri()}" alt="SIGEU"><div class="doc-headtext"><strong>SIGEU Educacional</strong>Grupo Educacional Unificado</div></div>
      <div class="title" style="border-bottom:2px solid {cor}"><h1 style="color:{cor}">DECLARAÇÃO</h1><h2>{titulo}</h2><p>{categoria}</p></div>
      <table class="info-table"><tr><th>Participante</th><td>{nome}</td></tr>
      <tr><th>CPF (mascarado)</th><td>{cpf}</td></tr>
      <tr><th>Data de referência</th><td>{referencia}</td></tr></table>
      <div class="section-title">Teor da declaração</div><p class="bodytext">{corpo}</p>
      <p class="bodytext">Emissão registrada em {emissao}.</p>
      <div class="validation-row"><div class="signature"><strong>{responsavel}</strong>
      <span class="role">{CARGO}</span><span class="electronic">Aprovação eletrônica registrada pelo sistema em {emissao}.</span></div>
      <div class="auth-block"><img src="{qr}" alt="QR Code de validação"><div><b>Autenticação eletrônica</b><br>
      Código: <span class="auth-code">{codigo}</span><br><div class="hash">SHA-256 dos dados de emissão: {digest}</div></div></div></div>
    </div><div class="page-note"><span>SIGEU EDUCACIONAL</span><span>{codigo} • Página 1 de 1</span></div></section>
    <button class="print-btn" style="position:fixed;bottom:20px;right:20px" onclick="window.print()">Imprimir / PDF</button>
    <style>@media print{{.print-btn{{display:none}}}} .bodytext{{overflow-wrap:anywhere}}</style>
    """ + _document_end()

def registrar_declaracoes_livres(app, main):
    from documentos_aceite_aluno import register as register_aceite_aluno
    register_aceite_aluno(app, main)
    @app.route("/mew/declaracoes-livres", methods=["GET", "POST"])
    def declaracoes_livres():
        if not session.get("mew_admin"):
            return redirect("/mew/login")
        token = session.setdefault("csrf_declaracoes_livres", secrets.token_urlsafe(32))
        habilitados = {k: bool(credencial_modelo({"modelo": k})) for k in MODELOS}
        conn = main.get_db_connection()
        cur = conn.cursor()
        try:
            if request.method == "POST":
                if not secrets.compare_digest(request.form.get("csrf", ""), token):
                    abort(403)
                acao = request.form.get("acao")
                if acao == "criar":
                    chave = request.form.get("modelo", "")
                    if chave not in MODELOS:
                        abort(400, "Modelo inválido.")
                    nome = request.form.get("nome", "").strip()
                    cpf = re.sub(r"\D", "", request.form.get("cpf", ""))
                    titulo = request.form.get("titulo", "").strip()
                    corpo = request.form.get("corpo", "").strip()
                    try:
                        referencia = date.fromisoformat(request.form.get("data_referencia", ""))
                    except ValueError:
                        abort(400, "Data de referência inválida.")
                    if not (1 <= len(nome) <= 200 and cpf_valido(cpf) and 1 <= len(titulo) <= 180 and 1 <= len(corpo) <= 1800):
                        abort(400, "Campos inválidos. Limite do corpo: 1800 caracteres.")
                    if cpf in re.sub(r"\D", "", corpo + titulo):
                        abort(400, "Não inclua o CPF no texto público.")
                    if referencia > datetime.now(ZoneInfo("America/Sao_Paulo")).date():
                        abort(400, "Data de referência futura.")
                    cur.execute("INSERT INTO declaracoes_livres (nome,cpf,titulo,corpo,data_referencia,modelo) VALUES (%s,%s,%s,%s,%s,%s)", (nome,cpf,titulo,corpo,referencia,chave))
                elif acao == "importar":
                    if request.form.get("conferido") != "on":
                        abort(400, "Confirme o cadastro dos rascunhos.")
                    arquivo = request.files.get("arquivo")
                    if not arquivo:
                        abort(400, "Selecione o arquivo JSON.")
                    bruto = arquivo.read(256001)
                    if len(bruto) > 256000:
                        abort(413, "Arquivo muito grande.")
                    try:
                        registros = json.loads(bruto.decode("utf-8-sig"))
                    except (UnicodeError, ValueError):
                        abort(400, "Arquivo JSON inválido.")
                    if not isinstance(registros, list) or not 1 <= len(registros) <= 50:
                        abort(400, "O arquivo deve conter uma lista de 1 a 50 rascunhos.")
                    validados = []
                    for i, item in enumerate(registros, 1):
                        if not isinstance(item, dict):
                            abort(400, f"Registro {i}: objeto inválido.")
                        campos = ("modelo", "nome", "cpf", "titulo", "corpo", "data_referencia")
                        if any(not isinstance(item.get(k), str) for k in campos):
                            abort(400, f"Registro {i}: campos ausentes ou inválidos.")
                        chave, nome, cpf, titulo, corpo, data_texto = (item[k].strip() for k in campos)
                        cpf = re.sub(r"\D", "", cpf)
                        try:
                            referencia = date.fromisoformat(data_texto)
                        except ValueError:
                            abort(400, f"Registro {i}: data de referência inválida.")
                        if not (chave in MODELOS and 1 <= len(nome) <= 200 and cpf_valido(cpf) and 1 <= len(titulo) <= 180 and 1 <= len(corpo) <= 1800):
                            abort(400, f"Registro {i}: dados inválidos.")
                        if cpf in re.sub(r"\D", "", corpo + titulo) or referencia > datetime.now(ZoneInfo("America/Sao_Paulo")).date():
                            abort(400, f"Registro {i}: CPF no texto ou data futura.")
                        validados.append((nome, cpf, titulo, corpo, referencia, chave))
                    cur.execute("SELECT pg_advisory_xact_lock(681410337)")
                    for dados in validados:
                        cur.execute("""
                            INSERT INTO declaracoes_livres (nome,cpf,titulo,corpo,data_referencia,modelo)
                            SELECT %s,%s,%s,%s,%s,%s
                            WHERE NOT EXISTS (SELECT 1 FROM declaracoes_livres
                                WHERE nome=%s AND cpf=%s AND titulo=%s AND corpo=%s AND data_referencia=%s AND modelo=%s)
                        """, dados + dados)
                elif acao == "aprovar":
                    try:
                        did = int(request.form.get("id", ""))
                    except ValueError:
                        abort(400)
                    cur.execute("SELECT * FROM declaracoes_livres WHERE id=%s FOR UPDATE", (did,))
                    row = cur.fetchone()
                    if not row or row["codigo"]:
                        abort(409, "Registro inexistente ou já emitido.")
                    d = dict(row)
                    hash_credencial = credencial_modelo(d)
                    if not hash_credencial or not request.form.get("confirmar") or not check_password_hash(hash_credencial, request.form.get("credencial", "")):
                        abort(403, "Aprovação pessoal não confirmada.")
                    responsavel = modelo(d)[2]
                    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
                    codigo = "DECL-" + secrets.token_hex(16).upper()
                    qr = main.gerar_qrcode_base64(BASE + "/validar-documento/" + codigo)
                    if not qr:
                        raise RuntimeError("QR indisponível")
                    payload = {"codigo":codigo,"nome":d["nome"],"cpf_mascarado":"***.***.***-"+d["cpf"][-2:],"titulo":d["titulo"],"corpo":d["corpo"],"data_referencia":str(d["data_referencia"]),"aprovado_por":responsavel,"aprovado_em":agora.isoformat()}
                    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",",":"))
                    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                    html = render_doc(d, codigo, qr, digest, agora)
                    emissao = agora.strftime("%d/%m/%Y %H:%M:%S")
                    validade = (agora + timedelta(days=365*5)).strftime("%d/%m/%Y")
                    meta = json.dumps({"origem":"declaracao_livre","hash_escopo":"dados_canonicos_emissao","dados_emissao":payload}, ensure_ascii=False)
                    cur.execute("""INSERT INTO documentos_autenticados
                      (codigo,codigo_autenticacao,aluno_nome,aluno_ra,tipo,tipo_documento,conteudo_html,data_geracao,qr_code,hash_documento,data_emissao,data_validade,metadados)
                      VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                      (codigo,codigo,d["nome"],"N/I",TIPO,TIPO,html,emissao,qr,digest,emissao,validade,meta))
                    cur.execute("UPDATE declaracoes_livres SET codigo=%s,aprovado_em=%s,aprovado_por=%s WHERE id=%s",(codigo,agora,responsavel,did))
                else:
                    abort(400)
                conn.commit()
                return redirect(url_for("declaracoes_livres", aba="pendencias" if acao in {"criar", "importar"} else "emitidas"))
            aba = request.args.get("aba", "pendencias")
            if aba not in {"nova", "importar", "pendencias", "emitidas"}:
                abort(400)
            cur.execute("SELECT COUNT(*) FILTER (WHERE codigo IS NULL) AS pendentes, COUNT(*) FILTER (WHERE codigo IS NOT NULL) AS emitidas FROM declaracoes_livres")
            totais = cur.fetchone()
            docs = []
            if aba in {"pendencias", "emitidas"}:
                cur.execute("SELECT id,nome,titulo,corpo,data_referencia,codigo,aprovado_em,modelo FROM declaracoes_livres WHERE (codigo IS NULL) = %s ORDER BY id DESC LIMIT 100", (aba == "pendencias",))
                docs = cur.fetchall()
            return render_template_string(FORM,csrf=token,docs=docs,habilitados=habilitados,modelos=MODELOS,aba=aba,pendentes=totais["pendentes"],emitidas=totais["emitidas"])
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()
