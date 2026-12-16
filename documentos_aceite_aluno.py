"""Documentos de aceite do aluno, sem alterar notas, pagamentos ou histórico."""
import os, json, re, secrets, hashlib, base64, io
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit
import hmac
import requests
from flask import jsonify
from flask import abort, redirect, request, session, render_template_string, url_for, make_response, send_file
from werkzeug.security import generate_password_hash
from PIL import Image, ImageChops

BASE = "https://sigeueducacional.com.br"
def digits(s): return re.sub(r"\D", "", str(s or ""))
def digest(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()
def init(conn):
    cur=conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS documentos_aceite_aluno (
        id BIGSERIAL PRIMARY KEY, aluno_id INTEGER NOT NULL REFERENCES alunos(id),
        referencia TEXT UNIQUE, titulo TEXT NOT NULL, corpo TEXT NOT NULL,
        nome TEXT NOT NULL, ra TEXT NOT NULL, cpf TEXT NOT NULL, telefone TEXT NOT NULL,
        token TEXT UNIQUE NOT NULL, hash_documento TEXT NOT NULL,
        criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        expira_em TIMESTAMPTZ NOT NULL DEFAULT NOW()+INTERVAL '30 days',
        assinado_em TIMESTAMPTZ, assinatura BYTEA, hash_assinatura TEXT,
        telefone_confirmado TEXT, aceite_hash TEXT, tentativas INTEGER NOT NULL DEFAULT 0,
        revogado BOOLEAN NOT NULL DEFAULT FALSE
    )""")
    init_payment(cur)
    init_test_document(cur)
    init_production_validation(cur)
    raw=os.getenv("SIGEU_ACEITE_ALUNO_SEED_JSON","")
    if not raw:
        cur.close(); return
    cur.execute("SAVEPOINT seed_aceite_aluno")
    try:
        d=json.loads(raw)
        cpf=digits(d["cpf"]); ra=d["ra"]; tel=digits(d["telefone"])
        if len(cpf)!=11 or len(tel) not in (10,11) or not re.fullmatch(r"\d{8}",ra):
            raise ValueError("dados de identificação inválidos")
        cur.execute("SELECT pg_advisory_xact_lock(713609242)")
        cur.execute("SELECT id FROM documentos_aceite_aluno WHERE referencia=%s",(d["referencia"],))
        if not cur.fetchone():
            cur.execute("""SELECT a.id,a.nome,a.ra FROM alunos a JOIN dados_pessoais p ON p.aluno_id=a.id
                          WHERE regexp_replace(coalesce(p.cpf,''),'[^0-9]','','g')=%s""",(cpf,))
            rows=cur.fetchall()
            if len(rows)>1: raise ValueError("CPF duplicado")
            if rows:
                aluno=rows[0]
                if aluno["nome"].strip().casefold()!=d["nome"].strip().casefold(): raise ValueError("nome divergente")
            else:
                cur.execute("SELECT id FROM alunos WHERE ra=%s OR lower(email)=lower(%s)",(ra,d["email"]))
                if cur.fetchone(): raise ValueError("RA ou email já existente")
                cur.execute("INSERT INTO alunos(nome,email,ra,senha) VALUES(%s,%s,%s,%s) RETURNING id,nome,ra",
                            (d["nome"],d["email"],ra,generate_password_hash(secrets.token_urlsafe(32))))
                aluno=cur.fetchone()
                cur.execute("""INSERT INTO dados_pessoais(aluno_id,cpf,telefone,endereco,cidade,estado,cep,email_alternativo)
                               VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (aluno["id"],cpf,tel,d["endereco"],d["cidade"],d["estado"],d["cep"],d["email_alternativo"]))
            insert(cur,aluno,cpf,tel,d["titulo"],d["corpo"],d["referencia"])
        seed_payment(cur)
        cur.execute("RELEASE SAVEPOINT seed_aceite_aluno")
    except Exception as e:
        cur.execute("ROLLBACK TO SAVEPOINT seed_aceite_aluno")
        cur.execute("RELEASE SAVEPOINT seed_aceite_aluno")
        print("Seed de aceite não aplicado:",type(e).__name__,flush=True)
    finally: cur.close()

def init_test_document(cur):
    # Test records are separate from all student accounts and academic records.
    cur.execute("ALTER TABLE documentos_aceite_aluno ADD COLUMN IF NOT EXISTS teste BOOLEAN NOT NULL DEFAULT FALSE")
    cur.execute("ALTER TABLE documentos_aceite_aluno ALTER COLUMN aluno_id DROP NOT NULL")
    cur.execute("SELECT pg_advisory_xact_lock(713609243)")
    cur.execute("SELECT 1 FROM pg_constraint WHERE conname=%s AND conrelid='documentos_aceite_aluno'::regclass", ("aceite_aluno_ou_teste_ck",))
    cur.fetchone()  # Legacy constraint is superseded by init_production_validation.
    raw=os.getenv("SIGEU_ACEITE_TESTE_JSON","")
    if not raw: return
    cur.execute("SAVEPOINT seed_teste_aceite")
    try:
        d=json.loads(raw)
        ref=d["referencia"]; token=d["token"]
        if not re.fullmatch(r"teste-checkout-[0-9-]{10,30}",ref) or not re.fullmatch(r"[A-Za-z0-9_-]{54}",token):
            raise ValueError("configuração de teste inválida")
        nome="USUÁRIO FICTÍCIO — TESTE"
        ra="TESTE"; cpf="00000000000"; tel="00000000000"
        titulo="SIMULAÇÃO — teste de assinatura e checkout"
        corpo="Documento técnico de teste, sem validade acadêmica ou contratual. Não constitui matrícula nem declaração de conclusão. O checkout usa credenciais de teste e simula R$ 2,00, ou R$ 1,00 com o cupom TESTE1. Utilize exclusivamente uma conta compradora e um cartão de teste. Não utilize dados ou assinatura de terceiros."
        payload=json.dumps([nome,ra,cpf,titulo,corpo],ensure_ascii=False,separators=(",",":"))
        cur.execute("""INSERT INTO documentos_aceite_aluno
            (aluno_id,teste,referencia,titulo,corpo,nome,ra,cpf,telefone,token,hash_documento,expira_em,valor_cobranca_centavos,cupom_codigo,cupom_desconto_centavos)
            VALUES(NULL,TRUE,%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW()+INTERVAL '24 hours',200,'TESTE1',100)
            ON CONFLICT(referencia) DO NOTHING""",(ref,titulo,corpo,nome,ra,cpf,tel,token,digest(payload)))
        cur.execute("RELEASE SAVEPOINT seed_teste_aceite")
        print("Documento isolado de teste configurado.",flush=True)
        if os.getenv("SIGEU_ACEITE_DIAGNOSTICO_MP")=="1":
            diagnostico_mp_teste(cur,ref)
    except Exception as e:
        cur.execute("ROLLBACK TO SAVEPOINT seed_teste_aceite")
        cur.execute("RELEASE SAVEPOINT seed_teste_aceite")
        print("Seed de teste não aplicado:",type(e).__name__,flush=True)

