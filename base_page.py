"""Base dos Page Objects: esperas explícitas, clique robusto e limpeza de anúncios."""
import re

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ESPERA = 15

# O site mostra anúncios que às vezes cobrem botões. Removemos esses elementos
# antes de clicar (isso afeta só o navegador do teste, nunca o site).
JS_LIMPAR_ANUNCIOS = """
document.querySelectorAll(
  'ins.adsbygoogle, iframe[id^="aswift"], iframe[id^="google_ads"], div[id^="aswift"],'
  + ' div[id^="google_ads"], .google-auto-placed, #ad_position_box, #google_vignette'
).forEach(e => e.remove());
if (document.body) { document.body.style.overflow = 'auto'; }
"""


def so_numeros(texto: str, com_sinal: bool = False) -> int:
    """'Rs. 500' -> 500.  Com com_sinal=True, '-1' -> -1 (útil para detectar quantidade negativa)."""
    padrao = r"[^\d-]" if com_sinal else r"\D"
    limpo = re.sub(padrao, "", texto or "")
    try:
        return int(limpo)
    except ValueError:
        return 0


class BasePage:
    def __init__(self, driver, base_url: str):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, ESPERA)

    # ---------- navegação ----------
    def abrir(self, caminho: str = "/"):
        self.driver.get(self.base_url + caminho)
        self.limpar_anuncios()
        return self

    def limpar_anuncios(self):
        try:
            self.driver.execute_script(JS_LIMPAR_ANUNCIOS)
        except Exception:
            pass  # sem página carregada ou alerta aberto: ignorar

    # ---------- esperas ----------
    def esperar_visivel(self, by, seletor, tempo: int = ESPERA):
        return WebDriverWait(self.driver, tempo).until(
            EC.visibility_of_element_located((by, seletor)))

    def esperar_presente(self, by, seletor, tempo: int = ESPERA):
        return WebDriverWait(self.driver, tempo).until(
            EC.presence_of_element_located((by, seletor)))

    def existe(self, by, seletor, tempo: int = 3) -> bool:
        """True se o elemento ficar visível dentro do tempo dado (não levanta erro)."""
        try:
            self.esperar_visivel(by, seletor, tempo)
            return True
        except TimeoutException:
            return False

    # ---------- ações ----------
    def clicar(self, by, seletor):
        """Rola até o elemento e clica; tenta de novo se um anúncio atrapalhar."""
        for _ in range(3):
            self.limpar_anuncios()
            try:
                el = self.esperar_presente(by, seletor)
                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                self.wait.until(EC.element_to_be_clickable((by, seletor))).click()
                return
            except (ElementClickInterceptedException, StaleElementReferenceException,
                    TimeoutException):
                continue
        # Último recurso: clique via JavaScript (levanta erro se o elemento não existir).
        el = self.driver.find_element(by, seletor)
        self.driver.execute_script("arguments[0].click();", el)

    def digitar(self, by, seletor, texto: str):
        campo = self.esperar_visivel(by, seletor)
        campo.clear()
        campo.send_keys(texto)

    def texto(self, by, seletor) -> str:
        el = self.esperar_presente(by, seletor)
        return (el.get_attribute("textContent") or "").strip()

    def aceitar_alerta(self, tempo: int = 5) -> str:
        alerta = WebDriverWait(self.driver, tempo).until(EC.alert_is_present())
        msg = alerta.text
        alerta.accept()
        return msg
