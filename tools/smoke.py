"""Open a temporary Flet session and exercise actual controls with isolated data."""

import sys
import tempfile
import time
import traceback
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import flet as ft

import main
from storage import Storage

passed = False


def check(page):
    global passed
    with tempfile.TemporaryDirectory() as path:
        db = Storage(path)
        main.Storage = lambda: db

        def walk(control):
            yield control
            for child in control._get_children():
                yield from walk(child)

        def click(text):
            control = next(
                c
                for c in walk(page)
                if getattr(c, "text", None) == text and hasattr(c, "on_click")
            )
            control.on_click(SimpleNamespace(control=control))

        try:
            main.main(page)
            time.sleep(1)
            click("Preencher exemplo")
            click("Gerar contrato")
            assert len(db.history()) == 1
            click("Fechar")
            for i in (1, 2, 3, 0):
                nav = page.navigation_bar
                nav.selected_index = i
                nav.on_change(None)
                time.sleep(0.4)
            passed = True
        except Exception:
            traceback.print_exc()
        finally:
            page.window.destroy()


if __name__ == "__main__":
    ft.app(target=check, host="127.0.0.1")
    if not passed:
        raise SystemExit("Falha no teste da janela.")
    print("Flet OK")