def init_production_validation(cur):
    # Live payment validation is neither a student record nor a sandbox transaction.
    cur.execute("ALTER TABLE documentos_aceite_aluno ADD COLUMN IF NOT EXISTS validacao_producao BOOLEAN NOT NULL DEFAULT FALSE")
    cur.execute("ALTER TABLE documentos_aceite_aluno ADD COLUMN IF NOT EXISTS email_validacao TEXT")
    cur.execute("SELECT pg_advisory_xact_lock(713609244)")
    cur.execute("SELECT 1 FROM pg_constraint WHERE conname=%s AND conrelid='documentos_aceite_aluno'::regclass",("aceite_aluno_ambiente_ck",))
    if not cur.fetchone():
        cur.execute("ALTER TABLE documentos_aceite_aluno ADD CONSTRAINT aceite_aluno_ambiente_ck CHECK ((aluno_id IS NULL AND (teste <> validacao_producao)) OR (aluno_id IS NOT NULL AND NOT teste AND NOT validacao_producao))")
    cur.execute("ALTER TABLE documentos_aceite_aluno DROP CONSTRAINT IF EXISTS aceite_aluno_ou_teste_ck")
    raw=os.getenv("SIGEU_ACEITE_VALIDACAO_PRODUCAO_JSON","")
    if not raw: return
    cur.execute("SAVEPOINT validacao_prod")
    try:
        d=json.loads(raw)
        ref=d["referencia"]; token=d["token"]; cpf=digits(d["cpf"]); email=d["email"].strip().lower()
        if not re.fullmatch(r"validacao-prod-[0-9-]{10,30}",ref) or not re.fullmatch(r"[A-Za-z0-9_-]{54}",token) or len(cpf)!=11 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email):
            raise ValueError("configuracao de validacao invalida")
        nome="Responsável pela validação"; ra="VALIDACAO"
        titulo="Termo de validação de pagamento em produção"
        corpo=("FINALIDADE: validar a assinatura eletrônica e a integração de pagamento do SiGEU em ambiente de produção.\n\n"
               "VALOR E PAGAMENTO: R$ 2,00 (dois reais), em cobrança real e única. O responsável poderá escolher Pix no Mercado Pago, quando disponível. A assinatura não efetua o pagamento automaticamente.\n\n"
               "ESCOPO: este termo não constitui matrícula, contratação de curso, aquisição de disciplina, declaração acadêmica ou certificação. Não modifica registros de alunos.\n\n"
               "ACEITE: ao assinar, o responsável confirma que leu o termo e concorda em realizar, voluntariamente, a validação técnica. A confirmação do pagamento depende do retorno verificado do Mercado Pago.")
        payload=json.dumps([nome,ra,cpf,titulo,corpo],ensure_ascii=False,separators=(",",":"))
        cur.execute("""INSERT INTO documentos_aceite_aluno
            (aluno_id,teste,validacao_producao,email_validacao,referencia,titulo,corpo,nome,ra,cpf,telefone,token,hash_documento,expira_em,valor_cobranca_centavos)
            VALUES(NULL,FALSE,TRUE,%s,%s,%s,%s,%s,%s,%s,'',%s,%s,NOW()+INTERVAL '24 hours',200)
            ON CONFLICT(referencia) DO NOTHING""",(email,ref,titulo,corpo,nome,ra,cpf,token,digest(payload)))
        cur.execute("RELEASE SAVEPOINT validacao_prod")
        print("[SIGEU MP] documento isolado de validacao em producao R$2 configurado",flush=True)
    except Exception as e:
        cur.execute("ROLLBACK TO SAVEPOINT validacao_prod")
        cur.execute("RELEASE SAVEPOINT validacao_prod")
        print("[SIGEU MP] seed validacao producao:",type(e).__name__,flush=True)

