r"""IEEE journal figure style and helpers (paper-finalize skill asset).

Copy into a manuscript's figures\ folder as _figutil.py, then set RUNS and the STYLE map for the paper.
* Reads a results.csv under RUNS and aggregates over seeds (mean, 95% Student-t half-width).
* IEEE style: Times-like serif (STIX mathtext), 8 pt labels/ticks, 7 pt legends; single column 3.5 in (COLW), double
  column 7.16 in (TEXTW); figures saved at exact size, so \includegraphics[width=\columnwidth] keeps nominal fonts.
  For another venue change COLW/TEXTW and the font settings in rcParams.
* One encoding per method (STYLE): colour + marker + line style, readable in black-and-white print.
  Default categorical palette validated with the dataviz validate_palette.js (light mode, white surface, adjacent
  pairs: all PASS, every slot >= 3:1 contrast): #0072B2, #D55E00, #009E73, #B07D00, #C2549A, #6250D6, #3E9BD6, #A0522D.
  Theory and bound curves are black or gray, dashed or dotted, without markers.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FixedLocator, LogLocator, NullFormatter, NullLocator  # noqa: E402
from scipy import stats  # noqa: E402

RUNS = Path(r"SET_ME")      # folder holding the run directories, each with a results.csv; set per paper
HERE = Path(__file__).resolve().parent

COLW, TEXTW = 3.5, 7.16           # IEEE column and text widths (in)

PALETTE = ["#0072B2", "#D55E00", "#009E73", "#B07D00", "#C2549A", "#6250D6", "#3E9BD6", "#A0522D"]
GRID = "#d9d9d9"
INK = "#000000"
INK2 = "#666666"                  # secondary theory curves

# ---------------------------------------------------------------------------------------------------------------
# One encoding per method across the whole paper.
# ---------------------------------------------------------------------------------------------------------------
_DASH = (0, (4.0, 1.6))
_DASHDOT = (0, (4.0, 1.2, 1.0, 1.2))
_DOT = (0, (1.0, 1.2))
_LDASH = (0, (6.0, 1.6))

STYLE = {
    # Rename/extend these roles for the paper (keep one entry per method, the same everywhere in the paper).
    "ours": dict(color=PALETTE[0], marker="o", ls="-", lw=1.4, zorder=5),        # the proposed method
    "base1": dict(color=PALETTE[1], marker="s", ls=_DASHDOT, lw=1.0, zorder=4),
    "base2": dict(color=PALETTE[2], marker="^", ls=_DASH, lw=1.0, zorder=4),
    "base3": dict(color=PALETTE[3], marker="v", ls=_DOT, lw=1.1, zorder=4),
    "base4": dict(color=PALETTE[4], marker="D", ls=_LDASH, lw=1.0, zorder=4),
    "base5": dict(color=PALETTE[5], marker="P", ls=_DASH, lw=1.0, zorder=4),
    "base6": dict(color=PALETTE[6], marker="X", ls=_DASHDOT, lw=1.0, zorder=4),
    "base7": dict(color=PALETTE[7], marker="h", ls=_DOT, lw=1.1, zorder=4),
    "oracle": dict(color="#333333", marker="*", ls="-", lw=1.0, zorder=3),       # ideal / full-information reference
    "naive": dict(color="#8c8c8c", marker="x", ls=_DASHDOT, lw=1.0, zorder=3),   # naive / no-coordination reference
    # theory / bound curves
    "theory": dict(color=INK, marker="", ls="--", lw=0.9, zorder=6),
    "theory2": dict(color=INK2, marker="", ls=":", lw=1.1, zorder=6),
    "theory3": dict(color=INK, marker="", ls="-", lw=0.8, zorder=6),
}
# Secondary metrics (not methods) that share an axis with a method curve, e.g. rate shortfall next to power change.
METRIC = {
    "power": dict(color=PALETTE[0], marker="o", ls="-", lw=1.2, zorder=5),
    "shortfall": dict(color=PALETTE[1], marker="s", ls=_DASHDOT, lw=1.0, zorder=4),
    "alt1": dict(color=PALETTE[2], marker="^", ls=_DASH, lw=1.0, zorder=4),
    "alt2": dict(color=PALETTE[5], marker="D", ls=_DASHDOT, lw=1.0, zorder=4),
}
# Ordered (ordinal) blue ramp for families of one method at several targets (light -> dark = larger target).
BLUE_RAMP = ["#6aa9dc", "#2f7fc1", "#0b4f8a"]

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 7, "axes.titlesize": 8,
    "axes.linewidth": 0.6, "axes.edgecolor": "#333333", "axes.labelpad": 2.0,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.4, "ytick.minor.size": 1.4,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
    "xtick.major.pad": 2.5, "ytick.major.pad": 2.0,
    "axes.grid": True, "axes.grid.which": "major", "grid.color": GRID, "grid.linewidth": 0.4, "grid.linestyle": "-",
    "axes.axisbelow": True,
    "lines.linewidth": 1.1, "lines.markersize": 3.6, "lines.markeredgewidth": 0.5,
    "legend.frameon": False, "legend.handlelength": 2.4, "legend.handletextpad": 0.5, "legend.borderaxespad": 0.3,
    "legend.columnspacing": 1.0, "legend.labelspacing": 0.25, "legend.borderpad": 0.3,
    "figure.constrained_layout.use": True,
    "figure.constrained_layout.h_pad": 0.02, "figure.constrained_layout.w_pad": 0.02,
    "figure.constrained_layout.hspace": 0.02, "figure.constrained_layout.wspace": 0.04,
    "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.formatter.use_mathtext": True,
})


# ---------------------------------------------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------------------------------------------
def load(run):
    df = pd.read_csv(RUNS / run / "results.csv")
    return df[df.method != "all"]


def ci95(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 2:
        return 0.0
    return stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)


def agg(series, by):
    """series indexed by a MultiIndex containing level(s) `by`; returns DataFrame mean, ci, n (NaN dropped)."""
    g = series.dropna().groupby(level=by)
    return pd.DataFrame({"mean": g.mean(), "ci": g.apply(ci95), "n": g.count()})


# ---------------------------------------------------------------------------------------------------------------
# Figure and marks
# ---------------------------------------------------------------------------------------------------------------
def figure(ncols=1, h=2.3, w=COLW, nrows=1, **kw):
    fig, axs = plt.subplots(nrows, ncols, figsize=(w, h), **kw)
    return fig, axs


def curve(ax, x, a, key, label=None, band=True, table=None, markers=True, logfloor=None, **over):
    """Mean line with markers and a light 95% CI band. `a` is an agg() frame or an array of means.
    `over` overrides the style entry (e.g. marker="s")."""
    st = dict((table or STYLE)[key])
    st.update(over)
    mk = st.pop("marker") if markers else ""
    x = np.asarray(x, float)
    m = np.asarray(a["mean"] if isinstance(a, pd.DataFrame) else a, float)
    hollow = "mfc" in st
    ax.plot(x, m, color=st["color"], ls=st["ls"], lw=st["lw"], marker=mk or None,
            mec=st.get("mec", "white"), mfc=st.get("mfc", st["color"]), mew=0.8 if hollow else 0.5,
            ms=st.get("ms", plt.rcParams["lines.markersize"]), zorder=st["zorder"], label=label,
            solid_capstyle="round", dash_capstyle="round")
    if band and isinstance(a, pd.DataFrame) and np.any(np.asarray(a["ci"], float) > 0):
        ci = np.asarray(a["ci"], float)
        lo = m - ci
        if logfloor is not None:
            lo = np.maximum(lo, m * logfloor)
        if band == "bar":                # light error bars where a band would fold back (non-monotone x)
            ax.errorbar(x, m, yerr=[m - lo, ci], fmt="none", ecolor=st["color"], elinewidth=0.6, capsize=1.5,
                        capthick=0.6, alpha=0.6, zorder=st["zorder"] - 1)
        else:
            ax.fill_between(x, lo, m + ci, color=st["color"], alpha=0.15, lw=0, zorder=st["zorder"] - 2)


def theory(ax, x, y, key="theory", label=None, **over):
    st = dict(STYLE[key])
    st.update(over)
    ax.plot(np.asarray(x, float), np.asarray(y, float), color=st["color"], ls=st["ls"], lw=st["lw"],
            zorder=st["zorder"], label=label, dash_capstyle="butt")


def hline(ax, y, key="theory", label=None, **over):
    st = dict(STYLE[key])
    st.update(over)
    ax.axhline(y, color=st["color"], ls=st["ls"], lw=st["lw"], zorder=st["zorder"] - 3, label=label)


def zero_line(ax):
    ax.axhline(0.0, color="#999999", lw=0.5, zorder=1)


def panel(ax, tag, text=None):
    """Panel label above the axes, left aligned: '(a) Backbone, N=3'."""
    ax.set_title(tag if text is None else f"{tag} {text}", loc="left", fontsize=8, pad=3)


def log_ticks(ax, axis, ticks, labels=None):
    """Fixed, readable ticks on a log axis (major only, minor ticks off)."""
    labels = labels or [f"{t:g}" for t in ticks]
    a = ax.xaxis if axis == "x" else ax.yaxis
    a.set_major_locator(FixedLocator(ticks))
    a.set_ticklabels(labels)
    a.set_minor_locator(NullLocator())


def log_minor(ax, axis="y"):
    """Decade majors with light minor ticks (no minor labels)."""
    a = ax.xaxis if axis == "x" else ax.yaxis
    a.set_major_locator(LogLocator(base=10, numticks=12))
    a.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=12))
    a.set_minor_formatter(NullFormatter())


def legend(ax, loc="best", ncol=1, frame=False, **kw):
    lg = ax.legend(loc=loc, ncol=ncol, frameon=frame, **kw)
    if frame:
        fr = lg.get_frame()
        fr.set_facecolor("white")
        fr.set_alpha(0.85)
        fr.set_edgecolor("none")
        fr.set_linewidth(0)
    return lg


def top_legend(fig, handles=None, labels=None, ncol=None, axs=None):
    """One-row legend above the panels, outside the data area."""
    if handles is None:
        src = axs if axs is not None else fig.axes
        handles, labels, seen = [], [], set()
        for ax in np.atleast_1d(src):
            for h, lab in zip(*ax.get_legend_handles_labels()):
                if lab not in seen:
                    seen.add(lab)
                    handles.append(h)
                    labels.append(lab)
    return fig.legend(handles, labels, loc="outside upper center", ncol=ncol or len(labels), frameon=False,
                      handlelength=2.3, columnspacing=1.0)


def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf")
    fig.savefig(HERE / f"{name}.png", dpi=300)
    plt.close(fig)
