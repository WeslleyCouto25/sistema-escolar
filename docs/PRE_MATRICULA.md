# Pré-matrícula SIGEU — implantação
- /pre-matricula: catálogo de nomenclaturas acadêmicas já cadastradas, com 60/80/120 h.
- /pre-matricula/enfermagem: quatro escolhas iniciais, 200h, Pix e cupom do MEW.
- /mew/pre-matriculas: pedidos, documentos privados, cupons, preparação de cobrança e confirmação.
- Migração aditiva, sem criar alunos durante pré-inscrição. O cupom inicial é aleatório e tem um uso.
- Valores em centavos no servidor. O pacote custa R$ 1.196 quando aplicado o cupom específico.
- A oferta é sujeita a validação. Nenhum material fictício é publicado. Para os quatro itens e variantes sem disciplina real, preparar conteúdo no MEW antes da cobrança.
- Antes de colocar em produção: testar migração em réplica, contagem real do catálogo, upload R2 privado, SMTP, fluxo com conta fictícia, conferência do Pix/cartão e acesso/contrato após matrícula; validar política de privacidade e retenção; configurar limites de upload e proteção contra abuso no proxy.
- O ambiente de produção existente não foi usado para testes de escrita. Não inserir CPF/documentos reais em repositório.
