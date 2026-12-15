"""Emissão curricular isolada autorizada de dois planos de Psicologia.
Reutiliza o emissor de catálogo, sem efetivação, matrícula ou alteração de notas.
Conteúdo adaptado dos planos versionados em academic_plans/source_positiva.txt
e academic_plans/source_transito.txt. Bibliografia complementada para o modelo.
"""
import json

PLANOS = json.loads(r'''[
  [
    "PE-PSIPOS-80H-20261215",
    {
      "nome": "Fundamentos da Psicologia Positiva",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum",
      "enquadramento_curricular": "Ciências Humanas, Políticas e Aplicadas — fundamentos e aplicações da Psicologia",
      "ementa": "Antecedentes filosóficos da vida boa, eudaimonia e tradições humanistas. Psicologia Positiva como programa científico: Seligman, Csikszentmihalyi, Snyder e Lopez. Epistemologia, psicometria, validade e limites causais. Bem-estar hedônico e eudaimônico, satisfação com a vida, afetos e florescimento. Felicidade autêntica, PERMA, forças de caráter e classificação VIA. Emoções positivas, teoria ampliar-e-construir, gratidão, compaixão e autorregulação. Esperança, otimismo, autoeficácia e estilos explicativos. Flow, motivação e autodeterminação. Resiliência, enfrentamento, relações, sentido e crescimento pós-traumático. Intervenções educacionais, organizacionais, comunitárias e em saúde. Avaliação de evidências, ética, diferenças culturais, desigualdades e crítica à positividade compulsória.",
      "objetivo_geral": "Estudar criticamente as bases históricas, filosóficas, conceituais e empíricas da Psicologia Positiva, seus modelos de bem-estar e seus limites metodológicos e éticos.",
      "objetivos_especificos": "Reconstruir os antecedentes históricos do campo.\nDistinguir bem-estar hedônico, eudaimonia e florescimento.\nInterpretar PERMA, VIA, ampliar-e-construir, esperança, flow e autodeterminação.\nAnalisar emoções, forças de caráter, relações, resiliência e propósito.\nComparar instrumentos e evidências empíricas.\nDelimitar aplicações educativas e institucionais sem substituir cuidados clínicos.",
      "habilidades": "Distinguir teorias, construtos e indicadores; interpretar delineamentos, validade, efeitos e generalização; comparar modelos de bem-estar considerando fatores sociais e culturais; propor atividades educativas fundamentadas; respeitar privacidade, autonomia, diversidade e limites profissionais.",
      "metodologia": "Leitura orientada, videoaulas, fóruns e atividades no AVA. Estudos de caso, mapas teóricos, comparação de escalas publicadas e análise crítica de artigos. Exercícios educativos podem utilizar vinhetas fictícias, sem exposição de dados íntimos. Discussão transversal sobre ética, contexto cultural e limites das intervenções.",
      "avaliacao": "Avaliação formativa e cumulativa: fichamento crítico (15 pontos), portfólio de aplicação fundamentada (15), mapa conceitual comparativo (15), seminário de evidências e críticas (20) e avaliação final integradora (35). Total: 100 pontos. Aproveitamento inferior a 60 pontos: avaliação suplementar conforme regimento. Critérios: precisão conceitual, qualidade da análise, fundamentação e ética.",
      "bibliografia_basica": "SNYDER, C. R.; LOPEZ, S. J. **Psicologia positiva: uma abordagem científica e prática das qualidades humanas.** Artmed, 2009.\nBORGES, Evandro. **Psicologia positiva: uma mudança de perspectiva.** Clube de Autores, 2017.\nHUTZ, Claudio Simon (org.). **Avaliação em psicologia positiva.** Artmed, 2014.\nPETERSON, C.; SELIGMAN, M. E. P. **Character strengths and virtues: a handbook and classification.** Oxford University Press, 2004.\nSELIGMAN, M. E. P. **Flourish: a visionary new understanding of happiness and well-being.** Free Press, 2011.",
      "bibliografia_complementar": "CSIKSZENTMIHALYI, Mihaly. **Flow: the psychology of optimal experience.** Harper & Row, 1990.\nBANDURA, Albert. **Self-efficacy: the exercise of control.** W. H. Freeman, 1997.\nSEIBEL, B.; POLETTO, M.; KOLLER, S. H. (org.). **Psicologia positiva: teoria, pesquisa e intervenção.** Juruá, 2016.\nRYAN, R. M.; DECI, E. L. **Self-determination theory: basic psychological needs in motivation, development, and wellness.** Guilford Press, 2017.\nLAZARUS, R. S.; FOLKMAN, S. **Stress, appraisal, and coping.** Springer, 1984.",
      "unidades": [
        {
          "titulo": "1. Antecedentes filosóficos e história do campo",
          "carga_horaria": 8,
          "topicos": [
            "Aristóteles: eudaimonia, virtude e vida boa.",
            "Hedonismo, excelência, sentido e realização.",
            "William James e tradições do estudo da mente.",
            "Maslow e Rogers: psicologia humanista.",
            "Frankl: sentido e responsabilidade.",
            "Seligman e Csikszentmihalyi: consolidação científica."
          ]
        },
        {
          "titulo": "2. Conceitos, epistemologia e pesquisa científica",
          "carga_horaria": 8,
          "topicos": [
            "Ciência psicológica e distinção da autoajuda.",
            "Experiências, disposições e instituições.",
            "Construtos, hipóteses e delineamentos.",
            "Mensuração, validade, fidedignidade e vieses.",
            "Associação, causalidade, efeito e replicabilidade.",
            "Snyder, Lopez e pesquisa brasileira."
          ]
        },
        {
          "titulo": "3. Felicidade, bem-estar e florescimento",
          "carga_horaria": 8,
          "topicos": [
            "Diener: satisfação com a vida e afetos.",
            "Bem-estar hedônico e eudaimônico.",
            "Ryff: dimensões do bem-estar psicológico.",
            "Qualidade de vida e indicadores objetivos e subjetivos.",
            "Bem-estar relacional e social; desigualdade.",
            "Medidas, interpretação e limitações."
          ]
        },
        {
          "titulo": "4. Felicidade autêntica e modelo PERMA",
          "carga_horaria": 8,
          "topicos": [
            "Evolução da felicidade autêntica ao florescimento.",
            "P: emoções positivas; E: engajamento.",
            "R: relações; M: significado; A: realização.",
            "Satisfação com a vida e virtudes.",
            "Mensuração e validade discriminante.",
            "Crítica à universalização e fatores estruturais."
          ]
        },
        {
          "titulo": "5. Forças de caráter e classificação VIA",
          "carga_horaria": 8,
          "topicos": [
            "Peterson e Seligman: 24 forças e seis virtudes.",
            "Sabedoria: criatividade, curiosidade e julgamento.",
            "Coragem: perseverança, bravura e vitalidade.",
            "Humanidade e justiça: vínculos, equidade e liderança.",
            "Temperança: perdão, prudência e autorregulação.",
            "Transcendência: gratidão, esperança e espiritualidade.",
            "Uso equilibrado das forças e limites empíricos."
          ]
        },
        {
          "titulo": "6. Emoções positivas e regulação afetiva",
          "carga_horaria": 8,
          "topicos": [
            "Fredrickson: teoria ampliar-e-construir.",
            "Repertórios cognitivos e vínculos sociais.",
            "Alegria, interesse, serenidade e gratidão.",
            "Savoring e apreciação de experiências.",
            "Gross: reavaliação cognitiva e aceitação.",
            "Crítica à supressão emocional e à positividade coercitiva."
          ]
        },
        {
          "titulo": "7. Esperança, otimismo e autoeficácia",
          "carga_horaria": 8,
          "topicos": [
            "Snyder: metas, caminhos e agência.",
            "Otimismo disposicional e estilo explicativo.",
            "Desamparo aprendido e otimismo aprendido.",
            "Bandura: fontes da autoeficácia.",
            "Crenças, atribuições e expectativas realistas.",
            "Diferenças entre esperança, eficácia e resiliência."
          ]
        },
        {
          "titulo": "8. Flow, motivação e experiência ótima",
          "carga_horaria": 8,
          "topicos": [
            "Csikszentmihalyi: experiência ótima e atenção.",
            "Equilíbrio desafio-habilidade, metas e feedback.",
            "Concentração, imersão e percepção temporal.",
            "Deci e Ryan: autonomia, competência e vínculo.",
            "Motivação intrínseca e extrínseca.",
            "Aplicações na educação, no trabalho e no lazer."
          ]
        },
        {
          "titulo": "9. Resiliência, relações, sentido e adversidade",
          "carga_horaria": 8,
          "topicos": [
            "Bonanno: adaptação e trajetórias de resiliência.",
            "Lazarus e Folkman: estresse e coping.",
            "Apoio social, empatia e compaixão.",
            "Frankl: significado e projetos existenciais.",
            "Tedeschi e Calhoun: crescimento pós-traumático.",
            "Luto, desigualdade e sofrimento sem culpabilização."
          ]
        },
        {
          "titulo": "10. Intervenções, aplicações e avaliação crítica",
          "carga_horaria": 8,
          "topicos": [
            "Gratidão, forças de caráter e atos de bondade.",
            "Três coisas boas e melhor eu possível: limites.",
            "Educação, organizações, saúde e comunidades.",
            "Controle, seguimento, adesão e vieses de publicação.",
            "Escalas de bem-estar e interpretação responsável.",
            "Proposta educativa: ética, cultura e efetividade."
          ]
        }
      ]
    }
  ],
  [
    "PE-PSITRANS-80H-20261215",
    {
      "nome": "Psicologia e Cognição no Trânsito",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum",
      "enquadramento_curricular": "Ciências Humanas, Políticas e Aplicadas — Psicologia do Trânsito, mobilidade humana, educação e cidadania",
      "ementa": "História, objeto e métodos da Psicologia do Trânsito e de Tráfego. Trânsito como sistema sociotécnico, mobilidade humana, direitos e cidadania. Sensopercepção, atenção, vigilância, consciência situacional, memória, funções executivas, decisão e risco. Aprendizagem, motivação, atitudes, autorregulação e comportamento social. Emoções, estresse, agressividade, fadiga, sono, substâncias psicoativas e distração digital. Comportamento do condutor, fatores humanos, ergonomia, segurança viária e prevenção de sinistros. Vulnerabilidades e mobilidade inclusiva. Avaliação psicológica, psicometria, ética e limites profissionais. Educação, comunicação de riscos, políticas públicas e mobilidade sustentável. Código de Trânsito Brasileiro, Política Nacional de Mobilidade Urbana, Pnatrans e normas pertinentes do CFP e Contran.",
      "objetivo_geral": "Analisar os processos psicológicos e cognitivos dos participantes do trânsito, articulando fundamentos científicos, ética, educação, cidadania, segurança viária e políticas de mobilidade humana.",
      "objetivos_especificos": "Identificar história, teorias e campos de atuação da Psicologia do Trânsito.\nExplicar percepção, atenção, memória, emoção, motivação e decisão.\nComparar aprendizagem social, comportamento planejado, fatores humanos e autorregulação.\nInterpretar fundamentos e limites éticos da avaliação psicológica.\nAnalisar legislação, acessibilidade e prevenção de sinistros.\nProjetar intervenções educativas baseadas em evidências.",
      "habilidades": "Analisar fatores cognitivos, comportamentais, sociais e ambientais; interpretar situações-problema, dados viários e normas; identificar riscos, vieses e barreiras de acessibilidade; planejar intervenções com indicadores verificáveis; reconhecer limites da competência profissional e o caráter privativo de testes e laudos psicológicos.",
      "metodologia": "Leitura orientada, videoaulas, estudos de caso e fóruns no AVA. Análise de dados públicos de sinistros, sinalização e mapas de risco; simulações não diagnósticas de atenção e percepção. Projeto educativo com público-alvo, objetivos e indicadores. Preservação da segurança, privacidade e limites profissionais; sem aplicação de testes privativos.",
      "avaliacao": "Avaliação processual: estudo de caso cognitivo-comportamental (20 pontos), debate sobre legislação e cidadania (10), avaliação parcial aplicada (20), projeto educativo (30) e seminário integrador (20). Total: 100 pontos. Aproveitamento inferior a 60 pontos: avaliação suplementar conforme regimento. Critérios: fundamentação, interpretação normativa, análise de riscos e viabilidade preventiva.",
      "bibliografia_basica": "ROZESTRATEN, Reinier J. A. **Psicologia do trânsito: conceitos e processos básicos.** EPU/EDUSP, 1988.\nHOFFMANN, M. H.; CRUZ, R. M.; ALCHIERI, J. C. (org.). **Comportamento humano no trânsito.** Casa do Psicólogo, 2003.\nCONSELHO FEDERAL DE PSICOLOGIA. **Referências técnicas para atuação de psicólogas(os) em políticas públicas de mobilidade humana e trânsito.** CFP, 2018.\nREASON, James. **Human error.** Cambridge University Press, 1990.\nKAHNEMAN, Daniel. **Rápido e devagar: duas formas de pensar.** Objetiva, 2012.",
      "bibliografia_complementar": "BANDURA, Albert. **Social learning theory.** Prentice-Hall, 1977.\nAJZEN, Icek. **Attitudes, personality and behavior.** 2. ed. Open University Press, 2005.\nGIBSON, James J. **The ecological approach to visual perception.** Houghton Mifflin, 1979.\nSHINAR, David. **Traffic safety and human behavior.** 2. ed. Emerald, 2017.\nENDSLEY, M. R.; JONES, D. G. **Designing for situation awareness: an approach to user-centered design.** 2. ed. CRC Press, 2012.",
      "unidades": [
        {
          "titulo": "1. Fundamentos históricos e objeto do campo",
          "carga_horaria": 8,
          "topicos": [
            "Origem da Psicologia do Trânsito e Rozestraten.",
            "Trânsito como sistema regulamentado e comportamento humano.",
            "Psicologia de Tráfego, Social e Ambiental.",
            "Pessoa, veículo, via, ambiente e organização.",
            "Pesquisa, prevenção, perícia, educação e políticas públicas.",
            "Cidadania, convivência e direito à mobilidade."
          ]
        },
        {
          "titulo": "2. Sensopercepção, atenção e consciência situacional",
          "carga_horaria": 8,
          "topicos": [
            "Percepção visual e auditiva; campo visual e movimento.",
            "Atenção seletiva, alternada, dividida e sustentada.",
            "Vigilância, carga mental, reação e julgamento de distâncias.",
            "Gestalt, Gibson e affordances.",
            "Detecção de sinais e cegueira por desatenção.",
            "Endsley: percepção, compreensão e projeção."
          ]
        },
        {
          "titulo": "3. Memória, funções executivas e tomada de decisão",
          "carga_horaria": 8,
          "topicos": [
            "Memória de trabalho, automatização e aprendizagem de rotas.",
            "Inibição, flexibilidade cognitiva e planejamento.",
            "Heurísticas e vieses: ancoragem e excesso de confiança.",
            "Kahneman e Tversky: escolhas sob risco.",
            "Julgamento de velocidade e intenção versus comportamento.",
            "Distração digital e multitarefa."
          ]
        },
        {
          "titulo": "4. Aprendizagem, atitudes e mudança comportamental",
          "carga_horaria": 8,
          "topicos": [
            "Skinner: condicionamento operante e hábitos.",
            "Bandura: aprendizagem social e modelagem.",
            "Fishbein e Ajzen: ação racional e comportamento planejado.",
            "Crenças, normas subjetivas e controle percebido.",
            "Motivação, autorregulação e aprendizagem contínua.",
            "Feedback e educação para prevenção."
          ]
        },
        {
          "titulo": "5. Emoções, personalidade e condições psicofisiológicas",
          "carga_horaria": 8,
          "topicos": [
            "Ansiedade, raiva, impulsividade e regulação emocional.",
            "Estresse, pressão temporal e carga de trabalho.",
            "Busca de sensações e autocontrole.",
            "Fadiga, privação de sono e ritmos circadianos.",
            "Álcool, medicamentos e substâncias psicoativas.",
            "Empatia, convivência e conflitos."
          ]
        },
        {
          "titulo": "6. Mobilidade humana, diversidade e vulnerabilidades",
          "carga_horaria": 8,
          "topicos": [
            "Pedestres, ciclistas, motociclistas e motoristas profissionais.",
            "Desenvolvimento infantil, mediação adulta e educação.",
            "Envelhecimento e mudanças sensoriais e cognitivas.",
            "Deficiência, acessibilidade e desenho universal.",
            "Gênero, renda e desigualdades territoriais.",
            "Justiça espacial, direito à cidade e mobilidade ativa."
          ]
        },
        {
          "titulo": "7. Segurança viária e fatores humanos",
          "carga_horaria": 8,
          "topicos": [
            "Reason: erro, violação e sistemas de defesa.",
            "Michon: hierarquia da tarefa; Fuller: demanda-capacidade.",
            "Wilde: homeostase do risco e controvérsias.",
            "Ergonomia cognitiva e legibilidade da sinalização.",
            "Sistema Seguro, Visão Zero e responsabilidade compartilhada.",
            "Indicadores de sinistros e causalidade multifatorial."
          ]
        },
        {
          "titulo": "8. Avaliação psicológica, perícia e ética",
          "carga_horaria": 8,
          "topicos": [
            "Finalidades e limites da avaliação no trânsito.",
            "Entrevista, observação e integração de evidências.",
            "Psicometria, validade, precisão, normas e SATEPSI.",
            "CFP: Resoluções 01/2019, 06/2019, 31/2022 e 03/2022.",
            "CTB e requisitos de habilitação; normas Contran vigentes.",
            "Sigilo, direitos do avaliado e competência privativa."
          ]
        },
        {
          "titulo": "9. Educação, cidadania e cultura de segurança",
          "carga_horaria": 8,
          "topicos": [
            "Paulo Freire: educação crítica e convivência viária.",
            "Normas sociais, cooperação e comunicação não violenta.",
            "CTB: direitos, deveres e educação (arts. 72 a 79).",
            "Campanhas educativas e comunicação de riscos.",
            "Prevenção em escolas, trabalho e comunidades.",
            "Indicadores de processo, resultado e impacto."
          ]
        },
        {
          "titulo": "10. Legislação, políticas públicas e intervenção",
          "carga_horaria": 8,
          "topicos": [
            "Lei 9.503/1997: Código de Trânsito Brasileiro.",
            "Lei 12.587/2012: Política Nacional de Mobilidade Urbana.",
            "Lei 13.614/2018: Pnatrans e Resolução Contran 1.004/2023.",
            "Normas de formação de condutores e fiscalização de álcool.",
            "Observatórios, metas e avaliação de políticas públicas.",
            "Projeto educativo preventivo contextualizado."
          ]
        }
      ]
    }
  ]
]''')

