"""Importação idempotente e transacional das disciplinas POO e Programação para Web."""
from __future__ import annotations

import calendar
import json
import os
import re
import unicodedata
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo

from werkzeug.security import generate_password_hash

ROOT = Path(__file__).resolve().parents[1]
R2_PUBLIC = "https://pub-1371be77f091443ba1bcf8b5247fbc21.r2.dev"
COURSES = (
    {
        "slug": "poo",
        "name": "Paradigmas de Programação I: Programação Orientada a Objetos (POO)",
        "video_prefix": R2_PUBLIC + "/POO/POOAula",
        "pdf_path": ROOT / "static" / "poo" / "Apostila_Paradigmas_de_Programacao_I_POO.pdf",
        "tex_path": ROOT / "course_content" / "poo" / "Apostila_Paradigmas_de_Programacao_I_POO.tex",
        "pdf_key": "POO/Apostila_Paradigmas_de_Programacao_I_POO_v1.pdf",
        "pdf_fallback": "https://sigeueducacional.com.br/static/poo/Apostila_Paradigmas_de_Programacao_I_POO.pdf",
    },
    {
        "slug": "programacao_web",
        "name": "Programação para Web",
        "video_prefix": R2_PUBLIC + "/ProgramacaoWeb/ProgramacaoWebAula",
        "pdf_path": ROOT / "static" / "programacao-web" / "Apostila_Programacao_para_Web.pdf",
        "tex_path": ROOT / "course_content" / "programacao_web" / "Apostila_Programacao_para_Web.tex",
        "pdf_key": "ProgramacaoWeb/Apostila_Programacao_para_Web_v1.pdf",
        "pdf_fallback": "https://sigeueducacional.com.br/static/programacao-web/Apostila_Programacao_para_Web.pdf",
    },
)
ACTIVITY_TYPES = {"graph", "lab", "classify", "matrix", "quiz", "scenario", "order"}
ZONE = ZoneInfo("America/Sao_Paulo")


def norm(value):
    value = unicodedata.normalize("NFKD", str(value or ""))
    return " ".join("".join(c for c in value if not unicodedata.combining(c)).casefold().split())


def three_months_earlier(day: date) -> date:
    month = day.month - 3
    year = day.year
    while month <= 0:
        month += 12
        year -= 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def question_valid(q):
    return (
        isinstance(q, dict) and isinstance(q.get("p"), str) and q["p"].strip()
        and isinstance(q.get("o"), list) and len(q["o"]) == 4
        and all(isinstance(x, str) and x.strip() for x in q["o"])
        and isinstance(q.get("a"), int) and 0 <= q["a"] <= 3
        and isinstance(q.get("e"), str) and q["e"].strip()
    )


def load_and_validate(spec):
    folder = ROOT / "course_content" / spec["slug"]
    catalog = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    questions = json.loads((folder / "questions.json").read_text(encoding="utf-8"))
    if catalog.get("name") != spec["name"] or len(catalog.get("units", [])) != 8:
        raise RuntimeError("Título ou quantidade de capítulos inválidos em " + spec["slug"])
    if catalog.get("unit_count") != 8 or len(questions.get("modules", [])) != 8:
        raise RuntimeError("Catálogo e banco de módulos não têm oito unidades.")
    if any(len(bank) != 10 for bank in questions["modules"]) or len(questions.get("final", [])) != 30:
        raise RuntimeError("O banco deve conter dez questões por capítulo e trinta questões finais.")
    all_questions = [q for bank in questions["modules"] for q in bank] + questions["final"]
    if not all(question_valid(q) for q in all_questions):
        raise RuntimeError("Há questão sem quatro alternativas, gabarito ou explicação.")
    visible_chars = 0
    interactive = set()
    for index, unit in enumerate(catalog["units"], start=1):
        expected_video = spec["video_prefix"] + str(index) + ".mp4"
        if unit.get("video") != expected_video:
            raise RuntimeError(f"URL de vídeo divergente no capítulo {index} de {spec['slug']}.")
        paragraphs = json.loads((folder / f"unidade_{index}.json").read_text(encoding="utf-8"))
        if not 2 <= len(paragraphs) <= 6 or any(len(p.get("body", "").split()) < 250 for p in paragraphs):
            raise RuntimeError(f"Texto insuficiente no capítulo {index} de {spec['slug']}.")
        visible_chars += sum(len(p["body"]) for p in paragraphs)
        video_blocks = [b for b in unit["blocks"] if b.get("type") == "video" and b.get("required")]
        if len(video_blocks) != 1:
            raise RuntimeError(f"Vídeo principal obrigatório ausente no capítulo {index}.")
        if len({b.get("id") for b in unit["blocks"]}) != len(unit["blocks"]) or len(unit["blocks"]) < 12:
            raise RuntimeError(f"Blocos ausentes ou com identificadores repetidos no capítulo {index}.")
        interactive.update(b["type"] for b in unit["blocks"] if b.get("type") in ACTIVITY_TYPES)
    if visible_chars < 6000 or interactive != ACTIVITY_TYPES:
        raise RuntimeError("A disciplina não alcança o mínimo de texto e sete dinâmicas.")
    if not spec["pdf_path"].is_file() or not spec["tex_path"].is_file():
        raise RuntimeError("Fonte LaTeX ou PDF ausente para " + spec["slug"])
    from pypdf import PdfReader
    pages = len(PdfReader(str(spec["pdf_path"])).pages)
    if pages < 25:
        raise RuntimeError(f"Apostila de {spec['slug']} tem menos de 25 páginas.")
    return catalog, questions, visible_chars, pages


