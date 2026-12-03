"""Gera o relatório A3 (Word) a partir do modelo + resultados REAIS da execução.

Uso:   python3 gerar_relatorio.py
Entrada: modelo/Relatorio_A3_Grupo_5_Modelo.docx  e  evidencias/resultados.json (se existir)
Saída:   saida/Relatorio_A3_Grupo_5_Automation_Exercise.docx (+ PDF, se o LibreOffice existir)

Regra do A3 (relato honesto): este script NÃO inventa resultado. Sem resultados.json o
relatório sai com tudo "Pendente"; teste reprovado vira defeito; teste bloqueado nunca conta
como aprovado.
"""
import copy
import datetime
import json
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.table import Table, _Row

from casos import CASOS, CASOS_POR_ID, CRITERIOS, FLUXOS, RECOMENDACOES_GERAIS

RAIZ = Path(__file__).parent
MODELO = RAIZ / "modelo" / "Relatorio_A3_Grupo_5_Modelo.docx"
EVID = RAIZ / "evidencias"
SAIDA = RAIZ / "saida"
NOME_SAIDA = "Relatorio_A3_Grupo_5_Automation_Exercise.docx"

COR_STATUS = {  # (fundo, texto)
    "aprovado": ("C6EFCE", "006100"),
    "reprovado": ("FFC7CE", "9C0006"),
    "bloqueado": ("FFEB9C", "9C5700"),
    "pendente": ("EDEDED", "404040"),
}


# ============================================================ dados / métricas
def carregar_resultados():
    arq = EVID / "resultados.json"
    if not arq.exists():
        return None
    try:
        return json.loads(arq.read_text(encoding="utf-8"))
    except Exception:
        return None


def analisar(res):
    por_id = (res or {}).get("resultados", {})
    status = {c["id"]: por_id.get(c["id"], {}).get("status", "pendente") for c in CASOS}
    cont = {s: sum(1 for v in status.values() if v == s) for s in COR_STATUS}
    executados = cont["aprovado"] + cont["reprovado"] + cont["bloqueado"]
    perc = round(cont["aprovado"] / executados * 100) if executados else None

    # critérios: com teste automatizado (todos os CT estão automatizados) e com todos aprovados
    ca_auto = {c["ca"] for c in CASOS}
    ca_ok = {ca for ca in CRITERIOS
             if all(status[c["id"]] == "aprovado" for c in CASOS if c["ca"] == ca)}
    defeitos = []
    for c in CASOS:
        if status[c["id"]] == "reprovado":
            defeitos.append(dict(df=f"DF{len(defeitos) + 1:02d}", caso=c,
                                 info=por_id.get(c["id"], {})))
    por_fluxo = {f: sum(1 for d in defeitos if d["caso"]["fluxo"] == f) for f in FLUXOS}
    return dict(por_id=por_id, status=status, cont=cont, executados=executados, perc=perc,
                ca_auto=ca_auto, ca_ok=ca_ok, defeitos=defeitos, por_fluxo=por_fluxo,
                bloqueados=[c for c in CASOS if status[c["id"]] == "bloqueado"])


# ============================================================ helpers de docx
def achar_par(doc, inicio, estilo=None):
    for p in doc.paragraphs:
        if p.text.strip().startswith(inicio) and (estilo is None or p.style.name == estilo):
            return p
    raise LookupError(f"Parágrafo não encontrado: {inicio!r}")


def achar_tabela(doc, cabecalho):
    for t in doc.tables:
        if [c.text.strip() for c in t.rows[0].cells][:len(cabecalho)] == cabecalho:
            return t
    raise LookupError(f"Tabela não encontrada: {cabecalho}")


def definir_texto(par, texto):
    """Troca o texto do parágrafo mantendo a formatação do primeiro trecho."""
    runs = par.runs
    if runs:
        runs[0].text = texto
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        par.add_run(texto)


def clonar_par(modelo, texto):
    novo = copy.deepcopy(modelo._p)
    from docx.text.paragraph import Paragraph
    p = Paragraph(novo, modelo._parent)
    definir_texto(p, texto)
    return p


class Cursor:
    """Insere elementos em sequência logo depois de uma âncora."""
    def __init__(self, ancora_elem):
        self.atual = ancora_elem

    def add(self, elem):
        self.atual.addnext(elem)
        self.atual = elem
        return elem


def sombrear(celula, hex_fundo):
    tcPr = celula._tc.get_or_add_tcPr()
    for antigo in tcPr.findall(qn("w:shd")):
        tcPr.remove(antigo)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fundo)
    tcPr.append(shd)


