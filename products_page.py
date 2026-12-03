"""Fluxo 2 (busca) e parte do fluxo 3 (adicionar ao carrinho)."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage

CSS = By.CSS_SELECTOR


class ProductsPage(BasePage):
    def abrir_lista(self):
        return self.abrir("/products")

    def abrir_detalhe(self, produto_id: int):
        return self.abrir(f"/product_details/{produto_id}")

    # ---------- busca ----------
    def buscar(self, termo: str):
        self.digitar(By.ID, "search_product", termo)
        self.clicar(By.ID, "submit_search")

    def titulo_resultados(self) -> str:
        return self.esperar_visivel(CSS, ".features_items h2.title").text.strip()

    def nomes_resultados(self) -> list:
        elementos = self.driver.find_elements(CSS, ".features_items .productinfo p")
        return [(e.get_attribute("textContent") or "").strip() for e in elementos]

    # ---------- carrinho (adicionar) ----------
    def adicionar_da_lista(self, produto_id: int):
        self.clicar(CSS, f'.productinfo a.add-to-cart[data-product-id="{produto_id}"]')
        self.esperar_visivel(By.ID, "cartModal")

    def continuar_comprando(self):
        self.clicar(CSS, "#cartModal .close-modal")
        WebDriverWait(self.driver, 10).until(EC.invisibility_of_element_located((By.ID, "cartModal")))

    def ver_carrinho_no_modal(self):
        self.clicar(CSS, '#cartModal a[href="/view_cart"]')

    def adicionar_com_quantidade(self, quantidade: int) -> bool:
        """Na página do produto: digita a quantidade e clica em adicionar.
        Retorna True se o site aceitou (apareceu o modal), False se rejeitou/bloqueou."""
        self.limpar_anuncios()
        campo = self.esperar_visivel(By.ID, "quantity")
        campo.clear()
        campo.send_keys(str(quantidade))
        self.clicar(CSS, "button.cart")
        try:
            WebDriverWait(self.driver, 4).until(
                EC.visibility_of_element_located((By.ID, "cartModal")))
            return True
        except TimeoutException:
            return False
