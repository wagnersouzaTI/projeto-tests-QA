"""Configuração do pytest: navegador, fixtures, prints de evidência e registro de resultados.

Classificação de cada teste (gravada em evidencias/resultados.json):
  aprovado  -> o comportamento observado é o esperado
  reprovado -> o teste observou um comportamento DIFERENTE do esperado (candidato a defeito)
  bloqueado -> o teste não conseguiu observar o comportamento (seletor mudou, site fora do ar,
               timeout...). NÃO é defeito confirmado e NÃO conta como aprovado: investigar.
"""
import datetime
import json
import re
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from casos import CASOS_POR_ID, SITE
from dados import novo_usuario
from pages.login_page import LoginPage

RAIZ = Path(__file__).parent
EVIDENCIAS = RAIZ / "evidencias"
ARQUIVO_RESULTADOS = EVIDENCIAS / "resultados.json"

_RESULTADOS = {}
_INFO = {"navegador": "", "base_url": SITE}

# Domínios de anúncios bloqueados SOMENTE no navegador do teste (evita botões cobertos por anúncios).
_BLOQUEIO_ANUNCIOS = ",".join(f"MAP {d} 127.0.0.1" for d in (
    "*.googlesyndication.com", "*.doubleclick.net", "*.googleadservices.com",
    "*.adtrafficquality.google"))


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", help="Roda o Chrome sem abrir janela")
    parser.addoption("--base-url", default=SITE, help="Endereço do site (só o site do case!)")
    parser.addoption("--com-anuncios", action="store_true",
                     help="Não bloquear os domínios de anúncios no navegador do teste")


# ---------------------------------------------------------------- fixtures
@pytest.fixture(scope="session")
def base_url(request):
    url = request.config.getoption("--base-url").rstrip("/")
    if "automationexercise.com" not in url:
        pytest.exit("Regra do A3: só é permitido testar o site do case (automationexercise.com).")
    _INFO["base_url"] = url
    return url


@pytest.fixture
def driver(request):
    opcoes = Options()
    if request.config.getoption("--headless"):
        opcoes.add_argument("--headless=new")
    opcoes.add_argument("--window-size=1366,900")
    opcoes.add_argument("--disable-notifications")
    opcoes.add_argument("--lang=en-US")
    if not request.config.getoption("--com-anuncios"):
        opcoes.add_argument(f"--host-resolver-rules={_BLOQUEIO_ANUNCIOS}")
    opcoes.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
    })
    opcoes.page_load_strategy = "eager"
    navegador = webdriver.Chrome(options=opcoes)
    navegador.set_page_load_timeout(40)
    caps = navegador.capabilities
    _INFO["navegador"] = f"{caps.get('browserName', 'chrome')} {caps.get('browserVersion', '')}".strip()
    yield navegador
    navegador.quit()


@pytest.fixture
def usuario(driver, base_url):
    """Dados fictícios únicos. Ao final do teste, se a conta ficou criada, ela é excluída."""
    u = novo_usuario()
    yield u
    if u.conta_ativa:
        try:
            pagina = LoginPage(driver, base_url)
            pagina.abrir("/")
            if not pagina.esta_logado():
                pagina.abrir_login()
                pagina.entrar(u.email, u.senha)
            pagina.excluir_conta()
            u.conta_ativa = False
        except Exception as erro:  # limpeza não deve derrubar o relatório
            print(f"[AVISO] não foi possível excluir a conta de teste {u.email}: {erro}")


@pytest.fixture
def conta(driver, base_url, usuario):
    """Conta fictícia já criada e logada (excluída automaticamente no fim)."""
    LoginPage(driver, base_url).cadastrar_completo(usuario)
    usuario.conta_ativa = True
    return usuario


# ----------------------------------------------- evidências e resultados
def _ct_id(nome_teste):
    m = re.match(r"test_(ct\d{2})", nome_teste)
    return m.group(1).upper() if m else None


def _resumo_erro(excinfo):
    if excinfo is None:
        return ""
    primeira = str(excinfo.value).strip().splitlines()[0] if str(excinfo.value).strip() else ""
    if excinfo.errisinstance(AssertionError):
        return primeira[:400]
    return f"{excinfo.typename}: {primeira}"[:400]


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    rep = resultado.get_result()
    ct = _ct_id(item.name)
    if ct is None:
        return
    if not (rep.when == "call" or (rep.when == "setup" and rep.failed)):
        return

    if rep.passed:
        status = "aprovado"
    elif call.excinfo is not None and call.excinfo.errisinstance(AssertionError) and rep.when == "call":
        status = "reprovado"
    else:
        status = "bloqueado"

    arquivo = None
    navegador = item.funcargs.get("driver")
    if navegador is not None:
        EVIDENCIAS.mkdir(exist_ok=True)
        nome_png = CASOS_POR_ID[ct]["evidencia"]
        try:
            navegador.save_screenshot(str(EVIDENCIAS / nome_png))
            arquivo = nome_png
        except Exception:
            arquivo = None

    _RESULTADOS[ct] = {
        "status": status,
        "mensagem": _resumo_erro(call.excinfo),
        "observacoes": dict(item.user_properties).get("observacoes", ""),
        "duracao_s": round(rep.duration, 2),
        "evidencia": arquivo,
        "executado_em": datetime.datetime.now().isoformat(timespec="seconds"),
    }


def pytest_sessionfinish(session, exitstatus):
    if not _RESULTADOS:
        return
    EVIDENCIAS.mkdir(exist_ok=True)
    antigos = {}
    if ARQUIVO_RESULTADOS.exists():
        try:
            antigos = json.loads(ARQUIVO_RESULTADOS.read_text(encoding="utf-8")).get("resultados", {})
        except Exception:
            antigos = {}
    antigos.update(_RESULTADOS)
    ARQUIVO_RESULTADOS.write_text(json.dumps({
        "gerado_em": datetime.datetime.now().isoformat(timespec="seconds"),
        "base_url": _INFO["base_url"],
        "navegador": _INFO["navegador"],
        "resultados": antigos,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
