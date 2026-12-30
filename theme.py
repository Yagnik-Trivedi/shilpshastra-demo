"""Design tokens (from the 'Carved sandstone, ink and vermilion' token sheet) and shared UI pieces."""

import flet as ft

BORDER_RADIUS = 16
BORDER_RADIUS_SM = 8

FONT_FAMILY = "NotoSansGujarati"
# ponytail: one font for everything; the sheet's Source Serif 4 / Noto Serif Gujarati
# headings need two more bundled .ttf files, add them to assets + page.fonts if wanted.

LIGHT = ft.ColorScheme(
    primary="#7A4E2A", on_primary="#FFFFFF",
    primary_container="#F1DCC3", on_primary_container="#3A2410",
    secondary="#3D4E6C", on_secondary="#FFFFFF",
    secondary_container="#DCE3F1", on_secondary_container="#1D2A40",
    tertiary="#A8321C", on_tertiary="#FFFFFF",
    tertiary_container="#F8D9CF", on_tertiary_container="#4A1208",
    error="#B3261E", on_error="#FFFFFF",
    error_container="#F9DEDC", on_error_container="#410E0B",
    surface="#FAF5EA", on_surface="#221A12", on_surface_variant="#5A4A38",
    surface_container_lowest="#FFFDF8", surface_container_low="#F5EEDD",
    surface_container="#F0E7D3", surface_container_high="#EAE0C9",
    surface_container_highest="#E4D9BF",
    inverse_surface="#3A2E24", on_inverse_surface="#F7EEDF", inverse_primary="#E8B98A",
    outline="#8A7355", outline_variant="#D9CCB0",
)

DARK = ft.ColorScheme(
    primary="#E8B98A", on_primary="#3A2410",
    primary_container="#5C3A1D", on_primary_container="#F6DEC4",
    secondary="#B5C6E8", on_secondary="#1D2A40",
    secondary_container="#33445F", on_secondary_container="#DCE3F1",
    tertiary="#FF9A85", on_tertiary="#4A1208",
    tertiary_container="#6B2214", on_tertiary_container="#FFDAD1",
    error="#FFB4AB", on_error="#690005",
    error_container="#93000A", on_error_container="#FFDAD6",
    surface="#1A130D", on_surface="#F0E5D6", on_surface_variant="#D2C3AE",
    surface_container_lowest="#130D08", surface_container_low="#211912",
    surface_container="#261D15", surface_container_high="#30261C",
    surface_container_highest="#3B3025",
    inverse_surface="#EFE3D0", on_inverse_surface="#2A2018", inverse_primary="#7A4E2A",
    outline="#9C8A72", outline_variant="#4F4132",
)

# Matrix quadrant tints (token sheet "qInput" / "qAnswer"); themed per brightness at runtime.
Q_INPUT = {"light": "#F6EBD2", "dark": "#2E2318"}
Q_ANSWER = {"light": "#E9E6DC", "dark": "#221B14"}
SUCCESS_CONTAINER = {"light": "#DBEBD7", "dark": "#1F4A29"}
ON_SUCCESS_CONTAINER = {"light": "#1F4A29", "dark": "#DBEBD7"}


def text_theme(color: str) -> ft.TextTheme:
    """Type scale from the token sheet; colour must be explicit or Flutter falls back to white."""
    def ts(size, height, weight=ft.FontWeight.W_400):
        return ft.TextStyle(size=size, height=height / size, weight=weight, color=color)
    return ft.TextTheme(
        display_small=ts(40, 52, ft.FontWeight.W_600),
        headline_medium=ts(28, 40, ft.FontWeight.W_600),
        headline_small=ts(24, 36, ft.FontWeight.W_600),
        title_large=ts(22, 32, ft.FontWeight.W_600),
        title_medium=ts(17, 28, ft.FontWeight.W_600),
        title_small=ts(15, 24, ft.FontWeight.W_600),
        body_large=ts(17, 30),
        body_medium=ts(16, 28),
        body_small=ts(14, 24),
        label_large=ts(15, 22, ft.FontWeight.W_600),
        label_medium=ts(13, 20, ft.FontWeight.W_600),
        label_small=ts(12, 16, ft.FontWeight.W_600),
    )


