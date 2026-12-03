"""Gera os slides da apresentação (10 min + demo) a partir dos resultados REAIS.

Uso:   python3 gerar_slides.py
Saída: saida/Slides_A3_Grupo_5_Automation_Exercise.pptx

Sem evidencias/resultados.json os slides de resultado mostram "pendente" (nada é inventado).
Roteiro de tempo: Sistema e plano 2 min | Demo ao vivo 3 min | Defeitos e métricas 2 min | Ética 3 min.
"""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from casos import ALUNOS, CASOS, CRITERIOS, FLUXOS, RECOMENDACOES_GERAIS, RISCOS_GERAIS
from gerar_relatorio import analisar, carregar_resultados

RAIZ = Path(__file__).parent
SAIDA = RAIZ / "saida"

AZUL = RGBColor(0x1F, 0x4E, 0x79)
AZUL_CLARO = RGBColor(0xDD, 0xEA, 0xF5)
CINZA = RGBColor(0x40, 0x40, 0x40)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)
VERDE = RGBColor(0x1E, 0x8E, 0x3E)
VERMELHO = RGBColor(0xC6, 0x28, 0x28)
AMARELO = RGBColor(0xE0, 0x9A, 0x00)
CINZA_CLARO = RGBColor(0xEE, 0xEE, 0xEE)
COR_STATUS = {"aprovado": VERDE, "reprovado": VERMELHO, "bloqueado": AMARELO, "pendente": RGBColor(0x80, 0x80, 0x80)}
FONTE = "Calibri"


# ----------------------------------------------------------------- helpers
def novo_slide(prs, titulo, tempo=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # em branco
    barra = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.0))
    barra.fill.solid()
    barra.fill.fore_color.rgb = AZUL
    barra.line.fill.background()
    texto(slide, titulo, 0.5, 0.18, 10.5, 0.7, 28, True, BRANCO)
    if tempo:
        texto(slide, tempo, 11.0, 0.3, 2.0, 0.5, 14, False, AZUL_CLARO, PP_ALIGN.RIGHT)
    return slide


