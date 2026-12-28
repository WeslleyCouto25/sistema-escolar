"""Emissão isolada de três planos curriculares propostos a pedido da administração. Sem atribuição docente, matrícula ou alteração de registros acadêmicos."""
import json

PLANOS_ANTERIORES = json.loads(r'''[
  [
    "PE-ANALISE-CRIMINAL-80H-20261216",
    {
      "nome": "Análise Criminal e Tecnologias",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum pré-requisito formal no catálogo.",
      "enquadramento_curricular": "Ciências sociais aplicadas, criminologia, segurança pública e tecnologias de informação.",
      "ementa": "Fundamentos da análise criminal e sua aplicação à segurança pública. Produção, qualidade e governança de dados; estatística descritiva e inferencial; análise espacial e temporal; sistemas de informação geográfica; visualização e indicadores; inteligência analítica; tecnologias digitais, automação e inteligência artificial. Limites de inferência, vieses, direitos fundamentais, proteção de dados e avaliação de políticas públicas.",
      "objetivo_geral": "Compreender e aplicar métodos analíticos e tecnologias de informação à interpretação responsável de fenômenos criminais e à avaliação de estratégias de prevenção.",
      "objetivos_especificos": "Distinguir tipos de análise criminal; avaliar qualidade das fontes; interpretar indicadores e padrões espaço-temporais; construir visualizações; examinar aplicações tecnológicas e suas limitações; comunicar evidências com responsabilidade.",
      "habilidades": "Tratamento de dados agregados; leitura crítica de indicadores; elaboração de mapas e relatórios; interpretação estatística; avaliação de vieses e riscos; comunicação técnica e proteção de dados.",
      "metodologia": "Videoaulas, leituras orientadas, atividades no AVA, análise de dados públicos agregados e conjuntos sintéticos, exercícios de estatística e geovisualização, estudos de caso e relatório analítico. Não serão usados dados pessoais identificáveis.",
      "avaliacao": "Quatro avaliações parciais (AV1 a AV4) e prova final (PF), em escala de 0 a 10. MP = (AV1 + AV2 + AV3 + AV4)/4; MF = (MP + PF)/2. Aprovação com MF igual ou superior a 7,0, conforme regimento aplicável. Critérios: domínio conceitual, fundamentação, análise crítica e ética.",
      "bibliografia_basica": "SANTOS, Rachel Boba. **Crime Analysis with Crime Mapping.**\nCHAINEY, Spencer; RATCLIFFE, Jerry. **GIS and Crime Mapping.**\nRATCLIFFE, Jerry H. **Intelligence-Led Policing.**\nCLARKE, Ronald V.; ECK, John E. **Crime Analysis for Problem Solvers in 60 Small Steps.**\nHARRIES, Keith. **Mapping Crime: Principle and Practice.**",
      "bibliografia_complementar": "WICKHAM, Hadley; GROLEMUND, Garrett. **R for Data Science.**\nMCKINNEY, Wes. **Python for Data Analysis.**\nPROVOST, Foster; FAWCETT, Tom. **Data Science for Business.**\nTUFTE, Edward R. **The Visual Display of Quantitative Information.**\nGIL, Antonio Carlos. **Métodos e técnicas de pesquisa social.**",
      "unidades": [
        {
          "titulo": "1. Fundamentos de análise criminal",
          "carga_horaria": 10,
          "topicos": [
            "Conceitos de crime, violência e segurança pública",
            "Análise estratégica, tática e administrativa",
            "Criminologia ambiental e prevenção",
            "Ciclo de produção de conhecimento",
            "Ética e direitos fundamentais"
          ]
        },
        {
          "titulo": "2. Fontes e qualidade dos dados",
          "carga_horaria": 10,
          "topicos": [
            "Registros administrativos e pesquisas de vitimização",
            "Subnotificação e representatividade",
            "Estruturação, limpeza e integração",
            "Dicionários, metadados e rastreabilidade",
            "Anonimização e segurança da informação"
          ]
        },
        {
          "titulo": "3. Estatística aplicada",
          "carga_horaria": 10,
          "topicos": [
            "Frequências, taxas e proporções",
            "Medidas de tendência e dispersão",
            "Amostragem e intervalos de confiança",
            "Correlação e limites de causalidade",
            "Comparações e incerteza"
          ]
        },
        {
          "titulo": "4. Análise espacial",
          "carga_horaria": 10,
          "topicos": [
            "Fundamentos de georreferenciamento",
            "SIG e dados territoriais agregados",
            "Mapas temáticos e densidades",
            "Autocorrelação espacial e escala",
            "Limitações ecológicas e vieses territoriais"
          ]
        },
        {
          "titulo": "5. Análise temporal e padrões",
          "carga_horaria": 10,
          "topicos": [
            "Séries temporais e tendências",
            "Sazonalidade e variações",
            "Comparabilidade de indicadores",
            "Detecção e interpretação de anomalias",
            "Avaliação de hipóteses"
          ]
        },
        {
          "titulo": "6. Tecnologias e ciência de dados",
          "carga_horaria": 10,
          "topicos": [
            "Bancos de dados e consultas SQL",
            "Python e R para análise exploratória",
            "Visualização e painéis de indicadores",
            "Aprendizado de máquina: fundamentos",
            "Validação, explicabilidade e supervisão humana"
          ]
        },
        {
          "titulo": "7. Governança e responsabilidade",
          "carga_horaria": 10,
          "topicos": [
            "Proteção de dados e LGPD",
            "Auditoria e controle de acesso",
            "Discriminação algorítmica",
            "Transparência e proporcionalidade",
            "Limites legais da vigilância"
          ]
        },
        {
          "titulo": "8. Aplicação e avaliação",
          "carga_horaria": 10,
          "topicos": [
            "Formulação de questões analíticas",
            "Indicadores de processo e resultado",
            "Métodos de avaliação de políticas",
            "Comunicação e visualização de evidências",
            "Relatório aplicado a dados sintéticos"
          ]
        }
      ]
    }
  ],
  [
    "PE-EXECUCAO-PENAL-80H-20261216",
    {
      "nome": "Imersão Profissional: A Execução Penal e a Finalidade da Pena",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum pré-requisito formal no catálogo.",
      "enquadramento_curricular": "Ciências jurídicas, criminologia, políticas públicas e práticas profissionais.",
      "ementa": "Fundamentos da pena e da execução penal no ordenamento brasileiro. Teorias da punição, individualização, regimes, direitos e deveres, órgãos da execução, incidentes, fiscalização, assistência, alternativas penais e reintegração social. Estudo de casos simulados e práticas profissionais orientadas por direitos humanos e ética.",
      "objetivo_geral": "Analisar a execução penal e as finalidades da pena em perspectiva jurídica, criminológica e social, articulando teoria e prática profissional simulada.",
      "objetivos_especificos": "Compreender teorias da pena; interpretar a Lei de Execução Penal e princípios constitucionais; distinguir regimes e institutos; analisar direitos, assistências e mecanismos de controle; avaliar alternativas e reintegração.",
      "habilidades": "Leitura de normas e decisões; elaboração de pareceres acadêmicos; análise de casos fictícios; identificação de direitos e garantias; argumentação fundamentada; reflexão crítica e ética.",
      "metodologia": "Aulas no AVA, leitura de legislação em versão vigente, estudos de casos fictícios, análise de jurisprudência, elaboração de fluxos e relatório de imersão simulada. As atividades não constituem estágio externo nem prática jurídica privativa.",
      "avaliacao": "Quatro avaliações parciais (AV1 a AV4) e prova final (PF), em escala de 0 a 10. MP = (AV1 + AV2 + AV3 + AV4)/4; MF = (MP + PF)/2. Aprovação com MF igual ou superior a 7,0, conforme regimento aplicável. Critérios: domínio conceitual, fundamentação, análise crítica e ética.",
      "bibliografia_basica": "MARCÃO, Renato. **Curso de execução penal.**\nNUCCI, Guilherme de Souza. **Leis penais e processuais penais comentadas.**\nGRECO, Rogério. **Curso de direito penal.**\nBITENCOURT, Cezar Roberto. **Tratado de direito penal.**\nCARVALHO, Salo de. **Penas e medidas de segurança no direito penal brasileiro.**",
      "bibliografia_complementar": "FOUCAULT, Michel. **Vigiar e punir.**\nBARATTA, Alessandro. **Criminologia crítica e crítica do direito penal.**\nZAFFARONI, Eugenio Raúl; PIERANGELI, José Henrique. **Manual de direito penal brasileiro.**\nDAVIS, Angela. **Estarão as prisões obsoletas?**\nZEHR, Howard. **Trocando as lentes: um novo foco sobre o crime e a justiça.**",
      "unidades": [
        {
          "titulo": "1. Fundamentos da pena",
          "carga_horaria": 10,
          "topicos": [
            "Evolução histórica da punição",
            "Teorias retributivas e preventivas",
            "Teorias mistas e críticas",
            "Legalidade e culpabilidade",
            "Proporcionalidade e dignidade"
          ]
        },
        {
          "titulo": "2. Marco normativo da execução",
          "carga_horaria": 10,
          "topicos": [
            "Constituição e direitos fundamentais",
            "Lei de Execução Penal",
            "Individualização da pena",
            "Aplicação temporal das normas",
            "Tratados e padrões de direitos humanos"
          ]
        },
        {
          "titulo": "3. Órgãos e atores da execução",
          "carga_horaria": 10,
          "topicos": [
            "Juízo da execução penal",
            "Ministério Público e Defensoria",
            "Administração penitenciária",
            "Conselhos e patronatos",
            "Competências e controle institucional"
          ]
        },
        {
          "titulo": "4. Regimes e institutos",
          "carga_horaria": 10,
          "topicos": [
            "Regimes fechado, semiaberto e aberto",
            "Progressão e regressão",
            "Remição e detração",
            "Livramento condicional",
            "Saídas e requisitos legais"
          ]
        },
        {
          "titulo": "5. Direitos, deveres e disciplina",
          "carga_horaria": 10,
          "topicos": [
            "Assistência material e à saúde",
            "Assistência jurídica e educacional",
            "Trabalho e assistência social",
            "Deveres e faltas disciplinares",
            "Contraditório e controle judicial"
          ]
        },
        {
          "titulo": "6. Alternativas e reintegração",
          "carga_horaria": 10,
          "topicos": [
            "Penas restritivas de direitos",
            "Medidas de segurança e limites",
            "Alternativas ao encarceramento",
            "Justiça restaurativa e voluntariedade",
            "Apoio a egressos e redes sociais"
          ]
        },
        {
          "titulo": "7. Crítica e políticas públicas",
          "carga_horaria": 10,
          "topicos": [
            "Superlotação e condições de custódia",
            "Seletividade e desigualdades",
            "Prevenção de violência institucional",
            "Indicadores de reincidência",
            "Avaliação de programas de reintegração"
          ]
        },
        {
          "titulo": "8. Imersão profissional simulada",
          "carga_horaria": 10,
          "topicos": [
            "Análise de processo fictício",
            "Fluxo de execução e incidentes",
            "Estudo de decisões judiciais",
            "Relatório técnico fundamentado",
            "Ética e limites da atuação profissional"
          ]
        }
      ]
    }
  ],
  [
    "PE-VITIMOLOGIA-80H-20261216",
    {
      "nome": "Vitimologia",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum pré-requisito formal no catálogo.",
      "enquadramento_curricular": "Criminologia, ciências humanas, direitos humanos, segurança pública e assistência às vítimas.",
      "ementa": "Fundamentos históricos e teóricos da vitimologia; vitimização primária, secundária e terciária; vitimização direta e indireta; pesquisas e subnotificação; impactos psicossociais; direitos e proteção das vítimas; vulnerabilidades, redes de atendimento, justiça restaurativa e políticas de prevenção. Ética e abordagem informada pelo trauma, sem culpabilização.",
      "objetivo_geral": "Compreender processos de vitimização e respostas institucionais e sociais, desenvolvendo análise crítica orientada à proteção integral, à dignidade e ao acesso à justiça.",
      "objetivos_especificos": "Reconhecer teorias e conceitos de vitimologia; interpretar pesquisas; identificar impactos e barreiras de acesso a direitos; analisar respostas institucionais; propor estratégias de prevenção e acolhimento.",
      "habilidades": "Leitura crítica de evidências; análise de casos fictícios; interpretação de indicadores; identificação de redes de proteção; comunicação respeitosa; sigilo, não discriminação e encaminhamento responsável.",
      "metodologia": "Videoaulas, leituras, fóruns no AVA, estudos de casos simulados, análise de pesquisas de vitimização e elaboração de mapas de redes de proteção. Atividades sem coleta de relatos pessoais nem atendimento clínico ou jurídico.",
      "avaliacao": "Quatro avaliações parciais (AV1 a AV4) e prova final (PF), em escala de 0 a 10. MP = (AV1 + AV2 + AV3 + AV4)/4; MF = (MP + PF)/2. Aprovação com MF igual ou superior a 7,0, conforme regimento aplicável. Critérios: domínio conceitual, fundamentação, análise crítica e ética.",
      "bibliografia_basica": "KARMEN, Andrew. **Crime Victims: An Introduction to Victimology.**\nDOERNER, William G.; LAB, Steven P. **Victimology.**\nFATTAH, Ezzat A. **Understanding Criminal Victimization.**\nWALKLATE, Sandra. **Imagining the Victim of Crime.**\nFISHER, Bonnie S.; LAB, Steven P. (org.). **Encyclopedia of Victimology and Crime Prevention.**",
      "bibliografia_complementar": "HERMAN, Judith Lewis. **Trauma and Recovery.**\nKIRCHENGAST, Tyrone. **The Victim in Criminal Law and Justice.**\nELIAS, Robert. **The Politics of Victimization: Victims, Victimology, and Human Rights.**\nJOHNSTONE, Gerry. **Restorative Justice: Ideas, Values, Debates.**\nDAVIS, Robert C.; LURIGIO, Arthur J.; HERMAN, Susan (org.). **Victims of Crime.**",
      "unidades": [
        {
          "titulo": "1. Fundamentos e história",
          "carga_horaria": 10,
          "topicos": [
            "Objeto de estudo e desenvolvimento histórico",
            "Vitimologia e criminologia",
            "Abordagens positivistas e críticas",
            "Direitos humanos e reconhecimento",
            "Crítica à culpabilização da vítima"
          ]
        },
        {
          "titulo": "2. Processos de vitimização",
          "carga_horaria": 10,
          "topicos": [
            "Vitimização primária, secundária e terciária",
            "Vítimas diretas e indiretas",
            "Vitimização repetida e revitimização",
            "Consequências individuais e coletivas",
            "Fatores sociais e contextuais"
          ]
        },
        {
          "titulo": "3. Pesquisa e mensuração",
          "carga_horaria": 10,
          "topicos": [
            "Pesquisas de vitimização",
            "Subnotificação e cifra oculta",
            "Métodos quantitativos e qualitativos",
            "Indicadores e comparabilidade",
            "Ética, consentimento e privacidade"
          ]
        },
        {
          "titulo": "4. Impactos psicossociais",
          "carga_horaria": 10,
          "topicos": [
            "Reações ao trauma e ao estresse",
            "Luto, medo e efeitos sociais",
            "Resiliência e redes de apoio",
            "Abordagem informada pelo trauma",
            "Limites profissionais e encaminhamento"
          ]
        },
        {
          "titulo": "5. Diversidade e vulnerabilidades",
          "carga_horaria": 10,
          "topicos": [
            "Violência doméstica e de gênero",
            "Crianças e adolescentes",
            "Pessoas idosas e com deficiência",
            "Discriminação e barreiras de acesso",
            "Vitimização em ambientes digitais"
          ]
        },
        {
          "titulo": "6. Direitos e respostas institucionais",
          "carga_horaria": 10,
          "topicos": [
            "Direito à informação e participação",
            "Acesso à justiça e proteção",
            "Prevenção da revitimização institucional",
            "Acolhimento e escuta respeitosa",
            "Sigilo e proteção de dados"
          ]
        },
        {
          "titulo": "7. Redes de atenção e prevenção",
          "carga_horaria": 10,
          "topicos": [
            "Serviços de saúde e assistência social",
            "Rede de proteção e encaminhamento",
            "Prevenção primária, secundária e terciária",
            "Reparação e justiça restaurativa",
            "Avaliação de programas de atendimento"
          ]
        },
        {
          "titulo": "8. Aplicações e análise crítica",
          "carga_horaria": 10,
          "topicos": [
            "Estudo de casos fictícios",
            "Mapeamento de redes de proteção",
            "Análise de políticas públicas",
            "Indicadores de qualidade do atendimento",
            "Relatório acadêmico e reflexão ética"
          ]
        }
      ]
    }
  ]
]''')

