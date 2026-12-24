"""Liberação administrativa pontual das disciplinas POO e Web."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from db_pool import get_db_connection
from payment_release import get_course_access


def executar(ra):
    courses = (18, 19)
    today = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id FROM alunos WHERE ra=%s FOR UPDATE
            """, (ra,))
            students = cur.fetchall()
            if len(students) != 1:
                raise RuntimeError("Matrícula não encontrada ou duplicada.")
            student_id = students[0]["id"]
            cur.execute("""
                SELECT ad.disciplina_id, dd.data_inicio,
                       (SELECT status FROM situacao_financeira sf
                        WHERE sf.aluno_id=ad.aluno_id ORDER BY id DESC LIMIT 1) AS status
                FROM aluno_disciplina ad
                LEFT JOIN aluno_disciplina_datas dd USING (aluno_id, disciplina_id)
                WHERE ad.aluno_id=%s AND ad.disciplina_id IN %s
                ORDER BY ad.disciplina_id FOR UPDATE OF ad
            """, (student_id, courses))
            rows = cur.fetchall()
            if (tuple(row["disciplina_id"] for row in rows) != courses
                    or any(row["status"] != "pago" for row in rows)):
                raise RuntimeError("Liberação exige as duas matrículas e pagamento confirmado.")
            for row in rows:
                start = today - timedelta(days=3)
                if row["data_inicio"]:
                    start = min(start, datetime.strptime(row["data_inicio"], "%d/%m/%Y").date())
                cur.execute("""
                    INSERT INTO acessos_disciplina_admin
                        (aluno_id, disciplina_id, estado, data_limite, inicio_calendario)
                    VALUES (%s,%s,'liberado',NULL,%s)
                    ON CONFLICT (aluno_id,disciplina_id) DO UPDATE SET
                        estado=EXCLUDED.estado, data_limite=EXCLUDED.data_limite,
                        inicio_calendario=EXCLUDED.inicio_calendario,
                        atualizado_em=CURRENT_TIMESTAMP
                """, (student_id, row["disciplina_id"], start))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            for course in courses:
                access = get_course_access(cur, student_id, course)
                if (not access["acesso_permitido"]
                        or access["motivo"] != "liberacao_administrativa"):
                    raise RuntimeError("Liberação administrativa não confirmada após a gravação.")
    finally:
        conn.close()
    print("[SIGEU ADMIN RELEASE VERIFIED] courses=18,19 access=permitted", flush=True)