def texto(slide, conteudo, x, y, w, h, tamanho=16, negrito=False, cor=CINZA, alinhar=PP_ALIGN.LEFT,
          ancora=MSO_ANCHOR.TOP):
    caixa = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caixa.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancora
    linhas = conteudo if isinstance(conteudo, list) else [conteudo]
    for i, linha in enumerate(linhas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinhar
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = linha
        r.font.size = Pt(tamanho)
        r.font.bold = negrito
        r.font.name = FONTE
        r.font.color.rgb = cor
    return caixa


def cartao(slide, x, y, w, h, valor, rotulo, cor):
    forma = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    forma.fill.solid()
    forma.fill.fore_color.rgb = cor
    forma.line.fill.background()
    texto(slide, str(valor), x, y + 0.1, w, h * 0.55, 34, True, BRANCO, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    texto(slide, rotulo, x, y + h * 0.58, w, h * 0.4, 13, False, BRANCO, PP_ALIGN.CENTER)


def tabela(slide, cabecalho, linhas, x, y, larguras, altura_linha=0.38, tamanho=12, col_status=None):
    forma = slide.shapes.add_table(len(linhas) + 1, len(cabecalho), Inches(x), Inches(y),
                                   Inches(sum(larguras)), Inches(altura_linha * (len(linhas) + 1)))
    tab = forma.table
    for i, w in enumerate(larguras):
        tab.columns[i].width = Inches(w)

    def preencher(cel, valor, negrito=False, cor=CINZA, fundo=None):
        cel.text = ""
        p = cel.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = str(valor)
        r.font.size = Pt(tamanho)
        r.font.bold = negrito
        r.font.name = FONTE
        r.font.color.rgb = cor
        cel.margin_top = cel.margin_bottom = Inches(0.03)
        cel.fill.solid()
        cel.fill.fore_color.rgb = fundo or BRANCO
        cel.vertical_anchor = MSO_ANCHOR.MIDDLE

    for i, h in enumerate(cabecalho):
        preencher(tab.cell(0, i), h, True, BRANCO, AZUL)
    for r, linha in enumerate(linhas, start=1):
        for c, valor in enumerate(linha):
            if col_status is not None and c == col_status:
                preencher(tab.cell(r, c), str(valor).upper(), True, BRANCO,
                          COR_STATUS.get(str(valor).lower(), CINZA))
            else:
                preencher(tab.cell(r, c), valor, False, CINZA, CINZA_CLARO if r % 2 == 0 else BRANCO)
    return tab


def notas(slide, conteudo):
    slide.notes_slide.notes_text_frame.text = conteudo


# ----------------------------------------------------------------- deck
def main():
    res = carregar_resultados()
    an = analisar(res)
    tem_res = res is not None and an["executados"] > 0

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    # 1. Capa
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fundo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    fundo.fill.solid()
    fundo.fill.fore_color.rgb = AZUL
    fundo.line.fill.background()
    texto(s, "A3 · Garantia da Qualidade de Software", 0.8, 1.2, 11.5, 0.6, 20, False, AZUL_CLARO)
    texto(s, "Planejar, automatizar, medir e refletir:", 0.8, 1.9, 11.5, 0.9, 38, True, BRANCO)
    texto(s, "a qualidade do Automation Exercise", 0.8, 2.7, 11.5, 0.9, 38, True, BRANCO)
    texto(s, "Grupo 5 · USJT 2026/2 · Prof. Leandro Negreiros", 0.8, 4.2, 11.5, 0.5, 18, False, BRANCO)
    texto(s, " · ".join(ALUNOS), 0.8, 4.8, 11.8, 1.0, 14, False, AZUL_CLARO)
    notas(s, "Apresentação 02/12: 10 minutos + 5 de perguntas. Todos falam. Tenha um vídeo curto da execução como plano B.")

    # 2. Sistema e plano
    s = novo_slide(prs, "O sistema e o plano de testes", "2 min")
    texto(s, ["Automation Exercise: loja virtual de roupas (site público para prática de testes).",
              "Escopo: 5 fluxos com dados fictícios. Fora do escopo: carga, outros sites, pagamento real.",
              "Qualidade priorizada (ISO 25010): adequação funcional e confiabilidade."],
          0.5, 1.2, 6.1, 3.5, 17)
    tabela(s, ["Fluxo", "Casos"],
           [[f"{f}. {nome}", ", ".join(c["id"] for c in CASOS if c["fluxo"] == f)] for f, nome in FLUXOS.items()],
           6.9, 1.3, [3.6, 2.4], 0.5, 13)
    texto(s, "Critérios de aceitação", 0.5, 4.6, 6, 0.4, 16, True, AZUL)
    texto(s, [f"{k}: {v}" for k, v in CRITERIOS.items()], 0.5, 5.0, 12.3, 2.3, 12)
    notas(s, "2 min. Apresentar o sistema, os 5 fluxos e os 5 critérios de aceitação (Dado/Quando/Então no relatório).")

    # 3. Casos de teste
    s = novo_slide(prs, "10 casos de teste, 5 fluxos, 2 técnicas", "2 min")
    tabela(s, ["ID", "Caso", "Fluxo", "Técnica", "Critério"],
           [[c["id"], c["titulo"], FLUXOS[c["fluxo"]], c["tecnica"], c["ca"]] for c in CASOS],
           0.7, 1.3, [0.9, 4.2, 4.0, 1.3, 1.3], 0.5, 13)
    texto(s, "PE = partição de equivalência · VL = valor-limite (CT05: quantidades 0, 1 e 999)", 0.7, 6.9, 12, 0.4, 12)
    notas(s, "Mostrar que cada caso tem ID, passos, dados e resultado esperado no relatório (cap. 2).")

    # 4. Automação / demo
    s = novo_slide(prs, "Automação: Selenium + pytest + Page Object", "3 min · demo")
    texto(s, ["Os 10 casos viram 10 testes pytest (um por função, nome começa com o ID).",
              "Page Objects em pages/: o teste diz O QUE fazer; a página sabe COMO.",
              "Cada execução salva print de cada caso e grava resultados.json.",
              "Dados fictícios únicos; a conta criada é excluída ao final (limpeza automática).",
              "Classificação: aprovado · reprovado (comportamento diferente do esperado) · bloqueado (teste não conseguiu observar)."],
          0.5, 1.2, 7.4, 5.5, 16)
    caixa = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.2), Inches(1.4), Inches(4.6), Inches(2.6))
    caixa.fill.solid()
    caixa.fill.fore_color.rgb = RGBColor(0x20, 0x20, 0x20)
    caixa.line.fill.background()
    texto(s, ["# demo ao vivo", "python3 rodar_testes.py", "", "# só um teste:", "python3 -m pytest -v tests/", "test_fluxo2_busca.py"],
          8.4, 1.5, 4.3, 2.4, 14, False, RGBColor(0xA5, 0xF3, 0xA5))
    notas(s, "3 min. Rodar a demo ao vivo (ou mostrar o vídeo de reserva). Explicar o conftest, um Page Object e um teste.")

    # 5. Resultados e métricas
    s = novo_slide(prs, "Resultados e métricas", "2 min")
    c = an["cont"]
    if tem_res:
        cartao(s, 0.6, 1.3, 2.2, 1.5, c["aprovado"], "aprovados", VERDE)
        cartao(s, 3.0, 1.3, 2.2, 1.5, c["reprovado"], "reprovados", VERMELHO)
        cartao(s, 5.4, 1.3, 2.2, 1.5, c["bloqueado"], "bloqueados", AMARELO)
        cartao(s, 7.8, 1.3, 2.4, 1.5, f"{an['perc']}%", "taxa de aprovação", AZUL)
        cartao(s, 10.4, 1.3, 2.4, 1.5, f"{len(an['ca_ok'])}/{len(CRITERIOS)}", "critérios 100% aprovados", AZUL)
        dados = CategoryChartData()
        dados.categories = [f"F{f}" for f in FLUXOS]
        for st in ("aprovado", "reprovado", "bloqueado"):
            dados.add_series(st, [sum(1 for k in CASOS if k["fluxo"] == f and an["status"][k["id"]] == st) for f in FLUXOS])
        grafico = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(0.6), Inches(3.1), Inches(6.2), Inches(4.0), dados).chart
        grafico.has_legend = True
        grafico.legend.position = XL_LEGEND_POSITION.BOTTOM
        grafico.legend.include_in_layout = False
        for serie, cor in zip(grafico.series, (VERDE, VERMELHO, AMARELO)):
            serie.format.fill.solid()
            serie.format.fill.fore_color.rgb = cor
        grafico.has_title = True
        grafico.chart_title.text_frame.text = "Casos por fluxo (F1 a F5)"
        tabela(s, ["Caso", "Resultado"], [[k["id"] + " " + k["titulo"], an["status"][k["id"]]] for k in CASOS],
               7.1, 3.1, [3.7, 1.9], 0.36, 11, col_status=1)
    else:
        texto(s, ["Resultados pendentes.", "Execute: python3 rodar_testes.py", "Este slide é preenchido automaticamente com os números reais."],
              0.8, 2.0, 11.5, 3, 24, True, AZUL)
    notas(s, "2 min (junto com defeitos). Métricas: % aprovados, cobertura dos critérios, defeitos por fluxo. "
             "Reprovado/bloqueado nunca contam como aprovado.")

    # 6. Defeitos
    s = novo_slide(prs, "Defeitos encontrados", "2 min")
    if not tem_res:
        texto(s, "Pendente: execute a suíte para listar os defeitos com evidência.", 0.8, 2.0, 11.5, 2, 24, True, AZUL)
    elif an["defeitos"]:
        tabela(s, ["ID", "Caso", "Severidade (sugerida)", "O que aconteceu"],
               [[d["df"], f"{d['caso']['id']} {d['caso']['titulo']}", d["caso"]["severidade"],
                 (d["info"].get("mensagem") or "ver evidência")[:110]] for d in an["defeitos"]],
               0.5, 1.3, [0.8, 3.0, 1.9, 6.8], 0.6, 12)
        texto(s, "Severidade sugerida automaticamente: confirmar manualmente antes da entrega.", 0.5, 6.9, 12, 0.4, 12)
    else:
        texto(s, ["Nenhum caso reprovado nesta execução.",
                  "Isso não prova ausência de defeitos: só mostra que os cenários testados se comportaram como esperado."],
              0.8, 2.0, 11.5, 3, 24, True, AZUL)
    if tem_res and an["bloqueados"]:
        texto(s, "Bloqueados (investigar): " + ", ".join(k["id"] for k in an["bloqueados"]), 0.5, 6.5, 12, 0.4, 13, True, AMARELO)
    notas(s, "Mostrar o print de evidência de cada defeito e explicar passos, esperado e obtido.")

    # 7. Ética
    s = novo_slide(prs, "Ética: quem é prejudicado?", "3 min")
    if tem_res and an["defeitos"]:
        linhas = [[d["df"], d["caso"]["impacto"][0], d["caso"]["impacto"][1], d["caso"]["impacto"][2]] for d in an["defeitos"]]
        tabela(s, ["Defeito", "Quem", "Como", "Norma a verificar"], linhas, 0.5, 1.3, [0.9, 2.2, 5.6, 3.7], 0.7, 12)
    else:
        texto(s, "Riscos analisados (preventivo):", 0.5, 1.2, 12, 0.4, 16, True, AZUL)
        tabela(s, ["Situação", "Quem", "Impacto"], [list(r) for r in RISCOS_GERAIS], 0.5, 1.7, [3.3, 2.2, 6.8], 0.8, 12)
    notas(s, "3 min (junto com recomendações). Partir do que o teste encontrou: quem sofre com cada defeito e por quê. "
             "Citar LGPD (necessidade, eliminação, segurança) e CDC (informação correta, preço) como pontos a verificar.")

    # 8. Recomendações + regras
    s = novo_slide(prs, "Recomendações e boas práticas", "")
    recs = list(RECOMENDACOES_GERAIS)
    if tem_res:
        recs += [f"{d['df']}: {d['caso']['recomendacao']}" for d in an["defeitos"]]
    texto(s, recs[:8], 0.5, 1.2, 7.4, 5.8, 15)
    texto(s, "Como trabalhamos (regras do A3)", 8.2, 1.2, 4.6, 0.4, 16, True, AZUL)
    texto(s, ["Só o site do case, sem teste de carga.", "Somente dados fictícios.",
              "Relato honesto: teste que falha fica no relatório.", "IA declarada: usada no código e nos textos-base."],
          8.2, 1.7, 4.6, 4, 14)

    # 9. Encerramento
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fundo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    fundo.fill.solid()
    fundo.fill.fore_color.rgb = AZUL
    fundo.line.fill.background()
    texto(s, "Perguntas?", 0.8, 2.6, 11.5, 1.2, 54, True, BRANCO, PP_ALIGN.CENTER)
    texto(s, "Grupo 5 · Automation Exercise · USJT 2026/2", 0.8, 4.2, 11.5, 0.6, 18, False, AZUL_CLARO, PP_ALIGN.CENTER)
    notas(s, "5 min de perguntas. O professor escolhe quem responde: todos devem saber explicar o código.")

    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / "Slides_A3_Grupo_5_Automation_Exercise.pptx"
    prs.save(str(destino))
    print(f"Slides gerados: {destino}")
    if not tem_res:
        print("(sem resultados: slides de resultados marcados como pendentes)")


if __name__ == "__main__":
    main()
