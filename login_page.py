"""Fluxo 1: cadastro, login, logout e exclusão de conta."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from .base_page import BasePage

CSS = By.CSS_SELECTOR


class LoginPage(BasePage):
    def abrir_login(self):
        return self.abrir("/login")

    # ---------- cadastro ----------
    def iniciar_cadastro(self, nome: str, email: str):
        self.digitar(CSS, 'input[data-qa="signup-name"]', nome)
        self.digitar(CSS, 'input[data-qa="signup-email"]', email)
        self.clicar(CSS, 'button[data-qa="signup-button"]')

    def resultado_inicio_cadastro(self) -> str:
        """Devolve 'formulario' (site seguiu para o cadastro) ou 'erro: <mensagem>'."""
        def _ver(driver):
            if driver.find_elements(CSS, 'input[data-qa="password"]'):
                return "formulario"
            erros = driver.find_elements(CSS, ".signup-form p")
            if erros and erros[0].text.strip():
                return "erro: " + erros[0].text.strip()
            return False
        return WebDriverWait(self.driver, 10).until(_ver)

    def preencher_e_enviar_cadastro(self, u):
        self.esperar_visivel(CSS, 'input[data-qa="password"]')
        self.clicar(By.ID, "id_gender1")
        self.digitar(CSS, 'input[data-qa="password"]', u.senha)
        Select(self.driver.find_element(CSS, 'select[data-qa="days"]')).select_by_value(str(u.dia))
        Select(self.driver.find_element(CSS, 'select[data-qa="months"]')).select_by_value(str(u.mes))
        Select(self.driver.find_element(CSS, 'select[data-qa="years"]')).select_by_value(str(u.ano))
        self.digitar(CSS, 'input[data-qa="first_name"]', u.primeiro_nome)
        self.digitar(CSS, 'input[data-qa="last_name"]', u.sobrenome)
        self.digitar(CSS, 'input[data-qa="company"]', u.empresa)
        self.digitar(CSS, 'input[data-qa="address"]', u.endereco)
        self.digitar(CSS, 'input[data-qa="address2"]', u.endereco2)
        Select(self.driver.find_element(CSS, 'select[data-qa="country"]')).select_by_visible_text(u.pais)
        self.digitar(CSS, 'input[data-qa="state"]', u.estado)
        self.digitar(CSS, 'input[data-qa="city"]', u.cidade)
        self.digitar(CSS, 'input[data-qa="zipcode"]', u.cep)
        self.digitar(CSS, 'input[data-qa="mobile_number"]', u.telefone)
        self.clicar(CSS, 'button[data-qa="create-account"]')

    def titulo_conta_criada(self) -> str:
        return self.esperar_visivel(CSS, 'h2[data-qa="account-created"]').text.strip()

    def continuar(self):
        self.clicar(CSS, 'a[data-qa="continue-button"]')

    def cadastrar_completo(self, u):
        """Atalho usado pelas fixtures: abre /login, cadastra e continua (usuário fica logado)."""
        self.abrir_login()
        self.iniciar_cadastro(u.nome, u.email)
        assert self.resultado_inicio_cadastro() == "formulario", "Falha ao iniciar cadastro de teste"
        self.preencher_e_enviar_cadastro(u)
        self.titulo_conta_criada()
        self.continuar()

    # ---------- login / logout ----------
    def entrar(self, email: str, senha: str):
        self.digitar(CSS, 'input[data-qa="login-email"]', email)
        self.digitar(CSS, 'input[data-qa="login-password"]', senha)
        self.clicar(CSS, 'button[data-qa="login-button"]')

    def resultado_login(self) -> str:
        """Devolve 'logado' ou 'erro: <mensagem>'."""
        def _ver(driver):
            if driver.find_elements(By.XPATH, "//a[contains(., 'Logged in as')]"):
                return "logado"
            erros = driver.find_elements(CSS, ".login-form p")
            if erros and erros[0].text.strip():
                return "erro: " + erros[0].text.strip()
            return False
        return WebDriverWait(self.driver, 10).until(_ver)

    def esta_logado(self) -> bool:
        return self.existe(By.XPATH, "//a[contains(., 'Logged in as')]", tempo=4)

    def nome_logado(self) -> str:
        return self.texto(By.XPATH, "//a[contains(., 'Logged in as')]/b")

    def sair(self):
        if self.esta_logado():
            self.clicar(CSS, 'a[href="/logout"]')
            self.esperar_visivel(CSS, 'input[data-qa="login-email"]')

    # ---------- exclusão ----------
    def excluir_conta(self) -> str:
        self.clicar(CSS, 'a[href="/delete_account"]')
        return self.esperar_visivel(CSS, 'h2[data-qa="account-deleted"]').text.strip()
