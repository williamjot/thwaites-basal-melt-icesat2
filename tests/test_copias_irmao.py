"""O código copiado do repositório irmão tem corpo idêntico ao da origem (hash AST).

`tests/hashes_ast_origem.csv` guarda, por função/classe/constante copiada, o hash AST da origem
(com a troca declarada de importação em `balanco`) e o da cópia no momento em que foi gerado por
`tests/gerar_hashes_origem.py`. Aqui se recalcula o hash da cópia atual: qualquer edição no corpo
de uma função copiada quebra o teste. Não precisa do irmão em disco.
"""
import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "tests"))

from gerar_hashes_origem import hashes_copia  # noqa: E402

LINHAS = list(csv.DictReader(open(REPO / "tests" / "hashes_ast_origem.csv", encoding="utf-8")))


def test_tabela_nao_vazia_e_com_todas_as_funcoes():
    nomes = {(l["modulo_copia"], l["nome"]) for l in LINHAS}
    for par in [("nucleo_lagrangiano.py", "ajuste_plano"), ("nucleo_lagrangiano.py", "div_plano"),
                ("nucleo_lagrangiano.py", "smb_e_firn"), ("nucleo_lagrangiano.py", "Velocidade"),
                ("caixa_aterramento.py", "balanco"), ("massa_firn_gia.py", "fac_nas_celulas"),
                ("massa_entrada_saida.py", "k_s1"), ("estatistica.py", "mqo_ar1"),
                ("estatistica.py", "taxa_janela_movel")]:
        assert par in nomes, par


def test_corpo_copiado_igual_ao_da_origem():
    atuais = {}
    for modulo in {l["modulo_copia"] for l in LINHAS}:
        atuais[modulo] = hashes_copia(modulo)
    for l in LINHAS:
        tipo, h = atuais[l["modulo_copia"]][l["nome"]]
        assert h == l["hash_copia"], f'{l["modulo_copia"]}:{l["nome"]} mudou depois da cópia'
        if l["igual"] == "sim":
            assert h == l["hash_origem"], f'{l["modulo_copia"]}:{l["nome"]} difere da origem'
        else:
            assert l["igual"].startswith("adaptacao:"), l


def test_unica_adaptacao_declarada():
    assert [l["nome"] for l in LINHAS if l["igual"] != "sim"] == ["SIS_K"]
