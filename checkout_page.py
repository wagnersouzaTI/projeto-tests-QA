"""Fluxo 4: checkout (revisão de endereço e pedido). O pagamento NÃO é feito."""
from selenium.webdriver.common.by import By

from .base_page import BasePage, so_numeros
from .cart_page import ler_itens

CSS = By.CSS_SELECTOR


class CheckoutPage(BasePage):
    def aguardar_pagina(self):
        self.esperar_visivel(By.ID, "address_delivery")
        return self

    def texto_endereco_entrega(self) -> str:
        return self.texto(By.ID, "address_delivery")

    def itens(self) -> list:
        return ler_itens(self.driver, "#cart_info tbody tr[id^='product-']")

    def total_pedido(self) -> int:
        valores = self.driver.find_elements(CSS, "#cart_info .cart_total_price")
        return so_numeros(valores[-1].get_attribute("textContent")) if valores else 0

    def botao_confirmar_disponivel(self) -> bool:
        return self.existe(CSS, 'a[href="/payment"]')
