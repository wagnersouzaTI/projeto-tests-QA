"""Roda TODA a suíte, guarda o log em evidencias/ e gera relatório + slides automaticamente.

Uso:
    python3 rodar_testes.py                 # tudo (abre o Chrome; bom para a demo)
    python3 rodar_testes.py --headless      # sem abrir janela
    python3 rodar_testes.py --sem-docs      # só os testes, sem gerar relatório/slides
    python3 rodar_testes.py tests/test_fluxo2_busca.py   # só um arquivo (mantém resultados anteriores)
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).parent
EVID = RAIZ / "evidencias"


def main() -> int:
    argumentos = sys.argv[1:]
    gerar_docs = "--sem-docs" not in argumentos
    argumentos = [a for a in argumentos if a != "--sem-docs"]
    rodando_tudo = not any(a.startswith("tests") or "::" in a for a in argumentos)

    EVID.mkdir(exist_ok=True)
    if rodando_tudo:  # execução completa começa do zero, para não misturar com resultados antigos
        (EVID / "resultados.json").unlink(missing_ok=True)

    comando = [sys.executable, "-m", "pytest", *argumentos]
    with open(EVID / "resultado_pytest.txt", "w", encoding="utf-8") as log:
        proc = subprocess.Popen(comando, cwd=RAIZ, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        for linha in proc.stdout:
            sys.stdout.write(linha)
            log.write(linha)
        codigo = proc.wait()

    if gerar_docs:
        for script in ("gerar_relatorio.py", "gerar_slides.py"):
            print(f"\n>>> {script}")
            subprocess.run([sys.executable, script], cwd=RAIZ)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
