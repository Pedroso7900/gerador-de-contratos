"""Modal form to add a complete contract record directly to the database."""

from dataclasses import replace
import logging

import flet as ft

import theme
from components.contract_fields import ContractFields
from components.screen import PrimaryAction, Screen
from contracts import ContractDraft, draft_to_record, validate
from state import StateContext

log = logging.getLogger(f"app.{__name__}")


@ft.component
def DatabaseAddScreen():
    state = ft.use_context(StateContext)
    page = ft.context.page
    draft, set_draft = ft.use_state(lambda: ContractDraft())
    feedback, set_feedback = ft.use_state("")
    errors = validate(draft, require_id=True)

    def edit(**changes):
        set_draft(lambda current: replace(current, **changes))

    async def add_record():
        current_errors = validate(draft, require_id=True)
        if current_errors:
            return
        if state.record_by_id(draft.record_id.strip()):
            set_feedback("Este ID já existe. Informe um ID diferente.")
            return
        set_feedback("")
        record = draft_to_record(draft, state.selected_template, draft.record_id)
        try:
            await state.add_record(record)
            page.navigate("/database")
        except Exception:
            log.exception("Could not add a database record")
            set_feedback("O registro não pôde ser salvo. Tente novamente.")

    can_add = not errors and state.status == "ready"
    body = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L, controls=[
        ft.Text("Adicionar item", theme_style=theme.Text.DISPLAY),
        ft.Text("Informe um ID exclusivo e os dados do contrato para cadastrar o registro.", color=ft.Colors.ON_SURFACE_VARIANT),
        ContractFields(draft, edit, errors, require_id=True),
        ft.Text(feedback, color=ft.Colors.ERROR, visible=bool(feedback)),
    ])
    return Screen(
        "Novo registro",
        body,
        modal=True,
        primary=PrimaryAction("Adicionar registro", ft.Icons.ADD, add_record, disabled=not can_add),
    )
