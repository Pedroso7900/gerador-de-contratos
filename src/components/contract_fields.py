"""Shared, live-validating fields for creating and registering a contract."""

from datetime import date, datetime
from typing import Callable

import flet as ft

import theme
from contracts import ContractDraft


@ft.component
def ContractFields(
    draft: ContractDraft,
    edit: Callable,
    errors: dict[str, str],
    *,
    require_id: bool = False,
):
    picking_date, set_picking_date = ft.use_state(False)

    try:
        picker_date = datetime.strptime(draft.contract_date, "%d/%m/%Y").date()
    except ValueError:
        picker_date = date.today()

    def picked_date(event):
        set_picking_date(False)
        selected = event.control.value
        if selected:
            edit(contract_date=selected.astimezone().date().strftime("%d/%m/%Y"))

    ft.use_dialog(
        ft.DatePicker(
            value=picker_date,
            first_date=date(1990, 1, 1),
            last_date=date(2100, 12, 31),
            on_change=picked_date,
            on_dismiss=lambda: set_picking_date(False),
        )
        if picking_date
        else None
    )

    def section(title: str, hint: str, fields: list[ft.Control]):
        return ft.Container(
            padding=theme.Space.L,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=theme.Radius.M,
            content=ft.Column(
                spacing=theme.Space.M,
                controls=[
                    ft.Column(
                        tight=True,
                        spacing=theme.Space.XS,
                        controls=[
                            ft.Text(title, theme_style=theme.Text.TITLE),
                            ft.Text(hint, theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                        ],
                    ),
                    *fields,
                ],
            ),
        )

    def text_field(label, key, value, *, keyboard=None, hint=None, read_only=False, on_click=None):
        return ft.TextField(
            label=label,
            value=value,
            hint_text=hint,
            keyboard_type=keyboard,
            read_only=read_only,
            error=errors.get(key),
            on_change=(lambda e: edit(**{key: e.control.value})) if not read_only else None,
            on_click=on_click,
            suffix_icon=ft.Icons.CALENDAR_MONTH if read_only else None,
            expand=True,
        )

    rows: list[ft.Control] = []
    if require_id:
        rows.append(text_field("ID do registro", "record_id", draft.record_id, hint="Ex.: CTR-2026-001"))

    rows.extend([
        section("Partes", "Identifique comprador e empresa vendedora.", [
            ft.Row(spacing=theme.Space.M, controls=[
                text_field("Nome do comprador", "buyer_name", draft.buyer_name),
                text_field("Empresa vendedora", "company_name", draft.company_name),
            ]),
        ]),
        section("Caminhão", "Dados para identificar o veículo financiado.", [
            ft.Row(spacing=theme.Space.M, controls=[
                text_field("Marca e modelo", "truck_model", draft.truck_model),
                text_field("Ano", "truck_year", draft.truck_year, keyboard=ft.KeyboardType.NUMBER, hint="2024"),
            ]),
            text_field("Chassi / VIN", "vin", draft.vin, hint="Número de identificação do veículo"),
        ]),
        section("Condições do financiamento", "Valores numéricos aceitam ponto decimal; vírgulas e letras são inválidas.", [
            ft.Row(spacing=theme.Space.M, controls=[
                text_field("Valor financiado", "financed_amount", draft.financed_amount, keyboard=ft.KeyboardType.NUMBER, hint="125000.00"),
                text_field("Juros anual (%)", "interest_rate", draft.interest_rate, keyboard=ft.KeyboardType.NUMBER, hint="7.25"),
                text_field("Prazo (anos)", "term_years", draft.term_years, keyboard=ft.KeyboardType.NUMBER, hint="5"),
            ]),
            ft.TextField(
                label="Data do financiamento",
                value=draft.contract_date,
                hint_text="DD/MM/AAAA",
                keyboard_type=ft.KeyboardType.DATETIME,
                error=errors.get("contract_date"),
                on_change=lambda e: edit(contract_date=e.control.value),
                suffix=ft.IconButton(
                    icon=ft.Icons.CALENDAR_MONTH,
                    tooltip="Escolher data",
                    on_click=lambda: set_picking_date(True),
                ),
                expand=True,
            ),
        ]),
    ])
    return ft.Column(spacing=theme.Space.M, controls=rows)
