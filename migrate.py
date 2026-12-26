"""Migrações idempotentes executadas antes do Gunicorn, nunca dentro de uma requisição HTTP."""
import os

from app import app, init_db, init_contratos_db, init_pagamentos_db, init_picpay_db, init_cobrancas_avulsas_db, init_documentos_integrados_db, get_db_connection
from cobrancas_avulsas import seed_rascunhos_cobranca_avulsa, publicar_rascunho_individual_95984


def table_exists(cursor, name):
    cursor.execute("SELECT to_regclass(%s) AS reg", (f"public.{name}",))
    row = cursor.fetchone()
    return bool(row and row.get("reg"))


def ensure_extra_schema():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # Um processo por vez faz a parte complementar da migração.
        cur.execute("SELECT pg_advisory_lock(834729151)")

        cur.execute("ALTER TABLE notas ADD COLUMN IF NOT EXISTS detalhes_prova TEXT")
        cur.execute("ALTER TABLE notas_finais ADD COLUMN IF NOT EXISTS detalhes_prova TEXT")

        # Tabelas de disciplinas alternativas: algumas instalações antigas já as possuem,
        # mas uma instalação limpa precisa nascer completa antes das rotas serem acessadas.
        # CREATE IF NOT EXISTS não altera nem apaga estruturas já existentes.
        cur.execute("""
            CREATE TABLE IF NOT EXISTS disciplinas_alternativas (
                id SERIAL PRIMARY KEY,
                nome TEXT NOT NULL,
                mural TEXT,
                data_criacao TEXT,
                ativa INTEGER DEFAULT 1
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS aluno_disciplina_alternativa (
                id SERIAL PRIMARY KEY,
                aluno_id INTEGER NOT NULL,
                disciplina_id INTEGER NOT NULL,
                data_matricula TEXT,
                UNIQUE (aluno_id, disciplina_id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS anexos_disciplina_alternativa (
                id SERIAL PRIMARY KEY,
                aluno_id INTEGER NOT NULL,
                disciplina_id INTEGER NOT NULL,
                nome_arquivo TEXT,
                url_arquivo TEXT,
                descricao TEXT,
                data_envio TEXT,
                status TEXT DEFAULT 'pendente',
                nota REAL,
                feedback TEXT,
                data_correcao TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notas_finais_alternativas (
                id SERIAL PRIMARY KEY,
                aluno_id INTEGER NOT NULL,
                disciplina_id INTEGER NOT NULL,
                nota_final REAL,
                status TEXT,
                data_realizacao TEXT
            )
        """)

        # Avisos acadêmicos exibidos ao aluno após o login.
        # A mensagem pode ser geral ou direcionada a alunos específicos e o fechamento
        # é registrado por aluno para que ela não reapareça depois do X.
        cur.execute("""
            CREATE TABLE IF NOT EXISTS avisos_academicos (
                id SERIAL PRIMARY KEY,
                titulo TEXT NOT NULL,
                mensagem TEXT,
                publico_todos BOOLEAN NOT NULL DEFAULT TRUE,
                media_tipo TEXT,
                media_url TEXT,
                media_r2_key TEXT,
                media_mime TEXT,
                ativo BOOLEAN NOT NULL DEFAULT TRUE,
                criado_por TEXT DEFAULT 'MEW',
                data_criacao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS avisos_academicos_destinatarios (
                aviso_id INTEGER NOT NULL REFERENCES avisos_academicos(id) ON DELETE CASCADE,
                aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
                PRIMARY KEY (aviso_id, aluno_id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS avisos_academicos_visualizacoes (
                aviso_id INTEGER NOT NULL REFERENCES avisos_academicos(id) ON DELETE CASCADE,
                aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
                fechado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (aviso_id, aluno_id)
            )
        """)

        # Migração defensiva: se uma versão intermediária dessas tabelas já existir
        # no PostgreSQL, completa as colunas sem destruir avisos ou visualizações.
        for sql in [
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS titulo TEXT",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS mensagem TEXT",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS publico_todos BOOLEAN NOT NULL DEFAULT TRUE",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS media_tipo TEXT",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS media_url TEXT",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS media_r2_key TEXT",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS media_mime TEXT",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS ativo BOOLEAN NOT NULL DEFAULT TRUE",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS criado_por TEXT DEFAULT 'MEW'",
            "ALTER TABLE avisos_academicos ADD COLUMN IF NOT EXISTS data_criacao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP",
            "ALTER TABLE avisos_academicos_visualizacoes ADD COLUMN IF NOT EXISTS fechado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP",
        ]:
            cur.execute(sql)

        # Registros legados eventualmente criados durante desenvolvimento recebem
        # um título válido, preservando o conteúdo existente.
        cur.execute("UPDATE avisos_academicos SET titulo='Aviso acadêmico' WHERE titulo IS NULL OR TRIM(titulo)='' ")
        cur.execute("ALTER TABLE avisos_academicos ALTER COLUMN titulo SET NOT NULL")

        # Funil público de contratação de unidade curricular.
        # Guarda apenas dados do processo e metadados dos documentos; os arquivos ficam no R2.
        cur.execute("""
            CREATE TABLE IF NOT EXISTS solicitacoes_matricula_publica (
                id SERIAL PRIMARY KEY,
                token TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL DEFAULT 'previa',
                disciplina_digitada TEXT,
                disciplina_confirmada TEXT,
                curso_area TEXT,
                departamento TEXT,
                carga_horaria INTEGER,
                ementa_sugerida TEXT,
                plano_html TEXT,
                plano_dados_json TEXT,
                plano_documento_id INTEGER,
                valor_total NUMERIC(12,2),
                nome TEXT,
                email TEXT,
                cpf TEXT,
                telefone TEXT,
                endereco TEXT,
                cidade TEXT,
                estado TEXT,
                cep TEXT,
                aluno_id INTEGER,
                cobranca_id INTEGER,
                contrato_id INTEGER,
                disciplina_id INTEGER,
                documentos_json TEXT DEFAULT '[]',
                observacao_aluno TEXT,
                observacao_mew TEXT,
                aceite_termos BOOLEAN DEFAULT FALSE,
                data_criacao TEXT,
                data_plano TEXT,
                data_aceite TEXT,
                data_pagamento TEXT,
                data_documentos TEXT,
                data_aprovacao TEXT,
                data_liberacao TEXT
            )
        """)


        # Plano simplificado da consulta pública: não é documento acadêmico e não cria disciplina.
        cur.execute("""
            CREATE TABLE IF NOT EXISTS planos_simplificados (
                id SERIAL PRIMARY KEY, solicitacao_id INTEGER UNIQUE, token TEXT UNIQUE NOT NULL, pedido_token TEXT,
                disciplina_nome TEXT NOT NULL, curso_area TEXT, carga_horaria INTEGER, ementa_base TEXT,
                unidades_json TEXT NOT NULL DEFAULT '[]', conteudos_consulta TEXT, data_criacao TEXT, data_contratacao TEXT
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_planos_simplificados_pedido ON planos_simplificados(pedido_token)")
        if table_exists(cur, "pagamentos_mercadopago"):
            cur.execute("ALTER TABLE pagamentos_mercadopago ALTER COLUMN aluno_id DROP NOT NULL")

        # Cloudflare R2: banco guarda apenas chave/metadados. Campos antigos ficam para leitura legada.
        for sql in [
            "ALTER TABLE contratos_alunos ADD COLUMN IF NOT EXISTS assinatura_r2_key TEXT",
            "ALTER TABLE contratos_alunos ADD COLUMN IF NOT EXISTS assinatura_mime TEXT",
            "ALTER TABLE contratos_alunos ADD COLUMN IF NOT EXISTS foto_assinatura_r2_key TEXT",
            "ALTER TABLE contratos_alunos ADD COLUMN IF NOT EXISTS foto_assinatura_mime TEXT",
            "ALTER TABLE contratos_alunos ADD COLUMN IF NOT EXISTS pdf_assinado_r2_key TEXT",
            "ALTER TABLE solicitacoes_documentos_integrados ADD COLUMN IF NOT EXISTS arquivo_r2_key TEXT",
            "ALTER TABLE solicitacoes_documentos_integrados ADD COLUMN IF NOT EXISTS configuracao_admin_json TEXT",
            "ALTER TABLE projetos_finais ADD COLUMN IF NOT EXISTS arquivo_r2_key TEXT",
            "ALTER TABLE projetos_finais ADD COLUMN IF NOT EXISTS arquivo_atividade_r2_key TEXT",
            "ALTER TABLE documentos_autenticados ADD COLUMN IF NOT EXISTS arquivo_r2_key TEXT",
            "ALTER TABLE documentos_autenticados ADD COLUMN IF NOT EXISTS arquivo_nome TEXT",
            "ALTER TABLE documentos_autenticados ADD COLUMN IF NOT EXISTS arquivo_mime TEXT",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS plano_dados_json TEXT",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS plano_documento_id INTEGER",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS pedido_token TEXT",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS item_ordem INTEGER",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS solicitacao_extra TEXT",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS solicitacao_extra_respondida BOOLEAN DEFAULT FALSE",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS data_solicitacao_extra TEXT",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS docente_id INTEGER",
            "ALTER TABLE solicitacoes_matricula_publica ADD COLUMN IF NOT EXISTS docente_nome TEXT",
        ]:
            cur.execute(sql)

        # Solicitações antigas tornam-se pedidos unitários automaticamente.
        if table_exists(cur, "solicitacoes_matricula_publica"):
            cur.execute("UPDATE solicitacoes_matricula_publica SET pedido_token=token WHERE COALESCE(TRIM(pedido_token),'')='' ")
            cur.execute("UPDATE solicitacoes_matricula_publica SET item_ordem=1 WHERE item_ordem IS NULL")
            cur.execute("UPDATE solicitacoes_matricula_publica SET solicitacao_extra_respondida=TRUE WHERE COALESCE(solicitacao_extra_respondida,FALSE)=FALSE AND (cobranca_id IS NOT NULL OR data_aceite IS NOT NULL OR data_pagamento IS NOT NULL)")

        if table_exists(cur, "anexos_disciplina_alternativa"):
            cur.execute("ALTER TABLE anexos_disciplina_alternativa ADD COLUMN IF NOT EXISTS r2_key TEXT")
            cur.execute("ALTER TABLE anexos_disciplina_alternativa ADD COLUMN IF NOT EXISTS content_type TEXT")
            cur.execute("ALTER TABLE anexos_disciplina_alternativa ADD COLUMN IF NOT EXISTS feedback TEXT")

        # Índices das consultas mais frequentes. Só cria se a tabela existir.
        indexes = {
            "aluno_disciplina": [
                ("idx_ad_aluno", "aluno_id"), ("idx_ad_disciplina", "disciplina_id")],
            "aluno_disciplina_datas": [
                ("idx_add_aluno_disc", "aluno_id, disciplina_id")],
            "dados_pessoais": [("idx_dp_aluno", "aluno_id")],
            "situacao_financeira": [("idx_sf_aluno_id", "aluno_id, id DESC")],
            "notas": [("idx_notas_aluno_disc_cap", "aluno_id, disciplina_id, capitulo")],
            "notas_finais": [("idx_nf_aluno_disc", "aluno_id, disciplina_id")],
            "capitulos": [("idx_cap_disc", "disciplina_id")],
            "provas": [("idx_provas_cap", "capitulo_id")],
            "questoes_finais": [("idx_qf_disc", "disciplina_id")],
            "contratos_alunos": [("idx_contratos_aluno_id", "aluno_id, id DESC")],
            "pagamentos_mercadopago": [("idx_mp_aluno_id", "aluno_id, id DESC")],
            "solicitacoes_material": [("idx_sm_aluno", "aluno_id")],
            "solicitacoes_declaracoes": [("idx_sd_aluno", "aluno_id")],
            "documentos_enviados": [("idx_de_aluno_status", "aluno_id, status")],
            "documentos_autenticados": [("idx_da_codigo", "codigo"), ("idx_da_aluno", "aluno_id")],
            "solicitacoes_documentos_integrados": [
                ("idx_sdi_aluno_status", "aluno_id, status"), ("idx_sdi_status_id", "status, id DESC")],
            "projetos_finais": [("idx_pf_aluno_disc", "aluno_id, disciplina_id")],
            "disciplina_docente": [("idx_dd_disc", "disciplina_id, id DESC")],
            "anexos_disciplina_alternativa": [("idx_ada_aluno_disc", "aluno_id, disciplina_id")],
            "avisos_academicos": [("idx_avisos_ativo_id", "ativo, id DESC")],
            "avisos_academicos_destinatarios": [("idx_aviso_dest_aluno", "aluno_id, aviso_id")],
            "avisos_academicos_visualizacoes": [("idx_aviso_vis_aluno", "aluno_id, aviso_id")],
            "solicitacoes_matricula_publica": [
                ("idx_smp_status_id", "status, id DESC"),
                ("idx_smp_aluno", "aluno_id"),
                ("idx_smp_cobranca", "cobranca_id"),
                ("idx_smp_pedido", "pedido_token, id")
            ],
        }
        for table, specs in indexes.items():
            if table_exists(cur, table):
                for name, columns in specs:
                    cur.execute(f"CREATE INDEX IF NOT EXISTS {name} ON {table} ({columns})")

        from declaracoes_livres import init_declaracoes_livres
        init_declaracoes_livres(conn)
        conn.commit()
    finally:
        try:
            cur.execute("SELECT pg_advisory_unlock(834729151)")
            conn.commit()
        except Exception:
            pass
        conn.close()


def verificar_leitura_contrato(ra):
    from html import unescape
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM alunos WHERE ra=%s", (ra,))
            alunos = cur.fetchall()
            if len(alunos) != 1:
                raise RuntimeError("Matrícula de verificação não identificada.")
            aluno_id = alunos[0]["id"]
    finally:
        conn.close()
    with app.test_client() as client:
        with client.session_transaction() as sess:
            sess["aluno_id"] = aluno_id
        page = client.get("/contrato-pendente")
        html = unescape(page.get_data(as_text=True))
        if (page.status_code != 200 or 'srcdoc="' not in html
                or any(item not in html for item in (
                    "Pai:", "Mãe:", "Programação para Web",
                    "Programação Orientada a Objetos", "CLÁUSULA 12",
                ))):
            raise RuntimeError("Leitura do contrato individualizado não confirmada.")
    print("[SIGEU CONTRACT READER VERIFIED] inline=yes disciplines=2 clauses=yes", flush=True)


def main():
    # Snapshot imutavel antes de qualquer atualizacao estrutural no banco.
    # Quando o backup esta habilitado, uma falha interrompe o novo deploy:
    # o processo anterior pode continuar servindo enquanto a causa e corrigida.
    if os.getenv("SIGEU_BACKUP_ON_DEPLOY") == "1":
        from backup_sigeu import create_backup, database_overview
        anterior = database_overview()
        print("[SIGEU DB PRE-MIGRATE] id=%s contagens=%s" %
              (anterior["database_id"], anterior["contagens"]), flush=True)
        backup = create_backup()
        print("[SIGEU BACKUP VERIFIED] source=%s tables=%s rows=%s critical=%s sha256=%s" %
              (backup["database_id"], backup["tables"], backup["rows"],
               backup["critical_counts"], backup["sha256"]), flush=True)
        # Dump integral antes das migracoes; CSV validado acima segue obrigatorio.
        try:
            from backup_postgres_full_r2 import create_full_backup
            integral = create_full_backup()
            print("[SIGEU FULL BACKUP VERIFIED] bytes=%s sha256=%s key=%s" %
                  (integral["bytes"], integral["sha256"], integral["id"]), flush=True)
        except Exception as exc:
            print("[SIGEU FULL BACKUP FAILED] type=%s (CSV backup preservado)" %
                  type(exc).__name__, flush=True)
    init_db()
    init_contratos_db()
    init_pagamentos_db()
    init_picpay_db()
    init_cobrancas_avulsas_db()
    seed_rascunhos_cobranca_avulsa()
    # Renderiza o instrumento individualizado em contexto Flask.
    # Não publica antes que a identificação privada esteja configurada.
    with app.app_context():
        publicar_rascunho_individual_95984()
    init_documentos_integrados_db()
    ensure_extra_schema()
    from pre_matricula import migrar as migrar_pre_matricula
    pre_conn = get_db_connection()
    try:
        migrar_pre_matricula(pre_conn.cursor())
        pre_conn.commit()
    except Exception:
        pre_conn.rollback()
        raise
    finally:
        pre_conn.close()
    # Garante controle transacional de liberacao D+1 (24h apos pagamento)
    # e preserva data documentada de baixa administrativa anterior.
    from payment_release import ensure_payment_release_schema
    con = get_db_connection()
    try:
        cur = con.cursor()
        ensure_payment_release_schema(cur)
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
    print("[SIGEU PAYMENT RELEASE SCHEMA VERIFIED] prazo_horas=24", flush=True)
    # Os dados pessoais jamais sao colocados no GitHub. Um JSON temporario do
    # ambiente permite cadastrar a turma inicial em UMA transacao idempotente.
    from initial_enrollments import provision_initial_enrollments
    initial = provision_initial_enrollments()
    if initial:
        print("[SIGEU INITIAL ENROLLMENTS VERIFIED] "
              "alunos=%s disciplinas=%s vinculos=%s" %
              (initial["alunos"], initial["disciplinas"], initial["vinculos"]), flush=True)
        # O backup anterior à migração ainda não inclui a matrícula recém-criada.
        # Protege IMEDIATAMENTE os novos alunos com duas cópias independentes.
        from backup_sigeu import create_backup as csv_backup
        from backup_postgres_full_r2 import create_full_backup, verify_full_backup
        csv = csv_backup()
        print("[SIGEU INITIAL CSV BACKUP VERIFIED] tables=%s rows=%s" %
              (csv["tables"], csv["rows"]), flush=True)
        full = create_full_backup()
        verification = verify_full_backup(full["id"])
        if not verification.get("verified") or not verification.get("archive_readable"):
            raise RuntimeError("Backup integral pos-matricula nao verificado")
        print("[SIGEU INITIAL FULL BACKUP VERIFIED] bytes=%s sha256=%s" %
              (full["bytes"], full["sha256"]), flush=True)
    # Atualizacao de uma ficha existente, com dados confidenciais SOMENTE do
    # ambiente Render. O mesmo deploy publica os planos institucionais no R2.
    from update_student_record import atualizar_ficha_autorizada
    from publish_academic_plans import publish_academic_plans
    if os.getenv("SIGEU_SEED_BIOLOGIA", "") == "1":
        from scripts.seed_biologia_teste import executar as seed_biologia
        seed_biologia()
    updated = atualizar_ficha_autorizada()
    if updated:
        print("[SIGEU STUDENT UPDATE VERIFIED] students=%s titles=%s paid_admin=%s" %
              (updated["alunos"], updated["titulos"],
               updated["status_financeiro"] == "pago"), flush=True)
    plans = publish_academic_plans()
    if plans["planos"] != 3:
        raise RuntimeError("Planos de ensino incompletos")
    print("[SIGEU COURSE PLANS R2 VERIFIED] count=%s" % plans["planos"], flush=True)
    if updated:
        from backup_sigeu import create_backup
        from backup_postgres_full_r2 import create_full_backup, verify_full_backup
        csv = create_backup()
        full = create_full_backup()
        verified = verify_full_backup(full["id"])
        if not verified.get("verified") or not verified.get("archive_readable"):
            raise RuntimeError("Backup posterior ao cadastro nao validado")
        print("[SIGEU STUDENT POST-UPDATE BACKUP VERIFIED] tables=%s rows=%s bytes=%s" %
              (csv["tables"], csv["rows"], full["bytes"]), flush=True)
    # Importacao pontual autorizada: quatro capitulos de Psicologia Positiva.
    # Sem a flag, todas as outras implantacoes continuam inalteradas.
    if os.getenv("SIGEU_SEED_PSICOPOSITIVA", "") == "1":
        from scripts.seed_psicologia_positiva import executar as importar_psicopositiva
        importar_psicopositiva()
    if os.getenv("SIGEU_SEED_TRANSITO_QUESTOES", "") == "1":
        from scripts.seed_transito_questoes import executar as atualizar_transito
        atualizar_transito()
    if os.getenv("SIGEU_LIBERAR_MATRICULA_HELI", "") == "1":
        from scripts.liberar_matricula_heli import executar as liberar_heli
        liberar_heli()
    from disciplina_plano import migrar as migrar_disciplina_plano
    migrar_disciplina_plano(get_db_connection)
    # Publicação curricular autorizada; nenhum vínculo acadêmico é criado.
    from planos_catalogo.publicar_poo import emitir as emitir_plano_poo
    try:
        emitir_plano_poo()
    except Exception:
        app.logger.exception("SIGEU POO: emissão não concluída; rascunho preservado.")

    # Emissão curricular isolada autorizada, sem efetivação acadêmica.
    from planos_catalogo.publicar_fotovoltaicos import emitir as emitir_plano_fv
    try:
        emitir_plano_fv()
    except Exception:
        app.logger.exception("SIGEU FV: emissão não concluída; rascunho preservado.")

    # Emissão curricular de Psicologia, sem matrícula nem efetivação acadêmica.
    from planos_catalogo.publicar_psicologia import emitir as emitir_planos_psico
    try:
        emitir_planos_psico()
    except Exception:
        app.logger.exception("SIGEU PSICO: emissão não concluída; rascunho preservado.")

    # Emissão curricular isolada: três novos planos, sem vínculos acadêmicos.
    from planos_catalogo.publicar_criminologia import emitir as emitir_planos_criminologia
    emitir_planos_criminologia()

    # Importação curricular autorizada para POO e Programação para Web.
    if os.getenv("SIGEU_SEED_POO_WEB", "") == "1":
        from scripts.seed_poo_programacao_web import executar as importar_poo_web
        importar_poo_web()

    release_ra = os.getenv("SIGEU_ADMIN_RELEASE_POO_WEB_RA", "").strip()
    if release_ra:
        from scripts.liberar_poo_web_matricula import executar as liberar_poo_web
        liberar_poo_web(release_ra)

    reopen = os.getenv("SIGEU_REOPEN_CONTRACT_ONCE", "").strip()
    if reopen:
        from scripts.reabrir_contrato_pontual import executar as reabrir_contrato
        reabrir_contrato(*reopen.split("|", 1))

    review_ra = os.getenv("SIGEU_VERIFY_CONTRACT_READER_RA", "").strip()
    if review_ra:
        verificar_leitura_contrato(review_ra)

    from course_editorial_smoke import smoke_editorial
    smoke_editorial()
    print("[MIGRATE] Banco conferido. DDL fora das requisições HTTP.", flush=True)
    # Teste funcional real, somente leitura, no banco conectado ao deploy.
    # Testa a sessao administrativa e renderizacao completa sem expor alunos no log.
    with app.test_client() as client:
        with client.session_transaction() as sess:
            sess["mew_admin"] = True
        rotas = ["/mew/dashboard", "/mew/alunos", "/mew/disciplinas", "/mew/disciplinas-plano", "/planos-de-ensino"]
        if initial:
            for aluno_id in initial["student_ids"]:
                rotas.extend([
                    "/mew/editar-aluno/%d" % aluno_id,
                    "/mew/aluno/%d/disciplinas" % aluno_id,
                ])
        for rota in rotas:
            result = client.get(rota, follow_redirects=False)
            if result.status_code != 200:
                raise RuntimeError(
                    "SIGEU ADMIN SMOKE falhou em %s: HTTP %s" %
                    (rota, result.status_code)
                )
            print("[SIGEU ADMIN SMOKE] %s status=200" % rota, flush=True)
        # Emissao de links de R2 em rotas privadas (nao baixa o PDF).
        from publish_academic_plans import SOURCES
        # get_db_connection já é importado no escopo global deste módulo.
        connection = get_db_connection()
        try:
            cursor = connection.cursor()
            for course, _, _ in SOURCES:
                cursor.execute("SELECT id FROM disciplinas WHERE nome=%s", (course,))
                ids = cursor.fetchall()
                if len(ids) != 1:
                    raise RuntimeError("Disciplina de plano nao univoca")
                url = "/disciplina/%s/plano-ensino" % ids[0]["id"]
                result = client.get(url, follow_redirects=False)
                if result.status_code != 302:
                    raise RuntimeError("Plano de ensino privado sem link R2")
                print("[SIGEU PLAN URL SMOKE] status=302", flush=True)
        finally:
            connection.close()

    reemissao = os.getenv("SIGEU_REEMISSAO_CONTRATO_JSON", "").strip()
    if reemissao:
        from scripts.reemitir_contrato import executar
        executar(reemissao)


if __name__ == "__main__":
    main()
