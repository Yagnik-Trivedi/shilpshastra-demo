import flet as ft
import csv
import logging

from pages.ui_helpers import responsive_image, get_resource_path
from theme import PHONE, card, chip, content_w, on_resize, page_header, segmented, span, styled_table

_log = logging.getLogger(__name__)


def clean_val(val):
    """Removes trailing .0 from numbers and strips whitespace to keep the UI clean."""
    v = str(val).strip()
    return v[:-2] if v.endswith('.0') else v


def safe_get(row, idx):
    """Safely retrieves a value from a CSV row to prevent out-of-index crashes."""
    return clean_val(row[idx]) if idx < len(row) else ""


def read_csv(name: str) -> list[list[str]]:
    path = get_resource_path(f"assets/{name}")
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return list(csv.reader(f))
    except Exception:
        _log.exception("Error loading CSV: %s", path)
        return []


def section_title(text: str) -> ft.Text:
    return ft.Text(text, theme_style=ft.TextThemeStyle.HEADLINE_SMALL)


def scroll_x(control: ft.Control) -> ft.Row:
    """Wide tables scroll sideways inside the page."""
    return ft.Row([control], scroll=ft.ScrollMode.AUTO)


def tab_page(*controls, spacing=20) -> ft.Column:
    return ft.Column(list(controls), scroll=ft.ScrollMode.AUTO, expand=True, spacing=spacing)


SAMPLE = "નમૂનો"  # "sample": the demo holds no real reference text
DIRECTIONS = ["ઉત્તર", "ઇશાન", "પૂર્વ", "અગ્નિ", "દક્ષિણ", "નૈઋત્ય", "પશ્ચિમ", "વાયવ્ય"]
SAMPLE_NOTE = "This is sample text. The working app shows the owner's own reference notes here."

