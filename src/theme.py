"""Design tokens. Views use these names, never raw colours, sizes or paddings."""

import flet as ft

SEED = "#136A72"  # teal: commercial vehicles and durable financing


class Space:
    XS = 4
    S = 8
    M = 12
    L = 16
    XL = 24
    XXL = 32


class Radius:
    S = 8
    M = 12
    L = 16


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL  # big numbers
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM  # section and row titles
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM  # captions, secondary info


MAX_CONTENT_WIDTH = 1120  # comfortable workspace width on desktop
COMPACT_BREAKPOINT = 600  # below: bottom NavigationBar + FAB; above: NavigationRail


def build_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=SEED)


def build_dark_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=SEED)
