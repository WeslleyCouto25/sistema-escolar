"""Emissão isolada e idempotente do plano curricular autorizado."""
import json
from pathlib import Path

CODIGO = "PE-FV-80H-20261215"

def emitir():
    import app as servico
    from disciplina_plano import validar, publicar
    dados = json.loads(Path(__file__).with_name("fotovoltaicos_80h.json").read_text(encoding="utf-8"))
    nome, carga, valor, docente, campos = validar(dados)
    conn = servico.get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO disciplina_plano(codigo,nome,carga_horaria,valor,docente,conteudo)
                    VALUES(%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(codigo) DO NOTHING""",
                    (CODIGO,nome,carga,valor,docente or None,json.dumps(campos,ensure_ascii=False)))
        cur.execute("SELECT status,nome,carga_horaria,disciplina_id FROM disciplina_plano WHERE codigo=%s",(CODIGO,))
        row = cur.fetchone()
        if row["nome"] != nome or row["carga_horaria"] != carga or row["disciplina_id"]:
            raise ValueError("Código de catálogo associado a registro diferente.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    if row["status"] == "rascunho":
        publicar(servico,CODIGO)
    conn = servico.get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT status,hash_pdf,octet_length(documento_pdf) AS bytes FROM disciplina_plano WHERE codigo=%s",(CODIGO,))
        row = cur.fetchone()
        if row["status"] != "publicado" or not row["hash_pdf"] or not row["bytes"]:
            raise RuntimeError("Plano não publicado; conferir estado no catálogo.")
        print("[SIGEU FV PLAN] codigo=%s status=%s bytes=%s sha256=%s" %
              (CODIGO,row["status"],row["bytes"],row["hash_pdf"]),flush=True)
    finally:
        conn.close()
