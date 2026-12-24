"""Reabre o único contrato do aluno indicado para uma nova assinatura."""
from datetime import datetime

from app import app
from db_pool import get_db_connection


def executar(ra, limite):
    deadline = datetime.fromisoformat(limite)
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT c.id, c.aluno_id, c.status, c.data_assinatura
                FROM contratos_alunos c JOIN alunos a ON a.id=c.aluno_id
                WHERE a.ra=%s FOR UPDATE OF c
            """, (ra,))
            rows = cur.fetchall()
            if len(rows) != 1:
                raise RuntimeError("Contrato da matrícula não identificado de forma única.")
            row = rows[0]
            if row["status"] == "assinado":
                signed_at = datetime.strptime(row["data_assinatura"], "%d/%m/%Y %H:%M:%S")
                if signed_at > deadline:
                    raise RuntimeError("O contrato recebeu assinatura posterior ao pedido.")
                cur.execute("""
                    UPDATE contratos_alunos SET
                      status='pendente', assinatura_base64=NULL,
                      foto_assinatura_base64=NULL, assinatura_r2_key=NULL,
                      assinatura_mime=NULL, foto_assinatura_r2_key=NULL,
                      foto_assinatura_mime=NULL, pdf_assinado=NULL,
                      pdf_assinado_r2_key=NULL, arquivo_assinado_path=NULL,
                      data_assinatura=NULL, ip_assinatura=NULL,
                      user_agent_assinatura=NULL, aceite_contrato=FALSE,
                      aceite_foto=FALSE, texto_aceite=NULL, hash_assinado=NULL
                    WHERE id=%s
                """, (row["id"],))
            elif row["status"] != "pendente":
                raise RuntimeError("O estado do contrato não permite a reabertura solicitada.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    with app.test_client() as client:
        with client.session_transaction() as session:
            session["aluno_id"] = row["aluno_id"]
        response = client.get("/contrato-pendente")
        if (response.status_code != 200 or b"aceite_contrato" not in response.data
                or b"foto_assinatura" not in response.data):
            raise RuntimeError("A tela de nova assinatura não foi confirmada.")
    print("[SIGEU CONTRACT REOPEN VERIFIED] pending=yes signature_form=yes photo_form=yes", flush=True)
