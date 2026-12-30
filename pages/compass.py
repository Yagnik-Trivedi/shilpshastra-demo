import flet as ft
import flet.canvas as cv
import math
import logging

from theme import card, content_w, eyebrow, on_resize, page_header

_log = logging.getLogger(__name__)

DIRECTIONS = ["ઉત્તર (North)", "ઇશાન (North-East)", "પૂર્વ (East)", "અગ્નિ (South-East)",
              "દક્ષિણ (South)", "નૈઋત્ય (South-West)", "પશ્ચિમ (West)", "વાયવ્ય (North-West)"]

DIAL_BG, DIAL_RING, DIAL_INK, DIAL_DIM = "#221A12", "#3B3025", "#F0E5D6", "#8C7B66"
VERMILION, GOLD = "#E0533A", "#E8B98A"


def get_gujarati_direction(heading_deg: float) -> str:
    """Gujarati 8-direction name for a heading; each sector is 45° centred on its direction."""
    return DIRECTIONS[sector(heading_deg)]


def sector(heading_deg: float) -> int:
    return int(((heading_deg % 360) + 22.5) // 45) % 8


def build_dial(size: float) -> cv.Canvas:
    R = size / 2
    shapes = [
        cv.Circle(x=R, y=R, radius=R - 2, paint=ft.Paint(color=DIAL_BG, style=ft.PaintingStyle.FILL)),
        cv.Circle(x=R, y=R, radius=R - 2, paint=ft.Paint(color=DIAL_RING, stroke_width=2, style=ft.PaintingStyle.STROKE)),
        cv.Circle(x=R, y=R, radius=R * 0.62, paint=ft.Paint(color=DIAL_RING, stroke_width=1, style=ft.PaintingStyle.STROKE)),
        cv.Circle(x=R, y=R, radius=R * 0.36, paint=ft.Paint(color=DIAL_RING, stroke_width=1, style=ft.PaintingStyle.STROKE)),
    ]
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        major, cardinal = deg % 30 == 0, deg % 90 == 0
        r_out = R - 8
        r_in = r_out - (14 if cardinal else 10 if major else 5)
        color = VERMILION if deg == 0 else GOLD if major else DIAL_DIM
        shapes.append(cv.Line(x1=R + r_out * math.sin(rad), y1=R - r_out * math.cos(rad),
                              x2=R + r_in * math.sin(rad), y2=R - r_in * math.cos(rad),
                              paint=ft.Paint(stroke_width=2 if major else 1, color=color)))
        lr = R - 36
        if cardinal:
            shapes.append(cv.Text(x=R + lr * math.sin(rad), y=R - lr * math.cos(rad), value={0: "N", 90: "E", 180: "S", 270: "W"}[deg],
                                  style=ft.TextStyle(size=size * 0.07, weight=ft.FontWeight.BOLD,
                                                     color=VERMILION if deg == 0 else GOLD),
                                  alignment=ft.Alignment(0, 0)))
        elif major:
            shapes.append(cv.Text(x=R + lr * math.sin(rad), y=R - lr * math.cos(rad), value=str(deg),
                                  style=ft.TextStyle(size=size * 0.04, color=DIAL_INK), alignment=ft.Alignment(0, 0)))
    for i, name in enumerate(DIRECTIONS):  # Gujarati names on the middle ring
        rad = math.radians(i * 45)
        gr = R * 0.49
        shapes.append(cv.Text(x=R + gr * math.sin(rad), y=R - gr * math.cos(rad), value=name.split(" ")[0],
                              style=ft.TextStyle(size=size * 0.042, color=DIAL_INK, weight=ft.FontWeight.W_600),
                              alignment=ft.Alignment(0, 0)))
    return cv.Canvas(shapes=shapes, width=size, height=size)


def CompassView(page: ft.Page):
    is_mobile = page.platform in [ft.PagePlatform.ANDROID, ft.PagePlatform.IOS]
    state = {"deg": 0.0, "dial": None, "narrow": None}

    heading_text = ft.Text("0°", weight=ft.FontWeight.W_600, color=DIAL_INK)
    direction_text = ft.Text(DIRECTIONS[0], theme_style=ft.TextThemeStyle.HEADLINE_SMALL, color=ft.Colors.PRIMARY)
    pointer = cv.Canvas(width=24, height=18, shapes=[cv.Path(
        elements=[cv.Path.MoveTo(12, 18), cv.Path.LineTo(0, 0), cv.Path.LineTo(24, 0), cv.Path.Close()],
        paint=ft.Paint(color=VERMILION, style=ft.PaintingStyle.FILL))])
    compass = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)

    tiles = []
    for name in DIRECTIONS:
        guj, eng = name.split(" ", 1)
        tiles.append(ft.Container(
            ft.Column([ft.Text(guj, weight=ft.FontWeight.W_600), ft.Text(eng.strip("()"), size=12,
                                                                        color=ft.Colors.ON_SURFACE_VARIANT)],
                      spacing=0, tight=True),
            padding=10, border_radius=10, col={"xs": 6},
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT), bgcolor=ft.Colors.SURFACE_CONTAINER_LOW))

    def paint_heading():
        deg = state["deg"]
        heading_text.value = f"{int(round(deg)) % 360}°"
        direction_text.value = get_gujarati_direction(deg)
        state["dial"].rotate = -math.radians(deg)  # dial turns opposite so North stays true
        active = sector(deg)
        for i, t in enumerate(tiles):
            t.bgcolor = ft.Colors.PRIMARY_CONTAINER if i == active else ft.Colors.SURFACE_CONTAINER_LOW
            t.border = ft.Border.all(2 if i == active else 1, ft.Colors.PRIMARY if i == active else ft.Colors.OUTLINE_VARIANT)

    def update_compass_heading(heading_deg: float):
        state["deg"] = heading_deg
        paint_heading()
        page.update()

    side = [card(ft.Column([eyebrow("દિશા (Direction)"), direction_text], spacing=6))]

    if not is_mobile:
        slider = ft.Slider(min=0, max=360, divisions=360, value=0, label="{value}°",
                           on_change=lambda e: update_compass_heading(float(e.control.value)))
        side.append(card(ft.Column([
            ft.Text("Laptop Simulator Mode: Drag slider to rotate compass", theme_style=ft.TextThemeStyle.TITLE_SMALL),
            slider,
        ], spacing=4)))
    else:
        def handle_magnetometer_reading(e: ft.MagnetometerReadingEvent):
            try:
                x = getattr(e, "x", 0.0) or 0.0
                y = getattr(e, "y", 0.0) or 0.0
                update_compass_heading(math.degrees(math.atan2(-x, y)) % 360)
            except Exception as ex:
                _log.error("Magnetometer update error: %s", ex)

        mag = ft.Magnetometer(on_reading=handle_magnetometer_reading,
                              interval=ft.Duration(milliseconds=100), enabled=True)
        if mag not in page.services:
            page.services.append(mag)

    side.append(ft.ResponsiveRow(tiles, spacing=8, run_spacing=8))
    side_col = ft.Column(side, spacing=16, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    body = ft.Container()

    def resize(w):
        narrow = w < 760
        side_w = 0 if narrow else min(360, w * 0.36)
        # dial fills what's left of the width, capped so it also fits a laptop-height window
        dial_size = max(220, min(520, (w if narrow else w - side_w - 24) - 16, (page.height or 800) - 220))
        heading_text.size = dial_size * 0.09
        dial = ft.Container(build_dial(dial_size), width=dial_size, height=dial_size, rotate=0.0,
                            animate_rotation=ft.Animation(150, ft.AnimationCurve.EASE_OUT))
        state["dial"] = dial
        rim = ft.Container(width=dial_size, height=dial_size, border_radius=dial_size,
                           border=ft.Border.all(2, ft.Colors.OUTLINE))
        center = ft.Container(
            ft.Column([heading_text, ft.Text("HEADING", size=11, color=GOLD, weight=ft.FontWeight.W_600,
                                             style=ft.TextStyle(letter_spacing=1.5))],
                      horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0, tight=True),
            width=dial_size * 0.36, height=dial_size * 0.36, border_radius=dial_size, bgcolor=DIAL_BG,
            border=ft.Border.all(1, DIAL_RING), alignment=ft.Alignment(0, 0),  # = inner ring (0.36R)
        )
        compass.controls = [pointer, ft.Stack([dial, rim, center], width=dial_size, height=dial_size,
                                              alignment=ft.Alignment(0, 0))]
        if narrow != state["narrow"]:
            state["narrow"] = narrow
            side_col.width = None if narrow else side_w
            body.content = (ft.Column([compass, side_col], spacing=16, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
                            if narrow else
                            ft.Row([ft.Container(compass, expand=True, alignment=ft.Alignment(0, 0)), side_col],
                                   spacing=24, vertical_alignment=ft.CrossAxisAlignment.START))
        elif not narrow:
            side_col.width = side_w
        paint_heading()

    resize(content_w())
    return on_resize(ft.Column([page_header(ft.Icons.EXPLORE, "Compass"), body],
                               spacing=20, expand=True, scroll=ft.ScrollMode.ADAPTIVE), resize)
