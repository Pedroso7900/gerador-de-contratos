import re
from datetime import datetime
from decimal import Decimal

FIELDS = {
    "comprador": "Nome do comprador",
    "representante": "Representante da vendedora",
    "empresa": "Empresa vendedora",
    "veiculo": "Modelo",
    "ano": "Ano do bem",
    "chassi": "Chassi ou série",
    "valor": "Valor financiado (R$)",
    "juros": "Juros anuais (%)",
    "prazo": "Prazo (anos)",
    "carencia": "Até a 1ª parcela (meses)",
    "data": "Data (DD/MM/AAAA)",
}
DEMO = dict(
    comprador="Marina de Souza",
    representante="André Lima",
    ano="2026",
    chassi="DEMO0000000000123",
    valor="450.000,00",
    juros="8,50",
    prazo="5",
    carencia="3",
    data="15/06/2026",
)


def number(raw):
    if re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{3})+(?:,[0-9]{1,2})?", raw):
        raw = raw.replace(".", "")
    if not re.fullmatch(r"[0-9]{1,15}(?:[.,][0-9]{1,2})?", raw):
        raise ValueError("Use um número como 125000,50.")
    return Decimal(raw.replace(",", "."))


def validate(data):
    errors = {}
    for k, label in FIELDS.items():
        s = data.get(k, "").strip()
        if not s:
            errors[k] = "Campo obrigatório."
        elif "{{{" in s or "}}}" in s:
            errors[k] = "Remova as chaves do valor."
        elif k in ("valor", "juros"):
            try:
                if k == "valor" and number(s) <= 0:
                    raise ValueError("Informe um valor positivo.")
                number(s)
            except ValueError as exc:
                errors[k] = str(exc)
        elif k == "data":
            try:
                datetime.strptime(s, "%d/%m/%Y")
            except ValueError:
                errors[k] = "Confira a data (DD/MM/AAAA)."
        elif k in ("ano", "prazo", "carencia"):
            low, high = {"ano": (1900, 9999), "prazo": (1, 99), "carencia": (0, 1188)}[
                k
            ]
            if not re.fullmatch("[0-9]{1,4}", s) or not low <= int(s) <= high:
                errors[k] = f"Informe um inteiro de {low} a {high}."
    if not {"prazo", "carencia"} & errors.keys() and int(data["carencia"]) > 12 * int(
        data["prazo"]
    ):
        errors["carencia"] = "O intervalo excede o prazo."
    return errors


def normalize(data):
    values = {k: v.strip() for k, v in data.items()}
    errors = validate(values)
    if errors:
        k = next(iter(errors))
        raise ValueError(f"{FIELDS[k]}: {errors[k]}")
    for key in ("valor", "juros"):
        values[key] = f"{number(values[key]):,.2f}".translate(str.maketrans(".,", ",."))
    values["chassi"] = values["chassi"].upper()
    return values
