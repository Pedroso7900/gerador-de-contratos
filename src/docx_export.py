"""Build a minimal, standards-based DOCX document using Python's standard library."""

from datetime import date
from html import escape
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from contracts import ContractRecord, TEMPLATES


def _paragraph(text: str, style: str | None = None) -> str:
    style_xml = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return (
        f"<w:p>{style_xml}<w:r><w:t xml:space=\"preserve\">"
        f"{escape(text)}</w:t></w:r></w:p>"
    )


def build_contract_docx(record: ContractRecord) -> bytes:
    template_name, _ = TEMPLATES.get(record.template_id, TEMPLATES["template_1"])
    contract_date = date.fromisoformat(record.contract_date).strftime("%d/%m/%Y")
    paragraphs = [
        _paragraph("CONTRATO DE FINANCIAMENTO DE CAMINHÃO", "Title"),
        _paragraph(f"Registro: {record.record_id}    |    {template_name}"),
        _paragraph("1. PARTES", "Heading1"),
        _paragraph(f"Comprador: {record.buyer_name}"),
        _paragraph(f"Empresa vendedora: {record.company_name}"),
        _paragraph("2. BEM FINANCIADO", "Heading1"),
        _paragraph(f"Veículo: {record.truck_model} ({record.truck_year})"),
        _paragraph(f"Chassi / VIN: {record.vin}"),
        _paragraph("3. CONDIÇÕES FINANCEIRAS", "Heading1"),
        _paragraph(f"Valor financiado: R$ {record.financed_amount}"),
        _paragraph(f"Taxa de juros anual: {record.interest_rate}%"),
        _paragraph(f"Prazo: {record.term_years} anos"),
        _paragraph("4. CONDIÇÕES GERAIS", "Heading1"),
        _paragraph(
            {
                "template_1": "As partes registram nesta minuta as condições comerciais acima. Condições de pagamento, garantias, encargos por atraso e demais disposições deverão ser preenchidas e revisadas pelas partes antes da assinatura.",
                "template_2": "Comprador e empresa vendedora confirmam que os dados comerciais deste documento representam os termos acordados para a operação, sujeitos à formalização das condições complementares e assinaturas.",
                "template_3": "As partes deverão formalizar o calendário de pagamentos, a forma de amortização, as garantias aplicáveis, as responsabilidades por tributos e seguros, as condições de quitação antecipada e os procedimentos para inadimplência em instrumento definitivo.",
            }.get(record.template_id, "As partes registram as condições comerciais acima, sujeitas à revisão e formalização antes da assinatura.")
        ),
        _paragraph(f"Data: {contract_date}"),
        _paragraph(""),
        _paragraph("________________________________        ________________________________"),
        _paragraph(f"{record.buyer_name}                                      {record.company_name}"),
    ]
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(paragraphs)}"
        '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>'
        "</w:sectPr></w:body></w:document>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    relationships = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", relationships)
        archive.writestr("word/document.xml", document)
    return output.getvalue()
