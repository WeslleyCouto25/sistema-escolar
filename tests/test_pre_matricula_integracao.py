"""Integration with disposable PostgreSQL; R2 and SMTP replaced with controlled test doubles."""
import os, io, unittest, re
from types import SimpleNamespace
from unittest.mock import Mock, patch
from pathlib import Path
from flask import Flask
from werkzeug.datastructures import MultiDict
import psycopg2
from psycopg2.extras import RealDictCursor
from pre_matricula import registrar, migrar, PACOTE

@unittest.skipUnless(os.getenv("PRE_TEST_DB"),"Requires isolated test database")
class Integracao(unittest.TestCase):
    def db(self):
        return psycopg2.connect(os.environ["PRE_TEST_DB"],cursor_factory=RealDictCursor)
    def query(self,sql,args=()):
        with self.db() as c:
            with c.cursor() as cur:
                cur.execute(sql,args)
                return cur.fetchall() if cur.description else []
    def setUp(self):
        self.query("""DROP SCHEMA public CASCADE; CREATE SCHEMA public;
        CREATE TABLE disciplinas(id SERIAL PRIMARY KEY,nome TEXT,carga_horaria INTEGER);
        CREATE TABLE capitulos(id SERIAL PRIMARY KEY,disciplina_id INTEGER,video_url TEXT,pdf_url TEXT);
        CREATE TABLE alunos(id SERIAL PRIMARY KEY,nome TEXT,email TEXT,ra TEXT UNIQUE,senha TEXT);
        CREATE TABLE dados_pessoais(aluno_id INTEGER UNIQUE,cpf TEXT,rg TEXT,telefone TEXT,endereco TEXT,cidade TEXT,estado TEXT,cep TEXT,curso_referencia TEXT,nome_mae TEXT,nome_pai TEXT);
        CREATE TABLE situacao_financeira(aluno_id INTEGER,forma_pagamento TEXT,status TEXT,parcelas_total INTEGER,parcelas_pagas INTEGER,valor_total NUMERIC);
        CREATE TABLE aluno_disciplina(aluno_id INTEGER,disciplina_id INTEGER,UNIQUE(aluno_id,disciplina_id));
        CREATE TABLE aluno_disciplina_datas(aluno_id INTEGER,disciplina_id INTEGER,data_inicio TEXT,data_fim_previsto TEXT,UNIQUE(aluno_id,disciplina_id));""")
        for n,h in PACOTE:
            id=self.query("INSERT INTO disciplinas(nome,carga_horaria) VALUES(%s,%s) RETURNING id",(n,h))[0]["id"]
            self.query("INSERT INTO capitulos(disciplina_id,video_url,pdf_url) VALUES(%s,'https://example.invalid/video','https://example.invalid/pdf')",(id,))
        with self.db() as c:
            with c.cursor() as cur: migrar(cur); migrar(cur)
        self.ids=[str(self.query("SELECT id FROM pre_catalogo WHERE nome=%s AND carga=%s",(n,h))[0]["id"]) for n,h in PACOTE]
        self.codigo=self.query("SELECT codigo FROM pre_cupons")[0]["codigo"]
        self.core=SimpleNamespace(get_db_connection=self.db,gerar_ra=lambda:"12345678",_smtp_enviar=Mock(return_value=True),criar_contrato_aluno=Mock(),enviar_boas_vindas_titan=Mock(return_value=True))
        root=Path(__file__).resolve().parents[1]
        self.app=Flask(__name__,template_folder=str(root/"templates"),static_folder=str(root/"static"))
        self.app.secret_key="integration-tests-only"
        self.app.config["TESTING"]=True
        registrar(self.app,self.core)
        self.client=self.app.test_client()
        self.objects={}
        for target,func in [
            ("is_configured",lambda:True),("upload_bytes",lambda raw,key,mime:self.objects.update({key:raw})),
            ("delete_object",lambda key:self.objects.pop(key,None)),]:
            p=patch("pre_matricula.storage."+target,side_effect=func);p.start();self.addCleanup(p.stop)
        p=patch("pre_matricula.privado",side_effect=lambda key:"https://example.invalid/private/"+key);p.start();self.addCleanup(p.stop)
    def csrf(self):
        with self.client.session_transaction() as s:return s["pre_csrf"]
    def admin(self):
        with self.client.session_transaction() as s:s["mew_admin"]=True
    def form(self,metodo="pix",cupom=None,especial="1"):
        v={"csrf":self.csrf(),"especial":especial,"metodo":metodo,"cupom":self.codigo if cupom is None else cupom,
        "nome":"Aluno Ficticio","cpf":"52998224725","rg":"TESTE","rg_orgao":"TESTE","rg_uf":"RJ",
        "email":"teste@example.invalid","telefone":"21999999999","cep":"22250040","endereco":"Endereco ficticio",
        "cidade":"Rio","estado":"RJ","curso_referencia":"Enfermagem","aceite":"1",
        "documentos":(io.BytesIO(b"%PDF-1.4\nfixture"),"fixture.pdf")}
        return MultiDict(list(v.items())+[("itens",x) for x in self.ids])
    def post(self,route,**data):
        return self.client.post(route,data={"csrf":self.csrf(),**data})
    def test_pix_fluxo_completo(self):
        r=self.client.get("/pre-matricula/enfermagem");self.assertEqual(r.status_code,200);self.assertEqual(len(re.findall(rb'name="itens"[^>]*\bchecked\b',r.data)),4)
        self.assertEqual(self.client.get("/mew/pre-matriculas").status_code,403)
        self.assertEqual(self.client.post("/pre-matricula/cotacao").status_code,403)
        data=MultiDict([("csrf",self.csrf()),("especial","1"),("metodo","pix"),("cupom",self.codigo)]+[("itens",i) for i in self.ids])
        r=self.client.post("/pre-matricula/cotacao",data=data);self.assertEqual(r.json["total"],119600)
        data["metodo"]="cartao";self.assertEqual(self.client.post("/pre-matricula/cotacao",data=data).status_code,400)
        r=self.client.post("/pre-matricula/enviar",data=self.form(),content_type="multipart/form-data");self.assertEqual(r.status_code,200,r.data[-500:])
        p=self.query("SELECT * FROM pre_pedidos")[0];id=p["id"];base=f"/mew/pre-matriculas/{id}"
        self.assertEqual(p["status"],"em_analise");self.assertEqual(p["total_centavos"],119600)
        self.assertEqual(len(self.objects),1);self.assertEqual(self.query("SELECT * FROM alunos"),[])
        self.assertEqual(self.client.get("/pre-matricula/pagamento/"+p["token"]).status_code,404)
        self.admin();self.assertEqual(self.client.get("/mew/pre-matriculas").status_code,200)
        self.assertEqual(self.client.get(base+"/documento/0").status_code,302)
        self.assertEqual(self.post(base+"/confirmar",confirmacao="1",referencia="TESTE").status_code,400)
        r=self.post(base+"/aprovar",conferido="1",pix_codigo="PIX-FICTICIO",pix_img=(io.BytesIO(b"\x89PNG\r\n\x1a\nfixture"),"qr.png"));self.assertEqual(r.status_code,302,r.data[-500:])
        r=self.client.get("/pre-matricula/pagamento/"+p["token"]);self.assertEqual(r.status_code,200);self.assertIn(b"PIX-FICTICIO",r.data);self.assertIn(b"1.196,00",r.data)
        self.assertEqual(self.post(base+"/email").status_code,302)
        self.assertEqual(self.query("SELECT * FROM alunos"),[])
        r=self.post(base+"/confirmar",confirmacao="1",referencia="TESTE-PIX");self.assertEqual(r.status_code,302,r.data[-500:])
        self.assertEqual(len(self.query("SELECT * FROM alunos")),1)
        self.assertEqual(len(self.query("SELECT * FROM aluno_disciplina")),4)
        self.assertEqual(self.query("SELECT valor_total FROM situacao_financeira")[0]["valor_total"],1196)
        self.assertEqual(self.query("SELECT rg_orgao FROM dados_pessoais")[0]["rg_orgao"],"TESTE")
        self.assertEqual(self.post(base+"/confirmar",confirmacao="1",referencia="TESTE-PIX").status_code,302)
        self.assertEqual(len(self.query("SELECT * FROM alunos")),1)
        self.assertEqual(self.query("SELECT status FROM pre_pedidos")[0]["status"],"matriculado")
        self.core.criar_contrato_aluno.assert_called_once()
        self.core.enviar_boas_vindas_titan.assert_called_once()
    def test_cartao_e_cancelamento(self):
        self.client.get("/pre-matricula");self.admin()
        self.assertEqual(self.post("/mew/pre-matriculas/cupom",valor_reais="1400,00",tipo="total",modalidade="cartao").status_code,302)
        code=self.query("SELECT codigo FROM pre_cupons WHERE modalidade='cartao'")[0]["codigo"]
        r=self.client.post("/pre-matricula/enviar",data=self.form("cartao",code,"0"),content_type="multipart/form-data");self.assertEqual(r.status_code,200,r.data[-500:])
        p=self.query("SELECT * FROM pre_pedidos")[0];base=f"/mew/pre-matriculas/{p['id']}"
        self.assertEqual(p["total_centavos"],140000)
        self.assertEqual(self.post(base+"/aprovar",conferido="1",cartao_url="javascript:alert(1)").status_code,400)
        self.assertEqual(self.post(base+"/aprovar",conferido="1",cartao_url="https://example.invalid/card").status_code,302)
        r=self.client.get("/pre-matricula/pagamento/"+p["token"]);self.assertIn(b"https://example.invalid/card",r.data)
        self.assertEqual(self.post(base+"/cancelar",cancelar="1").status_code,302)
        self.assertEqual(self.client.get("/pre-matricula/pagamento/"+p["token"]).status_code,404)
        self.assertEqual(self.query("SELECT usos FROM pre_cupons WHERE codigo=%s",(code,))[0]["usos"],0)
        self.assertEqual(self.query("SELECT * FROM alunos"),[])
    def test_documentos_e_oferta(self):
        self.client.get("/pre-matricula/enfermagem")
        data=self.form();data["documentos"]=(io.BytesIO(b"<html>"),"falso.pdf")
        self.assertEqual(self.client.post("/pre-matricula/enviar",data=data,content_type="multipart/form-data").status_code,400)
        self.assertEqual(self.query("SELECT * FROM pre_pedidos"),[])
        self.assertEqual(self.objects,{})
        self.assertEqual(self.client.post("/pre-matricula/enviar",data=self.form(),content_type="multipart/form-data").status_code,200)
        p=self.query("SELECT * FROM pre_pedidos")[0];self.admin()
        self.query("DELETE FROM capitulos")
        self.assertEqual(self.post(f"/mew/pre-matriculas/{p['id']}/aprovar",conferido="1",pix_codigo="PIX-FICTICIO").status_code,400)
        self.assertEqual(self.query("SELECT status FROM pre_pedidos")[0]["status"],"em_analise")
        self.assertEqual(self.query("SELECT * FROM alunos"),[])