def formatar_celula(celula, texto, negrito=False, cor=None, fundo=None, tamanho=8, centro=False):
    celula.text = ""
    par = celula.paragraphs[0]
    par.paragraph_format.space_after = Pt(1)
    par.paragraph_format.space_before = Pt(1)
    if centro:
        par.alignment = 1
    run = par.add_run(str(texto))
    run.font.name = "Arial"
    run.font.size = Pt(tamanho)
    run.bold = negrito
    if cor:
        run.font.color.rgb = RGBColor.from_string(cor)
    if fundo:
        sombrear(celula, fundo)


def definir_texto_celula(celula, texto, cor=None, fundo=None, negrito=None):
    par = celula.paragraphs[0]
    for extra in celula.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    definir_texto(par, str(texto))
    if par.runs:
        if cor:
            par.runs[0].font.color.rgb = RGBColor.from_string(cor)
        if negrito is not None:
            par.runs[0].bold = negrito
    if fundo:
        sombrear(celula, fundo)


def construir_tabela(doc, cabecalho, linhas, larguras, coluna_status=None):
    tab = doc.add_table(rows=1, cols=len(cabecalho))
    tab.style = "Table Grid"
    tab.alignment = WD_TABLE_ALIGNMENT.CENTER
    tab.autofit = False
    for i, h in enumerate(cabecalho):
        formatar_celula(tab.rows[0].cells[i], h, negrito=True, cor="FFFFFF", fundo="1F4E79")
    for linha in linhas:
        cels = tab.add_row().cells
        for i, valor in enumerate(linha):
            if coluna_status is not None and i == coluna_status:
                fundo, cor = COR_STATUS.get(str(valor).lower(), ("FFFFFF", "000000"))
                formatar_celula(cels[i], str(valor).upper(), negrito=True, cor=cor, fundo=fundo, centro=True)
            else:
                formatar_celula(cels[i], valor)
    for i, w in enumerate(larguras):
        tab.columns[i].width = Inches(w)  # largura na grade da tabela (respeitada pelo Word e LibreOffice)
    for linha in tab.rows:
        for i, w in enumerate(larguras):
            linha.cells[i].width = Inches(w)
    nao_dividir_linhas(tab)
    return tab


def nao_dividir_linhas(tab):
    """Impede que uma linha da tabela seja cortada entre duas páginas."""
    for linha in tab.rows:
        trPr = linha._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))


def reescrever_linhas(tabela, linhas):
    """Mantém o cabeçalho e a formatação da 1ª linha de dados; troca o conteúdo das linhas."""
    tbl = tabela._tbl
    trs = tbl.tr_lst
    modelo = copy.deepcopy(trs[1])
    for tr in trs[1:]:
        tbl.remove(tr)
    for linha in linhas:
        tr = copy.deepcopy(modelo)
        tbl.append(tr)
        row = _Row(tr, tabela)
        for celula, texto in zip(row.cells, linha):
            definir_texto_celula(celula, texto)


def paragrafo_vazio_depois(cursor, modelo):
    cursor.add(clonar_par(modelo, "")._p)


