import flet as ft
import logging
import math
import json

from pages.ui_helpers import calculate_total_inches, num_field, get_resource_path
from theme import (PHONE, span, card, chip, content_w, eyebrow, icon_tile, on_resize, page_header, primary_button,
                   segmented, styled_table, SUCCESS_CONTAINER, ON_SUCCESS_CONTAINER, tone)

_log = logging.getLogger(__name__)

# The 27 nakshatras in their usual order, with sample numbers beside them.
# matrix_view.py lists the same names in another order: do not merge the two.
NAKSHATRA_NAMES = [
    "અશ્વિની", "ભરણી", "કૃતિકા", "રોહિણી", "મૃગશિર", "આર્દ્રા",
    "પુર્નવસુ", "પુષ્ય", "અશ્વલેખા", "મઘા", "પુર્વફાલ્ગુની", "ઉતરાફાલ્ગુની",
    "હસ્ત", "ચિત્રા", "સ્વાતિ", "વિશાખા", "અનુરાધા", "જ્યેષ્ઠા",
    "મૂળ", "પૂર્વાષાઠા", "ઉતરાષાઠા", "શ્રવણ", "ઘનિષ્ઠા", "શતભિષા",
    "પૂર્વાભાદાપદ", "ઉતરાભાદાપદ", "રેવતી",
]
NAKSHATRA_MAPPING = {n: (name, str(n)) for n, name in enumerate(NAKSHATRA_NAMES, 1)}

# Missing/corrupt data must not crash the app; the calculator shows an error instead.
_json_path = get_resource_path('assets/matrix_data.json')
try:
    with open(_json_path, 'r', encoding='utf-8') as _f:
        SHASTRA_DATA: dict = json.load(_f)
except Exception:
    _log.exception("Could not load matrix_data.json: %s", _json_path)
    SHASTRA_DATA = {}


OCTAGON = 2 * (math.sqrt(2) - 1)  # area of a regular octagon / its span squared


def octagon_area(span_in: float) -> float:
    return OCTAGON * span_in ** 2


def ft_in(total_in: float) -> str:
    return f"{math.floor(total_in / 12)} ft {total_in % 12:.2f} in"


