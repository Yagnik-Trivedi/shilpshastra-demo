# Shilpshastra demo

A calculator and reference app for temple architecture, in Gujarati and English. It is made with
Python and [Flet](https://flet.dev), with one layout for desktop and one for phones, and a light
and a dark theme.

> **Everything it shows is sample data.** This is a public copy of an app I made for a client.
> Their tables, formulas, drawings, branding and licence system are not here. Do not use these
> numbers to build anything.

## Pages

| Page | What it does |
|---|---|
| Nakshatra Calculator | Area of a rectangle, circle or octagon, the row it falls on (1 to 27), and circles and octagons of equal area |
| Shila Calculator | Two stone sizes for a building length |
| Measurement Matrix | Pick a cell in two quadrants and read the answers in the other two, with zoom |
| Shastra Docs | Reference tables, shown as tables or cards, and picture galleries |
| Compass | Eight directions with Gujarati names, from the phone's sensor |

## Run it

```powershell
pip install -r requirements.txt
python main.py
```

## Check it

```powershell
python check.py
```

This builds every page at phone and desktop widths, in both themes, without opening a window.

`scripts/make_samples.py` makes all the sample tables and pictures again. It needs Pillow.

## License

MIT, see [LICENSE](LICENSE). The font Noto Sans Gujarati is under the
[SIL Open Font License](assets/OFL.txt).
