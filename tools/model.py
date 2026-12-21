"""Regenerate the demonstration Word file from the repository root."""

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

doc = Document()
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = section.right_margin = Cm(1.95)
section.top_margin = section.bottom_margin = Cm(2.1)
for style, size, color, bold in [
    ("Normal", 11, "20374D", False),
    ("Title", 24, "122D47", True),
    ("Heading 1", 14, "106A70", True),
    ("Subtitle", 10, "106A70", True),
    ("Footer", 9, "526578", False),
]:
    s = doc.styles[style]
    s.font.name = "Arial"
    s.font.size = Pt(size)
    s.font.color.rgb = RGBColor.from_string(color)
    s.font.bold = bold
    s.paragraph_format.space_after = Pt(7)
    s.paragraph_format.space_before = Pt(12 if style == "Heading 1" else 0)
    s.paragraph_format.line_spacing = 1.16

head = section.header.paragraphs[0]
head.style = "Subtitle"
head.text = "SIMULAÇÃO     /     CRÉDITO PARA VEÍCULOS E EQUIPAMENTOS"
p = doc.add_paragraph
p("Contrato de financiamento", "Title")
p("Registro   {{{registro}}}      •      Data   {{{data}}}", "Subtitle")
p("1. Partes e objeto", "Heading 1")
p(
    "{{{empresa}}}, representada por {{{representante}}}, e {{{comprador}}}, na qualidade de parte compradora, simulam a aquisição financiada do bem descrito abaixo."
)
p(
    "Modelo: {{{veiculo}}}     •     Ano: {{{ano}}}     •     Chassi ou série: {{{chassi}}}"
)
p("2. Condições do financiamento", "Heading 1")
table = doc.add_table(rows=0, cols=2)
for label, val in [
    ("Valor financiado", "R$ {{{valor}}}"),
    ("Taxa anual de juros", "{{{juros}}}%"),
    ("Prazo total em anos", "{{{prazo}}}"),
    ("Meses até a primeira parcela", "{{{carencia}}}"),
]:
    a, b = table.add_row().cells
    sh = OxmlElement("w:shd")
    sh.set(qn("w:fill"), "E4F2F2")
    a._tc.get_or_add_tcPr().append(sh)
    for c, text in [(a, label), (b, val)]:
        para = c.paragraphs[0]
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)
        para.add_run(text).bold = c is a
p("3. Pagamento e entrega", "Heading 1")
p(
    "Nesta simulação, o intervalo até a primeira parcela começa na data do contrato. As demais parcelas vencem mensalmente. A entrega do bem ocorre após a conferência do modelo, do ano e do número de identificação."
)
p("4. Aceite simulado", "Heading 1")
p(
    "As partes conferem os dados acima apenas para testar o preenchimento automático. Este exemplo não constitui oferta de crédito nem cria obrigação de pagamento."
)
p("_____________________________                 _____________________________")
p("Comprador: {{{comprador}}}      •      Representante: {{{representante}}}")
section.footer.paragraphs[
    0
].text = "DOCUMENTO FICTÍCIO     /     SEM VALOR JURÍDICO     /     USO DEMONSTRATIVO"
out = Path("modelos/Financiamento.docx")
out.parent.mkdir(exist_ok=True)
doc.save(out)