PLANOS = json.loads(r'''[
  [
    "PE-ANALISE-CRIMINAL-80H-20261216",
    {
      "nome": "Tecnologias Aplicadas à Análise Criminal",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum pré-requisito formal no catálogo.",
      "enquadramento_curricular": "Ciências sociais aplicadas, criminologia, segurança pública e tecnologias de informação.",
      "ementa": "Fundamentos da análise criminal e sua aplicação à segurança pública. Produção, qualidade e governança de dados; estatística descritiva e inferencial; análise espacial e temporal; sistemas de informação geográfica; visualização e indicadores; inteligência analítica; tecnologias digitais, automação e inteligência artificial. Limites de inferência, vieses, direitos fundamentais, proteção de dados e avaliação de políticas públicas.",
      "objetivo_geral": "Compreender e aplicar métodos analíticos e tecnologias de informação à interpretação responsável de fenômenos criminais e à avaliação de estratégias de prevenção.",
      "objetivos_especificos": "Distinguir tipos de análise criminal; avaliar qualidade das fontes; interpretar indicadores e padrões espaço-temporais; construir visualizações; examinar aplicações tecnológicas e suas limitações; comunicar evidências com responsabilidade.",
      "habilidades": "Tratamento de dados agregados; leitura crítica de indicadores; elaboração de mapas e relatórios; interpretação estatística; avaliação de vieses e riscos; comunicação técnica e proteção de dados.",
      "metodologia": "Videoaulas, leituras orientadas, atividades no AVA, análise de dados públicos agregados e conjuntos sintéticos, exercícios de estatística e geovisualização, estudos de caso e relatório analítico. Não serão usados dados pessoais identificáveis.",
      "avaliacao": "Avaliações parciais, atividades formativas e avaliação final integradora conforme o regimento acadêmico aplicável. Critérios: domínio conceitual, fundamentação, análise crítica, comunicação técnica e ética.",
      "bibliografia_basica": "SANTOS, Rachel Boba. **Crime Analysis with Crime Mapping.**\nCHAINEY, Spencer; RATCLIFFE, Jerry. **GIS and Crime Mapping.**\nRATCLIFFE, Jerry H. **Intelligence-Led Policing.**\nCLARKE, Ronald V.; ECK, John E. **Crime Analysis for Problem Solvers in 60 Small Steps.**\nHARRIES, Keith. **Mapping Crime: Principle and Practice.**",
      "bibliografia_complementar": "WICKHAM, Hadley; GROLEMUND, Garrett. **R for Data Science.**\nMCKINNEY, Wes. **Python for Data Analysis.**\nPROVOST, Foster; FAWCETT, Tom. **Data Science for Business.**\nTUFTE, Edward R. **The Visual Display of Quantitative Information.**\nGIL, Antonio Carlos. **Métodos e técnicas de pesquisa social.**",
      "unidades": [
        {
          "titulo": "1. Fundamentos de análise criminal",
          "carga_horaria": 8,
          "topicos": [
            "Conceitos de crime, violência e segurança pública",
            "Análise estratégica, tática e administrativa",
            "Criminologia ambiental e prevenção",
            "Ciclo de produção de conhecimento",
            "Ética e direitos fundamentais",
            "Relação entre indicadores e decisões de prevenção"
          ]
        },
        {
          "titulo": "2. Fontes e qualidade dos dados",
          "carga_horaria": 8,
          "topicos": [
            "Registros administrativos e pesquisas de vitimização",
            "Subnotificação e representatividade",
            "Estruturação, limpeza e integração",
            "Dicionários, metadados e rastreabilidade",
            "Anonimização e segurança da informação",
            "Verificação de consistência e documentação das fontes"
          ]
        },
        {
          "titulo": "3. Estatística aplicada",
          "carga_horaria": 8,
          "topicos": [
            "Frequências, taxas e proporções",
            "Medidas de tendência e dispersão",
            "Amostragem e intervalos de confiança",
            "Correlação e limites de causalidade",
            "Comparações e incerteza",
            "Interpretação de resultados com denominadores adequados"
          ]
        },
        {
          "titulo": "4. Análise espacial",
          "carga_horaria": 8,
          "topicos": [
            "Fundamentos de georreferenciamento",
            "SIG e dados territoriais agregados",
            "Mapas temáticos e densidades",
            "Autocorrelação espacial e escala",
            "Limitações ecológicas e vieses territoriais",
            "Comunicação cartográfica e interpretação de legendas"
          ]
        },
        {
          "titulo": "5. Análise temporal e padrões",
          "carga_horaria": 8,
          "topicos": [
            "Séries temporais e tendências",
            "Sazonalidade e variações",
            "Comparabilidade de indicadores",
            "Detecção e interpretação de anomalias",
            "Avaliação de hipóteses",
            "Validação de tendências e mudanças estruturais"
          ]
        },
        {
          "titulo": "6. Tecnologias e ciência de dados",
          "carga_horaria": 8,
          "topicos": [
            "Bancos de dados e consultas SQL",
            "Python e R para análise exploratória",
            "Visualização e painéis de indicadores",
            "Aprendizado de máquina: fundamentos",
            "Validação, explicabilidade e supervisão humana",
            "Integração de bases públicas e controle de qualidade"
          ]
        },
        {
          "titulo": "7. Governança e responsabilidade",
          "carga_horaria": 8,
          "topicos": [
            "Proteção de dados e LGPD",
            "Auditoria e controle de acesso",
            "Discriminação algorítmica",
            "Transparência e proporcionalidade",
            "Limites legais da vigilância",
            "Avaliação de impactos sobre grupos vulneráveis"
          ]
        },
        {
          "titulo": "8. Aplicação e avaliação",
          "carga_horaria": 8,
          "topicos": [
            "Formulação de questões analíticas",
            "Indicadores de processo e resultado",
            "Métodos de avaliação de políticas",
            "Comunicação e visualização de evidências",
            "Relatório aplicado a dados sintéticos",
            "Revisão de hipóteses e limites da conclusão"
          ]
        },
        {
          "titulo": "9. Inteligência analítica e fontes abertas",
          "carga_horaria": 8,
          "topicos": [
            "Diferenças entre informação e conhecimento",
            "Fontes públicas e critérios de confiabilidade",
            "Triangulação de dados e revisão por pares",
            "Análise de redes em dados agregados",
            "Ciclo de inteligência e controles institucionais",
            "Limites éticos da coleta e da divulgação"
          ]
        },
        {
          "titulo": "10. Planejamento e projeto integrador",
          "carga_horaria": 8,
          "topicos": [
            "Definição de problema e indicadores",
            "Construção de base de dados sintética",
            "Exploração estatística e espacial",
            "Documentação de procedimentos e resultados",
            "Avaliação crítica de vieses e incertezas",
            "Apresentação de relatório e recomendações preventivas"
          ]
        }
      ]
    }
  ],
  [
    "PE-EXECUCAO-PENAL-80H-20261216",
    {
      "nome": "Prática Profissional em Execução Penal e Finalidades da Pena",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum pré-requisito formal no catálogo.",
      "enquadramento_curricular": "Ciências jurídicas, criminologia, políticas públicas e práticas profissionais.",
      "ementa": "Fundamentos da pena e da execução penal no ordenamento brasileiro. Teorias da punição, individualização, regimes, direitos e deveres, órgãos da execução, incidentes, fiscalização, assistência, alternativas penais e reintegração social. Estudo de casos simulados e práticas profissionais orientadas por direitos humanos e ética.",
      "objetivo_geral": "Analisar a execução penal e as finalidades da pena em perspectiva jurídica, criminológica e social, articulando teoria e prática profissional simulada.",
      "objetivos_especificos": "Compreender teorias da pena; interpretar a Lei de Execução Penal e princípios constitucionais; distinguir regimes e institutos; analisar direitos, assistências e mecanismos de controle; avaliar alternativas e reintegração.",
      "habilidades": "Leitura de normas e decisões; elaboração de pareceres acadêmicos; análise de casos fictícios; identificação de direitos e garantias; argumentação fundamentada; reflexão crítica e ética.",
      "metodologia": "Aulas no AVA, leitura de legislação em versão vigente, estudos de casos fictícios, análise de jurisprudência, elaboração de fluxos e relatório de imersão simulada. As atividades não constituem estágio externo nem prática jurídica privativa.",
      "avaliacao": "Avaliações parciais, atividades formativas e avaliação final integradora conforme o regimento acadêmico aplicável. Critérios: domínio conceitual, fundamentação, análise crítica, comunicação técnica e ética.",
      "bibliografia_basica": "MARCÃO, Renato. **Curso de execução penal.**\nNUCCI, Guilherme de Souza. **Leis penais e processuais penais comentadas.**\nGRECO, Rogério. **Curso de direito penal.**\nBITENCOURT, Cezar Roberto. **Tratado de direito penal.**\nCARVALHO, Salo de. **Penas e medidas de segurança no direito penal brasileiro.**",
      "bibliografia_complementar": "FOUCAULT, Michel. **Vigiar e punir.**\nBARATTA, Alessandro. **Criminologia crítica e crítica do direito penal.**\nZAFFARONI, Eugenio Raúl; PIERANGELI, José Henrique. **Manual de direito penal brasileiro.**\nDAVIS, Angela. **Estarão as prisões obsoletas?**\nZEHR, Howard. **Trocando as lentes: um novo foco sobre o crime e a justiça.**",
      "unidades": [
        {
          "titulo": "1. Fundamentos da pena",
          "carga_horaria": 8,
          "topicos": [
            "Evolução histórica da punição",
            "Teorias retributivas e preventivas",
            "Teorias mistas e críticas",
            "Legalidade e culpabilidade",
            "Proporcionalidade e dignidade",
            "Relação entre pena, prevenção e reintegração social"
          ]
        },
        {
          "titulo": "2. Marco normativo da execução",
          "carga_horaria": 8,
          "topicos": [
            "Constituição e direitos fundamentais",
            "Lei de Execução Penal",
            "Individualização da pena",
            "Aplicação temporal das normas",
            "Tratados e padrões de direitos humanos",
            "Princípios do devido processo na execução"
          ]
        },
        {
          "titulo": "3. Órgãos e atores da execução",
          "carga_horaria": 8,
          "topicos": [
            "Juízo da execução penal",
            "Ministério Público e Defensoria",
            "Administração penitenciária",
            "Conselhos e patronatos",
            "Competências e controle institucional",
            "Cooperação institucional e controle de legalidade"
          ]
        },
        {
          "titulo": "4. Regimes e institutos",
          "carga_horaria": 8,
          "topicos": [
            "Regimes fechado, semiaberto e aberto",
            "Progressão e regressão",
            "Remição e detração",
            "Livramento condicional",
            "Saídas e requisitos legais",
            "Requisitos e limites dos benefícios legais"
          ]
        },
        {
          "titulo": "5. Direitos, deveres e disciplina",
          "carga_horaria": 8,
          "topicos": [
            "Assistência material e à saúde",
            "Assistência jurídica e educacional",
            "Trabalho e assistência social",
            "Deveres e faltas disciplinares",
            "Contraditório e controle judicial",
            "Prevenção de tratamentos desumanos e degradantes"
          ]
        },
        {
          "titulo": "6. Alternativas e reintegração",
          "carga_horaria": 8,
          "topicos": [
            "Penas restritivas de direitos",
            "Medidas de segurança e limites",
            "Alternativas ao encarceramento",
            "Justiça restaurativa e voluntariedade",
            "Apoio a egressos e redes sociais",
            "Políticas de acompanhamento e inclusão social"
          ]
        },
        {
          "titulo": "7. Crítica e políticas públicas",
          "carga_horaria": 8,
          "topicos": [
            "Superlotação e condições de custódia",
            "Seletividade e desigualdades",
            "Prevenção de violência institucional",
            "Indicadores de reincidência",
            "Avaliação de programas de reintegração",
            "Controle público e transparência de indicadores"
          ]
        },
        {
          "titulo": "8. Imersão profissional simulada",
          "carga_horaria": 8,
          "topicos": [
            "Análise de processo fictício",
            "Fluxo de execução e incidentes",
            "Estudo de decisões judiciais",
            "Relatório técnico fundamentado",
            "Ética e limites da atuação profissional",
            "Discussão fundamentada de alternativas no caso simulado"
          ]
        },
        {
          "titulo": "9. Execução penal e direitos humanos",
          "carga_horaria": 8,
          "topicos": [
            "Regras de Mandela e padrões internacionais",
            "Dignidade, igualdade e não discriminação",
            "Proteção de grupos em situação de vulnerabilidade",
            "Controle judicial das condições de custódia",
            "Acesso à defesa e mecanismos de denúncia",
            "Responsabilidade estatal e garantias processuais"
          ]
        },
        {
          "titulo": "10. Projeto integrador de prática profissional",
          "carga_horaria": 8,
          "topicos": [
            "Delimitação do problema jurídico em caso fictício",
            "Consulta a fontes normativas e jurisprudenciais",
            "Identificação de direitos, deveres e incidentes",
            "Análise das finalidades da pena no caso",
            "Propostas de encaminhamento e reintegração",
            "Relatório reflexivo e apresentação fundamentada"
          ]
        }
      ]
    }
  ],
  [
    "PE-VITIMOLOGIA-80H-20261216",
    {
      "nome": "Fundamentos e Estudos Aplicados de Vitimologia",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Nenhum pré-requisito formal no catálogo.",
      "enquadramento_curricular": "Criminologia, ciências humanas, direitos humanos, segurança pública e assistência às vítimas.",
      "ementa": "Fundamentos históricos e teóricos da vitimologia; vitimização primária, secundária e terciária; vitimização direta e indireta; pesquisas e subnotificação; impactos psicossociais; direitos e proteção das vítimas; vulnerabilidades, redes de atendimento, justiça restaurativa e políticas de prevenção. Ética e abordagem informada pelo trauma, sem culpabilização.",
      "objetivo_geral": "Compreender processos de vitimização e respostas institucionais e sociais, desenvolvendo análise crítica orientada à proteção integral, à dignidade e ao acesso à justiça.",
      "objetivos_especificos": "Reconhecer teorias e conceitos de vitimologia; interpretar pesquisas; identificar impactos e barreiras de acesso a direitos; analisar respostas institucionais; propor estratégias de prevenção e acolhimento.",
      "habilidades": "Leitura crítica de evidências; análise de casos fictícios; interpretação de indicadores; identificação de redes de proteção; comunicação respeitosa; sigilo, não discriminação e encaminhamento responsável.",
      "metodologia": "Videoaulas, leituras, fóruns no AVA, estudos de casos simulados, análise de pesquisas de vitimização e elaboração de mapas de redes de proteção. Atividades sem coleta de relatos pessoais nem atendimento clínico ou jurídico.",
      "avaliacao": "Avaliações parciais, atividades formativas e avaliação final integradora conforme o regimento acadêmico aplicável. Critérios: domínio conceitual, fundamentação, análise crítica, comunicação técnica e ética.",
      "bibliografia_basica": "KARMEN, Andrew. **Crime Victims: An Introduction to Victimology.**\nDOERNER, William G.; LAB, Steven P. **Victimology.**\nFATTAH, Ezzat A. **Understanding Criminal Victimization.**\nWALKLATE, Sandra. **Imagining the Victim of Crime.**\nFISHER, Bonnie S.; LAB, Steven P. (org.). **Encyclopedia of Victimology and Crime Prevention.**",
      "bibliografia_complementar": "HERMAN, Judith Lewis. **Trauma and Recovery.**\nKIRCHENGAST, Tyrone. **The Victim in Criminal Law and Justice.**\nELIAS, Robert. **The Politics of Victimization: Victims, Victimology, and Human Rights.**\nJOHNSTONE, Gerry. **Restorative Justice: Ideas, Values, Debates.**\nDAVIS, Robert C.; LURIGIO, Arthur J.; HERMAN, Susan (org.). **Victims of Crime.**",
      "unidades": [
        {
          "titulo": "1. Fundamentos e história",
          "carga_horaria": 8,
          "topicos": [
            "Objeto de estudo e desenvolvimento histórico",
            "Vitimologia e criminologia",
            "Abordagens positivistas e críticas",
            "Direitos humanos e reconhecimento",
            "Crítica à culpabilização da vítima",
            "Vitimologia contemporânea e abordagens interdisciplinares"
          ]
        },
        {
          "titulo": "2. Processos de vitimização",
          "carga_horaria": 8,
          "topicos": [
            "Vitimização primária, secundária e terciária",
            "Vítimas diretas e indiretas",
            "Vitimização repetida e revitimização",
            "Consequências individuais e coletivas",
            "Fatores sociais e contextuais",
            "Interações entre vulnerabilidade e contexto social"
          ]
        },
        {
          "titulo": "3. Pesquisa e mensuração",
          "carga_horaria": 8,
          "topicos": [
            "Pesquisas de vitimização",
            "Subnotificação e cifra oculta",
            "Métodos quantitativos e qualitativos",
            "Indicadores e comparabilidade",
            "Ética, consentimento e privacidade",
            "Interpretação crítica de dados oficiais e amostrais"
          ]
        },
        {
          "titulo": "4. Impactos psicossociais",
          "carga_horaria": 8,
          "topicos": [
            "Reações ao trauma e ao estresse",
            "Luto, medo e efeitos sociais",
            "Resiliência e redes de apoio",
            "Abordagem informada pelo trauma",
            "Limites profissionais e encaminhamento",
            "Autonomia da vítima e prevenção de danos adicionais"
          ]
        },
        {
          "titulo": "5. Diversidade e vulnerabilidades",
          "carga_horaria": 8,
          "topicos": [
            "Violência doméstica e de gênero",
            "Crianças e adolescentes",
            "Pessoas idosas e com deficiência",
            "Discriminação e barreiras de acesso",
            "Vitimização em ambientes digitais",
            "Interseccionalidade e desigualdades no acesso à proteção"
          ]
        },
        {
          "titulo": "6. Direitos e respostas institucionais",
          "carga_horaria": 8,
          "topicos": [
            "Direito à informação e participação",
            "Acesso à justiça e proteção",
            "Prevenção da revitimização institucional",
            "Acolhimento e escuta respeitosa",
            "Sigilo e proteção de dados",
            "Participação da vítima e limites da exposição pública"
          ]
        },
        {
          "titulo": "7. Redes de atenção e prevenção",
          "carga_horaria": 8,
          "topicos": [
            "Serviços de saúde e assistência social",
            "Rede de proteção e encaminhamento",
            "Prevenção primária, secundária e terciária",
            "Reparação e justiça restaurativa",
            "Avaliação de programas de atendimento",
            "Articulação intersetorial e continuidade do atendimento"
          ]
        },
        {
          "titulo": "8. Aplicações e análise crítica",
          "carga_horaria": 8,
          "topicos": [
            "Estudo de casos fictícios",
            "Mapeamento de redes de proteção",
            "Análise de políticas públicas",
            "Indicadores de qualidade do atendimento",
            "Relatório acadêmico e reflexão ética",
            "Avaliação crítica de barreiras e propostas de melhoria"
          ]
        },
        {
          "titulo": "9. Direitos humanos e políticas de proteção",
          "carga_horaria": 8,
          "topicos": [
            "Princípios internacionais de proteção das vítimas",
            "Direito à reparação e garantias de não repetição",
            "Políticas de assistência e acesso à informação",
            "Proteção de testemunhas e segurança das vítimas",
            "Responsabilidades e limites dos agentes públicos",
            "Monitoramento de direitos e qualidade institucional"
          ]
        },
        {
          "titulo": "10. Projeto integrador em vitimologia",
          "carga_horaria": 8,
          "topicos": [
            "Seleção de estudo de caso fictício",
            "Identificação de fatores e tipos de vitimização",
            "Mapeamento de serviços e barreiras de acesso",
            "Elaboração de proposta de prevenção e acolhimento",
            "Indicadores de avaliação e proteção de dados",
            "Apresentação de relatório crítico fundamentado"
          ]
        }
      ]
    }
  ],
  [
    "PE-CALCULO-DIFERENCIAL-INTEGRAL-I-80H-20261216",
    {
      "nome": "Cálculo Diferencial e Integral I",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Recomenda-se domínio de álgebra elementar, trigonometria e geometria analítica.",
      "enquadramento_curricular": "Ciências exatas, matemática superior e formação básica em engenharias e computação.",
      "ementa": "Funções reais de uma variável real. Limites, continuidade e suas propriedades. Derivadas, regras de diferenciação e interpretação geométrica. Teoremas de Rolle e do valor médio. Aplicações da derivada: taxas de variação, otimização, análise e esboço de gráficos. Primitivas e integrais indefinidas. Integral definida, somas de Riemann e teorema fundamental do cálculo. Métodos de integração por substituição, partes, técnicas trigonométricas e frações parciais simples. Aplicações da integral ao cálculo de áreas, volumes e grandezas acumuladas.",
      "objetivo_geral": "Desenvolver a capacidade de compreender, calcular e aplicar limites, derivadas e integrais de funções reais de uma variável, articulando fundamentos matemáticos, interpretação gráfica e resolução de problemas científicos e tecnológicos.",
      "objetivos_especificos": "Identificar propriedades de funções reais; calcular limites e analisar continuidade; determinar derivadas por definição e regras; aplicar derivadas em problemas de variação e otimização; calcular integrais definidas e indefinidas; interpretar o teorema fundamental do cálculo e aplicar integrais a áreas, volumes e modelos físicos.",
      "habilidades": "Raciocínio lógico e analítico; manipulação algébrica; interpretação de funções e gráficos; formulação de modelos matemáticos; aplicação de técnicas de diferenciação e integração; argumentação matemática; verificação e comunicação de resultados.",
      "metodologia": "Videoaulas, leituras orientadas, listas graduadas de exercícios, estudos dirigidos, resolução comentada de problemas, atividades no AVA e exploração gráfica com ferramentas computacionais. A aprendizagem articula conceitos, procedimentos algébricos, interpretação geométrica e aplicações contextualizadas.",
      "avaliacao": "Avaliações parciais, atividades formativas e avaliação final integradora conforme o regimento acadêmico aplicável. Critérios: correção matemática, desenvolvimento do raciocínio, interpretação dos resultados, clareza dos procedimentos e aplicação dos conceitos a problemas.",
      "bibliografia_basica": "STEWART, James. **Cálculo.** Vol. 1. Cengage Learning.\nTHOMAS, George B. et al. **Cálculo.** Vol. 1. Pearson.\nGUIDORIZZI, Hamilton Luiz. **Um curso de cálculo.** Vol. 1. LTC.\nLEITHOLD, Louis. **O cálculo com geometria analítica.** Vol. 1. Harbra.\nANTON, Howard; BIVENS, Irl; DAVIS, Stephen. **Cálculo.** Vol. 1. Bookman.",
      "bibliografia_complementar": "APOSTOL, Tom M. **Calculus.** Vol. 1. Wiley.\nSPIVAK, Michael. **Calculus.** Publish or Perish.\nCOURANT, Richard; JOHN, Fritz. **Introduction to Calculus and Analysis.** Vol. 1. Springer.\nAYRES, Frank; MENDELSON, Elliott. **Schaum's Outline of Calculus.** McGraw-Hill.\nLARSON, Ron; EDWARDS, Bruce H. **Calculus.** Cengage Learning.",
      "unidades": [
        {
          "titulo": "1. Funções reais e modelos matemáticos",
          "carga_horaria": 8,
          "topicos": [
            "Conjuntos numéricos e intervalos da reta real",
            "Domínio, contradomínio e imagem de funções reais",
            "Funções polinomiais, racionais e definidas por partes",
            "Funções exponenciais, logarítmicas e trigonométricas",
            "Composição de funções e determinação de inversas",
            "Transformações gráficas e modelagem de grandezas"
          ]
        },
        {
          "titulo": "2. Limites de funções reais",
          "carga_horaria": 8,
          "topicos": [
            "Noção intuitiva e definição formal de limite",
            "Limites laterais e critérios de existência",
            "Propriedades algébricas e teorema do confronto",
            "Indeterminações e técnicas de simplificação algébrica",
            "Limites trigonométricos fundamentais",
            "Limites infinitos, no infinito e assíntotas"
          ]
        },
        {
          "titulo": "3. Continuidade e teoremas fundamentais",
          "carga_horaria": 8,
          "topicos": [
            "Continuidade em um ponto e em intervalos",
            "Classificação de descontinuidades de funções reais",
            "Continuidade de somas, produtos e composições",
            "Teorema do valor intermediário e suas aplicações",
            "Teorema dos valores extremos em intervalos fechados",
            "Interpretação gráfica e resolução de problemas"
          ]
        },
        {
          "titulo": "4. Derivadas e interpretação geométrica",
          "carga_horaria": 8,
          "topicos": [
            "Taxas médias e instantâneas de variação",
            "Definição de derivada pelo limite incremental",
            "Reta tangente e reta normal ao gráfico de uma função",
            "Derivabilidade e relações com a continuidade",
            "Derivadas de funções elementares e regras algébricas",
            "Interpretação de velocidade, aceleração e crescimento"
          ]
        },
        {
          "titulo": "5. Técnicas de diferenciação",
          "carga_horaria": 8,
          "topicos": [
            "Regras do produto e do quociente de funções",
            "Regra da cadeia e derivação de funções compostas",
            "Derivação implícita de relações entre variáveis",
            "Derivação logarítmica e de funções inversas",
            "Derivadas de ordem superior e suas interpretações",
            "Diferenciais e aproximações lineares de funções"
          ]
        },
        {
          "titulo": "6. Aplicações da derivada",
          "carga_horaria": 8,
          "topicos": [
            "Teoremas de Rolle e do valor médio",
            "Crescimento, decrescimento e pontos críticos",
            "Concavidade e identificação de pontos de inflexão",
            "Testes da primeira e da segunda derivadas",
            "Problemas de otimização e taxas relacionadas",
            "Esboço de curvas e regra de L'Hôpital"
          ]
        },
        {
          "titulo": "7. Primitivas e integração indefinida",
          "carga_horaria": 8,
          "topicos": [
            "Antiderivadas e famílias de funções primitivas",
            "Constante de integração e condições iniciais",
            "Propriedades algébricas da integral indefinida",
            "Integração de funções polinomiais e racionais simples",
            "Integração de funções exponenciais e trigonométricas",
            "Substituição de variáveis e verificação por derivação"
          ]
        },
        {
          "titulo": "8. Integração definida e teorema fundamental",
          "carga_horaria": 8,
          "topicos": [
            "Somas de Riemann e aproximação de áreas",
            "Definição de integral definida e integrabilidade",
            "Propriedades da integral e aditividade em intervalos",
            "Teorema fundamental do cálculo: primeira parte",
            "Teorema fundamental do cálculo: segunda parte",
            "Funções de acumulação e interpretação geométrica"
          ]
        },
        {
          "titulo": "9. Métodos de integração",
          "carga_horaria": 8,
          "topicos": [
            "Integração por substituição em integrais definidas",
            "Integração por partes e escolha de fatores",
            "Integração de potências de funções trigonométricas",
            "Decomposição em frações parciais simples",
            "Estratégias de seleção de métodos de integração",
            "Conferência de resultados por derivação e estimativa"
          ]
        },
        {
          "titulo": "10. Aplicações da integral e síntese",
          "carga_horaria": 8,
          "topicos": [
            "Área entre curvas e interpretação de áreas com sinal",
            "Volumes de sólidos por discos e arruelas",
            "Volumes de revolução pelo método das cascas",
            "Valor médio de uma função em um intervalo",
            "Aplicações físicas: deslocamento, trabalho e acumulação",
            "Resolução de problemas integradores de cálculo"
          ]
        }
      ]
    }
  ],
  [
    "PE-CALCULO-DIFERENCIAL-INTEGRAL-II-80H-20261216",
    {
      "nome": "Cálculo Diferencial e Integral II",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Recomenda-se domínio dos conteúdos de Cálculo Diferencial e Integral I, incluindo limites, derivadas e integrais de funções de uma variável.",
      "enquadramento_curricular": "Ciências exatas, matemática superior e formação básica em engenharias, computação e áreas afins.",
      "ementa": "Técnicas avançadas de integração, integrais impróprias e aplicações geométricas e físicas. Curvas paramétricas e coordenadas polares. Sequências e séries numéricas, critérios de convergência, séries de potências e de Taylor. Funções reais de várias variáveis, limites, continuidade, derivadas parciais e diferenciação total. Gradiente, derivadas direcionais e otimização com e sem restrições. Integrais duplas e triplas, mudanças de coordenadas e aplicações. Introdução às equações diferenciais ordinárias de primeira ordem.",
      "objetivo_geral": "Aprofundar os fundamentos do cálculo diferencial e integral, desenvolvendo métodos de análise de séries, diferenciação e integração multivariável e resolução de problemas aplicados às ciências e engenharias.",
      "objetivos_especificos": "Aplicar técnicas avançadas de integração; determinar a convergência de sequências e séries; representar funções por séries de potências; analisar funções de várias variáveis; calcular derivadas parciais e resolver problemas de otimização; calcular integrais múltiplas e resolver equações diferenciais elementares.",
      "habilidades": "Raciocínio lógico e analítico; interpretação geométrica de funções e superfícies; demonstração e aplicação de critérios de convergência; modelagem matemática multivariável; cálculo de derivadas parciais e integrais múltiplas; escolha de sistemas de coordenadas; interpretação e verificação de resultados.",
      "metodologia": "Videoaulas, leituras orientadas, listas graduadas de exercícios, estudos dirigidos, resolução comentada de problemas, atividades no AVA e exploração de curvas e superfícies com ferramentas computacionais. As atividades articulam fundamentos teóricos, técnicas analíticas e aplicações científicas e tecnológicas.",
      "avaliacao": "Avaliações parciais, atividades formativas e avaliação final integradora conforme o regimento acadêmico aplicável. Critérios: correção matemática, desenvolvimento do raciocínio, interpretação de resultados, clareza dos procedimentos e aplicação dos conceitos a problemas.",
      "bibliografia_basica": "STEWART, James. **Cálculo.** Vols. 1 e 2. Cengage Learning.\nTHOMAS, George B. et al. **Cálculo.** Vols. 1 e 2. Pearson.\nGUIDORIZZI, Hamilton Luiz. **Um curso de cálculo.** Vols. 2 e 3. LTC.\nANTON, Howard; BIVENS, Irl; DAVIS, Stephen. **Cálculo.** Vol. 2. Bookman.\nLEITHOLD, Louis. **O cálculo com geometria analítica.** Vols. 1 e 2. Harbra.",
      "bibliografia_complementar": "APOSTOL, Tom M. **Calculus.** Vols. 1 e 2. Wiley.\nCOURANT, Richard; JOHN, Fritz. **Introduction to Calculus and Analysis.** Springer.\nLARSON, Ron; EDWARDS, Bruce H. **Calculus.** Cengage Learning.\nMARSDEN, Jerrold E.; TROMBA, Anthony J. **Vector Calculus.** W. H. Freeman.\nBOYCE, William E.; DIPRIMA, Richard C. **Elementary Differential Equations and Boundary Value Problems.** Wiley.",
      "unidades": [
        {
          "titulo": "1. Técnicas avançadas de integração",
          "carga_horaria": 8,
          "topicos": [
            "Revisão de integração por substituição e por partes",
            "Integrais de produtos e potências trigonométricas",
            "Substituições trigonométricas e identidades fundamentais",
            "Integração de funções racionais por frações parciais",
            "Integrais impróprias com intervalos ilimitados",
            "Convergência de integrais impróprias e comparação"
          ]
        },
        {
          "titulo": "2. Aplicações da integração e curvas",
          "carga_horaria": 8,
          "topicos": [
            "Comprimento de arco de curvas planas regulares",
            "Área de superfícies geradas por revolução",
            "Trabalho realizado por forças variáveis",
            "Momentos, centros de massa e centroides",
            "Curvas paramétricas e coordenadas polares",
            "Cálculo de áreas em coordenadas polares"
          ]
        },
        {
          "titulo": "3. Sequências e séries numéricas",
          "carga_horaria": 8,
          "topicos": [
            "Sequências reais e critérios de convergência",
            "Limites de sequências monótonas e limitadas",
            "Séries geométricas e séries telescópicas",
            "Testes da integral, comparação e comparação por limite",
            "Testes da razão e da raiz para séries numéricas",
            "Séries alternadas e convergência absoluta e condicional"
          ]
        },
        {
          "titulo": "4. Séries de potências e aproximação",
          "carga_horaria": 8,
          "topicos": [
            "Definição e operações com séries de potências",
            "Raio e intervalo de convergência de séries",
            "Representação de funções por séries de potências",
            "Polinômios e séries de Taylor e Maclaurin",
            "Estimativas de erro e resto na aproximação de Taylor",
            "Derivação e integração de séries de potências"
          ]
        },
        {
          "titulo": "5. Funções de várias variáveis",
          "carga_horaria": 8,
          "topicos": [
            "Geometria analítica no espaço tridimensional",
            "Funções reais de duas e três variáveis independentes",
            "Domínios, gráficos, curvas de nível e superfícies",
            "Limites e análise de continuidade multivariável",
            "Limites por caminhos e critérios de inexistência",
            "Interpretação geométrica e modelagem de superfícies"
          ]
        },
        {
          "titulo": "6. Derivadas parciais e diferenciação",
          "carga_horaria": 8,
          "topicos": [
            "Derivadas parciais de primeira ordem e interpretação",
            "Derivadas de ordem superior e teorema de Clairaut",
            "Diferenciabilidade e aproximação por planos tangentes",
            "Diferencial total e propagação de pequenas variações",
            "Regra da cadeia para funções de várias variáveis",
            "Derivação implícita e funções definidas por relações"
          ]
        },
        {
          "titulo": "7. Gradiente e otimização multivariável",
          "carga_horaria": 8,
          "topicos": [
            "Derivadas direcionais e vetor gradiente",
            "Direções de crescimento máximo e curvas de nível",
            "Pontos críticos de funções de duas variáveis",
            "Classificação de extremos por meio da matriz Hessiana",
            "Extremos absolutos em regiões fechadas e limitadas",
            "Otimização com restrições e multiplicadores de Lagrange"
          ]
        },
        {
          "titulo": "8. Integrais duplas e aplicações",
          "carga_horaria": 8,
          "topicos": [
            "Integrais duplas sobre regiões retangulares",
            "Integrais iteradas e aplicação do teorema de Fubini",
            "Integração em regiões planas de tipos I e II",
            "Mudança da ordem de integração em regiões planas",
            "Integrais duplas em coordenadas polares",
            "Cálculo de áreas, volumes e massas de lâminas"
          ]
        },
        {
          "titulo": "9. Integrais triplas e mudanças de variáveis",
          "carga_horaria": 8,
          "topicos": [
            "Integrais triplas em coordenadas cartesianas",
            "Coordenadas cilíndricas e seus elementos de volume",
            "Coordenadas esféricas e seus elementos de volume",
            "Mudança de variáveis e determinante jacobiano",
            "Cálculo de massa e centro de massa de sólidos",
            "Aplicações geométricas e físicas das integrais múltiplas"
          ]
        },
        {
          "titulo": "10. Introdução às equações diferenciais e síntese",
          "carga_horaria": 8,
          "topicos": [
            "Equações diferenciais ordinárias de primeira ordem",
            "Equações separáveis e problemas de valor inicial",
            "Equações lineares de primeira ordem e fator integrante",
            "Modelos de crescimento e decaimento exponencial",
            "Resolução integrada de problemas científicos e técnicos",
            "Verificação analítica e computacional de resultados"
          ]
        }
      ]
    }
  ],
  [
    "PE-ECONOMETRIA-II-80H-20261222",
    {
      "nome": "Econometria II",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Econometria I",
      "enquadramento_curricular": "Secretaria de Ciências Sociais e Aplicadas",
      "ementa": "Especificação, estimação e inferência em modelos econométricos aplicados a dados de corte transversal, painéis e séries temporais. Hipóteses dos mínimos quadrados ordinários, heterocedasticidade, dependência serial e inferência robusta. Endogeneidade, variáveis instrumentais, mínimos quadrados em dois estágios e identificação de sistemas de equações simultâneas. Máxima verossimilhança, escolha binária e respostas censuradas. Heterogeneidade individual, efeitos fixos e aleatórios, avaliação de políticas e painéis dinâmicos. Processos estocásticos, defasagens distribuídas, estacionariedade, raízes unitárias, previsão e volatilidade condicional. Vetores autorregressivos, cointegração e correção de erros. Aplicações com indicadores brasileiros de trabalho, preços e atividade econômica.",
      "objetivo_geral": "Construir e avaliar modelos econométricos para responder a questões econômicas, justificando a estratégia de identificação, a escolha do estimador e o alcance das conclusões em função da estrutura dos dados.",
      "objetivos_especificos": "1. Formular hipóteses testáveis e distinguir parâmetros causais de associações condicionais e previsões.\n2. Diagnosticar falhas de especificação e selecionar uma matriz de covariância compatível com os erros.\n3. Identificar equações estruturais e discutir a validade e a força dos instrumentos disponíveis.\n4. Estimar probabilidades, efeitos marginais e mudanças dentro de uma mesma unidade ao longo do tempo.\n5. Investigar persistência, sazonalidade e equilíbrio de longo prazo em séries econômicas.\n6. Comparar previsões fora da amostra e comunicar resultados com medidas de incerteza.",
      "habilidades": "Organizar bases do IBGE e do Banco Central do Brasil, documentar transformações e conferir unidades, periodicidade e cobertura. Implementar rotinas reproduzíveis em R ou Python. Ler tabelas de regressão e gráficos de resíduos, interpretar elasticidades e intervalos de confiança e avaliar a magnitude econômica dos efeitos estimados. Examinar a sensibilidade das conclusões à janela amostral, às covariáveis e às defasagens. Redigir nota técnica com pergunta, dados, método, resultados e limitações.",
      "metodologia": "Cada módulo combina 3 horas de estudo orientado, 3 de laboratório e 2 de exercícios aplicados. Em R ou Python, o estudante reproduz uma estimação, altera uma hipótese e compara os resultados. As práticas usam dados simulados para estudar vieses e séries públicas do IBGE e do Banco Central para investigar inflação, juros e atividade econômica.",
      "avaliacao": "Listas de exercícios, relatórios de laboratório e projeto final com base documentada, código executável e nota técnica. No projeto, o estudante justifica o estimador, compara duas especificações e relata a incerteza dos resultados. Critérios de correção incluem coerência das hipóteses, diagnóstico, interpretação econômica e reprodutibilidade.",
      "bibliografia_basica": "WOOLDRIDGE, Jeffrey M. **Introductory Econometrics: A Modern Approach**. 7. ed. Cengage, 2020.\nGUJARATI, Damodar N.; PORTER, Dawn C. **Basic Econometrics**. 5. ed. McGraw-Hill/Irwin, 2009.\nSTOCK, James H.; WATSON, Mark W. **Introduction to Econometrics**. 4. ed. Pearson, 2020.\nWOOLDRIDGE, Jeffrey M. **Econometric Analysis of Cross Section and Panel Data**. 2. ed. MIT Press, 2010.\nENDERS, Walter. **Applied Econometric Time Series**. 4. ed. Wiley, 2015.",
      "bibliografia_complementar": "ANGRIST, Joshua D.; PISCHKE, Jörn-Steffen. **Mostly Harmless Econometrics: An Empiricist’s Companion**. Princeton University Press, 2009.\nCAMERON, A. Colin; TRIVEDI, Pravin K. **Microeconometrics: Methods and Applications**. Cambridge University Press, 2005.\nBALTAGI, Badi H. **Econometric Analysis of Panel Data**. 6. ed. Springer, 2021.\nHAMILTON, James D. **Time Series Analysis**. Princeton University Press, 1994.\nLÜTKEPOHL, Helmut. **New Introduction to Multiple Time Series Analysis**. Springer, 2005.",
      "unidades": [
        {
          "titulo": "Módulo 1 — Especificação e inferência",
          "carga_horaria": 8,
          "topicos": [
            "Regressão múltipla e hipóteses do MQO",
            "Exogeneidade, consistência e eficiência",
            "Formas funcionais, interações e elasticidades",
            "Testes t, F e Wald para restrições lineares",
            "Variáveis omitidas e teste RESET de Ramsey",
            "Estimação de uma equação de salários"
          ]
        },
        {
          "titulo": "Módulo 2 — Diagnóstico dos erros",
          "carga_horaria": 8,
          "topicos": [
            "Resíduos, alavancagem e distância de Cook",
            "Heterocedasticidade e testes de White e Breusch-Pagan",
            "Autocorrelação e teste de Breusch-Godfrey",
            "Erros padrão robustos HC, HAC e por grupo",
            "Mínimos quadrados ponderados e generalizados",
            "Comparação de intervalos de confiança"
          ]
        },
        {
          "titulo": "Módulo 3 — Variáveis instrumentais",
          "carga_horaria": 8,
          "topicos": [
            "Simultaneidade e erros de mensuração",
            "Relevância, exogeneidade e restrição de exclusão",
            "Mínimos quadrados em dois estágios (MQ2E)",
            "Primeiro estágio e instrumentos fracos",
            "Testes de Durbin-Wu-Hausman e sobreidentificação",
            "Retorno da escolaridade por MQO e MQ2E"
          ]
        },
        {
          "titulo": "Módulo 4 — Equações simultâneas",
          "carga_horaria": 8,
          "topicos": [
            "Formas estrutural e reduzida de um sistema",
            "Variáveis endógenas, exógenas e predeterminadas",
            "Condições de ordem e de posto",
            "Identificação exata, insuficiente e excessiva",
            "Estimação por MQ2E e introdução ao GMM",
            "Identificação da demanda em equilíbrio de mercado"
          ]
        },
        {
          "titulo": "Módulo 5 — Escolha discreta e censura",
          "carga_horaria": 8,
          "topicos": [
            "Modelo de probabilidade linear e seus limites",
            "Máxima verossimilhança em Logit e Probit",
            "Razões de chances e efeitos marginais médios",
            "Previsão e calibração de probabilidades",
            "Censura, truncamento e modelo Tobit",
            "Probabilidade de participação no mercado de trabalho"
          ]
        },
        {
          "titulo": "Módulo 6 — Dados em painel",
          "carga_horaria": 8,
          "topicos": [
            "Painéis balanceados e não balanceados",
            "MQO agrupado e primeiras diferenças",
            "Efeitos fixos individuais e de tempo",
            "Efeitos aleatórios e teste de Hausman",
            "Dependência intragrupo e inferência agrupada",
            "Renda e escolaridade em um painel municipal"
          ]
        },
        {
          "titulo": "Módulo 7 — Políticas e dinâmica de painel",
          "carga_horaria": 8,
          "topicos": [
            "Contrafactual e efeito médio sobre os tratados",
            "Diferenças em diferenças e tendências paralelas",
            "Estudos de evento e antecipação do tratamento",
            "Variável dependente defasada e viés de Nickell",
            "GMM em diferenças e estimador de Arellano-Bond",
            "Testes AR(2), Hansen e excesso de instrumentos"
          ]
        },
        {
          "titulo": "Módulo 8 — Séries temporais econômicas",
          "carga_horaria": 8,
          "topicos": [
            "Processos estocásticos, ruído branco e passeio aleatório",
            "Estacionariedade fraca e autocovariância",
            "Tendência, sazonalidade e quebras estruturais",
            "Defasagens distribuídas e multiplicadores dinâmicos",
            "Raiz unitária, testes ADF e KPSS e regressão espúria",
            "Transformações do índice de preços em inflação"
          ]
        },
        {
          "titulo": "Módulo 9 — Previsão e volatilidade",
          "carga_horaria": 8,
          "topicos": [
            "Funções de autocorrelação simples e parcial",
            "Modelos AR, MA, ARMA, ARIMA e SARIMA",
            "Box-Jenkins, critérios AIC e BIC e teste de Ljung-Box",
            "Previsão com janela móvel e intervalos preditivos",
            "Erros MAE e RMSE frente à previsão ingênua",
            "Teste ARCH e variância condicional em GARCH"
          ]
        },
        {
          "titulo": "Módulo 10 — Sistemas multivariados",
          "carga_horaria": 8,
          "topicos": [
            "Seleção de defasagens e estabilidade de um VAR",
            "Precedência temporal e causalidade de Granger",
            "Identificação de choques e resposta ao impulso",
            "Decomposição da variância do erro de previsão",
            "Cointegração por Engle-Granger e Johansen",
            "VECM e ajuste de curto prazo entre preços e câmbio"
          ]
        }
      ]
    }
  ],
  [
    "PE-ECONOMETRIA-IV-80H-20261222",
    {
      "nome": "Econometria IV",
      "carga_horaria": 80,
      "valor": "799.90",
      "docente": "",
      "pre_requisitos": "Econometria II ou conhecimentos equivalentes de regressão e inferência estatística.",
      "enquadramento_curricular": "Secretaria de Ciências Sociais e Aplicadas",
      "ementa": "Econometria de séries temporais univariadas e multivariadas aplicada à análise de preços, juros, câmbio e atividade econômica. Equações em diferenças de primeira e segunda ordem, estabilidade e propagação de choques. Estacionariedade, decomposição de Wold, equações de Yule-Walker e modelos AR, MA, ARMA e ADL. Estimação, diagnóstico e previsão. Passeio aleatório, tendências, raízes unitárias, quebras estruturais e integração sazonal. Modelos ARIMA e SARIMA. Sistemas VAR em forma reduzida e estrutural, respostas a impulsos e decomposição da variância do erro de previsão. Cointegração, Teorema de Representação de Granger e modelos de correção de erros. Volatilidade condicional simétrica e assimétrica. Método generalizado dos momentos aplicado a séries econômicas. Laboratórios em EViews com dados brasileiros.",
      "objetivo_geral": "Construir, diagnosticar e comparar modelos de séries temporais para estimar relações econômicas, avaliar a persistência de choques e produzir previsões com medidas de incerteza.",
      "objetivos_especificos": "1. Resolver equações em diferenças e relacionar as raízes características à trajetória de uma variável após um choque.\n2. Derivar autocovariâncias, identificar processos ARMA e estimar multiplicadores em modelos ADL.\n3. Distinguir tendência determinística, raiz unitária e quebra estrutural antes de transformar uma série.\n4. Comparar previsões de um, três e seis meses em amostras reservadas, com a mesma informação em cada data de origem.\n5. Identificar choques em sistemas VAR e examinar como a ordenação das variáveis altera as respostas estimadas.\n6. Testar cointegração, estimar um VECM e interpretar a velocidade de retorno ao equilíbrio.\n7. Modelar a resposta da volatilidade a notícias positivas e negativas de mesma magnitude.\n8. Justificar instrumentos e condições de momento em uma aplicação de GMM à política monetária.",
      "habilidades": "Preparar séries do IBGE e do Banco Central no EViews, compatibilizar frequências e registrar datas de divulgação. Interpretar correlogramas, raízes, testes e bandas de confiança. Diferenciar precedência temporal de interpretação causal. Programar previsões recursivas e conferir resultados em R ou Python. Documentar decisões de modelagem, limitações e sensibilidade à amostra em nota técnica reproduzível.",
      "metodologia": "Cada módulo reúne 3h de teoria, 3h de laboratório em EViews e 2h de exercícios. O estudante simula processos conhecidos, estima modelos com dados brasileiros e registra como as conclusões mudam ao variar defasagens, amostra e hipóteses.",
      "avaliacao": "Listas de derivação e diagnóstico (25%), laboratórios com arquivos do EViews (35%) e projeto final (40%). O projeto exige dados, código, comparação de modelos e nota técnica que discuta incerteza e robustez.",
      "bibliografia_basica": "ENDERS, Walter. **Applied Econometric Time Series**. 4. ed. Wiley, 2015.\nHAMILTON, James D. **Time Series Analysis**. Princeton University Press, 1994.\nLÜTKEPOHL, Helmut. **New Introduction to Multiple Time Series Analysis**. Springer, 2005.\nMORETTIN, Pedro A. **Econometria financeira: um curso em séries temporais financeiras**. 3. ed. Blucher, 2017.\nHYNDMAN, Rob J.; ATHANASOPOULOS, George. **Forecasting: Principles and Practice**. 3. ed. OTexts, 2021.",
      "bibliografia_complementar": "BOX, George E. P. et al. **Time Series Analysis: Forecasting and Control**. 5. ed. Wiley, 2015.\nTSAY, Ruey S. **Analysis of Financial Time Series**. 3. ed. Wiley, 2010.\nKILIAN, Lutz; LÜTKEPOHL, Helmut. **Structural Vector Autoregressive Analysis**. Cambridge University Press, 2017.\nJOHANSEN, Søren. **Likelihood-Based Inference in Cointegrated Vector Autoregressive Models**. Oxford University Press, 1995.\nHAYASHI, Fumio. **Econometrics**. Princeton University Press, 2000.",
      "unidades": [
        {
          "titulo": "Módulo 1 — Equações em diferenças",
          "carga_horaria": 8,
          "topicos": [
            "Defasagens, operador L e diferenças sucessivas",
            "Equações de primeira ordem e condições iniciais",
            "Solução por iteração e trajetória de equilíbrio",
            "Equações de segunda ordem e polinômio característico",
            "Raízes reais, repetidas e complexas conjugadas",
            "Soluções homogêneas e particulares sob choques",
            "Estabilidade, convergência e ciclos amortecidos",
            "EViews: simular trajetórias de renda e consumo"
          ]
        },
        {
          "titulo": "Módulo 2 — Processos estacionários",
          "carga_horaria": 8,
          "topicos": [
            "Processos estocásticos e realizações amostrais",
            "Estacionariedade estrita e de segunda ordem",
            "Ergodicidade e estimação de momentos",
            "Ruído branco e inovações não correlacionadas",
            "Autocovariância e autocorrelação por defasagem",
            "Teorema de Wold e representação em médias móveis",
            "Causalidade, invertibilidade e raízes de AR e MA",
            "EViews: estimar e interpretar correlogramas"
          ]
        },
        {
          "titulo": "Módulo 3 — Modelos ARMA",
          "carga_horaria": 8,
          "topicos": [
            "Momentos dos processos AR(1), AR(2) e MA(1)",
            "Equações de Yule-Walker para processos AR(p)",
            "Autocorrelação parcial e identificação de ordens",
            "Modelos ARMA(p,q) e cancelamento de raízes",
            "Máxima verossimilhança exata e condicional",
            "Box-Jenkins e seleção por AIC, AICc e BIC",
            "Diagnóstico de resíduos pelo teste de Ljung-Box",
            "EViews: ajustar modelos rivais à inflação mensal"
          ]
        },
        {
          "titulo": "Módulo 4 — Regressão dinâmica e ADL",
          "carga_horaria": 8,
          "topicos": [
            "Defasagens distribuídas finitas e geométricas",
            "Modelos autorregressivos com defasagens ADL(p,q)",
            "Multiplicadores de impacto, intermediários e totais",
            "Efeito de longo prazo e intervalo pelo método delta",
            "Exogeneidade e consistência dos mínimos quadrados",
            "Autocorrelação residual e teste de Breusch-Godfrey",
            "Inferência robusta HAC e estabilidade por CUSUM",
            "EViews: medir o repasse do câmbio aos preços"
          ]
        },
        {
          "titulo": "Módulo 5 — Raízes unitárias e integração",
          "carga_horaria": 8,
          "topicos": [
            "Passeio aleatório com e sem deslocamento",
            "Tendências determinísticas e estocásticas",
            "Processos I(0), I(1) e regressões espúrias",
            "Testes DF e ADF com constante e tendência",
            "Phillips-Perron e KPSS sob hipóteses nulas distintas",
            "Quebra estrutural e teste de Zivot-Andrews",
            "Diferenciação regular, sazonal e sobrediferenciação",
            "EViews: avaliar a persistência do nível de preços"
          ]
        },
        {
          "titulo": "Módulo 6 — Previsão e avaliação",
          "carga_horaria": 8,
          "topicos": [
            "Modelos ARIMA e SARIMA para dados mensais",
            "Previsão ARMA recursiva para múltiplos horizontes",
            "Variância do erro e intervalos de previsão",
            "Transformações logarítmicas e viés na reversão",
            "Janelas móveis e expansivas sem dados futuros",
            "Referências ingênuas, MAE, RMSE e MASE",
            "Teste de Diebold-Mariano e perdas por horizonte",
            "EViews: prever a produção industrial fora da amostra"
          ]
        },
        {
          "titulo": "Módulo 7 — Sistemas VAR e SVAR",
          "carga_horaria": 8,
          "topicos": [
            "VAR em forma reduzida e estimação por equação",
            "Matriz companheira, raízes e estabilidade do VAR",
            "Ordem de defasagem e testes de diagnóstico conjunto",
            "Causalidade de Granger e restrições em bloco",
            "VAR estrutural e identificação de choques",
            "Cholesky, ordenação e restrições de longo prazo",
            "Respostas a impulsos com bandas por bootstrap",
            "EViews: decompor a variância do erro de previsão"
          ]
        },
        {
          "titulo": "Módulo 8 — Cointegração e VECM",
          "carga_horaria": 8,
          "topicos": [
            "Tendências comuns e relações de equilíbrio",
            "Engle-Granger e testes sobre os resíduos estimados",
            "Teorema de Representação de Granger",
            "Johansen e testes do traço e do máximo autovalor",
            "Posto de cointegração e termos determinísticos",
            "VECM, vetores de equilíbrio e velocidades de ajuste",
            "Exogeneidade fraca e restrições de longo prazo",
            "EViews: estimar o ajuste entre preços e câmbio"
          ]
        },
        {
          "titulo": "Módulo 9 — Volatilidade condicional",
          "carga_horaria": 8,
          "topicos": [
            "Retornos, caudas pesadas e grupos de volatilidade",
            "Teste LM de Engle para efeitos ARCH",
            "Modelos ARCH(q), GARCH(p,q) e forma ARMA dos quadrados",
            "Positividade, persistência e variância incondicional",
            "Quase máxima verossimilhança e erros t de Student",
            "Assimetria em modelos EGARCH e GJR-GARCH",
            "Resíduos padronizados e previsão de volatilidade",
            "EViews: comparar previsões pela perda QLIKE"
          ]
        },
        {
          "titulo": "Módulo 10 — GMM e aplicação integrada",
          "carga_horaria": 8,
          "topicos": [
            "Método generalizado dos momentos (MGM ou GMM)",
            "Ortogonalidade, identificação e escolha de instrumentos",
            "Estimação em duas etapas e ponderação ótima",
            "Matriz HAC para momentos com dependência serial",
            "Teste J de Hansen e limites com instrumentos fracos",
            "EViews: estimar uma regra de juros por GMM",
            "Comparar estimativas por período e por instrumentos",
            "Defender resultados e entregar rotinas reproduzíveis"
          ]
        }
      ]
    }
  ]
]''')

