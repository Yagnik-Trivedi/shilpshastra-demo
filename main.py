"""
Shilpshastra — main entry point.

Startup sequence
----------------
1. Logging is configured before any other import so every module can use it.
2. Custom font is registered before the theme is applied.
3. >= 900px: NavigationRail (menu button toggles extended/collapsed); < 900px: NavigationDrawer.
"""

import logging
import logging.handlers
import os
import sys
import asyncio
import flet as ft
from flet import FontWeight

# Import views
from pages.nakshatra_calc import NakshatraCalcView
from pages.shila_calc import ShilaCalcView
from pages.matrix_view import MatrixView
from pages.shastra_docs import ShastraDocsView
from pages.compass import CompassView

# Import theme helpers
from theme import LAYOUT, LIGHT_THEME, DARK_THEME, FONT_FAMILY

def _init_logging() -> None:
    """Configure application-wide logging once at startup."""
    # Per-user data dir in built apps.
    log_dir = os.environ.get("FLET_APP_STORAGE_DATA") or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "shilpshastra.log")

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    fh = logging.handlers.RotatingFileHandler(
        log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    root.addHandler(fh)

    if sys.stderr and sys.stderr.isatty():
        ch = logging.StreamHandler(sys.stderr)
        ch.setLevel(logging.WARNING)
        ch.setFormatter(fmt)
        root.addHandler(ch)

_init_logging()
_log = logging.getLogger(__name__)
_log.info("Shilpshastra starting up")

WIDE_BREAKPOINT = 900

async def main(page: ft.Page) -> None:
    _log.info("Page initialising (width=%s)", page.width)

    page.title = "Shilpshastra"
    page.window.icon = "icon.windows.ico"
    page.theme_mode = ft.ThemeMode.SYSTEM  # light 'manuscript paper' / dark 'lamp-lit stone'
    page.padding = 0

    page.fonts = {FONT_FAMILY: "NotoSansGujarati-Regular.ttf"}
    page.theme, page.dark_theme = LIGHT_THEME, DARK_THEME

    # ---------------------------------------------------------
    # MAIN APP UI LOGIC
    # ---------------------------------------------------------
    NAV = [
        (ft.Icons.AUTO_AWESOME_OUTLINED, ft.Icons.AUTO_AWESOME, "Nakshatra Calculator", NakshatraCalcView),
        (ft.Icons.VIEW_IN_AR_OUTLINED, ft.Icons.VIEW_IN_AR, "Shila Calculator", ShilaCalcView),
        (ft.Icons.GRID_ON_OUTLINED, ft.Icons.GRID_ON, "Measurement Matrix", MatrixView),
        (ft.Icons.MENU_BOOK_OUTLINED, ft.Icons.MENU_BOOK, "Shastra Docs", ShastraDocsView),
        (ft.Icons.EXPLORE_OUTLINED, ft.Icons.EXPLORE, "Compass", CompassView),
    ]

    def load_main_app():
        page.controls.clear()
        page.padding = 0
        content_area = ft.Container(expand=True, padding=ft.Padding.symmetric(horizontal=24, vertical=20))
        state = {"selected_index": 0, "is_wide": None, "rail_pinned": False, "resize_seq": 0}

        def route_change() -> None:
            idx = state["selected_index"]
            try:
                content_area.content = NAV[idx][3](page)
            except Exception:
                _log.exception("Unexpected error building view for tab %d", idx)
            page.update()

        async def on_nav_change(e) -> None:
            idx = int(getattr(e.control, "selected_index", 0) or 0)
            state["selected_index"] = idx
            nav_rail.selected_index = drawer.selected_index = idx
            if not state["is_wide"]:
                await page.close_drawer()
            route_change()

        nav_rail = ft.NavigationRail(
            selected_index=0,
            extended=True,
            min_width=80,
            min_extended_width=248,
            label_type=ft.NavigationRailLabelType.NONE,
            destinations=[ft.NavigationRailDestination(icon=i, selected_icon=s, label=l) for i, s, l, _ in NAV],
            on_change=on_nav_change,
        )
        drawer = ft.NavigationDrawer(
            selected_index=0,
            on_change=on_nav_change,
            controls=[ft.Container(height=12)]
            + [ft.NavigationDrawerDestination(icon=i, selected_icon=s, label=l) for i, s, l, _ in NAV],
        )
        page.drawer = drawer

        async def toggle_sidebar(e) -> None:
            if state["is_wide"]:
                nav_rail.extended = not nav_rail.extended
                state["rail_pinned"] = True  # user choice wins over auto-collapse
                LAYOUT["w"] = content_width()
                notify_view()
                page.update()
            else:
                await page.show_drawer()

        page.appbar = ft.AppBar(
            leading=ft.IconButton(icon=ft.Icons.MENU, tooltip="Toggle Sidebar", on_click=toggle_sidebar),
            leading_width=56,
            title=ft.Row([
                ft.Container(ft.Image(src="logo.webp", width=36, height=36, fit=ft.BoxFit.CONTAIN),
                             border_radius=8, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
                ft.Column([
                    ft.Text("Shilpshastra", theme_style=ft.TextThemeStyle.TITLE_LARGE, weight=FontWeight.W_600),
                    ft.Text("DEMO · SAMPLE DATA", size=11, weight=FontWeight.W_600, color=ft.Colors.ON_SURFACE_VARIANT,
                            style=ft.TextStyle(letter_spacing=1.5)),
                ], spacing=0, tight=True),
            ], spacing=12),
            bgcolor=ft.Colors.SURFACE,
        )

        def content_width() -> float:
            w = page.width or 1000
            if not state["is_wide"]:
                return w - 32
            return w - (248 if nav_rail.extended else 80) - 48

        def apply_layout() -> None:
            w = page.width or 1000
            is_wide = w >= WIDE_BREAKPOINT
            if not state["rail_pinned"]:
                nav_rail.extended = w >= 1200  # collapse to icons on narrow PC windows
            if state["is_wide"] != is_wide:
                state["is_wide"] = is_wide
                page.controls.clear()
                content_area.padding = ft.Padding.symmetric(horizontal=24 if is_wide else 16, vertical=16)
                page.add(ft.Row([nav_rail, content_area], expand=True, spacing=0) if is_wide else content_area)
            LAYOUT["w"] = content_width()

        def notify_view() -> None:
            data = getattr(content_area.content, "data", None)
            if isinstance(data, dict) and callable(data.get("resize")):
                try:
                    data["resize"](LAYOUT["w"])
                except Exception:
                    _log.exception("Resize handler failed")

        async def on_resize(e):
            # Debounce: resize events stream while dragging; relayout once it settles.
            state["resize_seq"] += 1
            seq = state["resize_seq"]
            await asyncio.sleep(0.12)
            if seq != state["resize_seq"]:
                return
            apply_layout()
            notify_view()
            page.update()

        page.on_resize = on_resize
        apply_layout()
        route_change()

    load_main_app()

ft.run(main, assets_dir="assets")
