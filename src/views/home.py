"""Contract creation screen."""

from dataclasses import replace
from datetime import date
import logging
import uuid

import flet as ft

import theme
from components.contract_fields import ContractFields
from components.feedback import show_message
from components.screen import PrimaryAction, Screen
from contracts import ContractDraft, draft_to_record, validate
from docx_export import build_contract_docx
from state import StateContext

log = logging.getLogger(f"app.{__name__}")


@ft.component
def HomeScreen():
    state = ft.use_context(StateContext)
    draft, set_draft = ft.use_state(lambda: ContractDraft())
    saving, set_saving = ft.use_state(False)
    export_error, set_export_error = ft.use_state("")
    errors = validate(draft)

    def edit(**changes):
        set_draft(lambda previous: replace(previous, **changes))

    async def generate():
        if validate(draft) or state.status != "ready" or saving:
            return
        set_saving(True)
        set_export_error("")
        record_id = f"CTR-{date.today().year}-{uuid.uuid4().hex[:8].upper()}"
        record = draft_to_record(draft, state.selected_template, record_id)
        try:
            path = await state.save_document(
                f"contrato_{record_id.lower()}.docx",
                build_contract_docx(record),
            )
            if path:
                await state.add_record(record)
                show_message("Contrato DOCX gerado e registro salvo no database.")
        except Exception as exc:
            log.exception("Contract export failed")
            set_export_error(f"Não foi possível gerar o documento: {exc}")
        finally:
            set_saving(False)

    valid = not errors and state.status == "ready" and not saving
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Container(
                padding=theme.Space.XL,
                border_radius=theme.Radius.L,
                bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.PRIMARY),
                content=ft.Row(spacing=theme.Space.L, controls=[
                    ft.Container(
                        width=64,
                        height=64,
                        alignment=ft.Alignment.CENTER,
                        border_radius=theme.Radius.M,
                        bgcolor=ft.Colors.with_opacity(0.13, ft.Colors.PRIMARY),
                        content=ft.Icon(ft.Icons.LOCAL_SHIPPING, size=34, color=ft.Colors.PRIMARY),
                    ),
                    ft.Column(expand=True, spacing=theme.Space.XS, controls=[
                        ft.Text("Gerador de contratos", theme_style=theme.Text.DISPLAY),
                        ft.Text(
                            "Preencha os dados do comprador, do caminhão e do financiamento para criar um documento DOCX.",
                            theme_style=theme.Text.BODY,
                            color=ft.Colors.ON_SURFACE_VARIANT,
                        ),
                    ]),
                ]),
            ),
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("Novo contrato", theme_style=theme.Text.TITLE),
                ft.Text(
                    f"Template ativo · {state.selected_template.replace('template_', 'Opção ')}",
                    theme_style=theme.Text.LABEL,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
            ]),
            ContractFields(draft, edit, errors),
            ft.Text(
                "As taxas e valores aceitam somente números e ponto decimal. Os erros aparecem enquanto você digita.",
                theme_style=theme.Text.LABEL,
                color=ft.Colors.ON_SURFACE_VARIANT,
            ),
            ft.Text(export_error, color=ft.Colors.ERROR, visible=bool(export_error)),
            ft.Text(
                "Carregando registros salvos…" if state.status == "loading" else "Não foi possível carregar os dados salvos. Tente reabrir o app.",
                color=ft.Colors.ERROR if state.status == "error" else ft.Colors.ON_SURFACE_VARIANT,
                visible=state.status in ("loading", "error"),
            ),
        ],
    )
    return Screen(
        "Início",
        body,
        tab="/",
        primary=PrimaryAction(
            "Gerar contrato" if not saving else "Preparando DOCX…",
            ft.Icons.DESCRIPTION,
            generate,
            disabled=not valid,
        ),
    )
