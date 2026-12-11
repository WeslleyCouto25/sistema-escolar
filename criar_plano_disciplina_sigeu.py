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
    args = parser.parse_args()
    dados = json.loads(args.arquivo.read_text(encoding="utf-8"))
    from app import get_db_connection
    from disciplina_plano import criar
    codigo = criar(get_db_connection, dados)
    print(json.dumps({"codigo": codigo, "status": "rascunho",
        "painel": "https://sigeueducacional.com.br/mew/disciplinas-plano",
        "url_apos_publicacao": f"https://sigeueducacional.com.br/planos-de-ensino/{codigo}"},
        ensure_ascii=False))

if __name__ == "__main__":
    main()
