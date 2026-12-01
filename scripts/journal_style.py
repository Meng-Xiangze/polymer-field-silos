"""Shared Nature/ACS-like plotting defaults for this project."""
from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib import font_manager

# Okabe–Ito / muted journal palette
OKABE = {
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "green": "#009E73",
    "sky": "#56B4E9",
    "orange": "#E69F00",
    "purple": "#CC79A7",
    "yellow": "#F0E442",
    "gray": "#999999",
    "black": "#000000",
}
FIELD_COLORS = {
    "aging": OKABE["blue"],
    "catalytic": OKABE["vermillion"],
    "battery": OKABE["green"],
}
CJK_FONT = "Noto Sans CJK SC"

# Standard short community names for figures. Newlines keep a shared two-line
# rhythm on compact axes: Polymer aging, Chemical recycling, Battery aging.
COMMUNITY_LABELS = {
    True: ("Polymer\naging", "Chemical\nrecycling", "Battery\naging"),
    False: ("聚合物\n老化", "化学\n回收", "电池\n老化"),
}
PAIR_LABELS = {
    True: (
        "Polymer aging–\nChemical recycling",
        "Polymer aging–\nBattery aging",
        "Chemical recycling–\nBattery aging",
    ),
    False: (
        "聚合物老化–\n化学回收",
        "聚合物老化–\n电池老化",
        "化学回收–\n电池老化",
    ),
}


def community_labels(english: bool) -> tuple[str, str, str]:
    return COMMUNITY_LABELS[bool(english)]


def community_label_map(english: bool) -> dict[str, str]:
    aging, chemical, battery = community_labels(english)
    return {"aging": aging, "catalytic": chemical, "battery": battery}


def pair_labels(english: bool) -> tuple[str, str, str]:
    return PAIR_LABELS[bool(english)]


# Four short lines, for narrow axes (Fig. 3b) where two-line pair names collide.
PAIR_LABELS_NARROW = {
    True: (
        "Polymer\naging–\nChemical\nrecycling",
        "Polymer\naging–\nBattery\naging",
        "Chemical\nrecycling–\nBattery\naging",
    ),
    False: (
        "聚合物\n老化–\n化学\n回收",
        "聚合物\n老化–\n电池\n老化",
        "化学\n回收–\n电池\n老化",
    ),
}


def pair_labels_narrow(english: bool) -> tuple[str, str, str]:
    return PAIR_LABELS_NARROW[bool(english)]



def setup_style() -> str:
    regular = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    bold = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    for p in (regular, bold):
        if Path(p).exists():
            try:
                font_manager.fontManager.addfont(p)
            except Exception:
                pass
    plt.rcParams.update(
        {
            "font.family": CJK_FONT,
            "font.size": 8,
            "axes.unicode_minus": False,
            "axes.linewidth": 0.6,
            "axes.labelsize": 8,
            "axes.titlesize": 8,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "legend.fontsize": 7.5,
            "legend.frameon": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "savefig.dpi": 600,
            "svg.hashsalt": "polymer-field-silos",  # deterministic SVG ids
            "svg.fonttype": "path",
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    return CJK_FONT


def panel_label(ax, letter: str, text: str = "", x: float = -0.08, y: float = 1.08) -> None:
    """Bold lowercase panel letter at the top-left, optional short label."""
    label = rf"$\mathbf{{{letter}}}$"
    if text:
        ax.text(
            x,
            y,
            f"{letter}  {text}",
            transform=ax.transAxes,
            fontsize=9,
            fontweight="bold",
            ha="left",
            va="bottom",
            clip_on=False,
        )
    else:
        ax.text(
            x,
            y,
            letter,
            transform=ax.transAxes,
            fontsize=9,
            fontweight="bold",
            ha="left",
            va="bottom",
            clip_on=False,
        )


def thin_spines(ax, left_bottom_only: bool = True) -> None:
    for side, spine in ax.spines.items():
        spine.set_linewidth(0.6)
        spine.set_color("#333333")
        if left_bottom_only and side in ("top", "right"):
            spine.set_visible(False)
