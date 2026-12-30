import asyncio
import csv
import logging
import re

import flet as ft

from pages.nakshatra_calc import NAKSHATRA_NAMES
from pages.ui_helpers import get_resource_path
from theme import PHONE, Q_ANSWER, Q_INPUT, card, content_w, on_resize, page_header, tone

_log = logging.getLogger(__name__)

# --- NAKSHATRA MAPPING (Matrix version) ---
# Sample order (alphabetical).
NAKSHATRA_MAPPING = dict(enumerate(sorted(NAKSHATRA_NAMES), 1))


def load_matrix() -> list[list[str]]:
    path = get_resource_path('assets/sample-matrix.csv')
    try:
        with open(path, encoding='utf-8') as f:
            return list(csv.reader(f))
    except Exception:
        _log.exception("Could not load matrix CSV: %s", path)
        return [["Error loading CSV", ""]]


def MatrixView(page: ft.Page):
    SEP = 10
    q_input, q_answer = tone(page, Q_INPUT), tone(page, Q_ANSWER)

    matrix_data = load_matrix()
    num_rows = min(36, len(matrix_data))
    num_cols = min(36, len(matrix_data[0]) if num_rows > 0 else 0)

    def blank(v):
        v = str(v).strip()
        return "" if v in ("", "nan") else v

    sep_r = next((i for i in range(1, num_rows) if not blank(matrix_data[i][0])), 9)
    sep_c = next((j for j in range(1, num_cols) if not blank(matrix_data[0][j])), 9)

    def get_quadrant(r, c):
        if (r == 0 and c == 0) or r == sep_r or c == sep_c: return 0
        if r < sep_r and c > sep_c: return 1
        if r < sep_r and c < sep_c: return 2
        if r > sep_r and c < sep_c: return 3
        if r > sep_r and c > sep_c: return 4
        return 0

    def is_header(r, c):
        """Row 0 and column 0 hold the gaj labels for each column/row."""
        return r == 0 or c == 0

    cells: dict = {}
    state: dict = {"q1": None, "q3": None}

    # ---- status bar (pinned below the grid) -------------------------------------------
    status_icon = ft.Icon(ft.Icons.TOUCH_APP_OUTLINED, color=ft.Colors.ON_INVERSE_SURFACE)
    status_text = ft.Text("Select your first input from Quadrant 1 or Quadrant 3.", size=17,
                          weight=ft.FontWeight.W_600, color=ft.Colors.ON_INVERSE_SURFACE, expand=True)

    def set_status(text, icon, warn=False):
        status_text.value = text
        status_icon.icon = icon
        fg = ft.Colors.ON_TERTIARY_CONTAINER if warn else ft.Colors.ON_INVERSE_SURFACE
        status_text.color = status_icon.color = fg
        clear_btn.style = ft.ButtonStyle(color=fg, side=ft.BorderSide(1, fg))
        status_bar.bgcolor = ft.Colors.TERTIARY_CONTAINER if warn else ft.Colors.INVERSE_SURFACE
        status_bar.border = ft.Border(top=ft.BorderSide(3, ft.Colors.TERTIARY)) if warn else None

    def clear(e=None):
        state["q1"] = state["q3"] = None
        set_status("Select your first input from Quadrant 1 or Quadrant 3.", ft.Icons.TOUCH_APP_OUTLINED)
        repaint()
        page.update()

    clear_btn = ft.OutlinedButton("Clear", on_click=clear,
                                  style=ft.ButtonStyle(color=ft.Colors.ON_INVERSE_SURFACE,
                                                       side=ft.BorderSide(1, ft.Colors.ON_INVERSE_SURFACE)))
    status_bar = ft.Container(
        ft.Row([status_icon, status_text, clear_btn],
               spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=ft.Colors.INVERSE_SURFACE, padding=ft.Padding.symmetric(horizontal=20, vertical=14),
        border_radius=16,
    )

    # ---- cell painting ----------------------------------------------------------------
    def paint(r, c, role):
        cell = cells[(r, c)]
        txt = cell.content
        quad = get_quadrant(r, c)
        header = is_header(r, c)
        cell.border = None
        cell.bgcolor = ft.Colors.SURFACE_CONTAINER_HIGH if header else q_input if quad in (1, 3) else q_answer
        txt.weight = ft.FontWeight.W_700 if header else ft.FontWeight.W_400
        txt.color = ft.Colors.ON_SURFACE if quad in (1, 3) or header else ft.Colors.ON_SURFACE_VARIANT
        if role == "selected":
            cell.bgcolor, txt.color, txt.weight = ft.Colors.PRIMARY, ft.Colors.ON_PRIMARY, ft.FontWeight.W_700
            cell.border = ft.Border.all(3, ft.Colors.SURFACE)
        elif role == "header":
            cell.bgcolor, txt.color = ft.Colors.SECONDARY_CONTAINER, ft.Colors.ON_SECONDARY_CONTAINER
            side = ft.BorderSide(3, ft.Colors.SECONDARY)
            cell.border = ft.Border(bottom=side) if r == 0 else ft.Border(right=side)
        elif role == "answer":
            cell.bgcolor, txt.color, txt.weight = (ft.Colors.TERTIARY_CONTAINER, ft.Colors.ON_TERTIARY_CONTAINER,
                                                   ft.FontWeight.W_700)
            cell.border = ft.Border.all(3, ft.Colors.TERTIARY)
        elif role == "error":
            cell.bgcolor = ft.Colors.ERROR_CONTAINER
            cell.border = ft.Border.all(3, ft.Colors.ERROR)

    def repaint():
        for r, c in cells:
            paint(r, c, None)
        for key in ("q1", "q3"):
            if state[key]:
                r, c = state[key]
                paint(r, 0, "header")
                paint(0, c, "header")
                paint(r, c, "selected")
        if state["q1"] and state["q3"]:
            (r1, c1), (r3, c3) = state["q1"], state["q3"]
            paint(r1, c3, "answer")
            paint(r3, c1, "answer")

    async def on_cell_click(e):
        r, c = e.control.data
        quad = get_quadrant(r, c)
        if quad == 0 or is_header(r, c):
            return
        if quad in (2, 4):
            set_status("Please select inputs from Quadrant 1 (Top-Right) or Quadrant 3 (Bottom-Left) only.",
                       ft.Icons.WARNING_AMBER, warn=True)
            paint(r, c, "error")
            page.update()
            await asyncio.sleep(1.2)
            repaint()
            page.update()
            return

        if quad == 1:
            state["q1"] = (r, c)
            msg = "Quadrant 1 updated. Now select a cell from Quadrant 3 (Bottom-Left)."
        else:
            state["q3"] = (r, c)
            msg = "Quadrant 3 updated. Now select a cell from Quadrant 1 (Top-Right)."
        set_status(msg, ft.Icons.TOUCH_APP_OUTLINED)

        if state["q1"] and state["q3"]:
            (r1, c1), (r3, c3) = state["q1"], state["q3"]
            val_q2 = blank(matrix_data[r1][c3])
            val_q4 = blank(matrix_data[r3][c1])
            m = re.search(r'^(\d+)', val_q4)
            nak = NAKSHATRA_MAPPING.get(int(m.group(1)), "") if m else ""
            set_status(f"Remainder: {val_q2}    |    Answer: {val_q4}{f' ({nak})' if nak else ''}", ft.Icons.CHECK)
        repaint()
        page.update()

    # ---- grid -------------------------------------------------------------------------
    def cell_size(w: float) -> tuple[float, float, float]:
        """(width, height, font) so the grid fills the width; never below a comfortable tap size."""
        phone = w < PHONE
        cw = (w - 24 - SEP - 2 * num_cols) / max(1, num_cols - 1)
        cw = max(44 if phone else 40, min(72, cw))
        ch = max(44 if phone else 34, min(52, cw * 0.72))
        return cw, ch, max(10, min(14, cw * 0.2))

    boxes = []  # (container, r, c)
    CELL_W, CELL_H, CELL_FONT = cell_size(content_w())

    rows = []
    for r in range(num_rows):
        row_cells = []
        for c in range(num_cols):
            w = SEP if c == sep_c else CELL_W
            h = SEP if r == sep_r else (round(CELL_H * 0.8) if r == 0 else CELL_H)
            if get_quadrant(r, c) == 0:
                gap = ft.Container(width=w, height=h)  # corner / separator gap
                boxes.append((gap, r, c))
                row_cells.append(gap)
                continue
            cell = ft.Container(
                content=ft.Text(blank(matrix_data[r][c]), size=CELL_FONT, text_align=ft.TextAlign.CENTER),
                width=w, height=h, alignment=ft.Alignment(0, 0), border_radius=6,
                data=(r, c), on_click=on_cell_click,
            )
            cells[(r, c)] = cell
            boxes.append((cell, r, c))
            row_cells.append(cell)
        rows.append(ft.Row(row_cells, spacing=2, tight=True))
    repaint()

    viewer = ft.InteractiveViewer(
        content=ft.Container(ft.Column(rows, spacing=2, tight=True), padding=12),
        constrained=False, min_scale=0.5, max_scale=3, boundary_margin=ft.Margin.all(200), expand=True,
    )

    def zoom_btn(icon, tip, fn):
        return ft.IconButton(icon, tooltip=tip, on_click=fn,
                             style=ft.ButtonStyle(side=ft.BorderSide(1, ft.Colors.OUTLINE),
                                                  shape=ft.RoundedRectangleBorder(radius=12)))

    async def zoom_out(e): await viewer.zoom(0.8)
    async def zoom_in(e): await viewer.zoom(1.25)
    async def reset(e): await viewer.reset()

    actions = [zoom_btn(ft.Icons.ZOOM_OUT, "Zoom out", zoom_out),
               zoom_btn(ft.Icons.ZOOM_IN, "Zoom in", zoom_in),
               zoom_btn(ft.Icons.RESTART_ALT, "Reset view", reset)]

    # zoom buttons sit in the header on wide screens, on their own row on phones
    header_actions = ft.Row(actions, spacing=8, tight=True)
    phone_actions = ft.Row([zoom_btn(ft.Icons.ZOOM_OUT, "Zoom out", zoom_out),
                            zoom_btn(ft.Icons.ZOOM_IN, "Zoom in", zoom_in),
                            zoom_btn(ft.Icons.RESTART_ALT, "Reset view", reset)],
                           alignment=ft.MainAxisAlignment.END)

    def resize(w):
        phone = w < PHONE
        header_actions.visible, phone_actions.visible = not phone, phone
        cw, ch, font = cell_size(w)
        for box, r, c in boxes:
            box.width = SEP if c == sep_c else cw
            box.height = SEP if r == sep_r else (round(ch * 0.8) if r == 0 else ch)
            if box.content is not None:
                box.content.size = font

    resize(content_w())
    return on_resize(ft.Column([
        page_header(ft.Icons.GRID_ON, "Architectural Measurement Matrix",
                    "Select one cell from Quadrant 1 and one from Quadrant 3 to form a rectangle. Sample values.",
                    actions=[header_actions]),
        phone_actions,
        card(viewer, padding=0, expand=True),
        status_bar,
    ], expand=True, spacing=12), resize)
