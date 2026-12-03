"""Fluxo 3: carrinho. Também fornece a leitura de linhas usada no checkout."""
from dataclasses import dataclass

from selenium.webdriver.common.by import By

from .base_page import BasePage, so_numeros

CSS = By.CSS_SELECTOR


@dataclass
class Item:
    produto_id: int
    nome: str
    preco: int
    qtd: int
    total: int


def ler_itens(driver, seletor_linhas: str) -> list:
    itens = []
    for linha in driver.find_elements(CSS, seletor_linhas):
        def txt(sel):
            return (linha.find_element(CSS, sel).get_attribute("textContent") or "").strip()
        itens.append(Item(
            produto_id=int(linha.get_attribute("id").split("-")[1]),
            nome=txt("td.cart_description h4 a"),
            preco=so_numeros(txt("td.cart_price p")),
            qtd=so_numeros(txt("td.cart_quantity button"), com_sinal=True),
            total=so_numeros(txt("td.cart_total p.cart_total_price")),
        ))
    return itens


class CartPage(BasePage):
    def abrir_carrinho(self):
        self.abrir("/view_cart")
        self.esperar_presente(CSS, "section#cart_items")
        return self

    def aguardar_pagina(self):
        self.esperar_presente(CSS, "section#cart_items")
        return self

    def itens(self) -> list:
        return ler_itens(self.driver, "#cart_info_table tbody tr[id^='product-']")

    def esvaziar(self):
        """Remove todos os itens (usado entre as quantidades do CT05)."""
        for _ in range(20):
            botoes = self.driver.find_elements(CSS, "a.cart_quantity_delete")
            if not botoes:
                return
            quantidade = len(botoes)
            self.clicar(CSS, "a.cart_quantity_delete")
            self.wait.until(
                lambda d: len(d.find_elements(CSS, "a.cart_quantity_delete")) < quantidade)

    def proceder_checkout(self):
        self.clicar(CSS, "a.check_out")
