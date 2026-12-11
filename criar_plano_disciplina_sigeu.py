"""CRIAR PLANO DE DISCIPLINA SIGEU — executar no ambiente Render do SIGEU.
Uso: python criar_plano_disciplina_sigeu.py caminho.json
Publicar via painel MEW após revisão; não gera disciplina acadêmica.
"""
import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path)
    parser.add_argument("--publicar-autorizado", action="store_true", help="Use somente após aprovação explícita da emissão institucional.")
    args = parser.parse_args()
    dados = json.loads(args.arquivo.read_text(encoding="utf-8"))
    import app as servico
    from disciplina_plano import criar, publicar
    codigo = criar(servico.get_db_connection, dados)
    if args.publicar_autorizado:
        publicar(servico, codigo)
    print(json.dumps({"codigo": codigo, "status": "publicado" if args.publicar_autorizado else "rascunho",
        "painel": "https://sigeueducacional.com.br/mew/disciplinas-plano",
        "url_apos_publicacao": f"https://sigeueducacional.com.br/planos-de-ensino/{codigo}"},
        ensure_ascii=False))

if __name__ == "__main__":
    main()