def _theme(scheme: ft.ColorScheme) -> ft.Theme:
    return ft.Theme(
        color_scheme=scheme,
        font_family=FONT_FAMILY,
        text_theme=text_theme(scheme.on_surface),
        scaffold_bgcolor=scheme.surface,
        canvas_color=scheme.surface,
        appbar_theme=ft.AppBarTheme(bgcolor=scheme.surface, elevation=0, center_title=False),
        navigation_rail_theme=ft.NavigationRailTheme(
            bgcolor=scheme.surface_container_low, indicator_color=scheme.primary_container),
        navigation_drawer_theme=ft.NavigationDrawerTheme(
            bgcolor=scheme.surface_container_low, indicator_color=scheme.primary_container),
        divider_theme=ft.DividerTheme(color=scheme.outline_variant, thickness=1),
        tab_bar_theme=ft.TabBarTheme(
            label_color=scheme.primary, unselected_label_color=scheme.on_surface_variant,
            indicator_color=scheme.primary, divider_color=scheme.outline_variant),
        segmented_button_theme=ft.SegmentedButtonTheme(style=ft.ButtonStyle(
            bgcolor={ft.ControlState.SELECTED: scheme.primary_container, ft.ControlState.DEFAULT: scheme.surface_container_lowest},
            color={ft.ControlState.SELECTED: scheme.on_primary_container, ft.ControlState.DEFAULT: scheme.on_surface},
            side=ft.BorderSide(1, scheme.outline),
        )),
        data_table_theme=ft.DataTableTheme(
            heading_row_color=scheme.surface_container_high,
            data_row_min_height=44, heading_row_height=52),
    )


LIGHT_THEME, DARK_THEME = _theme(LIGHT), _theme(DARK)


def is_dark(page: ft.Page) -> bool:
    mode = page.theme_mode
    if mode == ft.ThemeMode.SYSTEM:
        return page.platform_brightness == ft.Brightness.DARK
    return mode == ft.ThemeMode.DARK


def tone(page: ft.Page, pair: dict) -> str:
    return pair["dark" if is_dark(page) else "light"]


# ---------------------------------------------------------------- responsive plumbing

# Width (px) of the content area, kept current by the app shell on every resize.
# ponytail: module-level, fine for the single-window desktop/mobile app; per-page state if served as multi-user web.
LAYOUT = {"w": 1000.0}
PHONE = 600  # below this, phone-style layouts


def content_w() -> float:
    return LAYOUT["w"]


