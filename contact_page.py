"""Fluxo 5: formulário de contato."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage

CSS = By.CSS_SELECTOR


class ContactPage(BasePage):
    def abrir_contato(self):
        return self.abrir("/contact_us")

    def preencher(self, nome, email, assunto, mensagem):
        self.digitar(CSS, 'input[data-qa="name"]', nome)
        if email:
            self.digitar(CSS, 'input[data-qa="email"]', email)
        self.digitar(CSS, 'input[data-qa="subject"]', assunto)
        self.digitar(CSS, 'textarea[data-qa="message"]', mensagem)

    def enviar(self):
        self.clicar(CSS, 'input[data-qa="submit-button"]')

    def alerta_apareceu(self, tempo: int = 3):
        """Se o formulário foi enviado, o site abre um alerta de confirmação. Devolve o texto ou None."""
        try:
            alerta = WebDriverWait(self.driver, tempo).until(EC.alert_is_present())
            texto = alerta.text
            alerta.accept()
            return texto
        except TimeoutException:
            return None

    def mensagem_sucesso(self) -> str:
        return self.esperar_visivel(CSS, ".status.alert-success", tempo=8).text.strip()

    def email_invalido_no_navegador(self) -> bool:
        """True se o navegador marca o campo de e-mail como inválido (obrigatório vazio)."""
        campo = self.driver.find_element(CSS, 'input[data-qa="email"]')
        return bool(self.driver.execute_script(
            "return !arguments[0].checkValidity();", campo))
