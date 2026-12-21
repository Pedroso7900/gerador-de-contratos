"""Small in-app feedback helpers for view actions."""

import flet as ft


def show_message(message: str) -> None:
    ft.context.page.show_dialog(ft.SnackBar(ft.Text(message)))
