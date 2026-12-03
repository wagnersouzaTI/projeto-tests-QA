"""Fluxo 3 — Carrinho (CA03): CT05 e CT06."""
from pages.cart_page import CartPage
from pages.products_page import ProductsPage

PRODUTO_ID = 1  # na vitrine do site é o produto "Blue Top"


def test_ct05_quantidade_0_1_999(driver, base_url, record_property):
    """CT05 (VL): quantidades 0, 1 e 999 na página do produto."""
    produtos = ProductsPage(driver, base_url)
    carrinho = CartPage(driver, base_url)
    erros, observacoes = [], []

    for qtd in (0, 1, 999):
        produtos.abrir_detalhe(PRODUTO_ID)
        aceito = produtos.adicionar_com_quantidade(qtd)
        carrinho.abrir_carrinho()
        itens = carrinho.itens()
        observacoes.append(
            f"qtd {qtd}: {'aceita' if aceito else 'rejeitada/bloqueada'}; "
            f"carrinho={[(i.qtd, i.total) for i in itens]}")

        invalidos = [i for i in itens if i.qtd <= 0]
        if invalidos:
            erros.append(f"qtd {qtd}: carrinho ficou com item de quantidade inválida {[i.qtd for i in invalidos]}")
        if qtd == 1 and not aceito:
            erros.append("quantidade 1 (válida) foi rejeitada")
        if qtd in (1, 999) and aceito:
            item = next((i for i in itens if i.qtd == qtd), None)
            if item is None:
                erros.append(f"qtd {qtd}: aceita, mas o carrinho não mostra essa quantidade")
            elif item.total != item.preco * qtd:
                erros.append(f"qtd {qtd}: total {item.total} difere de preço×quantidade ({item.preco * qtd})")
        carrinho.esvaziar()

    record_property("observacoes", " | ".join(observacoes))
    assert not erros, "; ".join(erros)


def test_ct06_dois_produtos_no_carrinho(driver, base_url):
    """CT06: dois produtos -> itens, quantidades e subtotais corretos."""
    produtos = ProductsPage(driver, base_url).abrir_lista()
    produtos.adicionar_da_lista(1)
    produtos.continuar_comprando()
    produtos.adicionar_da_lista(2)
    produtos.ver_carrinho_no_modal()

    carrinho = CartPage(driver, base_url)
    carrinho.aguardar_pagina()
    itens = carrinho.itens()
    assert len(itens) == 2, f"Esperados 2 itens no carrinho, encontrados {len(itens)}"
    assert {i.produto_id for i in itens} == {1, 2}, "Os produtos do carrinho não são os adicionados"
    for item in itens:
        assert item.qtd == 1, f"'{item.nome}': quantidade {item.qtd}, esperado 1"
        assert item.total == item.preco * item.qtd, \
            f"'{item.nome}': subtotal {item.total} difere de preço×quantidade ({item.preco * item.qtd})"
