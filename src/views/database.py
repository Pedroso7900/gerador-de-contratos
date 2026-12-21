"""Database overview, table, and record-management actions."""

import logging

import flet as ft

import theme
from components.feedback import show_message
from components.screen import Screen
from components.states import EmptyState, ErrorState, LoadingState
from contracts import ContractRecord
from state import StateContext

log = logging.getLogger(f"app.{__name__}")


@ft.component
def DatabaseScreen():
    state = ft.use_context(StateContext)
    body = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L, controls=[
        ft.Row(spacing=theme.Space.M, controls=[
            ft.Icon(ft.Icons.STORAGE, size=36, color=ft.Colors.PRIMARY),
            ft.Column(tight=True, spacing=theme.Space.XS, controls=[
                ft.Text("Database", theme_style=theme.Text.DISPLAY),
                ft.Text(f"{len(state.records)} registro(s) salvos neste dispositivo", color=ft.Colors.ON_SURFACE_VARIANT),
            ]),
        ]),
        DatabaseTable(),
        ft.Text("Ações do banco de dados", theme_style=theme.Text.TITLE),
        DatabaseActions(),
    ])
    return Screen("Database", body, tab="/database")


@ft.component
def DatabaseTable():
    state = ft.use_context(StateContext)
    if state.status == "loading":
        return LoadingState()
    if state.status == "error":
        return ErrorState("Não foi possível carregar o banco de dados.", on_retry=state.load)
    if not state.records:
        return EmptyState(
            ft.Icons.TABLE_ROWS,
            "Nenhum registro salvo",
            "Gere um contrato ou adicione um item para começar.",
        )
    return ft.Row(scroll=ft.ScrollMode.AUTO, controls=[_contract_table(state.records)])


def _contract_table(records: list[ContractRecord]) -> ft.DataTable:
    columns = ["ID", "Comprador", "Empresa", "Caminhão", "Chassi / VIN", "Valor", "Juros", "Prazo", "Data"]
    return ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text(label), numeric=label in {"Valor", "Juros", "Prazo"})
            for label in columns
        ],
        rows=[
            ft.DataRow(cells=[
                ft.DataCell(ft.Text(record.record_id)),
                ft.DataCell(ft.Text(record.buyer_name)),
                ft.DataCell(ft.Text(record.company_name)),
                ft.DataCell(ft.Text(f"{record.truck_model} · {record.truck_year}")),
                ft.DataCell(ft.Text(record.vin)),
                ft.DataCell(ft.Text(f"R$ {record.financed_amount}")),
                ft.DataCell(ft.Text(f"{record.interest_rate}%")),
                ft.DataCell(ft.Text(f"{record.term_years} anos")),
                ft.DataCell(ft.Text(record.contract_date)),
            ])
            for record in records
        ],
        heading_row_color=ft.Colors.with_opacity(0.08, ft.Colors.PRIMARY),
        column_spacing=theme.Space.L,
    )


@ft.component
def DatabaseActions():
    state = ft.use_context(StateContext)
    page = ft.context.page
    remove_value, set_remove_value = ft.use_state("")
    delete_id, set_delete_id = ft.use_state("")

    async def confirm_remove():
        target = delete_id
        set_delete_id("")
        try:
            if await state.remove_record(target):
                show_message(f"Registro {target} removido.")
            else:
                show_message("Não foi encontrado um registro com esse ID.")
        except Exception:
            log.exception("Could not remove database record")
            show_message("O registro não pôde ser removido.")

    ft.use_dialog(
        ft.AlertDialog(
            modal=True,
            title=ft.Text("Remover registro?"),
            content=ft.Text(f"O registro {delete_id} será removido do banco local."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda: set_delete_id("")),
                ft.FilledButton("Remover", on_click=confirm_remove),
            ],
            on_dismiss=lambda: set_delete_id(""),
        )
        if delete_id
        else None
    )
    return ft.Row(spacing=theme.Space.L, controls=[
        ft.Container(
            expand=True,
            padding=theme.Space.L,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=theme.Radius.M,
            content=ft.Column(spacing=theme.Space.M, controls=[
                ft.Row(spacing=theme.Space.S, controls=[
                    ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, color=ft.Colors.PRIMARY),
                    ft.Text("Adicionar item", theme_style=theme.Text.TITLE),
                ]),
                ft.Text("Cadastre um contrato e defina seu ID para localizar o registro depois.", color=ft.Colors.ON_SURFACE_VARIANT),
                ft.FilledButton("Adicionar ao banco", icon=ft.Icons.ADD, on_click=lambda: page.navigate("/database/new")),
            ]),
        ),
        ft.Container(
            expand=True,
            padding=theme.Space.L,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=theme.Radius.M,
            content=ft.Column(spacing=theme.Space.M, controls=[
                ft.Row(spacing=theme.Space.S, controls=[
                    ft.Icon(ft.Icons.DELETE_OUTLINE, color=ft.Colors.ERROR),
                    ft.Text("Remover item", theme_style=theme.Text.TITLE),
                ]),
                ft.TextField(
                    label="ID do registro",
                    value=remove_value,
                    hint_text="Informe o ID exato",
                    on_change=lambda e: set_remove_value(e.control.value),
                    on_submit=lambda: set_delete_id(remove_value.strip()) if remove_value.strip() else None,
                ),
                ft.OutlinedButton(
                    "Buscar e remover",
                    icon=ft.Icons.DELETE,
                    disabled=not remove_value.strip(),
                    on_click=lambda: set_delete_id(remove_value.strip()),
                ),
            ]),
        ),
    ])
