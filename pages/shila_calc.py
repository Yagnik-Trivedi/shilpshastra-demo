import flet as ft
import math

from pages.ui_helpers import calculate_total_inches, num_field
from theme import banner, card, content_w, eyebrow, icon_tile, on_resize, page_header, primary_button, span


def convert_to_feet_inches(total_inches):
    return math.floor(total_inches / 12), total_inches % 12


# (building length in inches, main size, regular size). Sample tiers: straight lines between them.
SAMPLE_TIERS = [(24, 5, 5), (300, 25, 20), (600, 35, 28), (1200, 45, 36)]


def shila_sizes(total_inches: float) -> tuple[float, float]:
    """(main, regular) shila size in inches for a building length in inches (24..1200)."""
    for (x0, *low), (x1, *high) in zip(SAMPLE_TIERS, SAMPLE_TIERS[1:]):
        if total_inches <= x1:
            break
    t = (total_inches - x0) / (x1 - x0)
    return tuple(a + t * (b - a) for a, b in zip(low, high))


def ShilaCalcView(page: ft.Page):
    i_feet = num_field("Input (Feet)", {"xs": 6})
    i_inches = num_field("Input (Inches)", {"xs": 6})
    for f in (i_feet, i_inches):
        f.border_radius = 12
        f.filled = True
        f.fill_color = ft.Colors.SURFACE_CONTAINER_LOWEST

    status = ft.Container()

    def value_block(title_icon, title, raw, feet, inches):
        dash = raw is None
        return card(ft.Column([
            ft.Row([icon_tile(title_icon, 36), ft.Text(title, theme_style=ft.TextThemeStyle.TITLE_MEDIUM)], spacing=10),
            eyebrow("Raw calculation"),
            ft.Row([ft.Text("—" if dash else f"{raw:.3f}", size=40, weight=ft.FontWeight.W_600),
                    ft.Text("in", theme_style=ft.TextThemeStyle.TITLE_SMALL, color=ft.Colors.ON_SURFACE_VARIANT)],
                   spacing=6, vertical_alignment=ft.CrossAxisAlignment.END),
            ft.Divider(),
            eyebrow("Dimensions"),
            ft.Text("— ft — in" if dash else f"{feet} ft {inches:.3f} in", size=22, weight=ft.FontWeight.W_600),
        ], spacing=8), col={"xs": 12, "sm": 6})

    main_card = ft.Container(col={"xs": 12, "sm": 6})
    reg_card = ft.Container(col={"xs": 12, "sm": 6})

    def set_results(main=None, reg=None):
        if main is None:
            main_card.content = value_block(ft.Icons.VIEW_IN_AR, "Main Shila Size", None, 0, 0)
            reg_card.content = value_block(ft.Icons.VIEW_IN_AR_OUTLINED, "Regular Shila Size", None, 0, 0)
        else:
            main_card.content = value_block(ft.Icons.VIEW_IN_AR, "Main Shila Size", main, *convert_to_feet_inches(main))
            reg_card.content = value_block(ft.Icons.VIEW_IN_AR_OUTLINED, "Regular Shila Size", reg, *convert_to_feet_inches(reg))

    def on_calculate_click(e):
        try:
            total_inches = calculate_total_inches(i_feet.value, i_inches.value)
        except ValueError:
            set_results()
            status.content = banner("Error: Please enter valid numbers.", "error")
            page.update()
            return

        if total_inches < 24 or total_inches > 1200:
            set_results()
            status.content = banner(
                f"Error: Invalid measurement ({total_inches} total inches). "
                "Please input a valid length between 24 inches (2 feet) and 1200 inches (100 feet).", "error")
        else:
            set_results(*shila_sizes(total_inches))
            status.content = banner(f"Total Input Length: {total_inches:.2f} inches", "info")
        page.update()

    i_feet.on_submit = i_inches.on_submit = on_calculate_click
    set_results()

    input_card = card(ft.Column([
        eyebrow("Size"),
        ft.ResponsiveRow([i_feet, i_inches]),
        ft.Text("Valid range 2–100 ft", theme_style=ft.TextThemeStyle.BODY_SMALL, color=ft.Colors.ON_SURFACE_VARIANT),
        ft.Row([primary_button("Calculate", ft.Icons.CALCULATE, on_calculate_click, expand=True)]),
    ], spacing=16))
    results_col = ft.Column([ft.ResponsiveRow([main_card, reg_card], spacing=16, run_spacing=16), status], spacing=16)

    def resize(w):
        two = w >= 860
        input_card.col, results_col.col = (5, 7) if two else (12, 12)
        main_card.col = reg_card.col = span((w - 20) * 7 / 12 if two else w, 260, 2)

    resize(content_w())
    return on_resize(ft.Column([
        page_header(ft.Icons.VIEW_IN_AR, "Shila Size Calculator",
                    "Enter the building dimensions to calculate Main and Regular Shila sizes. The demo uses sample tiers."),
        ft.ResponsiveRow([
            input_card,
            results_col,
        ], spacing=20, run_spacing=20, vertical_alignment=ft.CrossAxisAlignment.START),
    ], scroll=ft.ScrollMode.ADAPTIVE, expand=True, spacing=20), resize)
