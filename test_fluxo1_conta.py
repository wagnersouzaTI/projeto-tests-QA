"""Fluxo 1 — Cadastro, login e exclusão de conta (CA01): CT01, CT02, CT03, CT08."""
from dados import SENHA_ERRADA
from pages.login_page import LoginPage


def test_ct01_cadastro_valido(driver, base_url, usuario):
    """CT01 (PE): dados válidos + e-mail novo -> conta criada."""
    login = LoginPage(driver, base_url).abrir_login()
    login.iniciar_cadastro(usuario.nome, usuario.email)
    assert login.resultado_inicio_cadastro() == "formulario", \
        "Com e-mail novo o site deveria abrir o formulário de cadastro"
    login.preencher_e_enviar_cadastro(usuario)
    usuario.conta_ativa = True  # garante a limpeza (exclusão) no fim do teste

    titulo = login.titulo_conta_criada()
    assert "ACCOUNT CREATED" in titulo.upper(), f"Esperado 'Account Created!', obtido '{titulo}'"
    login.continuar()
    assert login.esta_logado(), "Após criar a conta o usuário deveria estar logado"
    assert login.nome_logado() == usuario.nome, "O nome exibido no topo difere do nome cadastrado"


def test_ct02_email_ja_cadastrado(driver, base_url, conta):
    """CT02 (PE): cadastrar de novo com o mesmo e-mail -> recusado."""
    login = LoginPage(driver, base_url)
    login.sair()
    login.abrir_login()
    login.iniciar_cadastro("Outro Nome QA", conta.email)
    resultado = login.resultado_inicio_cadastro()
    assert resultado.startswith("erro"), \
        "O site aceitou cadastrar novamente um e-mail já existente (abriu o formulário de cadastro)"
    assert "exist" in resultado.lower(), f"Mensagem de e-mail já usado não encontrada: {resultado}"


def test_ct03_login_senha_errada(driver, base_url, conta):
    """CT03 (PE): e-mail correto + senha errada -> acesso negado."""
    login = LoginPage(driver, base_url)
    login.sair()
    login.abrir_login()
    login.entrar(conta.email, SENHA_ERRADA)
    resultado = login.resultado_login()
    assert resultado != "logado", "Login com senha ERRADA permitiu acesso à conta"
    assert "incorrect" in resultado.lower(), f"Mensagem de erro esperada não apareceu: {resultado}"


def test_ct08_excluir_conta(driver, base_url, conta):
    """CT08: excluir a conta e tentar entrar novamente -> acesso negado."""
    login = LoginPage(driver, base_url)
    titulo = login.excluir_conta()
    conta.conta_ativa = False
    assert "DELETED" in titulo.upper(), f"Esperado 'Account Deleted!', obtido '{titulo}'"
    login.continuar()
    login.abrir_login()
    login.entrar(conta.email, conta.senha)
    resultado = login.resultado_login()
    assert resultado != "logado", "A conta excluída ainda permite login"
