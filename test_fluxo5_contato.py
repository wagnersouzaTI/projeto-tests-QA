"""Fluxo 5 — Formulário de contato (CA05): CT07 e CT10."""
from pages.contact_page import ContactPage

ASSUNTO = "Teste automatizado QA Grupo 5"
MENSAGEM = "Mensagem de teste com dados ficticios."
EMAIL_FICTICIO = "qa.grupo5.contato@example.com"


def test_ct07_contato_sem_email(driver, base_url):
    """CT07 (PE): e-mail vazio -> envio bloqueado ou campo marcado como inválido."""
    contato = ContactPage(driver, base_url).abrir_contato()
    contato.preencher("Teste QA", "", ASSUNTO, MENSAGEM)
    contato.enviar()

    alerta = contato.alerta_apareceu(tempo=3)
    assert alerta is None, "O formulário foi enviado mesmo com o e-mail vazio (alerta de confirmação apareceu)"
    assert contato.email_invalido_no_navegador(), \
        "O campo de e-mail vazio não foi marcado como inválido e nenhuma mensagem de erro foi exibida"


def test_ct10_contato_dados_validos(driver, base_url):
    """CT10 (PE): dados válidos -> confirmação de envio."""
    contato = ContactPage(driver, base_url).abrir_contato()
    contato.preencher("Teste QA", EMAIL_FICTICIO, ASSUNTO, MENSAGEM)
    contato.enviar()
    alerta = contato.alerta_apareceu(tempo=5)
    assert alerta is not None, "O site não pediu a confirmação de envio (alerta não apareceu)"
    sucesso = contato.mensagem_sucesso()
    assert "success" in sucesso.lower(), f"Mensagem de sucesso não encontrada: '{sucesso}'"
