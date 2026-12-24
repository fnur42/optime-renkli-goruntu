"""Palet ağırlığı taraması ve ikinci veri kümesiyle karşılaştırma."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from importlib.metadata import version
from pathlib import Path

import renkli_goruntu as temel

np = temel.np
AGIRLIKLAR = (0.1, 0.5, 0.7)
YONTEMLER = (*temel.YONTEMLER, "median_cut", *(f"kenar_arama_{a:g}" for a in AGIRLIKLAR))
OLCUTLER = ("de00_genel", "de00_kenar")


def kodak_yollari(folder, manifest):
    expected = json.loads(manifest.read_text(encoding="utf-8"))["gorseller"]
    if set(expected) != {f"kodim{i:02}.png" for i in range(1, 25)}:
        raise ValueError("Kodak manifestinde tam 24 beklenen dosya olmalı.")
    paths = []
    for name, digest in sorted(expected.items()):
        p = folder / name
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Eksik veya farklı Kodak dosyası: {p}")
        paths.append((p.stem, str(p.resolve())))
    return paths


def analiz(rows, output):
    by_method, keys = defaultdict(list), {}
    for row in rows:
        key = (row["gorsel"], row["renk"], row["tohum"], row["yontem"])
        if key in keys:
            raise ValueError(f"Yinelenen deney kaydı: {key}")
        keys[key] = row
        by_method[row["renk"], row["yontem"]].append(row)
    images = sorted({key[0] for key in keys})
    expected = {(img, k, seed, m) for img in images for k in temel.RENK_SAYILARI
                for seed in temel.TOHUMLAR for m in YONTEMLER}
    if not images or keys.keys() != expected:
        raise ValueError("Eksik ya da beklenmeyen deney kaydı.")
    summary = [
        {"renk": k, "yontem": m, "kosu": len(rows),
         **{field: float(np.mean([float(r[field]) for r in rows]))
            for field in (*OLCUTLER, "palet_cpu_s")}}
        for (k, m), rows in sorted(by_method.items())
    ]
    temel.csv_yaz(output / "yontem_ozeti.csv", summary)
    draw = np.random.default_rng(918).integers(len(images), size=(5000, len(images)))
    effects = []
    per_image = []
    for palette in ("birlesik", *temel.RENK_SAYILARI):
        sizes = temel.RENK_SAYILARI if palette == "birlesik" else (palette,)
        for method in YONTEMLER:
            if method == "esit_arama":
                continue
            for metric in OLCUTLER:
                x = np.asarray([np.mean([
                    float(keys[i, k, s, method][metric]) - float(keys[i, k, s, "esit_arama"][metric])
                    for k in sizes for s in temel.TOHUMLAR
                ]) for i in images])
                low, high = np.percentile(x[draw].mean(axis=1), [2.5, 97.5])
                effects.append({"renk": palette, "yontem": method, "olcut": metric,
                                "gorsel": len(images), "fark": float(x.mean()),
                                "alt95": float(low), "ust95": float(high),
                                "azalan": int((x < 0).sum()), "artan": int((x > 0).sum())})
                per_image.extend({"gorsel": name, "renk": palette, "yontem": method,
                                  "olcut": metric, "fark": float(value)}
                                 for name, value in zip(images, x, strict=True))
    temel.csv_yaz(output / "eslenik_farklar.csv", effects)
    temel.csv_yaz(output / "gorsel_farklari.csv", per_image)


def run(name, paths, output, workers):
    if len(paths) != {"bsds500": 200, "kodak": 24}[name]:
        raise ValueError(f"{name}: beklenen görüntü sayısı sağlanmadı.")
    output.mkdir(parents=True, exist_ok=False)
    jobs = [(ad, path, temel.RENK_SAYILARI, temel.TOHUMLAR, False) for ad, path in paths]
    solve = partial(temel.gorsel_deneyi, ek_agirliklar=AGIRLIKLAR, median_cut=True)
    rows = []
    with ProcessPoolExecutor(workers) as pool:
        for i, (result, _) in enumerate(pool.map(solve, jobs), 1):
            rows.extend(result)
            if i % 20 == 0 or i == len(jobs):
                print(f"{name}: {i}/{len(jobs)}", flush=True)
    temel.csv_yaz(output / "kosular.csv", rows)
    analiz(rows, output)
    (output / "ortam.json").write_text(json.dumps({
        "veri": name, "gorsel": len(paths), "kosu": len(rows),
        "paketler": {p: version(p) for p in ("numpy", "scipy", "scikit-image", "scikit-learn", "pillow")},
    }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--bsds", type=Path)
    source.add_argument("--kodak", type=Path)
    parser.add_argument("--cikti", type=Path, required=True)
    parser.add_argument("--islem", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    if args.bsds:
        run("bsds500", temel.bsds_yollari(args.bsds), args.cikti, args.islem)
    else:
        run("kodak", kodak_yollari(args.kodak, Path(__file__).with_name("kodak_listesi.json")),
            args.cikti, args.islem)