def NakshatraCalcView(page: ft.Page):
    view = {"phone": False, "rw": 0.0, "key": None, "last": None}
    field_col = {"xs": 6}
    shape = {"v": "rectangle"}

    l_feet, l_inches = num_field("Length (Feet)", field_col), num_field("Length (Inches)", field_col)
    w_feet, w_inches = num_field("Width (Feet)", field_col), num_field("Width (Inches)", field_col)
    d_feet, d_inches = num_field("Diameter (Feet)", field_col), num_field("Diameter (Inches)", field_col)
    o_feet, o_inches = num_field("Span (Feet)", field_col), num_field("Span (Inches)", field_col)
    for f in (l_feet, l_inches, w_feet, w_inches, d_feet, d_inches, o_feet, o_inches):
        f.border_radius = 12
        f.filled = True
        f.fill_color = ft.Colors.SURFACE_CONTAINER_LOWEST

    rect_layout = ft.Column([ft.ResponsiveRow([l_feet, l_inches]), ft.ResponsiveRow([w_feet, w_inches])])
    circle_layout = ft.ResponsiveRow([d_feet, d_inches], visible=False)
    octagon_layout = ft.ResponsiveRow([o_feet, o_inches], visible=False)

    def on_shape(value):
        shape["v"] = value
        rect_layout.visible = shape["v"] == "rectangle"
        circle_layout.visible = shape["v"] == "circle"
        octagon_layout.visible = shape["v"] == "octagon"
        page.update()

    shape_picker = segmented([(v, v.capitalize()) for v in ("rectangle", "circle", "octagon")], "rectangle", on_shape)

    results = ft.Column(spacing=16)

    def show_empty():
        results.controls = [card(ft.Column([
            icon_tile(ft.Icons.CALCULATE_OUTLINED),
            ft.Text("Results appear here", theme_style=ft.TextThemeStyle.TITLE_LARGE),
            ft.Text("Select a shape and enter the dimensions to fetch the corresponding data.",
                    color=ft.Colors.ON_SURFACE_VARIANT),
        ], spacing=12), bgcolor=ft.Colors.SURFACE_CONTAINER, padding=28)]

    def show_error(msg: str):
        results.controls = [card(ft.Row([ft.Icon(ft.Icons.ERROR_OUTLINE, color=ft.Colors.ON_ERROR_CONTAINER),
                                         ft.Text(msg, color=ft.Colors.ON_ERROR_CONTAINER, expand=True)]),
                                 bgcolor=ft.Colors.ERROR_CONTAINER, border=False)]
        page.update()

    def verified_chip(area):
        return chip(f"Verified {area:,.2f} sq in", tone(page, SUCCESS_CONTAINER), tone(page, ON_SUCCESS_CONTAINER),
                    ft.Icons.CHECK)

    def equiv_card(icon, title, value, area):
        return card(ft.Column([
            ft.Row([icon_tile(icon, 36), ft.Text(title, theme_style=ft.TextThemeStyle.TITLE_MEDIUM)], spacing=10),
            ft.Text(value, size=26, weight=ft.FontWeight.W_600),
            verified_chip(area),
        ], spacing=10), col=span(view["rw"], 280, 2))

    def on_calculate_click(e) -> None:
        view["last"] = None
        s = shape["v"]
        try:
            if s == "rectangle":
                area = calculate_total_inches(l_feet.value, l_inches.value) * calculate_total_inches(w_feet.value, w_inches.value)
                if area == 0:
                    return show_error("Error: Dimensions must be greater than 0.")
            elif s == "circle":
                diameter_in = calculate_total_inches(d_feet.value, d_inches.value)
                area = math.pi * diameter_in ** 2 / 4
                if area == 0:
                    return show_error("Error: Diameter must be greater than 0.")
            else:
                span_in = calculate_total_inches(o_feet.value, o_inches.value)
                if span_in == 0:
                    return show_error("Error: Span must be greater than 0.")
                area = octagon_area(span_in)
        except ValueError:
            return show_error("Error: Please enter valid numbers.")

        if not SHASTRA_DATA:
            return show_error("Error: Shastra data file could not be loaded. Check shilpshastra.log.")

        n = math.floor(area) % 27 or 27
        row_data = SHASTRA_DATA.get(str(n))
        if row_data is None:
            return show_error(f"Error: Could not find Row {n} in data.")
        view["last"] = (s, area, n, row_data)
        render(s, area, n, row_data)
        page.update()

    def render(s, area, n, row_data):
        phone = view["phone"]
        nak = str(row_data.get("નક્ષત્ર", "")).strip()

        hero = ft.Container(
            ft.ResponsiveRow([
                ft.Column([
                    eyebrow("Calculated Row Index (N)"),
                    ft.Text(str(n), size=64 if phone else 80, weight=ft.FontWeight.W_600,
                            color=ft.Colors.ON_PRIMARY_CONTAINER, style=ft.TextStyle(height=1.0)),
                    ft.Text(f"{nak} · 1–27", theme_style=ft.TextThemeStyle.TITLE_MEDIUM,
                            color=ft.Colors.ON_PRIMARY_CONTAINER),
                ], spacing=4, col=5 if view["rw"] >= 460 else 12),
                ft.Column([
                    eyebrow("Total Area"),
                    ft.Text(f"{area:,.2f} sq in", size=26 if phone else 30, weight=ft.FontWeight.W_600,
                            color=ft.Colors.ON_PRIMARY_CONTAINER),
                    ft.Text(f"{area / 144:,.2f} sq ft", size=26 if phone else 30, weight=ft.FontWeight.W_600,
                            color=ft.Colors.ON_PRIMARY_CONTAINER),
                ], spacing=4, col=7 if view["rw"] >= 460 else 12),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ft.Colors.PRIMARY_CONTAINER, border_radius=16, padding=20 if phone else 28,
        )
        controls = [hero]

        if s == "rectangle":
            d = math.sqrt(4 * area / math.pi)
            o = math.sqrt(area / OCTAGON)
            controls.append(ft.ResponsiveRow([
                equiv_card(ft.Icons.CIRCLE_OUTLINED, "Equivalent Circle", f"Ø {ft_in(d)}", math.pi * d ** 2 / 4),
                equiv_card(ft.Icons.STOP_OUTLINED, "Equivalent Octagon", ft_in(o), octagon_area(o)),
            ], spacing=16, run_spacing=16))

        pairs = [(k, str(v).strip()) for k, v in row_data.items() if k != "Index"]
        kv_rows = [ft.Container(
            ft.Row([ft.Text(k, color=ft.Colors.ON_SURFACE_VARIANT, size=15),
                    ft.Text(v, size=17, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.RIGHT, expand=True)]),
            padding=ft.Padding.symmetric(vertical=10),
            border=ft.Border(bottom=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)),
            col=span(view["rw"] - 40, 300, 2)) for k, v in pairs]
        controls.append(card(ft.Column([
            ft.Row([icon_tile(ft.Icons.TABLE_ROWS_OUTLINED, 36),
                    ft.Text("Result", theme_style=ft.TextThemeStyle.TITLE_MEDIUM, expand=True),
                    chip(f"N = {n}")], spacing=10),
            ft.ResponsiveRow(kv_rows, spacing=24, run_spacing=0),
        ], spacing=8)))

        results.controls = controls

    for f in (l_feet, l_inches, w_feet, w_inches, d_feet, d_inches, o_feet, o_inches):
        f.on_submit = on_calculate_click

    show_empty()

    input_card = card(ft.Column([
        eyebrow("Select Shape"),
        shape_picker,
        rect_layout, circle_layout, octagon_layout,
        ft.Row([primary_button("Calculate", ft.Icons.CALCULATE, on_calculate_click, expand=True)]),
    ], spacing=16))
    results_col = ft.Column([results])

    calc_content = ft.Column([
        ft.ResponsiveRow([input_card, results_col],
                         spacing=20, run_spacing=20, vertical_alignment=ft.CrossAxisAlignment.START),
    ], scroll=ft.ScrollMode.ADAPTIVE, expand=True)

    order_content = ft.Column([
        ft.Text("નક્ષત્ર ક્રમ માહિતી", theme_style=ft.TextThemeStyle.HEADLINE_SMALL),
        ft.Row([styled_table(["અંક", "નક્ષત્ર", "Sample"],
                             [[str(num), nak, sample] for num, (nak, sample) in NAKSHATRA_MAPPING.items()])],
               scroll=ft.ScrollMode.AUTO),
    ], scroll=ft.ScrollMode.ADAPTIVE, expand=True, spacing=16)

    tabs = ft.Tabs(
        selected_index=0, length=2, expand=True,
        content=ft.Column(expand=True, spacing=16, controls=[
            ft.TabBar(tabs=[ft.Tab(label="Calculator"), ft.Tab(label="નક્ષત્ર ક્રમ")], tab_alignment=ft.TabAlignment.START),
            ft.TabBarView(expand=True, controls=[calc_content, order_content]),
        ]),
    )

    def resize(w):
        two = w >= 860  # form beside results only when both get real room
        input_card.col, results_col.col = (5, 7) if two else (12, 12)
        view["phone"] = w < PHONE
        view["rw"] = (w - 20) * 7 / 12 if two else w
        key = (view["phone"], two, view["rw"] >= 460, span(view["rw"], 280, 2), span(view["rw"] - 40, 300, 2))
        if key != view["key"]:
            view["key"] = key
            if view["last"]:
                render(*view["last"])

    resize(content_w())

    return on_resize(ft.Column([page_header(ft.Icons.AUTO_AWESOME, "Nakshatra Calculator"), tabs],
                               expand=True, spacing=12), resize)
