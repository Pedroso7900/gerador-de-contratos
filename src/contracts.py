"""Contract records and validation rules for the financing form."""

from dataclasses import dataclass
from datetime import date, datetime
import re


@dataclass(frozen=True)
class ContractDraft:
    record_id: str = ""
    buyer_name: str = ""
    company_name: str = ""
    truck_model: str = ""
    truck_year: str = ""
    vin: str = ""
    financed_amount: str = ""
    interest_rate: str = ""
    term_years: str = ""
    contract_date: str = date.today().strftime("%d/%m/%Y")


@dataclass(frozen=True)
class ContractRecord:
    record_id: str
    buyer_name: str
    company_name: str
    truck_model: str
    truck_year: str
    vin: str
    financed_amount: str
    interest_rate: str
    term_years: str
    contract_date: str
    template_id: str


TEMPLATES = {
    "template_1": ("Template 1 · Clássico", "Estrutura tradicional, com cláusulas organizadas por seção."),
    "template_2": ("Template 2 · Executivo", "Apresentação objetiva para operações comerciais."),
    "template_3": ("Template 3 · Detalhado", "Inclui um resumo ampliado das condições financeiras."),
}


def validate(draft: ContractDraft, require_id: bool = False) -> dict[str, str]:
    errors: dict[str, str] = {}
    required = {
        "buyer_name": (draft.buyer_name, "Informe o nome do comprador."),
        "company_name": (draft.company_name, "Informe a empresa vendedora."),
        "truck_model": (draft.truck_model, "Informe a marca e o modelo do caminhão."),
        "truck_year": (draft.truck_year, "Informe o ano do caminhão."),
        "vin": (draft.vin, "Informe o chassi/VIN."),
        "financed_amount": (draft.financed_amount, "Informe o valor financiado."),
        "interest_rate": (draft.interest_rate, "Informe a taxa de juros."),
        "term_years": (draft.term_years, "Informe o prazo em anos."),
        "contract_date": (draft.contract_date, "Selecione a data do contrato."),
    }
    if require_id:
        required["record_id"] = (draft.record_id, "Informe o ID do registro.")
    for field, (value, message) in required.items():
        if not value.strip():
            errors[field] = message

    for field, value, label in (
        ("financed_amount", draft.financed_amount, "Use apenas números e ponto decimal (ex.: 125000.50)."),
        ("interest_rate", draft.interest_rate, "Use apenas números e ponto decimal (ex.: 7.25)."),
    ):
        if value and not re.fullmatch(r"\d+(?:\.\d{1,2})?", value):
            errors[field] = label
    if re.fullmatch(r"\d+(?:\.\d{1,2})?", draft.financed_amount) and float(draft.financed_amount) <= 0:
        errors["financed_amount"] = "O valor financiado deve ser maior que zero."

    if draft.term_years and not re.fullmatch(r"\d{1,2}", draft.term_years):
        errors["term_years"] = "Informe somente números inteiros para o prazo."
    elif draft.term_years and int(draft.term_years) < 1:
        errors["term_years"] = "O prazo mínimo é de 1 ano."

    if draft.truck_year and not re.fullmatch(r"\d{4}", draft.truck_year):
        errors["truck_year"] = "Informe um ano com quatro dígitos."
    elif draft.truck_year and int(draft.truck_year) < 1900:
        errors["truck_year"] = "Confira o ano informado."

    if draft.contract_date:
        try:
            datetime.strptime(draft.contract_date.strip(), "%d/%m/%Y")
        except ValueError:
            errors["contract_date"] = "Use o formato DD/MM/AAAA ou selecione uma data."
    return errors


def draft_to_record(draft: ContractDraft, template_id: str, record_id: str) -> ContractRecord:
    normalized_date = datetime.strptime(draft.contract_date.strip(), "%d/%m/%Y").date().isoformat()
    return ContractRecord(
        record_id=record_id.strip(),
        buyer_name=draft.buyer_name.strip(),
        company_name=draft.company_name.strip(),
        truck_model=draft.truck_model.strip(),
        truck_year=draft.truck_year.strip(),
        vin=draft.vin.strip().upper(),
        financed_amount=draft.financed_amount.strip(),
        interest_rate=draft.interest_rate.strip(),
        term_years=draft.term_years.strip(),
        contract_date=normalized_date,
        template_id=template_id,
    )


def record_to_draft(record: ContractRecord) -> ContractDraft:
    return ContractDraft(
        record_id=record.record_id,
        buyer_name=record.buyer_name,
        company_name=record.company_name,
        truck_model=record.truck_model,
        truck_year=record.truck_year,
        vin=record.vin,
        financed_amount=record.financed_amount,
        interest_rate=record.interest_rate,
        term_years=record.term_years,
        contract_date=date.fromisoformat(record.contract_date).strftime("%d/%m/%Y"),
    )
