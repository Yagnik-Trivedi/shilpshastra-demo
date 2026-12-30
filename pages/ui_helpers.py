import flet as ft
import logging
import os

_log = logging.getLogger(__name__)

NUMERIC_INPUT_FILTER = ft.InputFilter(allow=True, regex_string=r"^[0-9]*\.?[0-9]*$")


def get_resource_path(relative_path: str) -> str:
    """Absolute path to a bundled asset (Flet builds set FLET_ASSETS_DIR; dev runs use the project root)."""
    if "FLET_ASSETS_DIR" in os.environ:
        rel = relative_path.removeprefix("assets/").removeprefix("assets\\")
        return os.path.join(os.environ["FLET_ASSETS_DIR"], rel)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), relative_path)


def calculate_total_inches(feet, inches) -> float:
    f = float(feet) if feet and str(feet).strip() else 0.0
    i = float(inches) if inches and str(inches).strip() else 0.0
    return f * 12 + i


def select_all_on_focus(e):
    field = e.control
    field.selection = ft.TextSelection(base_offset=0, extent_offset=len(field.value or ""))
    field.update()


def num_field(label: str, col=None) -> ft.TextField:
    """Numeric feet/inches input used by the calculators."""
    return ft.TextField(label=label, value="0", keyboard_type=ft.KeyboardType.NUMBER, col=col,
                        on_focus=select_all_on_focus, input_filter=NUMERIC_INPUT_FILTER)


def responsive_image(
    page: ft.Page,
    src: str,
    height: int | float | None | str = "auto",
    fit: ft.BoxFit = ft.BoxFit.CONTAIN,
    caption: str | None = None,
):
    if height == "auto":
        width = page.width or 1000
        resolved_height = 160 if width < 600 else 260 if width < 1000 else 360
    else:
        resolved_height = height  # type: ignore

    def open_fullscreen(e):
        dlg = ft.AlertDialog(
            content=ft.Container(
                content=ft.InteractiveViewer(content=ft.Image(src=src, fit=fit), min_scale=0.5, max_scale=5.0),
                width=(page.width or 1000) * 0.9,
                height=(page.height or 700) * 0.85,
                bgcolor=ft.Colors.BLACK,
                border_radius=10,
            ),
            actions=[ft.TextButton("Close", on_click=lambda e: page.pop_dialog())],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.show_dialog(dlg)

    thumbnail = ft.Container(
        content=ft.Image(src=src, fit=fit, height=resolved_height, expand=(resolved_height is None)),
        on_click=open_fullscreen,
        ink=True,
        border_radius=8,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        tooltip="Click to zoom and view full size",
    )

    if caption:
        return ft.Column(
            [thumbnail, ft.Text(caption, size=12, text_align=ft.TextAlign.CENTER)],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4,
        )
    return thumbnail