def mp_preference(ref,total,teste=False,payer=None):
    pref={"items":[{"id":ref,"title":"Pagamento de documento SiGEU","quantity":1,"currency_id":"BRL","unit_price":float(Decimal(total)/100)}],"external_reference":ref,"notification_url":BASE+"/webhook/mercadopago/documentos-assinatura","back_urls":{k:BASE+"/pagamento/mercadopago/"+v for k,v in (("success","sucesso"),("pending","pendente"),("failure","falha"))},"auto_return":"approved"}
    if teste:
        pref["notification_url"] += "/teste"
    if payer and not teste:
        pref["payer"]=payer
        pref["payment_methods"]={"default_payment_method_id":"pix"}
    token=os.getenv("MERCADOPAGO_TEST_ACCESS_TOKEN" if teste else "MERCADOPAGO_ACCESS_TOKEN","").strip()
    if not token:
        print("[SIGEU MP] credencial ausente",flush=True)
        return None,"credencial ausente"
    try:
        r=requests.post("https://api.mercadopago.com/checkout/preferences",headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},json=pref,timeout=12,allow_redirects=False)
        data=r.json()
        if not isinstance(data,dict): data={}
        # Never log credentials, response URLs, buyer data or raw bodies.
        def safe(v):
            s=str(v or "")
            s=re.sub(r"(?i)(APP_USR|TEST)[-_][A-Za-z0-9_-]+","[redacted]",s)
            s=re.sub(r"https?://\S+","[url]",s)
            s=re.sub(r"[\w.+-]+@[\w.-]+","[email]",s)
            s=re.sub(r"\b\d{7,}\b","[id]",s)
            return re.sub(r"[\r\n\t]+"," ",s)[:180]
        err=safe(data.get("error"))
        msg=safe(data.get("message"))
        cause=data.get("cause")
        causes=[]
        if isinstance(cause,list):
            causes=[safe(x.get("code") or x.get("description")) for x in cause[:4] if isinstance(x,dict)]
        link=(data.get("sandbox_init_point") if token.startswith("TEST-") else data.get("init_point")) if teste else data.get("init_point")
        host=urlsplit(link).hostname if isinstance(link,str) else None
        host=host if host and re.fullmatch(r"[A-Za-z0-9.-]{1,100}",host) else "-"
        print(f"[SIGEU MP] ambiente={'teste' if teste else 'producao'} status={r.status_code} error={err} message={msg} causes={causes} id_present={bool(data.get('id'))} checkout_host={host}",flush=True)
        if r.ok and data.get("id") and checkout_link(link): return link,None
        return None,f"HTTP {r.status_code}; {err or ('endereco de checkout rejeitado' if data.get('id') else 'resposta sem ID')}"
    except Exception as e:
        print(f"[SIGEU MP] falha de comunicacao: {type(e).__name__}",flush=True)
        return None,"falha de comunicacao com a API"

def diagnostico_mp_teste(cur,ref):
    # Retry only the already signed, isolated test document, never student contracts.
    # Creating a preference does not debit any funds.
    cur.execute("SAVEPOINT mp_diag")
    try:
        cur.execute("""SELECT id,checkout_referencia FROM documentos_aceite_aluno
                       WHERE referencia=%s AND teste AND assinado_em IS NOT NULL AND NOT revogado
                       AND expira_em>NOW() FOR UPDATE""",(ref,))
        d=cur.fetchone()
        if d and not d["checkout_referencia"]:
            external="SIGEU-ACEITE-"+secrets.token_hex(20)
            link,err=mp_preference(external,100,teste=True)
            if link:
                cur.execute("""UPDATE documentos_aceite_aluno SET checkout_url=%s,checkout_referencia=%s,
                    checkout_valor_centavos=100,checkout_cupom='TESTE1',checkout_status='pending'
                    WHERE id=%s AND checkout_referencia IS NULL""",(link,external,d["id"]))
                print("[SIGEU MP] checkout isolado de R$1 criado",flush=True)
            else:
                print("[SIGEU MP] diagnostico do teste sem checkout",flush=True)
        cur.execute("RELEASE SAVEPOINT mp_diag")
    except Exception as e:
        cur.execute("ROLLBACK TO SAVEPOINT mp_diag")
        cur.execute("RELEASE SAVEPOINT mp_diag")
        print("[SIGEU MP] diagnostico isolado:",type(e).__name__,flush=True)

def init_payment(cur):
    for field, definition in (
        ("valor_cobranca_centavos","BIGINT NOT NULL DEFAULT 0"),
        ("cupom_codigo","TEXT"), ("cupom_desconto_centavos","BIGINT NOT NULL DEFAULT 0"),
        ("checkout_url","TEXT"), ("checkout_referencia","TEXT UNIQUE"),
        ("checkout_valor_centavos","BIGINT"), ("checkout_cupom","TEXT"),
        ("checkout_payment_id","TEXT"), ("checkout_status","TEXT"),
    ):
        cur.execute(f"ALTER TABLE documentos_aceite_aluno ADD COLUMN IF NOT EXISTS {field} {definition}")

def cents(value):
    try:
        n=Decimal(str(value or "0").strip().replace(",","."))
        if not n.is_finite() or n<0 or n>1000000 or n!=n.quantize(Decimal("0.01")): raise ValueError()
        return int(n*100)
    except (InvalidOperation,ValueError,OverflowError):
        abort(400,"Valor inválido; use até duas casas decimais.")

def configure(cur,did,amount,code,discount):
    code=str(code or "").strip().upper()
    if amount<0 or discount<0 or (discount and discount>=amount) or bool(code)!=bool(discount) or (code and not re.fullmatch(r"[A-Z0-9_-]{3,40}",code)):
        abort(400,"Confira valor e cupom. O desconto deve ser inferior à cobrança.")
    cur.execute("""UPDATE documentos_aceite_aluno SET valor_cobranca_centavos=%s,cupom_codigo=%s,cupom_desconto_centavos=%s
                   WHERE id=%s AND checkout_referencia IS NULL AND NOT revogado""",(amount,code or None,discount,did))
    if cur.rowcount!=1: abort(409,"Documento não disponível ou checkout já criado.")

def seed_payment(cur):
    raw=os.getenv("SIGEU_ACEITE_COBRANCA_JSON","")
    if not raw: return
    p=json.loads(raw)
    cur.execute("SELECT id,valor_cobranca_centavos,checkout_referencia FROM documentos_aceite_aluno WHERE referencia=%s FOR UPDATE",(p["referencia"],))
    d=cur.fetchone()
    if d and not d["valor_cobranca_centavos"] and not d["checkout_referencia"]:
        configure(cur,d["id"],cents(p["valor"]),p["cupom"],cents(p["desconto"]))

def checkout_total(d,code):
    if not d["valor_cobranca_centavos"]: abort(400,"Não há cobrança neste documento.")
    code=str(code or "").strip().upper()
    if code and (not d["cupom_codigo"] or not secrets.compare_digest(code,d["cupom_codigo"])):
        return None
    return d["valor_cobranca_centavos"]-(d["cupom_desconto_centavos"] if code else 0)