def span(width: float, min_item: float, max_per_row: int = 4) -> int:
    """ResponsiveRow column span (of 12) so items are at least min_item px wide in `width`.
    Flet's breakpoints follow the *window* width; this follows the space actually available."""
    per_row = max(1, min(max_per_row, int(width // min_item)))
    return 12 // per_row


def on_resize(control: ft.Control, fn) -> ft.Control:
    """Attach fn(width) to a page's root control; the shell calls it after every (debounced) resize."""
    control.data = {"resize": fn}
    return control


def segmented(options: list[tuple[str, str]], selected: str, on_change) -> ft.Container:
    """Segmented choice that always fits its width: equal segments, labels wrap instead of scrolling."""
    state = {"v": selected}
    segs = []

    def paint():
        for s in segs:
            sel = s.data == state["v"]
            s.bgcolor = ft.Colors.PRIMARY_CONTAINER if sel else ft.Colors.SURFACE_CONTAINER_LOWEST
            s.content.color = ft.Colors.ON_PRIMARY_CONTAINER if sel else ft.Colors.ON_SURFACE
            s.content.weight = ft.FontWeight.W_700 if sel else ft.FontWeight.W_500

    def click(e):
        if e.control.data != state["v"]:
            state["v"] = e.control.data
            paint()
            on_change(state["v"])
            e.control.page.update()

    for i, (value, label) in enumerate(options):
        segs.append(ft.Container(
            ft.Text(label, text_align=ft.TextAlign.CENTER, size=15),
            data=value, on_click=click, expand=True, alignment=ft.Alignment(0, 0),
            padding=ft.Padding.symmetric(horizontal=6, vertical=10),
            border=ft.Border(left=ft.BorderSide(1, ft.Colors.OUTLINE)) if i else None,
        ))
    paint()
    return ft.Container(ft.Row(segs, spacing=0, intrinsic_height=True,  # equal-height segments when a label wraps
                               vertical_alignment=ft.CrossAxisAlignment.STRETCH),
                        border=ft.Border.all(1, ft.Colors.OUTLINE), border_radius=12,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS)


# ---------------------------------------------------------------- shared pieces

def card(content: ft.Control, *, padding=20, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
         expand=None, col=None, border=True) -> ft.Container:
    """Flat card: lowest surface, 1px outlineVariant edge, radius 16 (no shadows on this sheet)."""
    return ft.Container(
        content=content, padding=padding, bgcolor=bgcolor, expand=expand, col=col,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT) if border else None,
        border_radius=BORDER_RADIUS,
    )



def icon_tile(icon, size=44, bgcolor=ft.Colors.PRIMARY_CONTAINER, color=ft.Colors.ON_PRIMARY_CONTAINER):
    return ft.Container(ft.Icon(icon, size=size * 0.5, color=color), width=size, height=size,
                        bgcolor=bgcolor, border_radius=12, alignment=ft.Alignment(0, 0))


def page_header(icon, title: str, subtitle: str | None = None, actions=None) -> ft.Control:
    text = ft.Column([ft.Text(title, theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM)]
                     + ([ft.Text(subtitle, theme_style=ft.TextThemeStyle.BODY_SMALL,
                                 color=ft.Colors.ON_SURFACE_VARIANT)] if subtitle else []),
                     spacing=0, expand=True)
    return ft.Row([icon_tile(icon, 48), text] + (actions or []),
                  spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def eyebrow(text: str) -> ft.Text:
    return ft.Text(text.upper(), theme_style=ft.TextThemeStyle.LABEL_SMALL,
                   color=ft.Colors.ON_SURFACE_VARIANT, style=ft.TextStyle(letter_spacing=1.2))


def chip(text: str, bgcolor=ft.Colors.PRIMARY_CONTAINER, color=ft.Colors.ON_PRIMARY_CONTAINER, icon=None):
    row = ([ft.Icon(icon, size=14, color=color)] if icon else []) + [
        ft.Text(text, theme_style=ft.TextThemeStyle.LABEL_MEDIUM, color=color)]
    return ft.Container(ft.Row(row, spacing=4, tight=True), bgcolor=bgcolor,
                        padding=ft.Padding.symmetric(horizontal=10, vertical=3), border_radius=8)


def banner(text: str, kind: str = "info") -> ft.Container:
    bg, fg, icon = {
        "info": (ft.Colors.SECONDARY_CONTAINER, ft.Colors.ON_SECONDARY_CONTAINER, ft.Icons.INFO_OUTLINE),
        "error": (ft.Colors.ERROR_CONTAINER, ft.Colors.ON_ERROR_CONTAINER, ft.Icons.ERROR_OUTLINE),
        "warn": (ft.Colors.TERTIARY_CONTAINER, ft.Colors.ON_TERTIARY_CONTAINER, ft.Icons.WARNING_AMBER),
    }[kind]
    return ft.Container(
        ft.Row([ft.Icon(icon, color=fg, size=20),
                ft.Text(text, color=fg, theme_style=ft.TextThemeStyle.BODY_SMALL, expand=True)],
               spacing=10, vertical_alignment=ft.CrossAxisAlignment.START),
        bgcolor=bg, padding=14, border_radius=12)


def primary_button(text: str, icon=None, on_click=None, expand=False) -> ft.FilledButton:
    return ft.FilledButton(
        text, icon=icon, on_click=on_click, expand=expand, height=52,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12),
                             text_style=ft.TextStyle(size=15, weight=ft.FontWeight.W_600)))


def styled_table(columns: list[str], rows: list[list[str]]) -> ft.DataTable:
    """Zebra rows (surfaceContainerLow), surfaceContainerHigh header, 44px rows."""
    return ft.DataTable(
        columns=[ft.DataColumn(label=ft.Text(c, theme_style=ft.TextThemeStyle.LABEL_LARGE)) for c in columns],
        rows=[ft.DataRow(cells=[ft.DataCell(content=ft.Text(v)) for v in r],
                         color=ft.Colors.SURFACE_CONTAINER_LOW if i % 2 else ft.Colors.SURFACE_CONTAINER_LOWEST)
              for i, r in enumerate(rows)],
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=12,
        horizontal_lines=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT),
        column_spacing=28,
    )
