"""Fluxo 4 — Checkout (CA04): CT09. O pagamento NÃO é realizado."""
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.products_page import ProductsPage


def test_ct09_checkout_revisao_do_pedido(driver, base_url, conta):
    """CT09: do carrinho ao checkout, conferindo endereço e itens (sem pagar)."""
    produtos = ProductsPage(driver, base_url).abrir_lista()
    produtos.adicionar_da_lista(1)
    produtos.continuar_comprando()
    produtos.adicionar_da_lista(2)
    produtos.ver_carrinho_no_modal()

    carrinho = CartPage(driver, base_url)
    carrinho.aguardar_pagina()
    itens_carrinho = carrinho.itens()
    carrinho.proceder_checkout()

    checkout = CheckoutPage(driver, base_url).aguardar_pagina()
    assert "/checkout" in driver.current_url, f"Não chegou ao checkout (URL: {driver.current_url})"

    endereco = checkout.texto_endereco_entrega().lower()
    for rotulo, valor in (("nome", conta.primeiro_nome), ("sobrenome", conta.sobrenome),
                          ("endereço", conta.endereco), ("cidade", conta.cidade),
                          ("CEP", conta.cep), ("telefone", conta.telefone)):
        assert valor.lower() in endereco, f"Endereço de entrega não mostra {rotulo} '{valor}'"

    itens_checkout = checkout.itens()
    assert [(i.produto_id, i.qtd) for i in itens_checkout] == \
           [(i.produto_id, i.qtd) for i in itens_carrinho], "Itens do checkout diferem do carrinho"
    assert checkout.total_pedido() == sum(i.total for i in itens_checkout), \
        "Total do pedido difere da soma dos subtotais dos itens"
    assert checkout.botao_confirmar_disponivel(), "Botão de confirmar o pedido não está disponível"
    # Fim do teste: NÃO clicamos em 'Place Order' (sem pagamento).
