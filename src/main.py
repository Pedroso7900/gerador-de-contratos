import json
import os
import sqlite3
import subprocess
import sys
import threading
from datetime import date
from pathlib import Path

import flet as ft

from contracts import DEMO, FIELDS, validate
from docx_export import generate, read_model, replace
from storage import Storage

NAVY = "#122E48"
TEAL = "#096D73"
MUTED = "#496579"
IC = ft.Icons


def card(*controls):
    return ft.Container(
        ft.Column(
            list(controls),
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        bgcolor="white",
        padding=20,
        border_radius=15,
        border=ft.border.all(1, "#DCE6EC"),
    )


def title(text):
    return ft.Text(text, size=17, weight="bold", color=NAVY)


def note(text):
    return ft.Text(text, color=MUTED, size=13, selectable=True)


def field(label):
    return ft.TextField(
        label=label,
        border_radius=9,
        border_color="#AEC4D0",
        focused_border_color=TEAL,
        bgcolor="#FAFCFD",
        text_size=14,
        max_length=None,
    )


def grid(*items):
    for item in items:
        item.col = {"xs": 12, "sm": 6, "lg": 12 // len(items)}
    return ft.ResponsiveRow(list(items), spacing=14, run_spacing=14)


def main(page: ft.Page):
    page.title = "Gerador de contratos"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=TEAL)
    page.bgcolor = "#EFF4F7"
    page.padding = 0
    page.window.width = 1100
    page.window.height = 875
    page.window.min_width = 460
    db = Storage()
    fields = {k: field(label) for k, label in FIELDS.items()}
    fields["data"].value = date.today().strftime("%d/%m/%Y")
    company, model = field("Empresa"), field("Modelo do bem")
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=14,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    lock = threading.Lock()

    def message(text):
        page.open(ft.SnackBar(ft.Text(str(text)), duration=5000))

    def open_file(path):
        try:
            if not Path(path).exists():
                raise FileNotFoundError("Arquivo ou pasta não encontrado.")
            if sys.platform == "win32":
                os.startfile(path)
            else:
                subprocess.Popen(
                    ["open" if sys.platform == "darwin" else "xdg-open", str(path)]
                )
        except OSError as exc:
            message(exc)

    def open_button(label, path, icon):
        return ft.OutlinedButton(label, icon=icon, on_click=lambda e: open_file(path))

    def dialog(name, content, actions):
        box = ft.AlertDialog(
            modal=True, title=title(name), content=content, actions=actions
        )
        box.actions.append(ft.TextButton("Fechar", on_click=lambda e: page.close(box)))
        page.open(box)
        return box

    def remove(table, key, name):
        def confirm(e):
            page.close(box)
            db.remove(table, key)
            refresh()

        box = dialog(
            "Remover " + name + "?",
            ft.Text(
                "Os arquivos no computador e os demais registros serão preservados."
            ),
            [ft.FilledButton("Remover", on_click=confirm)],
        )

    def choose_template(path):
        try:
            if path:
                replace(read_model(Path(path)))
            db.set("template", path)
            refresh()
        except Exception as exc:
            message(exc)

    def selected(e):
        if e.files:
            choose_template(e.files[0].path)

    def directory(e):
        if e.path:
            db.set("output", e.path)
            refresh()

    picker = ft.FilePicker(on_result=selected)
    folder = ft.FilePicker(on_result=directory)
    page.overlay.extend([picker, folder])

    def settings():
        path, out = db.settings()
        try:
            info = note(
                "Chaves encontradas  •  " + ", ".join(replace(read_model(path)))
            )
        except Exception as exc:
            info = ft.Text(str(exc), color="#AA342E")
        return [
            card(
                title("Modelo Word ativo"),
                note(str(path)),
                info,
                ft.Row(
                    [
                        ft.FilledButton(
                            "Selecionar DOCX",
                            icon=IC.FOLDER_OPEN,
                            on_click=lambda e: picker.pick_files(
                                file_type=ft.FilePickerFileType.CUSTOM,
                                allowed_extensions=["docx"],
                            ),
                        ),
                        open_button("Abrir modelo", path, IC.DESCRIPTION_OUTLINED),
                        ft.TextButton(
                            "Usar exemplo", on_click=lambda e: choose_template("")
                        ),
                    ],
                    wrap=True,
                ),
            ),
            card(
                title("Pasta dos contratos"),
                note(str(out)),
                ft.Row(
                    [
                        ft.OutlinedButton(
                            "Escolher pasta",
                            icon=IC.FOLDER_OPEN,
                            on_click=lambda e: folder.get_directory_path(),
                        )
                    ]
                ),
            ),
            card(
                title("Como criar seu modelo"),
                note(
                    "Salve uma cópia do exemplo e edite o texto no Word. Use três chaves de cada lado. Inclua R$ e % no próprio texto."
                ),
                ft.Text(
                    "   ".join("{{{" + key + "}}}" for key in [*FIELDS, "registro"]),
                    selectable=True,
                    color=TEAL,
                ),
                note(
                    "Com LibreOffice, o PDF usa o layout do DOCX. Sem ele, a conversão simplificada atende a textos e tabelas simples."
                ),
            ),
        ]

    def add_vehicle(e):
        try:
            db.add(company.value or "", model.value or "")
            company.value = model.value = ""
            refresh()
        except sqlite3.IntegrityError:
            message("Esse modelo já está cadastrado para a empresa.")
        except ValueError as exc:
            message(exc)

    def catalog():
        rows = db.vehicles()
        return [
            card(
                title("Adicionar ao catálogo"),
                grid(company, model),
                ft.Row(
                    [ft.FilledButton("Cadastrar", icon=IC.ADD, on_click=add_vehicle)]
                ),
            ),
            card(
                title(f"Veículos e equipamentos  ·  {len(rows)}"),
                *[
                    ft.Row(
                        [
                            ft.Icon(IC.LOCAL_SHIPPING_OUTLINED, color=TEAL),
                            ft.Text(
                                r["company"] + "  /  " + r["model"],
                                expand=True,
                                color=NAVY,
                            ),
                            ft.IconButton(
                                IC.DELETE_OUTLINE,
                                tooltip="Remover do catálogo",
                                on_click=lambda e, r=r: remove(
                                    "vehicles", r["id"], r["model"]
                                ),
                            ),
                        ]
                    )
                    for r in rows
                ],
            ),
        ]

    def reuse(row):
        data = json.loads(row["details"])
        for key, f in fields.items():
            f.value = data[key]
            f.error_text = None
        nav.selected_index = 0
        refresh()

    def history():
        result = []
        for r in db.history():
            data = json.loads(r["details"])
            result.append(
                card(
                    title(r["buyer"] + "   /   " + r["company"] + " " + r["model"]),
                    note(
                        f"{data['data']}    •    {r['id']}    •    R$ {data['valor']}    •    {data['juros']}% a.a.    •    {data['prazo']} ano(s)"
                    ),
                    note(
                        "Modelo: "
                        + r["template"]
                        + "\nArquivos: "
                        + str(Path(r["pdf"]).parent)
                        + "   •   "
                        + r["engine"]
                    ),
                    ft.Row(
                        [
                            open_button("Word", r["docx"], IC.DESCRIPTION_OUTLINED),
                            open_button("PDF", r["pdf"], IC.PICTURE_AS_PDF),
                            ft.TextButton(
                                "Reutilizar dados", on_click=lambda e, r=r: reuse(r)
                            ),
                            ft.IconButton(
                                IC.DELETE_OUTLINE,
                                tooltip="Remover do histórico",
                                on_click=lambda e, r=r: remove(
                                    "contracts", r["id"], r["id"]
                                ),
                            ),
                        ],
                        wrap=True,
                    ),
                )
            )
        return result or [
            card(
                title("Nenhum contrato gerado"),
                note("Os próximos contratos ficarão disponíveis aqui."),
            )
        ]

    def submit(e):
        if not lock.acquire(False):
            return
        button = e.control
        try:
            data = {k: (f.value or "").strip() for k, f in fields.items()}
            errors = validate(data)
            for k, f in fields.items():
                f.error_text = errors.get(k)
            if errors:
                message("Revise os campos indicados no formulário.")
                return
            button.disabled = True
            button.text = "Gerando…"
            nav.disabled = True
            page.update()
            word, pdf, engine = generate(db, data)
            dialog(
                "Contrato gerado",
                note(f"{word.stem}  •  {engine}\n{word.parent}"),
                [
                    open_button("Word", word, IC.DESCRIPTION_OUTLINED),
                    open_button("PDF", pdf, IC.PICTURE_AS_PDF),
                    open_button("Pasta", word.parent, IC.FOLDER_OPEN),
                ],
            )
        except Exception as exc:
            message("Não foi possível gerar. " + str(exc))
        finally:
            button.disabled = False
            button.text = "Gerar contrato"
            nav.disabled = False
            lock.release()
            page.update()

    def home():
        path, out = db.settings()
        vehicles = {str(r["id"]): r for r in db.vehicles()}

        def select(e):
            r = vehicles[e.control.value]
            fields["empresa"].value = r["company"]
            fields["veiculo"].value = r["model"]
            fields["empresa"].error_text = fields["veiculo"].error_text = None
            page.update()

        dropdown = ft.Dropdown(
            label="Escolher do catálogo ou preencher abaixo",
            options=[
                ft.dropdown.Option(k, r["company"] + "  /  " + r["model"])
                for k, r in vehicles.items()
            ],
            on_change=select,
            disabled=not vehicles,
        )

        def fill(demo):
            values = (
                dict(DEMO, empresa="Volvo", veiculo="FH 540")
                if demo
                else {"data": date.today().strftime("%d/%m/%Y")}
            )
            dropdown.value = None
            for k, f in fields.items():
                f.value = values.get(k, "")
                f.error_text = None
            page.update()

        def group(*keys):
            return grid(*(fields[k] for k in keys))

        return [
            ft.Row(
                [
                    ft.OutlinedButton(
                        "Preencher exemplo",
                        icon=IC.AUTO_FIX_HIGH,
                        on_click=lambda e: fill(True),
                    ),
                    ft.TextButton("Limpar", on_click=lambda e: fill(False)),
                    note("Modelo ativo  /  " + path.name),
                ],
                wrap=True,
            ),
            card(title("01    Partes"), group("comprador", "representante")),
            card(
                title("02    Veículo ou equipamento"),
                dropdown,
                group("empresa", "veiculo", "ano", "chassi"),
            ),
            card(
                title("03    Financiamento"),
                group("valor", "juros", "prazo", "carencia"),
                group("data"),
                ft.Row(
                    [
                        ft.FilledButton(
                            "Gerar contrato",
                            icon=IC.DESCRIPTION_OUTLINED,
                            on_click=submit,
                            height=46,
                        ),
                        ft.Text(
                            "DOCX + PDF   /   " + str(out),
                            expand=True,
                            color=MUTED,
                            size=12,
                        ),
                    ]
                ),
            ),
        ]

    def refresh(e=None):
        body.controls = [
            ft.Container(height=2),
            *(home, settings, catalog, history)[nav.selected_index](),
            ft.Container(height=12),
        ]
        page.update()
        body.scroll_to(offset=0)

    nav = ft.NavigationBar(
        selected_index=0,
        on_change=refresh,
        bgcolor="white",
        indicator_color="#CBEDEC",
        destinations=[
            ft.NavigationBarDestination(icon=icon, label=label)
            for icon, label in [
                (IC.EDIT_NOTE, "Contrato"),
                (IC.ARTICLE_OUTLINED, "Modelos"),
                (IC.LOCAL_SHIPPING_OUTLINED, "Catálogo"),
                (IC.HISTORY, "Histórico"),
            ]
        ],
    )
    page.navigation_bar = nav
    page.add(
        ft.Container(
            ft.Row(
                [
                    ft.Icon(IC.LOCAL_SHIPPING_OUTLINED, color="#8CE2D5", size=34),
                    ft.Column(
                        [
                            ft.Text(
                                "Gerador de contratos",
                                size=22,
                                weight="bold",
                                color="white",
                            ),
                            ft.Text(
                                "Financiamento de veículos e equipamentos",
                                size=13,
                                color="#CEE2ED",
                            ),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                ]
            ),
            bgcolor=NAVY,
            padding=ft.padding.symmetric(horizontal=26, vertical=16),
        ),
        ft.Container(body, expand=True, padding=ft.padding.symmetric(horizontal=22)),
    )
    refresh()


if __name__ == "__main__":
    ft.app(target=main, host="127.0.0.1")
