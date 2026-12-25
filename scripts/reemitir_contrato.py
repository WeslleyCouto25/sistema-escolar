"""Corrige a identificação de uma matrícula e emite outra via do contrato."""
from datetime import date
from html import unescape
import json
import re

from app import app, agora_brasilia, gerar_pdf_contrato_assinado
from db_pool import get_db_connection
from initial_enrollments import _cpf_valido
from r2_storage import object_exists


def _registro(cur, dados):
    cur.execute("""
        SELECT a.id, a.nome, dp.cpf, dp.data_nascimento, dp.nome_pai, dp.nome_mae
        FROM alunos a JOIN dados_pessoais dp ON dp.aluno_id=a.id
        WHERE a.ra=%s FOR UPDATE OF a, dp
    """, (dados["ra"],))
    ficha = cur.fetchone()
    if not ficha or ficha["nome"].strip().casefold() != dados["nome"].casefold():
        raise RuntimeError("Nome e matrícula não correspondem à mesma ficha.")
    return ficha


def _contratos(cur, aluno_id):
    cur.execute("""
        SELECT id, status, contrato_anterior_id, pdf_assinado_r2_key,
               pdf_assinado IS NOT NULL AS pdf_no_banco
        FROM contratos_alunos WHERE aluno_id=%s ORDER BY id DESC FOR UPDATE
    """, (aluno_id,))
    return cur.fetchall()


def _congelar_documento_anterior(dados):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            ficha = _registro(cur, dados)
            contratos = _contratos(cur, ficha["id"])
    finally:
        conn.close()

    if not contratos:
        raise RuntimeError("Contrato anterior não localizado para a matrícula.")
    anterior = contratos[0]
    if anterior["contrato_anterior_id"] and all(
        ficha[campo] == dados[campo] for campo in ("cpf", "data_nascimento", "nome_pai", "nome_mae")
    ):
        return
    if anterior["status"] != "assinado" or anterior["pdf_no_banco"]:
        return
    if anterior["pdf_assinado_r2_key"] and object_exists(anterior["pdf_assinado_r2_key"]):
        return
    with app.test_request_context("/", base_url="https://sigeueducacional.com.br"):
        key, _ = gerar_pdf_contrato_assinado(anterior["id"], salvar=True)
    if not object_exists(key):
        raise RuntimeError("PDF da via assinada não confirmado no armazenamento.")


def executar(raw):
    dados = json.loads(raw)
    campos = ("cpf", "data_nascimento", "nome_pai", "nome_mae")
    if not isinstance(dados, dict) or any(
        not isinstance(dados.get(campo), str) or not dados[campo].strip()
        for campo in ("ra", "nome", *campos)
    ):
        raise RuntimeError("Dados da reemissão incompletos.")
    dados = {campo: dados[campo].strip() for campo in ("ra", "nome", *campos)}
    dados["cpf"] = re.sub(r"\D", "", dados["cpf"])
    if not re.fullmatch(r"\d{8}", dados["ra"]) or not _cpf_valido(dados["cpf"]):
        raise RuntimeError("Identificadores da reemissão inválidos.")
    nascimento = date.fromisoformat(dados["data_nascimento"])
    dados["data_nascimento"] = nascimento.isoformat()

    _congelar_documento_anterior(dados)
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            ficha = _registro(cur, dados)
            aluno_id = ficha["id"]
            contratos = _contratos(cur, aluno_id)
            anterior = contratos[0]
            if anterior["contrato_anterior_id"] and all(ficha[campo] == dados[campo] for campo in campos):
                contrato_id = anterior["id"]
                status = anterior["status"]
                substituido = anterior["contrato_anterior_id"]
            else:
                if anterior["status"] not in ("pendente", "assinado"):
                    raise RuntimeError("A via atual tem um status inesperado.")
                if anterior["status"] == "assinado" and not (
                    anterior["pdf_no_banco"] or anterior["pdf_assinado_r2_key"]
                ):
                    raise RuntimeError("A via anterior foi assinada durante a reemissão. Execute novamente.")
                cur.execute("""
                    SELECT 1 FROM dados_pessoais
                    WHERE aluno_id<>%s AND regexp_replace(cpf,'[^0-9]','','g')=%s
                    LIMIT 1
                """, (aluno_id, dados["cpf"]))
                if cur.fetchone():
                    raise RuntimeError("O CPF da identidade já está em outro cadastro.")
                cur.execute("""
                    UPDATE dados_pessoais
                    SET cpf=%s, data_nascimento=%s, nome_pai=%s, nome_mae=%s
                    WHERE aluno_id=%s
                """, (*(dados[campo] for campo in campos), aluno_id))
                cur.execute("""
                    UPDATE contratos_alunos SET status='substituido'
                    WHERE aluno_id=%s AND status='pendente'
                """, (aluno_id,))
                cur.execute("""
                    INSERT INTO contratos_alunos
                        (aluno_id, pdf_path, status, data_envio, contrato_anterior_id)
                    VALUES (%s, '/contrato/registro/pendente', 'pendente', %s, %s)
                    RETURNING id
                """, (aluno_id, agora_brasilia().strftime("%d/%m/%Y %H:%M:%S"), anterior["id"]))
                contrato_id = cur.fetchone()["id"]
                cur.execute("UPDATE contratos_alunos SET pdf_path=%s WHERE id=%s",
                            (f"/contrato/registro/{contrato_id}", contrato_id))
                status = "pendente"
                substituido = anterior["id"]
            cur.execute("""
                SELECT status FROM situacao_financeira WHERE aluno_id=%s ORDER BY id DESC LIMIT 1
            """, (aluno_id,))
            financeiro = cur.fetchone()
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    with app.test_client() as client:
        with client.session_transaction() as session:
            session["aluno_id"] = aluno_id
        documento = client.get(f"/contrato/registro/{contrato_id}")
        cpf = dados["cpf"]
        documento_esperado = (
            f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}",
            nascimento.strftime("%d/%m/%Y"), dados["nome_pai"], dados["nome_mae"],
            f"CT-{contrato_id:08d}-{dados['ra']}",
        )
        if documento.status_code != 200 or any(
            item not in unescape(documento.get_data(as_text=True)) for item in documento_esperado
        ):
            raise RuntimeError("Dados da via publicada não confirmados.")
        if status == "pendente" and (not financeiro or financeiro["status"] == "pago"):
            portal = client.get("/contrato-pendente")
            pagina = unescape(portal.get_data(as_text=True))
            if portal.status_code != 200 or any(
                item not in pagina for item in (*documento_esperado, "srcdoc=", "aceite_contrato", "foto_assinatura")
            ):
                raise RuntimeError("Leitura e assinatura da nova via no portal não confirmadas.")
            antiga = client.post("/contrato-pendente", data={"contrato_id": substituido})
            if antiga.status_code != 409:
                raise RuntimeError("O formulário de assinatura da via anterior ainda está ativo.")
            portal_status = "pendente_verificado"
        else:
            portal_status = "aguardando_pagamento" if status == "pendente" else status
    print(f"[SIGEU REEMISSAO VERIFICADA] novo={contrato_id} anterior={substituido} portal={portal_status}",
          flush=True)
