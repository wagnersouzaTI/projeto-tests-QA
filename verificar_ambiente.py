"""Confere o ambiente antes de rodar os testes. Resultado esperado: AMBIENTE OK."""
import sys

problemas = []

if sys.version_info < (3, 9):
    problemas.append(f"Python 3.9+ necessário (você tem {sys.version.split()[0]})")

for modulo, pacote in (("selenium", "selenium"), ("pytest", "pytest"),
                       ("docx", "python-docx"), ("pptx", "python-pptx")):
    try:
        __import__(modulo)
    except ImportError:
        problemas.append(f"Falta instalar '{pacote}':  python3 -m pip install -r requirements.txt")

if not problemas:
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        op = Options()
        op.add_argument("--headless=new")
        nav = webdriver.Chrome(options=op)
        nav.get("https://automationexercise.com")
        titulo = nav.title
        nav.quit()
        print(f"Chrome abriu o site. Título da página: {titulo!r}")
    except Exception as erro:
        problemas.append(f"Não foi possível abrir o Chrome/site: {str(erro).splitlines()[0]}")
        problemas.append("Confira se o Google Chrome está instalado e se há internet.")

if problemas:
    print("PROBLEMAS ENCONTRADOS:")
    for p in problemas:
        print(" -", p)
    sys.exit(1)
print("AMBIENTE OK")
