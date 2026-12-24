"""Eşit ağırlıklı aramayı referans alan hata dengesi grafiği."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WEIGHTS = (("esit_arama", "0"), ("kenar_arama_0.1", "0,10"),
           ("kenar_arama", "0,30"), ("kenar_arama_0.5", "0,50"),
           ("kenar_arama_0.7", "0,70"))


def points(folder):
    with (folder / "eslenik_farklar.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = {(r["yontem"], r["olcut"]): float(r["fark"]) for r in csv.DictReader(stream)
                   if r["renk"] == "birlesik"}
    return {name: (records[name, "de00_genel"], records[name, "de00_kenar"])
            for name, metric in records if metric == "de00_genel"}


def draw(bsds, kodak, output):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.6), sharex=True, sharey=True,
                             layout="constrained")
    for ax, title, folder in zip(axes, ("BSDS500 (200 görüntü)", "Kodak (24 görüntü)"),
                                 (bsds, kodak), strict=True):
        values = points(folder)
        x, y = zip(*[(0, 0) if method == "esit_arama" else values[method]
                     for method, _ in WEIGHTS])
        ax.axhline(0, color="#aaaaaa", linewidth=0.8)
        ax.axvline(0, color="#aaaaaa", linewidth=0.8)
        ax.plot(x, y, "-o", color="#005577", label="Yerel arama")
        for i in range(len(WEIGHTS)):
            ax.annotate(WEIGHTS[i][1], (x[i], y[i]), xytext=(5, -13) if i == 1 else (5, 5),
                        textcoords="offset points", fontsize=9)
        ax.scatter(*values["kenar_kmeans"], marker="s", color="#8b3d17",
                   label="Ağırlıklı K-means")
        ax.set_title(title)
        ax.set_xlabel("Genel ΔE₀₀ farkı")
        ax.grid(alpha=0.16)
    axes[0].set_xlim(-0.016, 0.36)
    axes[0].set_ylabel("Kenar ΔE₀₀ farkı")
    axes[1].legend(loc="lower right", frameon=False)
    fig.savefig(output, dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bsds", type=Path, required=True)
    p.add_argument("--kodak", type=Path, required=True)
    p.add_argument("--cikti", type=Path, required=True)
    a = p.parse_args()
    draw(a.bsds, a.kodak, a.cikti)