def upload_pdf(spec):
    try:
        import r2_storage
        if r2_storage.is_configured():
            if not r2_storage.object_exists(spec["pdf_key"]):
                r2_storage.upload_path(
                    spec["pdf_path"], key=spec["pdf_key"],
                    content_type="application/pdf",
                    metadata={"course": spec["slug"], "edition": "2026-12"},
                )
            if r2_storage.object_exists(spec["pdf_key"]):
                return R2_PUBLIC + "/" + spec["pdf_key"], "r2"
    except Exception as exc:
        print("[SIGEU COURSE PDF R2 FALLBACK] course=%s error_type=%s" %
              (spec["slug"], type(exc).__name__), flush=True)
    return spec["pdf_fallback"], "static"


def teacher_for(cur, discipline_id):
    cur.execute("""
        SELECT doc.id, doc.nome, doc.titulacao
        FROM disciplina_docente dd
        JOIN docentes doc ON doc.id=dd.docente_id
        WHERE dd.disciplina_id=%s AND COALESCE(doc.ativo,1)=1
        ORDER BY dd.id DESC LIMIT 1
    """, (discipline_id,))
    row = cur.fetchone()
    if row:
        return row
    cur.execute("""
        SELECT id, nome, titulacao FROM docentes
        WHERE COALESCE(ativo,1)=1 AND NULLIF(TRIM(nome),'') IS NOT NULL
        ORDER BY id
    """)
    teachers = cur.fetchall()
    if not teachers:
        raise RuntimeError("Nenhum docente ativo cadastrado; disciplina não foi importada.")
    chosen = next((t for t in teachers if norm(t.get("nome")) == norm("João Fernando Souza")), teachers[0])
    cur.execute(
        "INSERT INTO disciplina_docente(disciplina_id,docente_id,ano_semestre) VALUES(%s,%s,%s)",
        (discipline_id, chosen["id"], datetime.now(ZONE).strftime("%Y.%m")),
    )
    return chosen


def ensure_revisor(cur):
    password = os.environ.get("SIGEU_REVISOR_PASSWORD", "")
    cur.execute("SELECT id,nome FROM alunos WHERE ra=%s FOR UPDATE", ("REVISOR",))
    row = cur.fetchone()
    if row:
        if norm(row.get("nome")) != norm("REVISOR"):
            raise RuntimeError("O RA REVISOR pertence a outro nome; nenhuma alteração foi feita.")
        if password:
            cur.execute("UPDATE alunos SET senha=%s WHERE id=%s",
                        (generate_password_hash(password), row["id"]))
        return row["id"]
    if not password:
        raise RuntimeError("Senha do perfil REVISOR não configurada para a criação inicial.")
    cur.execute(
        "INSERT INTO alunos(nome,email,ra,senha) VALUES(%s,%s,%s,%s) RETURNING id",
        ("REVISOR", "revisor@sigeu.invalid", "REVISOR", generate_password_hash(password)),
    )
    return cur.fetchone()["id"]


def course_has_academic_activity(cur, discipline_id):
    checks = (
        ("notas", "disciplina_id=%s"),
        ("notas_finais", "disciplina_id=%s"),
        ("estudo_editorial", "disciplina_id=%s"),
    )
    for table, clause in checks:
        cur.execute(f"SELECT EXISTS(SELECT 1 FROM {table} WHERE {clause}) AS has_rows", (discipline_id,))
        if cur.fetchone()["has_rows"]:
            return True
    return False