def adaptive_table(columns: list[str], rows: list[list[str]], resizers: list) -> ft.Column:
    """Wide table with a Table / Cards switch. Cards (one per row) by default on phone widths;
    follows the window size until the user picks one themselves."""
    mode = {"v": "cards" if content_w() < PHONE else "table", "picked": False, "w": content_w()}
    body = ft.Container()
    labels = [c.replace("\n", " ").strip() for c in columns]

    def as_cards():
        cards = []
        for r in rows:
            pairs = [ft.Row([ft.Text(k, color=ft.Colors.ON_SURFACE_VARIANT, size=14, expand=True),
                             ft.Text(v, size=16, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.RIGHT, expand=True)])
                     for k, v in zip(labels[1:], r[1:]) if v and k]
            # values whose CSV column has no header belong with the row's name
            title = " · ".join([r[0]] + [v for k, v in zip(labels[1:], r[1:]) if v and not k])
            cards.append(card(ft.Column([
                ft.Text(title, theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
                ft.Divider(height=1),
                *pairs,
            ], spacing=6), padding=16, col=span(mode["w"], 300, 3)))
        return ft.ResponsiveRow(cards, spacing=12, run_spacing=12)

    def render():
        body.content = as_cards() if mode["v"] == "cards" else scroll_x(styled_table(columns, rows))

    def pick(v):
        mode.update(v=v, picked=True)
        render()

    def resize(w):
        old_span = span(mode["w"], 300, 3)
        mode["w"] = w
        want = "cards" if w < PHONE else "table"
        if not mode["picked"] and want != mode["v"]:
            mode["v"] = want
            render()
            switch.content = segmented([("table", "Table"), ("cards", "Cards")], want, pick).content
        elif mode["v"] == "cards" and span(w, 300, 3) != old_span:
            render()

    switch = segmented([("table", "Table"), ("cards", "Cards")], mode["v"], pick)
    switch.width = 220
    render()
    resizers.append(resize)
    return ft.Column([ft.Row([switch], alignment=ft.MainAxisAlignment.END), body], spacing=12)


GALLERIES = [("પંચાયતન", "panchayatan", 3), ("દ્રશ્ટિ માપ", "drashti-map", 3), ("સામરણ", "samran", 3), ("મંડોવર", "mandover", 3)]


def ShastraDocsView(page: ft.Page):
    resizers = []

    # ---- TAB 1: શીલા વિગતો -----------------------------------------------------------
    sila_img = card(responsive_image(page, "sample-shila.webp", height=None), padding=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH)

    def size_sila(w):
        sila_img.height = max(220, min(520, w * 0.45))
    size_sila(content_w())
    resizers.append(size_sila)
    tab1 = tab_page(
        sila_img,
        section_title("શીલા અને તેને લગતી વિગતો"),
        scroll_x(styled_table(["દિશા", SAMPLE], [[d, f"{SAMPLE} {i}"] for i, d in enumerate(DIRECTIONS, 1)])),
        card(ft.Text(SAMPLE_NOTE, theme_style=ft.TextThemeStyle.BODY_LARGE),
            bgcolor=ft.Colors.SURFACE_CONTAINER),
    )

    # ---- TAB 2: સમચોરસ માપ -----------------------------------------------------------
    sq_grid = ft.GridView(expand=True, max_extent=220, child_aspect_ratio=1.35, spacing=12, run_spacing=12)
    dir_map = {"ઉત્તર": (0, 1), "પૂર્વ": (3, 4), "પશ્ચિમ": (6, 7)}

    def measure_card(gaj: str, nak: str) -> ft.Container:
        return card(ft.Column([
            ft.Text("ગજ", theme_style=ft.TextThemeStyle.LABEL_MEDIUM, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(gaj, size=30, weight=ft.FontWeight.W_600),
            chip(nak),
        ], spacing=4, tight=True), padding=16)

    def load_square_data(direction: str) -> None:
        sq_grid.controls.clear()
        if direction == "દક્ષિણ":  # Dakshin lives in its own CSV; header: માપ,નક્ષત્ર,ગણ
            for row in read_csv("sample-south.csv")[1:]:
                map_val, nak, gan = safe_get(row, 0), safe_get(row, 1), safe_get(row, 2)
                if map_val:
                    sq_grid.controls.append(measure_card(map_val, f"{nak} ({gan})" if gan else nak))
        else:
            idx_nakshatra, idx_gaj = dir_map[direction]
            for row in read_csv("sample-squares.csv")[2:]:
                nak, gaj = safe_get(row, idx_nakshatra), safe_get(row, idx_gaj)
                if nak:
                    sq_grid.controls.append(measure_card(gaj, nak))
        page.update()

    direction_selector = segmented([(d, d) for d in ("પૂર્વ", "પશ્ચિમ", "ઉત્તર", "દક્ષિણ")], "પૂર્વ", load_square_data)
    tab2 = ft.Column([
        tab2_head := ft.ResponsiveRow([
            ft.Column([section_title("સમચોરસ માપ"),
                       ft.Text("Sample sizes",
                               color=ft.Colors.ON_SURFACE_VARIANT)], spacing=2, col=span(content_w(), 420, 2)),
            ft.Container(direction_selector, col=span(content_w(), 420, 2)),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER, run_spacing=12),
        sq_grid,
    ], expand=True, spacing=16)

    # ---- TAB 3: પ્રસાદ તીર્થંકર -------------------------------------------------------
    pt = read_csv("sample-reference.csv")
    top_cols, top_rows, bot_cols, bot_rows = [], [], [], []
    if pt:
        headers = pt[0]
        if len(headers) >= 11:
            top_cols = [clean_val(h) for h in headers[0:11]]
        if len(headers) >= 17:
            bot_cols = [clean_val(h) for h in headers[12:17]]
        for row in pt[1:]:
            if len(row) >= 11 and safe_get(row, 0):
                top_rows.append([safe_get(row, i) for i in range(11)])
            if len(row) >= 17 and safe_get(row, 12):
                bot_rows.append([safe_get(row, i) for i in range(12, 17)])
    tab3 = tab_page(
        section_title("તીર્થંકર અને યક્ષ-યક્ષિણી વિગતો"),
        *([adaptive_table(top_cols, top_rows, resizers)] if top_cols else []),
        section_title("પ્રાસાદ ઇંડક વિગતો"),
        *([adaptive_table(bot_cols, bot_rows, resizers)] if bot_cols else []),
    )

    # ---- TAB 4: રાશિ મેળ --------------------------------------------------------------
    rm = read_csv("sample-match.csv")
    rashi = []
    if len(rm) >= 2:
        top_headers, sub_headers = rm[0], rm[1]
        cols = [(f"{safe_get(top_headers, i)}\n{safe_get(sub_headers, i)}" if safe_get(top_headers, i)
                 else safe_get(sub_headers, i)) for i in range(len(sub_headers))]
        rows = [[safe_get(row, i) for i in range(len(cols))] for row in rm[2:] if safe_get(row, 0)]
        rashi = [adaptive_table(cols, rows, resizers)]
    tab4 = tab_page(section_title("રાશિ મેળ"), *rashi)

    # ---- TAB 5: નક્ષત્ર વેર -----------------------------------------------------------
    tab5 = tab_page(
        section_title("નક્ષત્ર વેર"),
        ver_row := ft.ResponsiveRow([card(ft.Row([ft.Icon(ft.Icons.SYNC_ALT, color=ft.Colors.TERTIARY),
                                       ft.Text(p, theme_style=ft.TextThemeStyle.TITLE_MEDIUM)], spacing=12),
                               padding=16, col=span(content_w(), 280, 3)) for p in (f"{SAMPLE} {i}" for i in range(1, 7))],
                         spacing=12, run_spacing=12),
        card(ft.Text(SAMPLE_NOTE, theme_style=ft.TextThemeStyle.TITLE_SMALL,
                     color=ft.Colors.ON_TERTIARY_CONTAINER),
             bgcolor=ft.Colors.TERTIARY_CONTAINER, border=False),
    )

    # ---- TAB 6: આઇ (માહિતી) ----------------------------------------------------------
    tab6 = tab_page(section_title("માહિતી"),
                    ft.Row([styled_table(["No.", "નામ", "દિશા"], [[str(i), f"{SAMPLE} {i}", d] for i, d in enumerate(DIRECTIONS, 1)])],
                           scroll=ft.ScrollMode.AUTO))

    # ---- TABS 7-10: image galleries ---------------------------------------------------
    def gallery(title: str, prefix: str, count: int) -> ft.Column:
        def tile(i):
            return ft.Stack([
                ft.Container(responsive_image(page, f"{prefix}-{i}.webp", height=None),
                             bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH, border_radius=12,
                             border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT), padding=6, expand=True),
                ft.Container(chip(f"{i} / {count}", ft.Colors.SURFACE_CONTAINER_LOWEST, ft.Colors.ON_SURFACE),
                             left=10, top=10),
            ], expand=True)
        return ft.Column([
            section_title(title),
            ft.GridView(expand=True, max_extent=260, child_aspect_ratio=1.0,
                        spacing=16, run_spacing=16, controls=[tile(i) for i in range(1, count + 1)]),
        ], expand=True, spacing=16)

    galleries = [gallery(*g) for g in GALLERIES]

    tabs = ft.Tabs(
        selected_index=0, length=10, expand=True,
        content=ft.Column(expand=True, spacing=16, controls=[
            ft.TabBar(scrollable=True, tab_alignment=ft.TabAlignment.START, tabs=[ft.Tab(label=t) for t in (
                "શીલા વિગતો", "સમચોરસ માપ", "પ્રસાદ તીર્થંકર", "રાશિ મેળ", "નક્ષત્ર વેર", "આઇ",
                "પંચાયતન", "દ્રશ્ટિ માપ", "સામરણ", "મંડોવર")]),
            ft.TabBarView(expand=True, controls=[tab1, tab2, tab3, tab4, tab5, tab6, *galleries]),
        ]),
    )

    load_square_data("પૂર્વ")
    def resize(w):
        for c in ver_row.controls:
            c.col = span(w, 280, 3)
        for c in tab2_head.controls:
            c.col = span(w, 420, 2)
        for fn in resizers:
            fn(w)

    return on_resize(ft.Column([page_header(ft.Icons.MENU_BOOK, "Shastra Docs"), tabs], expand=True, spacing=12),
                     resize)