# ============================================================ montagem
def montar(doc, res, an):
    tem_res = res is not None and an["executados"] > 0
    modelo_normal = achar_par(doc, "O Automation Exercise é uma loja virtual")
    modelo_h2 = achar_par(doc, "1.1 O sistema")
    modelo_bullet = achar_par(doc, "Usar somente dados fictícios")
    hoje = datetime.date.today().strftime("%d/%m/%Y")
    data_exec = ""
    if tem_res:
        datas = [v.get("executado_em", "") for v in an["por_id"].values() if v.get("executado_em")]
        data_exec = max(datas)[:16].replace("T", " às ") if datas else res.get("gerado_em", "")[:10]

    # ---- capa
    capa = achar_par(doc, "Versão preliminar")
    if tem_res:
        definir_texto(capa, f"Relatório gerado em {hoje} a partir da execução da suíte em {data_exec} "
                            f"({res.get('navegador', 'navegador não informado')}).")
    else:
        definir_texto(capa, "Versão preliminar: rode 'python3 rodar_testes.py' para preencher resultados, "
                            "métricas e evidências reais.")

    # ---- seção 2: resultado por caso
    importante = achar_par(doc, "Importante: registrar o resultado real")
    if tem_res:
        definir_texto(importante, "Os resultados abaixo foram registrados automaticamente pela suíte (pytest). "
                                  "Aprovado = comportamento esperado; Reprovado = comportamento diferente do esperado "
                                  "(defeito candidato); Bloqueado = o teste não conseguiu observar o comportamento "
                                  "(não conta como aprovado).")
    else:
        definir_texto(importante, "Os resultados reais ainda não foram registrados: execute a suíte para preenchê-los.")
    cur = Cursor(importante._p)
    cur.add(clonar_par(modelo_h2, "2.1 Resultado da execução")._p)
    linhas = []
    for c in CASOS:
        r = an["por_id"].get(c["id"], {})
        st = an["status"][c["id"]]
        obtido = {"aprovado": "Comportamento esperado observado.",
                  "pendente": "—"}.get(st, r.get("mensagem") or "—")
        linhas.append([c["id"], c["titulo"], st, obtido, r.get("evidencia") or "—"])
    tab = construir_tabela(doc, ["ID", "Caso", "Resultado", "Resultado obtido", "Evidência"], linhas,
                           [0.5, 1.4, 1.0, 2.7, 1.5], coluna_status=2)
    cur.add(tab._tbl)
    paragrafo_vazio_depois(cur, modelo_normal)

    # ---- seção 3
    definir_texto(achar_par(doc, "O grupo pretende automatizar"),
                  "Foram automatizados os dez casos (CT01 a CT10), cobrindo os cinco fluxos e os cinco critérios "
                  "de aceitação. O mínimo exigido no roteiro é de cinco testes automatizados. Cada caso é uma "
                  "função pytest cujo nome começa com o ID (por exemplo, test_ct01_cadastro_valido).")

    reescrever_linhas(achar_tabela(doc, ["Arquivo/pasta", "Função"]), [
        ["conftest.py", "Abre o Chrome, cria as fixtures (usuário e conta fictícios), tira os prints e grava os resultados."],
        ["casos.py / dados.py", "Catálogo dos 10 casos (usado nos testes e nos documentos) e geração de dados fictícios únicos."],
        ["pages/", "Page Objects: base_page, login_page, products_page, cart_page, checkout_page e contact_page."],
        ["tests/", "test_fluxo1_conta (CT01, CT02, CT03, CT08), test_fluxo2_busca (CT04), test_fluxo3_carrinho (CT05, CT06), "
                   "test_fluxo4_checkout (CT09) e test_fluxo5_contato (CT07, CT10)."],
        ["evidencias/", "Prints, resultado_pytest.txt e resultados.json gerados a cada execução."],
        ["rodar_testes.py, gerar_relatorio.py, gerar_slides.py", "Executam a suíte e geram este relatório e os slides a partir dos resultados."],
    ])

    definir_texto(achar_par(doc, "Comando previsto"), "Comando completo (roda tudo, salva evidências e gera relatório e slides): python3 rodar_testes.py")
    definir_texto(achar_par(doc, "Para executar um teste específico"),
                  "Um teste específico: python3 -m pytest -v tests/test_fluxo1_conta.py::test_ct01_cadastro_valido")
    definir_texto(achar_par(doc, "Os seletores dos campos"),
                  "Os testes usam esperas explícitas do Selenium e seletores baseados nos atributos data-qa do site. "
                  "Se algum teste ficar bloqueado por seletor, o ajuste é feito somente na pasta pages/. Anúncios do site "
                  "são bloqueados no navegador do teste para não cobrirem botões; isso não altera o site.")

    # ---- 3.4 evidências
    def situacao(nome):
        return "Anexada" if (EVID / nome).exists() else "Pendente"
    linhas = [["Resultado do Pytest", "evidencias/resultado_pytest.txt", situacao("resultado_pytest.txt")],
              ["Resultados em JSON", "evidencias/resultados.json", situacao("resultados.json")]]
    for c in CASOS:
        linhas.append([f"Print {c['id']} — {c['titulo']}", f"evidencias/{c['evidencia']}", situacao(c["evidencia"])])
    reescrever_linhas(achar_tabela(doc, ["Evidência", "Arquivo sugerido", "Situação"]), linhas)

    nota_evid = achar_par(doc, "O material recebido não contém código")
    pngs = [c for c in CASOS if (EVID / c["evidencia"]).exists()]
    if pngs:
        definir_texto(nota_evid, "As capturas de tela de cada caso estão na seção 3.5.")
        cur = Cursor(nota_evid._p)
        cur.add(clonar_par(modelo_h2, "3.5 Capturas de tela")._p)
        colunas = 3
        grade = doc.add_table(rows=0, cols=colunas)
        grade.style = "Table Grid"
        grade.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i in range(0, len(pngs), colunas):
            linha = grade.add_row().cells
            for j in range(colunas):
                if i + j < len(pngs):
                    c = pngs[i + j]
                    par = linha[j].paragraphs[0]
                    par.alignment = 1
                    par.add_run().add_picture(str(EVID / c["evidencia"]), width=Inches(2.25))
                    leg = linha[j].add_paragraph()
                    leg.alignment = 1
                    r = leg.add_run(f"{c['id']} — {c['titulo']} ({an['status'][c['id']]})")
                    r.font.name = "Arial"
                    r.font.size = Pt(7)
        nao_dividir_linhas(grade)
        cur.add(grade._tbl)
        paragrafo_vazio_depois(cur, modelo_normal)
    else:
        definir_texto(nota_evid, "As capturas de tela e o log do pytest serão gerados na execução da suíte e "
                                 "inseridos automaticamente neste relatório.")

    # ---- seção 4.1 defeitos
    ainda = achar_par(doc, "Ainda não há defeitos confirmados")
    modelo_def = achar_tabela(doc, ["Informação", "O que registrar"])
    if tem_res:
        if an["defeitos"]:
            definir_texto(ainda, f"A execução reprovou {len(an['defeitos'])} caso(s). Cada falha abaixo foi registrada como "
                                 "defeito candidato; a severidade é uma sugestão automática e deve ser confirmada pelo grupo "
                                 "após repetir o cenário manualmente.")
        else:
            definir_texto(ainda, "Nenhum caso foi reprovado nesta execução, portanto nenhum defeito foi registrado. "
                                 "Isso não prova a ausência de defeitos: apenas indica que os cenários testados se "
                                 "comportaram como esperado.")
        cur = Cursor(ainda._p)
        for d in an["defeitos"]:
            c, info = d["caso"], d["info"]
            clone = copy.deepcopy(modelo_def._tbl)
            tabela = Table(clone, modelo_def._parent)
            definir_texto_celula(tabela.rows[0].cells[1], f"Defeito {d['df']}")
            valores = [
                f"{d['df']} — Falha em {c['id']}: {c['titulo']}",
                f"{c['severidade']} (sugestão automática; o grupo deve confirmar)",
                f"{c['id']} — {c['titulo']} (técnica {c['tecnica']}; critério {c['ca']})",
                c["passos"],
                f"Esperado: {c['esperado']} Obtido: {info.get('mensagem') or 'ver evidência'}",
                f"evidencias/{info.get('evidencia') or c['evidencia']}",
            ]
            for i, v in enumerate(valores, start=1):
                definir_texto_celula(tabela.rows[i].cells[1], v)
            cur.add(clone)
            paragrafo_vazio_depois(cur, modelo_normal)
        modelo_def._tbl.getparent().remove(modelo_def._tbl)
        if an["bloqueados"]:
            cur.add(clonar_par(modelo_normal,
                    "Casos bloqueados (não são defeitos confirmados e não contam como aprovados; investigar antes de concluir): "
                    + "; ".join(f"{c['id']} — {an['por_id'][c['id']].get('mensagem', '')[:140]}" for c in an["bloqueados"]))._p)

    # ---- 4.2 métricas
    tm = achar_tabela(doc, ["Métrica", "Como calcular", "Resultado"])
    if tem_res:
        c = an["cont"]
        txt1 = (f"{an['perc']}% ({c['aprovado']} de {an['executados']}; {c['reprovado']} reprovado(s), "
                f"{c['bloqueado']} bloqueado(s))")
        txt2 = (f"{round(len(an['ca_auto']) / len(CRITERIOS) * 100)}% ({len(an['ca_auto'])} de {len(CRITERIOS)} critérios com teste "
                f"automatizado); {len(an['ca_ok'])} de {len(CRITERIOS)} com todos os testes aprovados")
        txt3 = "; ".join(f"Fluxo {f}: {n}" for f, n in an["por_fluxo"].items()) + f" (total {len(an['defeitos'])})"
        for i, t in enumerate((txt1, txt2, txt3), start=1):
            definir_texto_celula(tm.rows[i].cells[2], t)
        definir_texto(achar_par(doc, "As métricas só podem ser calculadas"),
                      "Métricas calculadas automaticamente sobre os resultados reais. Falhas e testes bloqueados não são "
                      "contados como aprovados.")

    # ---- 5.1 impacto dos defeitos
    quem = achar_tabela(doc, ["Situação", "Quem pode ser afetado", "Impacto"])
    if tem_res:
        cur = Cursor(quem._tbl)
        paragrafo_vazio_depois(cur, modelo_normal)
        cur.add(clonar_par(modelo_h2, "5.1.1 Impacto dos defeitos encontrados nesta execução")._p)
        if an["defeitos"]:
            linhas = [[d["df"] + " (" + d["caso"]["id"] + ")", d["caso"]["impacto"][0],
                       d["caso"]["impacto"][1], d["caso"]["impacto"][2]] for d in an["defeitos"]]
            t = construir_tabela(doc, ["Defeito", "Quem é prejudicado", "Como", "Princípio/norma a verificar"],
                                 linhas, [0.9, 1.3, 3.0, 1.9])
            cur.add(t._tbl)
        else:
            cur.add(clonar_par(modelo_normal, "Como nenhum caso foi reprovado, não há defeitos para analisar nesta "
                               "execução; a tabela de riscos acima continua válida como análise preventiva. "
                               "Os testes bloqueados, se houver, precisam ser investigados antes de qualquer conclusão.")._p)

    # ---- 5.3 recomendações
    ultima = achar_par(doc, RECOMENDACOES_GERAIS[-1])
    if tem_res and an["defeitos"]:
        cur = Cursor(ultima._p)
        for d in an["defeitos"]:
            cur.add(clonar_par(modelo_bullet, f"{d['df']}: {d['caso']['recomendacao']}")._p)

    # ---- 6 conclusão
    concl = achar_par(doc, "O relatório agora considera cinco fluxos")
    if tem_res:
        c = an["cont"]
        txt = (f"Foram executados {an['executados']} casos de teste automatizados (CT01 a CT10) nos cinco fluxos do "
               f"Automation Exercise: {c['aprovado']} aprovados, {c['reprovado']} reprovados e {c['bloqueado']} bloqueados "
               f"({an['perc']}% de aprovação). ")
        if an["defeitos"]:
            fluxos = sorted({FLUXOS[d['caso']['fluxo']] for d in an["defeitos"]})
            txt += (f"Foram registrados {len(an['defeitos'])} defeito(s) candidato(s), nos fluxos: {', '.join(fluxos)}. "
                    "Eles afetam principalmente titulares de dados e consumidores (seção 5.1.1) e devem ser corrigidos e "
                    "retestados. ")
        else:
            txt += "Nenhum defeito foi registrado nesta execução, o que não garante ausência de defeitos. "
        if c["bloqueado"]:
            txt += "Os casos bloqueados precisam ser investigados e reexecutados antes da entrega final."
        definir_texto(concl, txt)
    else:
        definir_texto(concl, "O relatório considera cinco fluxos (cadastro/login/exclusão, busca, carrinho, checkout e "
                             "contato), dez casos de teste e a suíte automatizada correspondente. A qualidade do site só "
                             "poderá ser avaliada depois da execução (python3 rodar_testes.py) e do registro das evidências.")

    # ---- declaração de IA
    ia = achar_par(doc, "A IA foi usada como apoio")
    definir_texto(ia, "A IA (Claude, da Anthropic) foi usada para escrever o código da suíte de automação (Selenium e pytest), "
                      "os geradores deste relatório e dos slides, e a estrutura de texto dos casos de teste. A IA não executou os "
                      "testes no site e não produziu nenhum resultado: resultados, métricas e capturas deste relatório vêm "
                      "da execução automática da suíte pelo grupo. O grupo deve revisar o relatório e saber explicar o código "
                      "antes da apresentação.")


def converter_pdf(docx_path):
    for exe in ("soffice", "libreoffice"):
        if shutil.which(exe):
            try:
                subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(docx_path.parent), str(docx_path)],
                               check=True, timeout=180, capture_output=True)
                return docx_path.with_suffix(".pdf")
            except Exception:
                return None
    return None


def main():
    res = carregar_resultados()
    an = analisar(res)
    doc = Document(str(MODELO))
    montar(doc, res, an)
    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / NOME_SAIDA
    doc.save(str(destino))
    print(f"Relatório gerado: {destino}")
    if res is None:
        print("(sem evidencias/resultados.json: resultados marcados como pendentes)")
    pdf = converter_pdf(destino)
    print(f"PDF gerado: {pdf}" if pdf else "PDF: exporte pelo Word (Arquivo > Salvar como PDF) para entregar.")


if __name__ == "__main__":
    main()
