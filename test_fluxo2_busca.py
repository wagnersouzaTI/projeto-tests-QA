"""Fluxo 2 — Busca de produtos (CA02): CT04."""
from pages.products_page import ProductsPage

TERMO = "Blue Top"


def test_ct04_busca_de_produto(driver, base_url):
    """CT04 (PE): termo existente -> resultados relacionados ao termo."""
    produtos = ProductsPage(driver, base_url).abrir_lista()
    produtos.buscar(TERMO)
    titulo = produtos.titulo_resultados()
    assert "SEARCHED PRODUCTS" in titulo.upper(), f"Título da busca inesperado: '{titulo}'"
    nomes = produtos.nomes_resultados()
    assert nomes, f"A busca por '{TERMO}' não retornou nenhum produto"
    relacionados = [n for n in nomes if TERMO.lower() in n.lower()]
    assert relacionados, f"Nenhum resultado relacionado a '{TERMO}'. Resultados: {nomes}"