# Planos independentes de Direito, sem vínculo com os cadastros acadêmicos.
PLANOS_DIREITO = json.loads(r'''[
  [
    "PE-EXECUCAO-CIVIL-80H-20261228",
    {
      "nome": "Direito Processual Civil – Execução e Cumprimento de Sentença",
      "carga_horaria": 80,
      "docente": "",
      "pre_requisitos": "Sem pré-requisito formal. Recomenda-se familiaridade com a Constituição Federal.",
      "enquadramento_curricular": "Ciências Sociais Aplicadas • Direito • Direito Processual",
      "ementa": "Tutela executiva no Código de Processo Civil. Títulos judiciais e extrajudiciais. Liquidação, responsabilidade patrimonial e técnicas de satisfação do crédito. Cumprimento provisório e definitivo. Execução de obrigações pecuniárias e específicas. Alimentos e Fazenda Pública. Defesas, expropriação e encerramento da execução.",
      "objetivo_geral": "Planejar a satisfação de uma obrigação a partir do título, dos bens disponíveis e das garantias processuais das partes.",
      "objetivos_especificos": "Distinguir liquidação e cumprimento. Elaborar memória discriminada do débito. Justificar medidas de constrição e avaliar alternativas menos gravosas. Selecionar a defesa adequada e delimitar seu efeito sobre os atos executivos.",
      "habilidades": "Examinar a exigibilidade do título, conferir cálculos, identificar bens protegidos e redigir pedidos executivos e impugnações com suporte documental.",
      "metodologia": "Leitura orientada de normas e julgados, discussão de casos e oficina de cálculo e penhora em autos simulados. Cada módulo prevê 2h de estudo teórico, 2h de análise de casos e 4h de prática com revisão.",
      "avaliacao": "Exercícios dos módulos (30%), análise fundamentada de caso (30%) e requerimento de cumprimento com memória de cálculo (40%). Critérios de correção incluem precisão jurídica, coerência dos argumentos e clareza da redação.",
      "unidades": [
        {
          "titulo": "Fundamentos da tutela executiva",
          "topicos": [
            "Efetividade e contraditório",
            "Menor onerosidade",
            "Competência e legitimidade",
            "Cooperação processual",
            "Escolha da via executiva"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Títulos e patrimônio",
          "topicos": [
            "Certeza, liquidez e exigibilidade",
            "Títulos judiciais e extrajudiciais",
            "Responsabilidade de terceiros",
            "Fraude à execução",
            "Desconsideração da personalidade jurídica"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Liquidação de sentença",
          "topicos": [
            "Limites da coisa julgada",
            "Arbitramento",
            "Procedimento comum",
            "Cálculo aritmético",
            "Memória de atualização do débito"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Cumprimento de sentença",
          "topicos": [
            "Iniciativa do credor e intimação",
            "Pagamento voluntário",
            "Multa e honorários",
            "Cumprimento provisório e caução",
            "Levantamento de valores"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Execução por quantia certa",
          "topicos": [
            "Petição inicial e documentos",
            "Citação do executado",
            "Arresto executivo",
            "Parcelamento e seus limites",
            "Averbação premonitória"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Penhora e avaliação",
          "topicos": [
            "Pesquisa patrimonial",
            "Ordem de preferência",
            "Impenhorabilidades",
            "Bloqueio de ativos financeiros",
            "Substituição e avaliação do bem"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Defesas na execução",
          "topicos": [
            "Impugnação ao cumprimento",
            "Embargos à execução",
            "Excesso de execução",
            "Exceção de pré-executividade",
            "Embargos de terceiro"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Expropriação e pagamento",
          "topicos": [
            "Adjudicação",
            "Alienação por iniciativa particular",
            "Leilão eletrônico",
            "Concurso de credores",
            "Satisfação parcial do crédito"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Obrigações específicas e regimes especiais",
          "topicos": [
            "Entrega de coisa",
            "Fazer e não fazer",
            "Multa coercitiva",
            "Execução de alimentos",
            "Fazenda Pública, RPV e precatório"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Suspensão e encerramento",
          "topicos": [
            "Ausência de bens penhoráveis",
            "Prescrição intercorrente",
            "Acordo e suspensão",
            "Extinção por satisfação",
            "Revisão de autos executivos"
          ],
          "carga_horaria": 8
        }
      ],
      "bibliografia_basica": "ASSIS, Araken de. **Manual da execução**. Revista dos Tribunais.\nTHEODORO JÚNIOR, Humberto. **Curso de direito processual civil, v. III**. Forense.\nDIDIER JR., Fredie et al. **Curso de direito processual civil, v. 5, Execução**. JusPodivm.\nNEVES, Daniel Amorim Assumpção. **Manual de direito processual civil**. JusPodivm.\nBUENO, Cassio Scarpinella. **Manual de direito processual civil**. SaraivaJur.",
      "bibliografia_complementar": "CÂMARA, Alexandre Freitas. **O novo processo civil brasileiro**. Atlas.\nGONÇALVES, Marcus Vinicius Rios. **Direito processual civil esquematizado**. Saraiva.\nWAMBIER, Luiz Rodrigues e TALAMINI, Eduardo. **Curso avançado de processo civil, v. 3**. Revista dos Tribunais.\nMARINONI, Luiz Guilherme, ARENHART, Sérgio Cruz e MITIDIERO, Daniel. **Código de Processo Civil comentado**. Revista dos Tribunais.\nMEDINA, José Miguel Garcia. **Novo Código de Processo Civil comentado**. Revista dos Tribunais."
    }
  ],
  [
    "PE-PROCESSO-TRABALHO-80H-20261228",
    {
      "nome": "Direito Processual do Trabalho",
      "carga_horaria": 80,
      "docente": "",
      "pre_requisitos": "Sem pré-requisito formal. Recomenda-se familiaridade com a Constituição Federal.",
      "enquadramento_curricular": "Ciências Sociais Aplicadas • Direito • Direito Processual",
      "ementa": "Organização da Justiça do Trabalho. Jurisdição, competência e sujeitos do processo. Dissídios individuais e coletivos. Procedimentos, audiências, conciliação e prova. Sentença, sistema recursal, liquidação e execução trabalhista. Aplicação das normas da CLT e integração com o processo civil.",
      "objetivo_geral": "Conduzir a análise de um conflito trabalhista desde a definição da competência até a satisfação do crédito reconhecido em juízo.",
      "objetivos_especificos": "Relacionar fatos, pedidos e provas. Comparar os ritos trabalhistas. Preparar audiência e formular proposta de acordo. Examinar pressupostos recursais e conferir a liquidação de parcelas deferidas.",
      "habilidades": "Organizar documentos de jornada e remuneração, construir roteiro de perguntas, confrontar depoimentos e impugnar cálculos à luz do título judicial.",
      "metodologia": "Leitura orientada de normas e julgados, discussão de casos e simulação de audiência sobre horas extras com cartões de ponto e recibos. Cada módulo prevê 2h de estudo teórico, 2h de análise de casos e 4h de prática com revisão.",
      "avaliacao": "Exercícios dos módulos (30%), análise fundamentada de caso (30%) e dossiê de audiência com cálculo das parcelas deferidas (40%). Critérios de correção incluem precisão jurídica, coerência dos argumentos e clareza da redação.",
      "unidades": [
        {
          "titulo": "Justiça do Trabalho",
          "topicos": [
            "Órgãos e funções",
            "Princípios processuais",
            "Fontes e integração com o CPC",
            "Competência material",
            "Competência territorial"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Sujeitos e atos processuais",
          "topicos": [
            "Representação e assistência",
            "Jus postulandi e limites",
            "Preposto e procuradores",
            "Prazos e comunicações no PJe",
            "Gratuidade e honorários"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Reclamação e procedimentos",
          "topicos": [
            "Causa de pedir e pedidos",
            "Indicação dos valores",
            "Rito ordinário",
            "Ritos sumário e sumaríssimo",
            "Distribuição e notificação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Resposta e audiência",
          "topicos": [
            "Tentativas de conciliação",
            "Contestação e reconvenção",
            "Incompetência territorial",
            "Ausência das partes",
            "Revelia e confissão"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Instrução probatória",
          "topicos": [
            "Distribuição do ônus da prova",
            "Documentos de jornada",
            "Depoimento pessoal",
            "Testemunhas e contradita",
            "Perícia e quesitos"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Decisão e coisa julgada",
          "topicos": [
            "Razões finais",
            "Fundamentação da sentença",
            "Limites da condenação",
            "Custas e sucumbência",
            "Acordo homologado"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Recursos trabalhistas",
          "topicos": [
            "Admissibilidade e preparo",
            "Embargos de declaração",
            "Recurso ordinário",
            "Recurso de revista e transcendência",
            "Agravo de instrumento"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Tutelas e conflitos coletivos",
          "topicos": [
            "Tutela de urgência",
            "Substituição processual sindical",
            "Ação civil pública",
            "Dissídios coletivos",
            "Sentença normativa"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Liquidação trabalhista",
          "topicos": [
            "Leitura do dispositivo",
            "Bases de cálculo e reflexos",
            "Dedução de valores pagos",
            "Contribuições e tributos",
            "Impugnação dos cálculos"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Execução trabalhista",
          "topicos": [
            "Iniciativa e citação",
            "Garantia do juízo e penhora",
            "Embargos à execução",
            "Agravo de petição",
            "Expropriação e quitação"
          ],
          "carga_horaria": 8
        }
      ],
      "bibliografia_basica": "LEITE, Carlos Henrique Bezerra. **Curso de direito processual do trabalho**. SaraivaJur.\nSCHIAVI, Mauro. **Manual de direito processual do trabalho**. LTr.\nMARTINS, Sergio Pinto. **Direito processual do trabalho**. SaraivaJur.\nNASCIMENTO, Amauri Mascaro. **Curso de direito processual do trabalho**. Saraiva.\nTEIXEIRA FILHO, Manoel Antonio. **Curso de direito processual do trabalho**. LTr.",
      "bibliografia_complementar": "SCHIAVI, Mauro. **Provas no processo do trabalho**. LTr.\nTEIXEIRA FILHO, Manoel Antonio. **A prova no processo do trabalho**. LTr.\nTEIXEIRA FILHO, Manoel Antonio. **Sistema dos recursos trabalhistas**. LTr.\nCARRION, Valentin. **Comentários à Consolidação das Leis do Trabalho**. Saraiva.\nDELGADO, Mauricio Godinho. **Curso de direito do trabalho**. LTr."
    }
  ],
  [
    "PE-PENAL-RITOS-80H-20261228",
    {
      "nome": "Direito Processual Penal – Procedimentos e Recursos",
      "carga_horaria": 80,
      "docente": "",
      "pre_requisitos": "Sem pré-requisito formal. Recomenda-se familiaridade com a Constituição Federal.",
      "enquadramento_curricular": "Ciências Sociais Aplicadas • Direito • Direito Processual",
      "ementa": "Critérios de escolha do procedimento penal. Ritos comuns, Juizados Especiais Criminais, Tribunal do Júri e procedimentos especiais. Audiência de instrução, decisões e sentença. Teoria geral dos recursos, impugnações ordinárias e excepcionais e ações autônomas.",
      "objetivo_geral": "Reconstruir o percurso de uma causa penal e fundamentar a escolha do meio de impugnação adequado à decisão proferida.",
      "objetivos_especificos": "Comparar atos e prazos dos procedimentos. Ordenar a produção de prova oral. Distinguir decisões do júri. Delimitar o alcance da devolução da matéria ao tribunal e formular pedidos recursais compatíveis com a decisão.",
      "habilidades": "Elaborar fluxos de tramitação, interpretar decisões judiciais, selecionar precedentes e redigir razões e contrarrazões a partir dos autos.",
      "metodologia": "Leitura orientada de normas e julgados, discussão de casos e comparação de autos simulados dos ritos comum e do júri. Cada módulo prevê 2h de estudo teórico, 2h de análise de casos e 4h de prática com revisão.",
      "avaliacao": "Exercícios dos módulos (30%), análise fundamentada de caso (30%) e apelação com quadro de admissibilidade (40%). Critérios de correção incluem precisão jurídica, coerência dos argumentos e clareza da redação.",
      "unidades": [
        {
          "titulo": "Escolha do procedimento",
          "topicos": [
            "Competência e distribuição",
            "Pena cominada e rito aplicável",
            "Procedimentos comuns e especiais",
            "Conexão e continência",
            "Mapa de tramitação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Procedimento ordinário",
          "topicos": [
            "Exame inicial da acusação",
            "Citação e resposta",
            "Absolvição sumária",
            "Preparação da audiência",
            "Intimação das testemunhas"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Instrução e julgamento",
          "topicos": [
            "Declarações do ofendido",
            "Inquirição e esclarecimentos periciais",
            "Interrogatório",
            "Diligências e alegações finais",
            "Correlação entre acusação e sentença"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Ritos sumário e sumaríssimo",
          "topicos": [
            "Concentração dos atos",
            "Limites da prova testemunhal",
            "Termo circunstanciado",
            "Audiência preliminar",
            "Recursos nas turmas recursais"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Júri e formação da acusação",
          "topicos": [
            "Competência constitucional",
            "Instrução da primeira fase",
            "Pronúncia e impronúncia",
            "Desclassificação",
            "Absolvição sumária no júri"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Júri em plenário",
          "topicos": [
            "Preparação e desaforamento",
            "Seleção dos jurados",
            "Instrução e debates",
            "Formulação de quesitos",
            "Votação e sentença"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Procedimentos especiais",
          "topicos": [
            "Crimes funcionais",
            "Crimes contra a honra",
            "Lei de Drogas",
            "Violência doméstica e familiar",
            "Comparação das defesas preliminares"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Teoria geral dos recursos",
          "topicos": [
            "Taxatividade e fungibilidade",
            "Legitimidade e interesse",
            "Tempestividade",
            "Efeitos dos recursos",
            "Vedação à reforma prejudicial"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Recursos em espécie",
          "topicos": [
            "Recurso em sentido estrito",
            "Apelação no rito comum",
            "Apelação das decisões do júri",
            "Embargos de declaração",
            "Embargos infringentes e de nulidade"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Tribunais superiores e ações autônomas",
          "topicos": [
            "Recurso especial",
            "Recurso extraordinário",
            "Prequestionamento",
            "Habeas corpus",
            "Revisão criminal"
          ],
          "carga_horaria": 8
        }
      ],
      "bibliografia_basica": "GRINOVER, Ada Pellegrini, GOMES FILHO, Antonio Magalhães e FERNANDES, Antonio Scarance. **Recursos no processo penal**. Revista dos Tribunais.\nLOPES JR., Aury. **Direito processual penal**. SaraivaJur.\nLIMA, Renato Brasileiro de. **Manual de processo penal**. JusPodivm.\nBADARÓ, Gustavo Henrique. **Processo penal**. Thomson Reuters Brasil.\nNUCCI, Guilherme de Souza. **Código de Processo Penal comentado**. Forense.",
      "bibliografia_complementar": "PACELLI, Eugênio. **Curso de processo penal**. Atlas.\nGRINOVER, Ada Pellegrini, GOMES FILHO, Antonio Magalhães e FERNANDES, Antonio Scarance. **As nulidades no processo penal**. Revista dos Tribunais.\nBADARÓ, Gustavo Henrique. **Ônus da prova no processo penal**. Revista dos Tribunais.\nRANGEL, Paulo. **Direito processual penal**. Atlas.\nTÁVORA, Nestor e ALENCAR, Rosmar Rodrigues. **Curso de direito processual penal**. JusPodivm."
    }
  ],
  [
    "PE-ACAO-PENAL-80H-20261228",
    {
      "nome": "Ação Penal e Procedimentos + Nulidades e Recursos",
      "carga_horaria": 80,
      "docente": "",
      "pre_requisitos": "Sem pré-requisito formal. Recomenda-se familiaridade com a Constituição Federal.",
      "enquadramento_curricular": "Ciências Sociais Aplicadas • Direito • Direito Processual",
      "ementa": "Titularidade da ação penal, condições de exercício e justa causa. Representação, requisição, denúncia e queixa. Soluções consensuais e controle da acusação. Validade dos atos de citação, defesa, prova e julgamento. Prejuízo, preclusão, saneamento e extensão das nulidades. Estratégias de impugnação.",
      "objetivo_geral": "Avaliar a viabilidade da acusação e identificar, em autos simulados, o ato viciado, o prejuízo causado e a providência cabível.",
      "objetivos_especificos": "Verificar legitimidade e condições de procedibilidade. Revisar a descrição da imputação. Diferenciar irregularidade, ilicitude probatória e nulidade. Delimitar atos dependentes e fundamentar pedidos de renovação ou reforma.",
      "habilidades": "Montar cronologia de atos, analisar a justa causa, registrar objeções em audiência e construir uma tese de nulidade com referência concreta aos autos.",
      "metodologia": "Leitura orientada de normas e julgados, discussão de casos e oficina de revisão de denúncia e de reconstrução de audiência com falhas de intimação. Cada módulo prevê 2h de estudo teórico, 2h de análise de casos e 4h de prática com revisão.",
      "avaliacao": "Exercícios dos módulos (30%), análise fundamentada de caso (30%) e parecer sobre validade dos atos com pedido de reparação do vício (40%). Critérios de correção incluem precisão jurídica, coerência dos argumentos e clareza da redação.",
      "unidades": [
        {
          "titulo": "Bases da ação penal",
          "topicos": [
            "Sistema acusatório",
            "Direito de ação e defesa",
            "Legitimidade ativa e passiva",
            "Interesse de agir",
            "Justa causa e suporte probatório"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Ação penal pública",
          "topicos": [
            "Titularidade do Ministério Público",
            "Ação incondicionada",
            "Representação do ofendido",
            "Retratação e limites",
            "Requisição do Ministro da Justiça"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Ação penal privada",
          "topicos": [
            "Queixa e procuração especial",
            "Indivisibilidade",
            "Decadência e renúncia",
            "Perdão e perempção",
            "Ação subsidiária da pública"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Alternativas à persecução",
          "topicos": [
            "Arquivamento e revisão",
            "Acordo de não persecução penal",
            "Composição dos danos civis",
            "Transação penal",
            "Suspensão condicional do processo"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Controle da imputação",
          "topicos": [
            "Requisitos da denúncia e da queixa",
            "Individualização da conduta",
            "Inépcia e rejeição",
            "Recebimento e resposta",
            "Aditamento da acusação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Validade dos atos processuais",
          "topicos": [
            "Formas e garantias",
            "Mera irregularidade",
            "Nulidades absolutas e relativas",
            "Instrumentalidade das formas",
            "Demonstração de prejuízo"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Vícios de comunicação e defesa",
          "topicos": [
            "Citação inválida",
            "Intimação da defesa",
            "Ausência e deficiência de defesa",
            "Conflito entre corréus",
            "Registro de objeção em ata"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Prova e decisão",
          "topicos": [
            "Prova ilícita e derivada",
            "Cadeia de custódia",
            "Restrição à prova defensiva",
            "Fundamentação insuficiente",
            "Sentença fora dos limites da acusação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Arguição e saneamento",
          "topicos": [
            "Momento da alegação",
            "Preclusão e convalidação",
            "Dependência entre atos",
            "Renovação e retificação",
            "Extensão da invalidação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Impugnação do ato viciado",
          "topicos": [
            "Preliminar de apelação",
            "Recurso contra rejeição da denúncia",
            "Embargos por omissão",
            "Habeas corpus e constrangimento ilegal",
            "Pedidos principal e subsidiário"
          ],
          "carga_horaria": 8
        }
      ],
      "bibliografia_basica": "GRINOVER, Ada Pellegrini, GOMES FILHO, Antonio Magalhães e FERNANDES, Antonio Scarance. **As nulidades no processo penal**. Revista dos Tribunais.\nBADARÓ, Gustavo Henrique. **Ônus da prova no processo penal**. Revista dos Tribunais.\nPACELLI, Eugênio. **Curso de processo penal**. Atlas.\nLOPES JR., Aury. **Direito processual penal**. SaraivaJur.\nLIMA, Renato Brasileiro de. **Manual de processo penal**. JusPodivm.",
      "bibliografia_complementar": "BADARÓ, Gustavo Henrique. **Processo penal**. Thomson Reuters Brasil.\nNUCCI, Guilherme de Souza. **Código de Processo Penal comentado**. Forense.\nGRINOVER, Ada Pellegrini, GOMES FILHO, Antonio Magalhães e FERNANDES, Antonio Scarance. **Recursos no processo penal**. Revista dos Tribunais.\nRANGEL, Paulo. **Direito processual penal**. Atlas.\nTÁVORA, Nestor e ALENCAR, Rosmar Rodrigues. **Curso de direito processual penal**. JusPodivm."
    }
  ],
  [
    "PE-MULTIPORTAS-80H-20261228",
    {
      "nome": "Meios Alternativos de Solução de Conflitos e Deontologia Jurídica (Modelo Multiportas + Ética Profissional)",
      "carga_horaria": 80,
      "docente": "",
      "pre_requisitos": "Sem pré-requisito formal. Recomenda-se familiaridade com a Constituição Federal.",
      "enquadramento_curricular": "Ciências Sociais Aplicadas • Direito • Ética e resolução de conflitos",
      "ementa": "Acesso à justiça e escolha do método de tratamento de conflitos. Negociação, conciliação, mediação, arbitragem e práticas restaurativas. Política judiciária de solução consensual. Estatuto da Advocacia e Código de Ética e Disciplina da OAB. Sigilo, independência, honorários e responsabilidade profissional.",
      "objetivo_geral": "Recomendar um método de resolução adequado aos interesses e limites jurídicos das partes, com respeito aos deveres éticos de cada profissional.",
      "objetivos_especificos": "Mapear interesses e assimetrias. Distinguir as funções de advogado, mediador, conciliador e árbitro. Avaliar conflitos de interesses. Redigir cláusulas e termos de acordo com obrigações verificáveis.",
      "habilidades": "Conduzir escuta ativa, testar alternativas ao acordo, registrar consentimento informado, preservar informações confidenciais e justificar a recusa de atuação em caso de impedimento.",
      "metodologia": "Leitura orientada de normas e julgados, discussão de casos e simulação de negociação entre sócios com alternância de papéis e análise de dilemas éticos. Cada módulo prevê 2h de estudo teórico, 2h de análise de casos e 4h de prática com revisão.",
      "avaliacao": "Exercícios dos módulos (30%), análise fundamentada de caso (30%) e termo de acordo acompanhado de justificativa ética (40%). Critérios de correção incluem precisão jurídica, coerência dos argumentos e clareza da redação.",
      "unidades": [
        {
          "titulo": "Justiça multiportas",
          "topicos": [
            "Acesso à justiça",
            "Autocomposição e heterocomposição",
            "Resolução CNJ nº 125/2010",
            "CEJUSCs e atendimento inicial",
            "Critérios de escolha do método"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Diagnóstico do conflito",
          "topicos": [
            "Partes e terceiros afetados",
            "Posições e interesses",
            "Assimetrias de poder",
            "Riscos e limites do consenso",
            "Encaminhamento responsável"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Negociação por interesses",
          "topicos": [
            "Preparação e agenda",
            "Alternativa à falta de acordo",
            "Escuta ativa e reformulação",
            "Critérios objetivos",
            "Construção de opções"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Conciliação",
          "topicos": [
            "Papel do conciliador",
            "Audiência judicial",
            "Propostas sem constrangimento",
            "Autonomia das partes",
            "Formalização e homologação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Mediação",
          "topicos": [
            "Lei nº 13.140/2015",
            "Imparcialidade e autonomia",
            "Sessões conjuntas e privadas",
            "Confidencialidade e exceções",
            "Termo final de mediação"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Arbitragem",
          "topicos": [
            "Arbitrabilidade",
            "Cláusula e compromisso arbitral",
            "Escolha e revelação do árbitro",
            "Tutelas de urgência",
            "Sentença arbitral e controle judicial"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Outras práticas de resolução",
          "topicos": [
            "Círculos restaurativos",
            "Participação voluntária",
            "Resolução de disputas on-line",
            "Acessibilidade e inclusão",
            "Proteção de dados nas sessões"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Deontologia da advocacia",
          "topicos": [
            "Estatuto e Código de Ética",
            "Independência técnica",
            "Informação ao cliente",
            "Sigilo profissional",
            "Conflitos de interesses"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Exercício e responsabilidade profissional",
          "topicos": [
            "Contratação de honorários",
            "Prestação de contas",
            "Publicidade e captação de clientela",
            "Infrações e sanções",
            "Processo ético-disciplinar"
          ],
          "carga_horaria": 8
        },
        {
          "titulo": "Oficina de acordo",
          "topicos": [
            "Verificação dos poderes para transigir",
            "Objeto e limites do ajuste",
            "Prazos e critérios de cumprimento",
            "Consequências do inadimplemento",
            "Revisão ética da minuta"
          ],
          "carga_horaria": 8
        }
      ],
      "bibliografia_basica": "TARTUCE, Fernanda. **Mediação nos conflitos civis**. Método.\nSALLES, Carlos Alberto de, LORENCINI, Marco Antônio Garcia Lopes e SILVA, Paulo Eduardo Alves da (orgs.). **Negociação, mediação, conciliação e arbitragem**. Forense.\nCARMONA, Carlos Alberto. **Arbitragem e processo**. Atlas.\nNALINI, José Renato. **Ética geral e profissional**. Revista dos Tribunais.\nLÔBO, Paulo. **Comentários ao Estatuto da Advocacia e da OAB**. Saraiva.",
      "bibliografia_complementar": "FISHER, Roger, URY, William e PATTON, Bruce. **Como chegar ao sim**. Sextante.\nVASCONCELOS, Carlos Eduardo de. **Mediação de conflitos e práticas restaurativas**. Método.\nSCAVONE JUNIOR, Luiz Antonio. **Arbitragem, mediação, conciliação e negociação**. Forense.\nAZEVEDO, André Gomma de (org.). **Manual de mediação judicial**. Conselho Nacional de Justiça.\nMAMEDE, Gladston. **A advocacia e a Ordem dos Advogados do Brasil**. Atlas."
    }
  ]
]''')

