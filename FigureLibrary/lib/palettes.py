"""palettes: colour schemes and publication sizes shared by all figures.

Qualitative schemes must be used as given (no interpolation). Always pair colour with a second
cue (shape, line style, label) so figures survive greyscale printing and colour-vision deficiency.
"""

# Okabe & Ito (2008), Color Universal Design. https://jfly.uni-koeln.de/color/
OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

# Paul Tol, qualitative schemes (colour-blind safe). https://personal.sron.nl/~pault/
TOL_BRIGHT = ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"]
TOL_VIBRANT = ["#EE7733", "#0077BB", "#33BBEE", "#EE3377", "#CC3311", "#009988", "#BBBBBB"]
TOL_MUTED = ["#CC6677", "#332288", "#DDCC77", "#117733", "#88CCEE", "#882255", "#44AA99", "#999933", "#AA4499"]
TOL_LIGHT = ["#77AADD", "#EE8866", "#EEDD88", "#FFAABB", "#99DDFF", "#44BB99", "#BBCC33", "#AAAA00", "#DDDDDD"]

# Role colours for wireless diagrams (consistent across papers)
ROLE = {
    "ink": "#111111",          # text, primary strokes
    "signal": "#2f6db5",       # desired / serving link
    "interference": "#c0392b", # interfering link (also dashed)
    "reflected": "#2f9a68",    # RIS-reflected / relayed path (also dash-dot)
    "backhaul": "#8a8a8a",     # backhaul / backbone (dashed)
    "control": "#7b4fa0",      # control plane / guarantees
    "training": "#555555",     # training-only elements (dashed border)
    "ground": "#f4f2ed",
    "grid": "#dcd8cf",
    "safety_fill": "#f4c7c3",
    "safety_edge": "#9b1c14",
}

# Tints for panels: (border, fill)
LANES = {
    "blue": ("#3463c4", "#e3eaf8"),
    "green": ("#2f9a68", "#e1f1e8"),
    "amber": ("#dc9a1e", "#fbefd6"),
    "purple": ("#7b4fa0", "#eee8f5"),
    "grey": ("#555555", "#f6f6f4"),
}

# Publication sizes (inches) and resolution targets
IEEE = {
    "single_col_in": 3.5,      # IEEE Transactions column (~1050 px at 300 ppi)
    "double_col_in": 7.16,     # full text width (~2150 px at 300 ppi)
    "dpi_line_art": 600,       # IEEE: line art > 600 dpi
    "dpi_color": 300,          # IEEE: colour / greyscale > 300 dpi (we render at 600)
    "min_font_pt": 6.5,        # house rule: smallest text at print size
    "body_font_pt": 7.0,
    "title_font_pt": 8.0,
    "min_line_mm": 0.1,        # thinnest printed stroke
    "margin_mm": 2.0,
}


def px(width_in, dpi=600):
    return int(round(width_in * dpi))