def ensure_course(cur, revisor_id, spec, catalog, questions, pdf_url):
    cur.execute("SELECT id FROM disciplinas WHERE LOWER(TRIM(nome))=LOWER(%s)", (spec["name"],))
    matches = cur.fetchall()
    if len(matches) > 1:
        raise RuntimeError("Há disciplinas duplicadas com o título " + spec["name"])
    if matches:
        discipline_id = matches[0]["id"]
        if course_has_academic_activity(cur, discipline_id):
            raise RuntimeError("A disciplina já tem notas ou progresso; atualização interrompida.")
        cur.execute("""
            SELECT COUNT(*) AS total FROM aluno_disciplina
            WHERE disciplina_id=%s AND aluno_id<>%s
        """, (discipline_id, revisor_id))
        if cur.fetchone()["total"]:
            raise RuntimeError("A disciplina já possui outras matrículas; atualização interrompida.")
    else:
        cur.execute(
            "INSERT INTO disciplinas(nome,carga_horaria) VALUES(%s,80) RETURNING id",
            (spec["name"],),
        )
        discipline_id = cur.fetchone()["id"]

    teacher = teacher_for(cur, discipline_id)
    teacher_name = str(teacher["nome"]).strip()
    if teacher.get("titulacao"):
        teacher_name += " (" + str(teacher["titulacao"]).strip() + ")"
    cur.execute(
        "UPDATE disciplinas SET carga_horaria=80,docente_documental=%s WHERE id=%s",
        (teacher_name, discipline_id),
    )

    cur.execute("SELECT id,titulo,video_url FROM capitulos WHERE disciplina_id=%s ORDER BY id", (discipline_id,))
    existing = cur.fetchall()
    if existing and len(existing) != 8:
        raise RuntimeError("A disciplina existente não tem oito capítulos; revisão manual necessária.")
    if existing:
        expected = [(u["title"], u["video"]) for u in catalog["units"]]
        actual = [(c["titulo"], c["video_url"]) for c in existing]
        if actual != expected:
            raise RuntimeError("Títulos ou vídeos existentes diferem do plano fornecido; atualização interrompida.")

    chapter_ids = []
    for i, unit in enumerate(catalog["units"]):
        if existing:
            chapter_id = existing[i]["id"]
            cur.execute("UPDATE capitulos SET pdf_url=%s WHERE id=%s", (pdf_url, chapter_id))
        else:
            cur.execute("""
                INSERT INTO capitulos(disciplina_id,titulo,video_url,pdf_url)
                VALUES(%s,%s,%s,%s) RETURNING id
            """, (discipline_id, unit["title"], unit["video"], pdf_url))
            chapter_id = cur.fetchone()["id"]
        chapter_ids.append(chapter_id)
        module_questions = [
            {"pergunta": q["p"], "opcoes": dict(zip(("A","B","C","D"), q["o"])),
             "resposta_certa": "ABCD"[q["a"]], "explicacao": q["e"]}
            for q in questions["modules"][i]
        ]
        cur.execute("SELECT id FROM provas WHERE capitulo_id=%s ORDER BY id", (chapter_id,))
        exam_rows = cur.fetchall()
        if len(exam_rows) > 1:
            raise RuntimeError(f"Há provas duplicadas no capítulo {i+1}.")
        if exam_rows:
            cur.execute("UPDATE provas SET questoes_json=%s WHERE id=%s",
                        (json.dumps(module_questions, ensure_ascii=False), exam_rows[0]["id"]))
        else:
            cur.execute("INSERT INTO provas(capitulo_id,questoes_json) VALUES(%s,%s)",
                        (chapter_id, json.dumps(module_questions, ensure_ascii=False)))

    final_questions = questions["final"]
    cur.execute("SELECT id FROM questoes_finais WHERE disciplina_id=%s ORDER BY id", (discipline_id,))
    final_rows = cur.fetchall()
    if final_rows and len(final_rows) != 30:
        raise RuntimeError("A prova final existente não tem trinta questões; atualização interrompida.")
    for i, q in enumerate(final_questions):
        values = (q["p"], *q["o"], "ABCD"[q["a"]])
        if final_rows:
            cur.execute("""
                UPDATE questoes_finais SET pergunta=%s,opcao_a=%s,opcao_b=%s,opcao_c=%s,
                       opcao_d=%s,resposta_correta=%s WHERE id=%s
            """, (*values, final_rows[i]["id"]))
        else:
            cur.execute("""
                INSERT INTO questoes_finais
                    (disciplina_id,pergunta,opcao_a,opcao_b,opcao_c,opcao_d,resposta_correta)
                VALUES(%s,%s,%s,%s,%s,%s,%s)
            """, (discipline_id, *values))
    final_json = [
        {"pergunta": q["p"], "opcoes": dict(zip(("A","B","C","D"), q["o"])),
         "resposta_certa": "ABCD"[q["a"]], "explicacao": q["e"]}
        for q in final_questions
    ]
    cur.execute("SELECT id FROM provas_finais WHERE disciplina_id=%s ORDER BY id", (discipline_id,))
    stored_final = cur.fetchall()
    if len(stored_final) > 1:
        raise RuntimeError("Há mais de um banco final JSON para a disciplina.")
    if stored_final:
        cur.execute("UPDATE provas_finais SET questoes_json=%s WHERE id=%s",
                    (json.dumps(final_json, ensure_ascii=False), stored_final[0]["id"]))
    else:
        cur.execute("INSERT INTO provas_finais(disciplina_id,questoes_json) VALUES(%s,%s)",
                    (discipline_id, json.dumps(final_json, ensure_ascii=False)))

    cur.execute(
        "INSERT INTO aluno_disciplina(aluno_id,disciplina_id) VALUES(%s,%s) ON CONFLICT DO NOTHING",
        (revisor_id, discipline_id),
    )
    today = datetime.now(ZONE).date()
    start = three_months_earlier(today).strftime("%d/%m/%Y")
    cur.execute("""
        INSERT INTO aluno_disciplina_datas(aluno_id,disciplina_id,data_inicio)
        VALUES(%s,%s,%s)
        ON CONFLICT(aluno_id,disciplina_id)
        DO UPDATE SET data_inicio=COALESCE(NULLIF(aluno_disciplina_datas.data_inicio,''),EXCLUDED.data_inicio)
    """, (revisor_id, discipline_id, start))
    return discipline_id, teacher_name, start


