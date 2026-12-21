"""Settings for the contract document template."""

import logging

import flet as ft

import theme
from components.screen import Screen
from contracts import TEMPLATES
from state import StateContext

log = logging.getLogger(f"app.{__name__}")


@ft.component
def ConfigScreen():
    state = ft.use_context(StateContext)
    save_error, set_save_error = ft.use_state("")

    async def choose_template(event):
        template_id = event.control.value
        try:
            await state.set_template(template_id)
            set_save_error("")
        except Exception:
            log.exception("Could not save selected template")
            set_save_error("Não foi possível salvar a opção selecionada.")

    selected_name, selected_description = TEMPLATES.get(
        state.selected_template, TEMPLATES["template_1"]
    )
    body = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L, controls=[
        ft.Row(spacing=theme.Space.M, controls=[
            ft.Icon(ft.Icons.SETTINGS, size=36, color=ft.Colors.PRIMARY),
            ft.Column(tight=True, spacing=theme.Space.XS, controls=[
                ft.Text("Config", theme_style=theme.Text.DISPLAY),
                ft.Text("Escolha o modelo usado nos próximos contratos DOCX.", color=ft.Colors.ON_SURFACE_VARIANT),
            ]),
        ]),
        ft.Container(
            padding=theme.Space.XL,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=theme.Radius.L,
            content=ft.Column(spacing=theme.Space.M, controls=[
                ft.Text("Template do contrato", theme_style=theme.Text.TITLE),
                ft.Text("Selecione uma estrutura de documento. A escolha fica salva neste dispositivo.", color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Dropdown(
                    label="Template",
                    value=state.selected_template,
                    expand=True,
                    options=[ft.DropdownOption(key=key, text=value[0]) for key, value in TEMPLATES.items()],
                    on_select=choose_template,
                ),
                ft.Container(
                    padding=theme.Space.L,
                    border_radius=theme.Radius.M,
                    bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.PRIMARY),
                    content=ft.Column(spacing=theme.Space.XS, controls=[
                        ft.Text(f"Selecionado · {selected_name}", theme_style=theme.Text.TITLE),
                        ft.Text(selected_description, color=ft.Colors.ON_SURFACE_VARIANT),
                    ]),
                ),
                ft.Text(save_error, color=ft.Colors.ERROR, visible=bool(save_error)),
            ]),
        ),
        ft.Text("Opções disponíveis", theme_style=theme.Text.TITLE),
        *[
            ft.Container(
                padding=theme.Space.L,
                border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                border_radius=theme.Radius.M,
                content=ft.Row(spacing=theme.Space.M, controls=[
                    ft.Icon(ft.Icons.DESCRIPTION, color=ft.Colors.PRIMARY),
                    ft.Column(expand=True, spacing=theme.Space.XS, controls=[
                        ft.Text(name, theme_style=theme.Text.TITLE),
                        ft.Text(description, color=ft.Colors.ON_SURFACE_VARIANT),
                    ]),
                    ft.Icon(ft.Icons.CHECK_CIRCLE if key == state.selected_template else ft.Icons.RADIO_BUTTON_UNCHECKED,
                            color=ft.Colors.PRIMARY if key == state.selected_template else ft.Colors.OUTLINE),
                ]),
            )
            for key, (name, description) in TEMPLATES.items()
        ],
    ])
    return Screen("Config", body, tab="/config")