def emitir():
    import app as servico
    from disciplina_plano import validar, publicar
    for codigo, dados in PLANOS + PLANOS_DIREITO:
        try:
            nome, carga, valor, docente, campos = validar(dados)
            conn = servico.get_db_connection()
            try:
                cur = conn.cursor()
                cur.execute("""INSERT INTO disciplina_plano(codigo,nome,carga_horaria,valor,docente,conteudo)
                    VALUES(%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(codigo) DO NOTHING""",
                    (codigo,nome,carga,valor,None,json.dumps(campos,ensure_ascii=False)))
                cur.execute("SELECT status,nome,carga_horaria,conteudo FROM disciplina_plano WHERE codigo=%s",(codigo,))
                row = cur.fetchone()
                if row["nome"] != nome or row["carga_horaria"] != carga or row["conteudo"] != campos:
                    if codigo not in dict(PLANOS_ANTERIORES):
                        raise ValueError("Código ocupado por conteúdo diferente.")
                    anterior = dict(PLANOS_ANTERIORES)[codigo]
                    nome_ant, carga_ant, _, _, campos_ant = validar(anterior)
                    if row["status"] != "rascunho" or row["nome"] != nome_ant or row["carga_horaria"] != carga_ant or row["conteudo"] != campos_ant:
                        raise ValueError("Código ocupado por conteúdo diferente.")
                    cur.execute("""UPDATE disciplina_plano SET nome=%s,carga_horaria=%s,conteudo=%s::jsonb
                        WHERE codigo=%s AND status='rascunho' AND disciplina_id IS NULL""",
                        (nome,carga,json.dumps(campos,ensure_ascii=False),codigo))
                    if cur.rowcount != 1:
                        raise ValueError("Rascunho não atualizado; nenhum registro vinculado foi alterado.")
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
            if row["status"] == "rascunho":
                publicar(servico,codigo)
            conn = servico.get_db_connection()
            try:
                cur=conn.cursor()
                cur.execute("SELECT status,hash_pdf,hash_conteudo,octet_length(documento_pdf) AS bytes FROM disciplina_plano WHERE codigo=%s",(codigo,))
                row=cur.fetchone()
                if row["status"]!="publicado" or not row["hash_pdf"] or not row["hash_conteudo"] or not row["bytes"]:
                    raise RuntimeError("Emissão não validada: "+codigo)
                print("[SIGEU CRIMINOLOGIA PLAN] codigo=%s status=publicado bytes=%s sha256=%s" % (codigo,row["bytes"],row["hash_pdf"]),flush=True)
            finally:
                conn.close()
        except Exception:
            servico.app.logger.exception("SIGEU: emissão não concluída para %s; nenhum plano existente foi substituído.", codigo)