def executar():
    from db_pool import get_db_connection
    prepared = []
    for spec in COURSES:
        catalog, questions, chars, pages = load_and_validate(spec)
        pdf_url, destination = upload_pdf(spec)
        prepared.append((spec, catalog, questions, chars, pages, pdf_url, destination))
    connection = get_db_connection()
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(834729153)")
            revisor_id = ensure_revisor(cur)
            results = []
            for spec, catalog, questions, chars, pages, pdf_url, destination in prepared:
                results.append((spec, *ensure_course(
                    cur, revisor_id, spec, catalog, questions, pdf_url
                ), chars, pages, destination))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    verify_admin_visibility(revisor_id, results)
    for spec, discipline_id, teacher, start, chars, pages, destination in results:
        print("[SIGEU COURSE IMPORT VERIFIED] name=%s chapters=8 module_questions=80 final_questions=30 text_chars=%s interaction_types=7 pdf_pages=%s pdf=%s teacher_registered=yes revisor_enrolled=yes enrollment_start=%s id=%s" %
              (spec["name"], chars, pages, destination, start, discipline_id), flush=True)


def verify_admin_visibility(revisor_id, results):
    """Lê os registros já confirmados pelas mesmas rotas usadas pelo painel."""
    from app import app
    from db_pool import get_db_connection

    connection = get_db_connection()
    try:
        with connection.cursor() as cur:
            for spec, discipline_id, _, _, *_ in results:
                cur.execute("""
                    SELECT
                        (SELECT count(*) FROM capitulos WHERE disciplina_id=%s) AS chapters,
                        (SELECT count(*) FROM provas p JOIN capitulos c ON c.id=p.capitulo_id
                          WHERE c.disciplina_id=%s AND json_array_length(p.questoes_json::json)=10) AS modules,
                        (SELECT count(*) FROM questoes_finais WHERE disciplina_id=%s) AS final,
                        EXISTS(SELECT 1 FROM aluno_disciplina ad
                               JOIN aluno_disciplina_datas dst USING (aluno_id, disciplina_id)
                               WHERE ad.aluno_id=%s AND ad.disciplina_id=%s
                                 AND dst.data_inicio IS NOT NULL) AS enrollment
                """, (discipline_id, discipline_id, discipline_id, revisor_id, discipline_id))
                if dict(cur.fetchone()) != {"chapters": 8, "modules": 8, "final": 30, "enrollment": True}:
                    raise RuntimeError("Leitura após gravação divergente: " + spec["name"])
    finally:
        connection.close()

    with app.test_client() as client:
        with client.session_transaction() as session:
            session["mew_admin"] = True
        students = client.get("/mew/alunos?q=REVISOR", follow_redirects=False)
        courses = client.get(
            f"/mew/aluno/{revisor_id}/disciplinas", follow_redirects=False
        )
        if (students.status_code != 200
                or b"<td>REVISOR</td>" not in students.data):
            raise RuntimeError("REVISOR ausente da listagem administrativa após a gravação.")
        if courses.status_code != 200 or any(
            spec["name"].encode("utf-8") not in courses.data
            for spec, *_ in results
        ):
            raise RuntimeError("Disciplinas ausentes do painel de matrícula após a gravação.")
        print("[SIGEU IMPORT ADMIN VERIFIED] revisor=yes courses=2", flush=True)


if __name__ == "__main__":
    executar()
