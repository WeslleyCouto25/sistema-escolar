# Planos de ensino locais — padrão de trabalho

Painel autenticado: /mew/plano-local. Acesso também pelo botão Novo Plano (JSON / IA) em Meus Planos.

## Fluxo padrão (sem API)
1. Elaborar e revisar externamente o conteúdo curricular e as referências reais.
2. Fornecer um JSON integral com a estrutura abaixo. Não inventar dados de docentes, cargas, modalidades ou referências.
3. Colar/importar o JSON no painel, conferir dados acadêmicos e clicar em publicar. Ou salvar o JSON em planos_locais/ e executar `python gerar_plano_local.py planos_locais/NOME.json --publicar` quando todos os dados acadêmicos autorizados estiverem no próprio JSON.
4. Conferir documento e QR Code na listagem Meus Planos. O cadastro curricular não equivale a matrícula, conclusão ou aprovação de estudante.

## Contrato JSON
```json
{
  "disciplina": "Nome da disciplina",
  "dados_academicos": {
    "carga_horaria": 80,
    "docente_nome": "Nome real informado pela administração",
    "docente_titulo": "Titulação real informada pela administração",
    "modalidade": "EaD",
    "pre_requisitos": "Pré-requisitos aprovados"
  },
  "campos_plano": {
    "enquadramento_curricular": "Núcleo acadêmico",
    "ementa_expandida": "Ementa técnica completa",
    "objetivo_geral": "Objetivo geral",
    "objetivos_especificos": "Objetivos específicos numerados",
    "habilidades": "Competências e habilidades",
    "numero_unidades": 1,
    "conteudo_programatico_estruturado": [
      {"titulo": "UNIDADE 1 — Título", "topicos": ["Tópico técnico"]}
    ],
    "bibliografia_basica": "Referências reais separadas por quebra de linha",
    "bibliografia_complementar": "Referências reais separadas por quebra de linha"
  }
}
```
Os valores acima são exemplos de formato, não informações de uma disciplina real. Aceita 1–12 unidades; o número deve coincidir com a lista. Até 760 caracteres por unidade; não inserir HTML. Metodologia e avaliação são as constantes institucionais existentes, não campos livres. Até 8 unidades: 4 páginas. 9–12: 5 páginas. A emissão usa os dados reais do cadastro ou os informados pelo administrador; cadastros divergentes não são substituídos automaticamente. Uma disciplina com plano anterior diferente não é sobrescrita pelo gerador.

## Fluxo opcional de IA
No painel, preencher título, carga, núcleo, ementa base e número de unidades. Gerar rascunho por IA (usa API configurada e pode gerar cobrança). Revisar e corrigir JSON, inclusive referências, antes de publicar. A geração de rascunho não cadastra nem publica um plano.

## Futuras entregas
Priorizar JSON completo e comando de Shell em bloco único (heredoc), sem chamadas à API. Incluir somente dados acadêmicos efetivamente informados, permitindo completar campos faltantes no painel. Não registrar plano oficial sem aprovação/autorização administrativa.
