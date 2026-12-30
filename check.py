"""Smoke check: python check.py  (no network, no window)."""
import sys, os, types
sys.argv = ["check"]
import flet as ft

ft.run = lambda *a, **k: None  # importing main must not start the app
import main
from pages import compass, nakshatra_calc, shila_calc, matrix_view, shastra_docs

# compass sectors: boundaries and wrap-around
d = compass.get_gujarati_direction
assert d(0) == d(359.9) == d(22.4) == "ઉત્તર (North)"
assert d(22.5).startswith("ઇશાન") and d(90).startswith("પૂર્વ") and d(337.5).startswith("ઉત્તર")
assert d(292.4).startswith("પશ્ચિમ") and d(292.5).startswith("વાયવ્ય") and d(-10).startswith("ઉત્તર")

# every page builds with a stub page
for width, mode in ((1200, ft.ThemeMode.LIGHT), (390, ft.ThemeMode.DARK)):  # desktop + phone, both themes
    page = types.SimpleNamespace(width=width, height=800, platform=None, services=[], update=lambda: None,
                                 theme_mode=mode, platform_brightness=ft.Brightness.LIGHT)
    for view in (nakshatra_calc.NakshatraCalcView, shila_calc.ShilaCalcView, matrix_view.MatrixView,
                 shastra_docs.ShastraDocsView, compass.CompassView):
        root = view(page)
        assert root is not None, view.__name__
        resize = (root.data or {}).get("resize") if isinstance(root.data, dict) else None
        for w in (300, 390, 599, 600, 760, 900, 1200, 1920, 390):  # live window resizing, both ways
            if resize:
                resize(w)

# sample tiers: exact at each tier, straight in between, always growing
for x, *sizes in shila_calc.SAMPLE_TIERS:
    assert [round(v, 6) for v in shila_calc.shila_sizes(x)] == sizes
assert [round(v, 3) for v in shila_calc.shila_sizes(450)] == [30.0, 24.0]
grown = [shila_calc.shila_sizes(x) for x in range(24, 1201)]
assert all(a[0] < b[0] and a[1] < b[1] for a, b in zip(grown, grown[1:]))
assert abs(nakshatra_calc.octagon_area(10) - 82.843) < 0.001
assert nakshatra_calc.SHASTRA_DATA, "matrix_data.json not loaded"

# every sample file the pages name is there
for name in ["sample-shila", *(f"{p}-{i}" for _, p, n in shastra_docs.GALLERIES for i in range(1, n + 1))]:
    assert os.path.exists(f"assets/{name}.webp"), name
assert all(shastra_docs.read_csv(f"sample-{n}.csv") for n in ("south", "squares", "reference", "match"))
assert len(matrix_view.load_matrix()) == 22
print("all checks passed")
