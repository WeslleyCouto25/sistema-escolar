"""Publica somente o plano curricular de POO, sem criar disciplina acadêmica."""
import json
from pathlib import Path

CODIGOS_ANTERIORES = ("PE-POO-I-80H-20261211", "PE-POO-I-80H-20261211-V2", "PE-POO-I-80H-20261211-V3")
CODIGO = "PE-POO-I-80H-20261211-V4"

def emitir():
    import app as servico
    from disciplina_plano import validar, publicar
    dados = json.loads(Path(__file__).with_name("poo_80h.json").read_text(encoding="utf-8"))
    nome, carga, valor, docente, campos = validar(dados)
    conn = servico.get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO disciplina_plano(codigo,nome,carga_horaria,valor,docente,conteudo)
                    VALUES(%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(codigo) DO NOTHING""",
                    (CODIGO,nome,carga,valor,docente or None,json.dumps(campos,ensure_ascii=False)))
        cur.execute("SELECT status, disciplina_id FROM disciplina_plano WHERE codigo=%s",(CODIGO,))
        row = cur.fetchone()
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    if row["status"] == "rascunho":
        publicar(servico, CODIGO)
    conn = servico.get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT status,hash_pdf,octet_length(documento_pdf) AS bytes,disciplina_id FROM disciplina_plano WHERE codigo=%s",(CODIGO,))
        row = cur.fetchone()
        if row["status"] == "publicado" and row["bytes"] and row["hash_pdf"]:
            cur.execute("""UPDATE disciplina_plano SET status='retirado',documento_pdf=NULL
                        WHERE codigo IN (%s,%s,%s) AND status='publicado' AND disciplina_id IS NULL""",CODIGOS_ANTERIORES)
            conn.commit()
        print("[SIGEU POO PLAN] codigo=%s status=%s bytes=%s sha256=%s disciplina_id=%s" %
              (CODIGO,row["status"],row["bytes"],row["hash_pdf"],row["disciplina_id"]), flush=True)
    finally:
        conn.close()