def brl(n):
    return "R$ "+format(Decimal(n or 0)/100,",.2f").replace(",","_").replace(".",",").replace("_",".")

def checkout_link(value):
    u=urlsplit(value or "")
    host=u.hostname or ""
    return u.scheme=="https" and not u.username and not u.password and (host=="mercadopago.com.br" or host.endswith(".mercadopago.com.br") or host=="mercadopago.com" or host.endswith(".mercadopago.com"))

def insert(cur,a,cpf,tel,titulo,corpo,ref=None):
    token=secrets.token_urlsafe(40)
    payload=json.dumps([a["nome"],a["ra"],cpf,titulo,corpo],ensure_ascii=False,separators=(",",":"))
    cur.execute("""INSERT INTO documentos_aceite_aluno(aluno_id,referencia,titulo,corpo,nome,ra,cpf,telefone,token,hash_documento)
                   VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
                (a["id"],ref,titulo,corpo,a["nome"],a["ra"],cpf,tel,token,digest(payload)))
    return cur.fetchone()["id"]

STYLE="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>SiGEU | Documentos para assinatura</title>
<style>body{font:16px system-ui,sans-serif;background:#f1f4f7;color:#172a40;max-width:940px;margin:28px auto;padding:16px}article,form{background:white;border:1px solid #d9e1ea;border-radius:12px;padding:22px;margin:14px 0}label{display:block;margin:15px 0}input,textarea{box-sizing:border-box;width:100%;padding:10px;font:inherit;border:1px solid #aebccb;border-radius:5px}input[type=checkbox]{width:auto}button{background:#173e61;color:white;border:0;padding:12px 18px;border-radius:6px;cursor:pointer;font:inherit}a{color:#174d82}pre,.corpo{white-space:pre-wrap;overflow-wrap:anywhere}canvas{border:2px solid #aebccb;width:100%;max-width:600px;height:180px;touch-action:none;background:white}small{color:#526172}@media print{body{background:white}.noprint{display:none}}</style>"""
ADMIN=STYLE+"""<a href="/mew/dashboard">Painel MEW</a> · <a href="/mew/declaracoes-livres">Declarações livres</a><h1>Documentos para assinatura do aluno</h1>
<form method="get"><label>Localizar aluno por nome ou RA<input name="q" value="{{q}}" required></label><button>Buscar aluno</button></form>
{% for a in alunos %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="aluno_id" value="{{a.id}}"><input type="hidden" name="acao" value="criar"><b>{{a.nome}} · RA {{a.ra}}</b>
<label>Título<input name="titulo" maxlength="180" required></label><label>Texto integral do documento<textarea name="corpo" rows="9" maxlength="20000" required></textarea></label><label><input type="checkbox" name="confirmar" required> Revisei o documento e autorizo o envio individual ao aluno.</label><label>Valor a cobrar após assinatura (opcional, em reais)<input name="valor_cobranca" inputmode="decimal" placeholder="0,00"></label><label>Código do cupom (opcional)<input name="cupom_codigo" maxlength="40"></label><label>Desconto fixo em reais<input name="cupom_desconto" inputmode="decimal" placeholder="0,00"></label><button>Gerar link de assinatura</button></form>{% endfor %}
<h2>Documentos cadastrados</h2>{% for d in docs %}<article><b>{{d.titulo}}</b><p>{{d.nome}} · RA {{d.ra}} · {{'Assinado' if d.assinado_em else ('Revogado' if d.revogado else 'Aguardando assinatura')}}</p>
{% if not d.revogado %}<p>Cobrança: {{brl(d.valor_cobranca_centavos)}} · Cupom: {{d.cupom_codigo or "Nenhum"}} · Desconto: {{brl(d.cupom_desconto_centavos)}} · {{d.checkout_status or "Checkout não criado"}}</p>{% if not d.checkout_referencia %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="configurar_cobranca"><input type="hidden" name="id" value="{{d.id}}"><label>Valor (R$)<input name="valor_cobranca" value="{{d.valor_cobranca_centavos/100}}"></label><label>Cupom<input name="cupom_codigo" value="{{d.cupom_codigo or ''}}"></label><label>Desconto (R$)<input name="cupom_desconto" value="{{d.cupom_desconto_centavos/100}}"></label><button>Salvar cobrança</button></form>{% endif %}{% endif %}{% if d.assinado_em %}<a href="{{url_for('aceite_aluno_pdf',did=d.id)}}">PDF assinado</a>{% elif not d.revogado %}<label>Link individual (enviar somente ao aluno)<input readonly value="{{base}}/assinar-documento/{{d.token}}" onclick="this.select()"></label><form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="revogar"><input type="hidden" name="id" value="{{d.id}}"><button>Revogar link</button></form>{% endif %}</article>{% else %}<p>Nenhum documento.</p>{% endfor %}</html>"""
PUBLIC="""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta name="robots" content="noindex,nofollow"><title>Central de assinatura | Instituto SIGEduc</title>
<link rel="icon" href="{{url_for('static',filename='img/favicon.ico')}}">
<link rel="stylesheet" href="{{url_for('static',filename='css/public_polish.css')}}">
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#eef1f3;color:#20262a;line-height:1.55}
.aceite-shell{max-width:1080px;margin:auto;padding:34px 20px 10px;min-height:60vh}
.aceite-hero{background:#fff;border:1px solid #d7dde1;border-radius:20px 5px 20px 5px;overflow:hidden;box-shadow:0 12px 36px rgba(31,39,44,.07);margin-bottom:22px}
.aceite-intro{padding:28px 32px;background:linear-gradient(135deg,#edf0f2,#fff);border-left:6px solid #5c3b8c}
.aceite-kicker{font-size:11px;letter-spacing:.15em;font-weight:800;color:#5c3b8c;text-transform:uppercase}
.aceite-intro h1{font-size:clamp(26px,4vw,38px);line-height:1.16;margin:8px 0;color:#20262a}
.aceite-intro p{margin:6px 0 0;color:#59656c}
.aceite-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));padding:16px 26px;gap:10px;border-top:1px solid #d7dde1}
.aceite-step{display:flex;align-items:center;gap:9px;font-size:13px;color:#657078;font-weight:700}
.aceite-step span{flex:0 0 30px;height:30px;display:grid;place-items:center;border:1px solid #ccd2d8;border-radius:50%;background:#f5f6f7}
.aceite-step.active{color:#5c3b8c}.aceite-step.active span{background:#5c3b8c;color:#fff;border-color:#5c3b8c}
.aceite-step.done{color:#146b4d}.aceite-step.done span{background:#e1f3eb;color:#146b4d;border-color:#b9ddca}
.aceite-main{max-width:980px;margin:0 auto}
.aceite-main article,.aceite-main>form{background:#fff;border:1px solid #d7dde1;border-radius:16px 5px 16px 5px;padding:26px 30px;margin:16px 0;box-shadow:0 6px 20px rgba(31,39,44,.04)}
.aceite-main h2{font-size:22px;line-height:1.3;margin:0 0 13px;color:#20262a}
.aceite-main p{margin:10px 0}.aceite-main label{display:block;font-weight:700;font-size:14px;margin:16px 0}
.aceite-main input:not([type=checkbox]):not([type=hidden]),.aceite-main textarea{display:block;width:100%;margin-top:6px;padding:13px 14px;font:inherit;color:#20262a;border:1px solid #bcc4c9;border-radius:9px 3px 9px 3px;background:#fff}
.aceite-main input:focus-visible,.aceite-main button:focus-visible,.aceite-main a:focus-visible{outline:3px solid #0ba6b5;outline-offset:3px}
.aceite-main input[type=checkbox]{width:18px;height:18px;accent-color:#5c3b8c;flex:0 0 18px;margin:3px 0 0}
.aceite-main button,.aceite-main .aceite-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:12px 18px;background:linear-gradient(135deg,#5c3b8c,#3157b7);color:#fff;border:0;border-radius:12px 4px 12px 4px;font:700 14px Arial,sans-serif;cursor:pointer;text-decoration:none}
.aceite-main button:hover,.aceite-main .aceite-btn:hover{filter:brightness(.94)}
.aceite-main button.secondary,.aceite-main .aceite-btn.secondary{background:#fff;color:#3e4261;border:1px solid #b8b7ca}
.aceite-main a{color:#3157b7}.aceite-main .corpo{white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px;line-height:1.8;background:#fff;padding:18px 0;border-top:1px solid #e2e6e9;margin-top:18px}
.aceite-meta{color:#657078;font-size:13px}.aceite-hash{display:block;color:#657078;overflow-wrap:anywhere;font-size:11px;padding-top:12px;border-top:1px solid #e2e6e9}
.aceite-main canvas{border:2px dashed #aebccb;border-radius:10px;background:white;width:100%;max-width:900px;height:auto;aspect-ratio:10/3;touch-action:none;display:block}
.aceite-main small{color:#657078;display:block;margin-top:12px;line-height:1.55}
.aceite-main .aceite-consent{display:flex;align-items:flex-start;gap:12px;font-weight:400;background:#f7f8f9;border:1px solid #d7dde1;padding:15px;border-radius:10px}
.aceite-main .aceite-actions{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0 0}
.aceite-main .aceite-status{padding:15px 17px;border-left:4px solid #15845a;background:#eef8f2;border-radius:8px;color:#145b40}
.aceite-main .aceite-alert{background:#fff4ec;border-left:4px solid #d56424;padding:12px 14px;color:#813a12;border-radius:6px}
.aceite-main .aceite-total{padding:18px;margin:16px 0;background:#f6f8f9;border:1px solid #d7dde1;border-radius:12px}
.aceite-main .aceite-total p{display:flex;justify-content:space-between;gap:12px;margin:4px 0}
.aceite-main .aceite-total p:last-child{border-top:1px solid #d7dde1;padding-top:12px;margin-top:12px;font-size:20px;font-weight:700;color:#20262a}
.aceite-main .aceite-payment{border-top:3px solid #0ba6b5}
.aceite-note{font-size:13px;color:#657078;text-align:center;padding:12px}
@media(max-width:620px){.aceite-shell{padding:18px 10px 8px}.aceite-intro{padding:20px 18px}.aceite-steps{padding:13px 12px;gap:4px}.aceite-step{font-size:11px;gap:5px;align-items:flex-start}.aceite-step span{flex-basis:24px;height:24px}.aceite-main article,.aceite-main>form{padding:20px 16px}.aceite-main .aceite-btn,.aceite-main button[name=acao][value=checkout]{width:100%}.aceite-note{padding:8px 12px}}
</style></head><body>
{% include '_public_header.html' %}
<main class="aceite-shell"><section class="aceite-hero"><div class="aceite-intro"><div class="aceite-kicker">Central de documentos · Instituto SIGEduc</div><h1>Confirmação e assinatura de documento</h1><p>Confira seus dados, revise o documento e registre sua assinatura eletrônica. Se houver cobrança, prossiga para o pagamento após assinar.</p></div>
<div class="aceite-steps" aria-label="Etapas do processo">
<div class="aceite-step {{'done' if verificado else 'active'}}"><span>{{'✓' if verificado else '1'}}</span> Identificação</div>
<div class="aceite-step {{'done' if verificado and d.assinado_em else ('active' if verificado else '')}}"><span>{{'✓' if verificado and d.assinado_em else '2'}}</span> Documento e assinatura</div>
<div class="aceite-step {{'done' if verificado and d.checkout_status=='approved' else ('active' if verificado and d.assinado_em else '')}}"><span>{{'✓' if verificado and d.checkout_status=='approved' else '3'}}</span> {{'Pagamento' if d.valor_cobranca_centavos else 'Conclusão'}}</div></div></section>
<div class="aceite-main">{% if d.validacao_producao %}<p class="aceite-alert"><b>Validação em produção:</b> esta cobrança de R$ 2,00 é real. Não constitui matrícula ou contratação acadêmica.</p>{% endif %}
{% if not verificado %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="verificar"><h2>Identifique-se</h2><p>Confirme seus dados cadastrados para acessar o documento individual.</p><label>CPF<input name="cpf" inputmode="numeric" autocomplete="off" required></label>{% if d.validacao_producao %}<label>E-mail cadastrado<input name="email" type="email" autocomplete="off" required></label>{% else %}<label>Celular cadastrado (DDD e número)<input name="telefone" type="tel" autocomplete="off" required></label>{% endif %}<button>Conferir documento</button></form>
{% else %}<article><h2>{{d.titulo}}</h2><p class="aceite-meta">{{d.nome}} · RA {{d.ra}} · CPF final {{d.cpf[-2:]}}</p><div class="corpo">{{d.corpo}}</div><small class="aceite-hash">Integridade do documento (SHA-256): {{d.hash_documento}}</small></article>
{% if d.assinado_em %}<article><h2>Assinatura registrada</h2><p class="aceite-status">✓ Documento assinado em {{d.assinado_em}}.</p><p><a class="aceite-btn secondary" href="{{url_for('aceite_aluno_publico_pdf',token=d.token)}}">Baixar documento assinado (PDF)</a></p></article>{% if d.valor_cobranca_centavos %}<article class="aceite-payment"><div class="aceite-kicker">Etapa financeira</div><h2>Prosseguir para pagamento</h2><p>Valor original da cobrança: {{brl(d.valor_cobranca_centavos)}}</p>{% if d.checkout_status == 'approved' %}<p class="aceite-status"><b>✓ Pagamento confirmado pelo Mercado Pago.</b></p>{% elif d.checkout_url %}<div class="aceite-total"><p><span>Desconto aplicado</span><b>{{brl(d.valor_cobranca_centavos-d.checkout_valor_centavos)}}</b></p><p><span>Total a pagar</span><b>{{brl(d.checkout_valor_centavos)}}</b></p></div><p><a class="aceite-btn" href="{{d.checkout_url}}" rel="noreferrer">Continuar para Mercado Pago →</a></p>{% else %}<form method="post"><input type="hidden" name="csrf" value="{{csrf}}">{% if not d.validacao_producao %}<label>Tem algum cupom?<input name="cupom" maxlength="40" value="{{cupom or ''}}" placeholder="Digite seu código"></label>{% endif %}{% if erro %}<p class="aceite-alert" role="alert">{{erro}}</p>{% endif %}{% if not d.validacao_producao %}<button class="secondary" name="acao" value="simular_cupom">Aplicar cupom</button>{% endif %}{% if total is not none %}<div class="aceite-total"><p><span>Desconto</span><b>{{brl(d.valor_cobranca_centavos-total)}}</b></p><p><span>Total a pagar</span><b>{{brl(total)}}</b></p></div><button name="acao" value="checkout">Prosseguir para Mercado Pago</button>{% endif %}</form>{% endif %}<small>Você será direcionado ao ambiente do Mercado Pago. O pagamento só será confirmado após a validação pelo provedor.</small></article>{% endif %}
{% else %}<form method="post" id="sign"><input type="hidden" name="csrf" value="{{csrf}}"><input type="hidden" name="acao" value="assinar"><input type="hidden" name="assinatura" id="assinatura"><h2>Assinatura eletrônica</h2><label class="aceite-consent"><input type="checkbox" name="aceite" required><span> Li e concordo com o conteúdo acima. Confirmo que esta é minha assinatura e autorizo seu armazenamento como evidência deste aceite.</span></label><p>Assine com o dedo ou mouse:</p><canvas id="pad" width="900" height="270"></canvas><div class="aceite-actions"><button type="button" class="secondary" id="clear">Limpar assinatura</button><button>Confirmar assinatura</button></div></form>
<script>const c=document.getElementById('pad'),x=c.getContext('2d');let down=false,ink=false;x.strokeStyle='#172a40';x.lineWidth=4;x.lineCap='round';function p(e){const r=c.getBoundingClientRect();return [(e.clientX-r.left)*c.width/r.width,(e.clientY-r.top)*c.height/r.height]}c.onpointerdown=e=>{down=true;c.setPointerCapture(e.pointerId);x.beginPath();x.moveTo(...p(e))};c.onpointermove=e=>{if(down){x.lineTo(...p(e));x.stroke();ink=true}};c.onpointerup=c.onpointercancel=()=>down=false;document.getElementById('clear').onclick=()=>{x.clearRect(0,0,c.width,c.height);ink=false};document.getElementById('sign').onsubmit=e=>{if(!ink){e.preventDefault();alert('Desenhe sua assinatura.');return}document.getElementById('assinatura').value=c.toDataURL('image/png')}</script>{% endif %}{% endif %}</div><p class="aceite-note">Documento individual · Acesso mediante confirmação de dados · Instituto SIGEduc</p></main>{% include '_public_footer.html' %}</body></html>"""
PDF=STYLE+"""<article><h1>SiGEU Educacional</h1><h2>{{d.titulo}}</h2><p>{{d.nome}} · RA {{d.ra}} · CPF final {{d.cpf[-2:]}}</p><div class="corpo">{{d.corpo}}</div><hr><p>Assinatura registrada em {{d.assinado_em}}.</p><img style="width:300px;max-width:100%" src="data:image/png;base64,{{sig}}" alt="Assinatura do aluno"><p>Documento SHA-256: {{d.hash_documento}}</p><p>Assinatura SHA-256: {{d.hash_assinatura}}</p><p>Registro de aceite: {{d.aceite_hash}}</p></article></html>"""

def private_response(html):
    r=make_response(html); r.headers["Cache-Control"]="no-store"; r.headers["Referrer-Policy"]="no-referrer"; r.headers["X-Robots-Tag"]="noindex, nofollow"; return r

def signature(raw):
    if not raw.startswith("data:image/png;base64,") or len(raw)>800000: abort(400,"Assinatura inválida")
    try:
        b=base64.b64decode(raw.split(",",1)[1],validate=True)
        im=Image.open(io.BytesIO(b))
        if im.format!="PNG" or im.size!=(900,270): raise ValueError()
        im=im.convert("RGBA")
        bg=Image.new("RGBA",im.size,"white"); bg.alpha_composite(im)
        if ImageChops.difference(bg.convert("RGB"),Image.new("RGB",im.size,"white")).getbbox() is None: raise ValueError()
        out=io.BytesIO(); bg.convert("RGB").save(out,format="PNG"); return out.getvalue()
    except Exception: abort(400,"Assinatura inválida")

def register(app,main):
    @app.route("/mew/documentos-assinatura",methods=["GET","POST"])
    def aceite_aluno_admin():
        if not session.get("mew_admin"): return redirect("/mew/login")
        csrf=session.setdefault("csrf_aceite_admin",secrets.token_urlsafe(32))
        conn=main.get_db_connection(); cur=conn.cursor()
        try:
            if request.method=="POST":
                if not secrets.compare_digest(csrf,request.form.get("csrf","")): abort(403)
                if request.form.get("acao")=="revogar":
                    cur.execute("UPDATE documentos_aceite_aluno SET revogado=TRUE WHERE id=%s AND assinado_em IS NULL",(request.form.get("id",type=int),))
                elif request.form.get("acao")=="configurar_cobranca":
                    configure(cur,request.form.get("id",type=int),cents(request.form.get("valor_cobranca")),request.form.get("cupom_codigo"),cents(request.form.get("cupom_desconto")))
                elif request.form.get("acao")=="criar":
                    cur.execute("SELECT a.id,a.nome,a.ra,p.cpf,p.telefone FROM alunos a JOIN dados_pessoais p ON p.aluno_id=a.id WHERE a.id=%s",(request.form.get("aluno_id",type=int),))
                    a=cur.fetchone(); titulo=request.form.get("titulo","").strip(); corpo=request.form.get("corpo","").strip()
                    if not a or len(digits(a["cpf"]))!=11 or len(digits(a["telefone"])) not in (10,11) or not 1<=len(titulo)<=180 or not 1<=len(corpo)<=20000 or not request.form.get("confirmar"): abort(400,"Confira identificação, telefone e documento.")
                    did=insert(cur,a,digits(a["cpf"]),digits(a["telefone"]),titulo,corpo)
                    configure(cur,did,cents(request.form.get("valor_cobranca")),request.form.get("cupom_codigo"),cents(request.form.get("cupom_desconto")))
                else: abort(400)
                conn.commit(); return redirect(url_for("aceite_aluno_admin"))
            q=request.args.get("q","").strip()[:100]; alunos=[]
            if q:
                cur.execute("SELECT id,nome,ra FROM alunos WHERE nome ILIKE %s OR ra=%s ORDER BY nome LIMIT 30",("%"+q+"%",q)); alunos=cur.fetchall()
            cur.execute("SELECT id,nome,ra,titulo,token,assinado_em,revogado,valor_cobranca_centavos,cupom_codigo,cupom_desconto_centavos,checkout_referencia,checkout_status FROM documentos_aceite_aluno ORDER BY id DESC LIMIT 100")
            return private_response(render_template_string(ADMIN,csrf=csrf,q=q,alunos=alunos,docs=cur.fetchall(),base=BASE,brl=brl))
        finally: cur.close(); conn.close()

    @app.route("/assinar-documento/<token>",methods=["GET","POST"])
    def aceite_aluno_publico(token):
        if not re.fullmatch(r"[A-Za-z0-9_-]{54}",token): abort(404)
        csrf=session.setdefault("csrf_aceite_publico",secrets.token_urlsafe(32))
        conn=main.get_db_connection(); cur=conn.cursor()
        try:
            cur.execute("SELECT * FROM documentos_aceite_aluno WHERE token=%s FOR UPDATE",(token,)); d=cur.fetchone()
            if not d or d["revogado"]: abort(404)
            if d["expira_em"]<datetime.now(timezone.utc): abort(410,"Link expirado. Solicite novo link.")
            verified=session.get("aceite_verificado")==digest(token)
            total=d["valor_cobranca_centavos"]; cupom=""; erro=None
            if request.method=="POST":
                if not secrets.compare_digest(csrf,request.form.get("csrf","")): abort(403)
                if request.form.get("acao") in ("simular_cupom","checkout"):
                    if not verified or not d["assinado_em"]: abort(403)
                    if d["checkout_url"]: return redirect(url_for("aceite_aluno_publico",token=token))
                    cupom=request.form.get("cupom","").strip().upper(); total=checkout_total(d,cupom)
                    if total is None: erro="Cupom inválido para este documento."
                    if request.form.get("acao")=="checkout" and total is not None:
                        if d["checkout_referencia"]: abort(409,"Checkout em processamento. Consulte a secretaria.")
                        ref="SIGEU-ACEITE-"+secrets.token_hex(20)
                        payer={"email":d["email_validacao"],"identification":{"type":"CPF","number":d["cpf"]}} if d["validacao_producao"] else None
                        link,err=mp_preference(ref,total,teste=bool(d["teste"]),payer=payer)
                        if not link:
                            erro="Mercado Pago: "+err+". Confira o diagnóstico com a secretaria. Nenhum pagamento foi realizado."
                            return private_response(render_template_string(PUBLIC,d=d,csrf=csrf,verificado=verified,brl=brl,total=total,cupom=cupom,erro=erro))
                        cur.execute("UPDATE documentos_aceite_aluno SET checkout_url=%s,checkout_referencia=%s,checkout_valor_centavos=%s,checkout_cupom=%s,checkout_status='pending' WHERE id=%s",(link,ref,total,cupom or None,d["id"]))
                        conn.commit(); return redirect(link,code=303)
                    return private_response(render_template_string(PUBLIC,d=d,csrf=csrf,verificado=verified,brl=brl,total=total,cupom=cupom,erro=erro))
                if request.form.get("acao")=="verificar":
                    if d["tentativas"]>=10: abort(429,"Solicite novo link à secretaria.")
                    contato_ok=secrets.compare_digest(request.form.get("email","").strip().lower().encode(),str(d["email_validacao"] or "").encode()) if d["validacao_producao"] else secrets.compare_digest(digits(request.form.get("telefone")),d["telefone"])
                    ok=secrets.compare_digest(digits(request.form.get("cpf")),d["cpf"]) and contato_ok
                    if not ok:
                        cur.execute("UPDATE documentos_aceite_aluno SET tentativas=tentativas+1 WHERE id=%s",(d["id"],)); conn.commit(); abort(403,"Dados não conferem.")
                    session["aceite_verificado"]=digest(token)
                elif request.form.get("acao")=="assinar":
                    if not verified or d["assinado_em"] or not request.form.get("aceite"): abort(403)
                    b=signature(request.form.get("assinatura","")); sha=hashlib.sha256(b).hexdigest(); agora=datetime.now(timezone.utc)
                    aceite=digest("|".join([d["hash_documento"],sha,agora.isoformat(),str(d["id"])]))
                    cur.execute("UPDATE documentos_aceite_aluno SET assinatura=%s,hash_assinatura=%s,aceite_hash=%s,assinado_em=%s,telefone_confirmado=%s WHERE id=%s AND assinado_em IS NULL",(b,sha,aceite,agora,d["telefone"],d["id"]))
                else: abort(400)
                conn.commit(); return redirect(url_for("aceite_aluno_publico",token=token))
            return private_response(render_template_string(PUBLIC,d=d,csrf=csrf,verificado=verified,brl=brl,total=total,cupom=cupom,erro=erro))
        finally: cur.close(); conn.close()

    @app.post("/webhook/mercadopago/documentos-assinatura",defaults={"teste":False})
    @app.post("/webhook/mercadopago/documentos-assinatura/teste",defaults={"teste":True})
    def aceite_aluno_webhook(teste):
        dados=request.get_json(silent=True) or {}
        if (dados.get("type") or request.args.get("type")) not in (None,"payment"): return jsonify(ok=True)
        pid=request.args.get("data.id")
        secret=(os.getenv("MERCADOPAGO_TEST_WEBHOOK_SECRET") or os.getenv("MERCADOPAGO_WEBHOOK_SECRET","")) if teste else os.getenv("MERCADOPAGO_WEBHOOK_SECRET","")
        parts=dict(p.strip().split("=",1) for p in request.headers.get("x-signature","").split(",") if "=" in p)
        reqid=request.headers.get("x-request-id")
        if not secret or not pid or not reqid or not parts.get("ts") or not parts.get("v1"): abort(401)
        manifest=f"id:{pid.lower()};request-id:{reqid};ts:{parts['ts']};"
        expected=hmac.new(secret.encode(),manifest.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected,parts["v1"]): abort(401)
        if not re.fullmatch(r"[0-9]{1,30}",pid): abort(400)
        if teste:
            token=os.getenv("MERCADOPAGO_TEST_ACCESS_TOKEN","").strip()
            if not token: abort(503)
            try:
                r=requests.get("https://api.mercadopago.com/v1/payments/"+pid,headers={"Authorization":"Bearer "+token},timeout=12,allow_redirects=False)
                if not r.ok: abort(503)
                p=r.json()
            except requests.RequestException: abort(503)
        else:
            r=main.get_mercadopago_sdk().payment().get(pid)
            if not isinstance(r,dict) or r.get("status")!=200: abort(503)
            p=r.get("response",{})
        if not isinstance(p,dict): abort(503)
        ref=p.get("external_reference") or ""
        if not ref.startswith("SIGEU-ACEITE-"): return jsonify(ok=True)
        conn=main.get_db_connection(); cur=conn.cursor()
        try:
            cur.execute("SELECT * FROM documentos_aceite_aluno WHERE checkout_referencia=%s FOR UPDATE",(ref,))
            d=cur.fetchone()
            if not d or bool(d["teste"])!=teste: return jsonify(ok=True)
            if p.get("currency_id")!="BRL" or cents(p.get("transaction_amount"))!=d["checkout_valor_centavos"]: abort(409)
            status=p.get("status") or "unknown"
            if d["checkout_status"]=="approved" and str(pid)!=d["checkout_payment_id"]: return jsonify(ok=True)
            cur.execute("UPDATE documentos_aceite_aluno SET checkout_status=%s,checkout_payment_id=%s WHERE id=%s",(status,str(pid),d["id"]))
            conn.commit(); return jsonify(ok=True)
        finally: cur.close(); conn.close()

    def pdf(d):
        from pdf_tools import render_html_to_pdf_bytes
        html=render_template_string(PDF,d=d,sig=base64.b64encode(bytes(d["assinatura"])).decode())
        response=send_file(io.BytesIO(render_html_to_pdf_bytes(html)),mimetype="application/pdf",as_attachment=True,download_name="documento-assinado.pdf")
        response.headers["Cache-Control"]="no-store"; return response

    @app.get("/mew/documentos-assinatura/<int:did>/pdf")
    def aceite_aluno_pdf(did):
        if not session.get("mew_admin"): abort(403)
        conn=main.get_db_connection(); cur=conn.cursor()
        try:
            cur.execute("SELECT * FROM documentos_aceite_aluno WHERE id=%s AND assinado_em IS NOT NULL",(did,)); d=cur.fetchone()
        finally: cur.close(); conn.close()
        if not d: abort(404)
        return pdf(d)

    @app.get("/assinar-documento/<token>/pdf")
    def aceite_aluno_publico_pdf(token):
        if session.get("aceite_verificado")!=digest(token): abort(403)
        conn=main.get_db_connection(); cur=conn.cursor()
        try:
            cur.execute("SELECT * FROM documentos_aceite_aluno WHERE token=%s AND assinado_em IS NOT NULL AND NOT revogado AND expira_em>NOW()",(token,)); d=cur.fetchone()
        finally: cur.close(); conn.close()
        if not d: abort(404)
        return pdf(d)