def emitir():
    import app as servico
    from disciplina_plano import validar, publicar
    for codigo, dados in PLANOS:
        nome, carga, valor, docente, campos = validar(dados)
        conn = servico.get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute("""INSERT INTO disciplina_plano(codigo,nome,carga_horaria,valor,docente,conteudo)
                VALUES(%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(codigo) DO NOTHING""",
                (codigo,nome,carga,valor,docente or None,json.dumps(campos,ensure_ascii=False)))
            cur.execute("SELECT status,nome,carga_horaria,conteudo,disciplina_id FROM disciplina_plano WHERE codigo=%s",(codigo,))
            row=cur.fetchone()
            if row["nome"] != nome or row["carga_horaria"] != carga or row["conteudo"] != campos:
                raise ValueError("Código ocupado por conteúdo diferente.")
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
        if row["status"] == "rascunho":
            publicar(servico,codigo)
        conn=servico.get_db_connection()
        try:
            cur=conn.cursor()
            cur.execute("SELECT status,hash_pdf,hash_conteudo,octet_length(documento_pdf) AS bytes FROM disciplina_plano WHERE codigo=%s",(codigo,))
            row=cur.fetchone()
            if row["status"] != "publicado" or not row["hash_pdf"] or not row["hash_conteudo"] or not row["bytes"]:
                raise RuntimeError("Emissão não validada: "+codigo)
            # Substitui apenas versões antigas do catálogo não vinculadas, após validar a nova.
            cur.execute("""UPDATE disciplina_plano SET status='retirado'
                WHERE nome=%s AND codigo<>%s AND status='publicado' AND disciplina_id IS NULL""",(nome,codigo))
            conn.commit()
            print("[SIGEU PSICO PLAN] codigo=%s status=publicado bytes=%s sha256=%s" %
                  (codigo,row["bytes"],row["hash_pdf"]),flush=True)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
