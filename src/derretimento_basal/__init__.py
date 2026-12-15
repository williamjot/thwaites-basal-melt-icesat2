"""Biblioteca do derretimento basal da língua da Thwaites com ICESat-2.

Organizada por assunto: geometria/ (domínio, linha de aterramento), espessura/ (máscara de gelo
coerente, espessura hidrostática, base de segmentos L4), forcantes/ (velocidade e divergência) e
derretimento/ (advecção de parcelas, ajuste por célula, origem). Os módulos copiados do irmão
(metodo_meng2025, caixa_aterramento, massa_firn_gia, massa_entrada_saida) ficam na raiz do pacote,
com o corpo intacto (hash AST em tests/hashes_ast_origem.csv).
"""
