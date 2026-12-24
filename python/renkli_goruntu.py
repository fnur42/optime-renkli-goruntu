"""Renkli görüntüyü az sayıda renkle temsil et ve paleti iyileştir."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import multiprocessing as mp
import os
import time
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from pathlib import Path

# Küçük matrislerde her sürecin tek iş parçacığı kullanması yeterli.
for degisken in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[degisken] = "1"

import numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import sobel
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from skimage import color, data
from sklearn.cluster import KMeans

BOYUT = 256
ORNEK_PIKSEL = 3072
ADAY_RENK = 768
DENEME = 160
KENAR_PAYI = 0.10
KENAR_AGIRLIGI = 0.30
TOHUMLAR = (11, 12, 13)
RENK_SAYILARI = (8, 16)
DEMO_GORSELLERI = ("coffee", "astronaut", "chelsea", "rocket")
YONTEMLER = ("kmeans", "esit_arama", "kenar_arama", "kenar_kmeans")
ADLAR = dict(zip(YONTEMLER, (
    "K-means", "Eşit ağırlıklı arama", "Kenar ağırlıklı arama", "Ağırlıklı K-means",
)))


def goruntu_oku(yol, ad):
    """Kendi dosyanı veya paketle gelen örneği RGB olarak yükle."""
    if yol is None:
        image = Image.fromarray(getattr(data, ad)())
    else:
        with Image.open(yol) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
    image.thumbnail((BOYUT, BOYUT), Image.Resampling.LANCZOS)
    return np.asarray(image.convert("RGB"))


def kenar_bul(lab):
    """Üç Lab kanalındaki Sobel değişiminden en güçlü %10'u seç."""
    guc = np.zeros(lab.shape[:2])
    for kanal in range(3):
        x = lab[..., kanal]
        guc += sobel(x, axis=0, mode="reflect") ** 2 + sobel(x, axis=1, mode="reflect") ** 2
    guc = guc.ravel()
    sirali = np.argsort(-guc, kind="stable")[:max(1, int(np.ceil(guc.size * KENAR_PAYI)))]
    maske = np.zeros(guc.size, dtype=bool)
    maske[sirali] = guc[sirali] > 0
    if not maske.any():
        raise ValueError("Bu görüntüde ölçülebilecek renk geçişi yok.")
    return maske


def maliyet(palet, uzaklik, agirlik):
    """Her pikseli en yakın palet rengiyle temsil et; ağırlıklı hatayı topla."""
    piksel_hatasi = uzaklik[palet].min(axis=0)
    return float(np.dot(agirlik, piksel_hatasi))


def paleti_iyilestir(baslangic, uzaklik, agirlik, teklifler):
    """Optimizasyon: bir rengi değiştir, yalnızca hata düşerse kabul et."""
    palet = baslangic.copy()
    en_iyi = maliyet(palet, uzaklik, agirlik)
    iz = [en_iyi]
    kabul = 0
    for yer, yeni_renk in teklifler:
        denenen = palet.copy()
        if yeni_renk not in denenen:
            denenen[yer] = yeni_renk
        hata = maliyet(denenen, uzaklik, agirlik)
        if hata < en_iyi - 1e-10:
            palet, en_iyi = denenen, hata
            kabul += 1
        iz.append(en_iyi)
    return palet, iz, kabul


def adaylara_esle(merkezler, aday_lab):
    """Merkezleri, görüntüden alınan farklı RGB renklerine eşleştir."""
    satir, sutun = linear_sum_assignment(cdist(merkezler, aday_lab, "sqeuclidean"))
    assert len(satir) == len(merkezler)
    return sutun


def kalite(lab, kenar, palet_rgb, palet_lab):
    """Tüm görüntüyü yeniden renklendir; genel ve kenar hatasını ölç."""
    pikseller = lab.reshape(-1, 3)
    atama = cdist(pikseller, palet_lab, "sqeuclidean").argmin(axis=1)
    fark = color.deltaE_ciede2000(pikseller, palet_lab[atama])
    assert np.isfinite(fark).all()
    yeni = palet_rgb[atama].reshape(lab.shape)
    return float(fark.mean()), float(fark[kenar].mean()), int(np.unique(atama).size), yeni


def gorsel_deneyi(gorev, *, ek_agirliklar=(), median_cut=False):
    ad, yol, renkler, tohumlar, gorsel_al = gorev
    rgb = goruntu_oku(yol, ad)
    lab = color.rgb2lab(rgb)
    kenar = kenar_bul(lab)
    pix_lab = lab.reshape(-1, 3)
    pix_rgb = rgb.reshape(-1, 3)
    if gorsel_al and (ek_agirliklar or median_cut):
        raise ValueError("Genişletilmiş deneyde örnek paneli ayrı hazırlanır.")
    if len(set(ek_agirliklar)) != len(ek_agirliklar) or any(
        not 0 < weight <= 1 or weight == KENAR_AGIRLIGI for weight in ek_agirliklar
    ):
        raise ValueError("Ek ağırlıklar benzersiz olmalı ve temel ağırlığı tekrar etmemeli.")
    satirlar, ornek = [], None
    goruntu = Image.fromarray(rgb) if median_cut else None
    for tohum in tohumlar:
        rng = np.random.default_rng(tohum)
        indeks = rng.choice(len(pix_rgb), min(ORNEK_PIKSEL, len(pix_rgb)), replace=False)
        if not kenar[indeks].any():
            indeks[-1] = np.flatnonzero(kenar)[0]
        sec_lab = pix_lab[indeks]
        sec_kenar = kenar[indeks]
        aday_rgb = np.unique(pix_rgb[indeks], axis=0)
        if len(aday_rgb) < max(renkler):
            raise ValueError(f"{ad}: örneklemde istenen paleti oluşturacak kadar farklı renk yok.")
        if len(aday_rgb) > ADAY_RENK:
            aday_rgb = aday_rgb[np.sort(rng.choice(len(aday_rgb), ADAY_RENK, replace=False))]
        aday_lab = color.rgb2lab(aday_rgb.reshape(1, -1, 3)).reshape(-1, 3)
        t = time.process_time()
        uzaklik = cdist(aday_lab, sec_lab, "sqeuclidean")
        uzaklik_sure = time.process_time() - t
        esit = np.full(len(indeks), 1 / len(indeks))
        agir = (1 - KENAR_AGIRLIGI) * esit + KENAR_AGIRLIGI * sec_kenar / sec_kenar.sum()
        for k in renkler:
            t = time.process_time()
            km = KMeans(n_clusters=k, n_init=3, max_iter=100, random_state=tohum)
            km.fit(sec_lab)
            ilk = adaylara_esle(km.cluster_centers_, aday_lab)
            ilk_sure = time.process_time() - t
            teklif_rng = np.random.default_rng(1000 + tohum + k)
            teklifler = np.column_stack((teklif_rng.integers(k, size=DENEME),
                                         teklif_rng.integers(len(aday_rgb), size=DENEME)))
            paletler = {"kmeans": (ilk, ilk_sure, [], 0)}
            aramalar = {"esit_arama": esit, "kenar_arama": agir}
            for alpha in ek_agirliklar:
                aramalar[f"kenar_arama_{alpha:g}"] = (
                    (1 - alpha) * esit + alpha * sec_kenar / sec_kenar.sum()
                )
            for yontem, w in aramalar.items():
                t = time.process_time()
                palet, iz, kabul = paleti_iyilestir(ilk, uzaklik, w, teklifler)
                paletler[yontem] = (palet, ilk_sure + uzaklik_sure + time.process_time() - t, iz, kabul)
                assert len(iz) == DENEME + 1 and np.all(np.diff(iz) <= 0)
            t = time.process_time()
            wkm = KMeans(n_clusters=k, init=aday_lab[ilk].copy(), n_init=1,
                         max_iter=100, random_state=tohum)
            wkm.fit(sec_lab, sample_weight=agir * len(indeks))
            son = adaylara_esle(wkm.cluster_centers_, aday_lab)
            paletler["kenar_kmeans"] = (son, ilk_sure + time.process_time() - t, [], 0)

            if median_cut:
                t = time.process_time()
                median = goruntu.quantize(colors=k, method=Image.Quantize.MEDIANCUT,
                                           dither=Image.Dither.NONE)
                palet_rgb = np.unique(np.asarray(median.convert("RGB")).reshape(-1, 3), axis=0)
                median_sure = time.process_time() - t
                if not 1 <= len(palet_rgb) <= k:
                    raise RuntimeError("Median-cut palet boyutu geçersiz.")
                palet_lab = color.rgb2lab(palet_rgb.reshape(1, -1, 3)).reshape(-1, 3)
                genel, kenar_hatasi, kullanilan, _ = kalite(lab, kenar, palet_rgb, palet_lab)
                sec_uzaklik = cdist(sec_lab, palet_lab, "sqeuclidean").min(axis=1)
                satirlar.append({
                    "gorsel": ad, "renk": k, "tohum": tohum, "yontem": "median_cut",
                    "piksel": len(pix_rgb), "kenar_piksel": int(kenar.sum()),
                    "ornek_piksel": len(indeks), "aday_renk": "",
                    "de00_genel": genel, "de00_kenar": kenar_hatasi,
                    "palet_cpu_s": median_sure, "kullanilan_renk": kullanilan,
                    "arama_degerlendirmesi": 0, "kabul": 0,
                    "orneklem_esit_maliyet": float(esit @ sec_uzaklik),
                    "orneklem_kenar_maliyet": float(agir @ sec_uzaklik),
                    "palet_rgb": " ".join("#%02x%02x%02x" % tuple(row) for row in palet_rgb),
                })

            resimler, izler, etiketler = {}, {}, {}
            for yontem in paletler:
                palet, sure, iz, kabul = paletler[yontem]
                assert len(np.unique(palet)) == k
                genel, kenar_hatasi, kullanilan, yeni = kalite(lab, kenar, aday_rgb[palet], aday_lab[palet])
                assert 1 <= kullanilan <= k
                satirlar.append({
                    "gorsel": ad, "renk": k, "tohum": tohum, "yontem": yontem,
                    "piksel": len(pix_rgb), "kenar_piksel": int(kenar.sum()),
                    "ornek_piksel": len(indeks), "aday_renk": len(aday_rgb),
                    "de00_genel": genel, "de00_kenar": kenar_hatasi,
                    "palet_cpu_s": sure, "kullanilan_renk": kullanilan,
                    "arama_degerlendirmesi": len(iz), "kabul": kabul,
                    "orneklem_esit_maliyet": maliyet(palet, uzaklik, esit),
                    "orneklem_kenar_maliyet": maliyet(palet, uzaklik, agir),
                    "palet_rgb": " ".join("#%02x%02x%02x" % tuple(row) for row in aday_rgb[palet]),
                })
                if gorsel_al and ornek is None:
                    resimler[yontem] = yeni
                    izler[yontem] = iz
                    etiketler[yontem] = (genel, kenar_hatasi)
            if gorsel_al and ornek is None:
                ornek = dict(ad=ad, rgb=rgb, kenar=kenar.reshape(rgb.shape[:2]), k=k, tohum=tohum,
                             resimler=resimler, izler=izler, etiketler=etiketler)
    return satirlar, ornek


def csv_yaz(yol, satirlar):
    with yol.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)


def ornek_kaydet(ornek, cikti):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(2, 3, figsize=(10.2, 7.1), layout="constrained")
    panels = [("Orijinal", ornek["rgb"]), ("Kenar maskesi", ornek["kenar"])]
    for method in YONTEMLER:
        g, e = ornek["etiketler"][method]
        panels.append((f"{ADLAR[method]}\nGenel {g:.2f} · Kenar {e:.2f}", ornek["resimler"][method]))
    for a, (title, image) in zip(ax.flat, panels):
        a.imshow(image, cmap="gray" if image.ndim == 2 else None)
        a.set_title(title, fontsize=11)
        a.axis("off")
    fig.suptitle(f"{ornek['ad'].capitalize()} · {ornek['k']} renk · ΔE00 hatası", fontsize=15)
    fig.savefig(cikti / "ornek_karsilastirma.png", dpi=160)
    plt.close(fig)
    Image.fromarray(ornek["rgb"]).save(cikti / "orijinal.png")
    for method, image in ornek["resimler"].items():
        Image.fromarray(image).save(cikti / f"{method}.png")
    csv_yaz(cikti / "arama_izi.csv", [
        {"yontem": m, "degerlendirme": i + 1, "en_iyi_maliyet": j}
        for m, iz in ornek["izler"].items() for i, j in enumerate(iz)
    ])


def ozetle(satirlar, cikti):
    renkler = sorted({r["renk"] for r in satirlar})
    genel = []
    for k in renkler:
        for method in YONTEMLER:
            grup = [r for r in satirlar if r["renk"] == k and r["yontem"] == method]
            genel.append(dict(renk=k, yontem=method, kosu=len(grup),
                              **{key: float(np.mean([r[key] for r in grup]))
                                 for key in ("de00_genel", "de00_kenar", "palet_cpu_s")}))
    csv_yaz(cikti / "yontem_ozeti.csv", genel)
    index = {(r["gorsel"], r["renk"], r["tohum"], r["yontem"]): r for r in satirlar}
    assert len(index) == len(satirlar)
    gorseller = sorted({r["gorsel"] for r in satirlar})
    tohumlar = sorted({r["tohum"] for r in satirlar})
    farklar = []
    for ad in gorseller:
        satir = {"gorsel": ad}
        for olcut in ("de00_genel", "de00_kenar"):
            for baz in ("esit_arama", "kenar_kmeans"):
                satir[f"kenar_arama_eksi_{baz}_{olcut}"] = float(np.mean([
                    index[ad, k, s, "kenar_arama"][olcut] - index[ad, k, s, baz][olcut]
                    for k in renkler for s in tohumlar
                ]))
        farklar.append(satir)
    csv_yaz(cikti / "gorsel_bazinda_farklar.csv", farklar)
    secim = np.random.default_rng(918).integers(len(gorseller), size=(5000, len(gorseller)))
    etkiler = {}
    for key in list(farklar[0])[1:]:
        x = np.array([r[key] for r in farklar])
        aralik = np.percentile(x[secim].mean(axis=1), [2.5, 97.5]).tolist() if len(x) > 1 else None
        etkiler[key] = {"ortalama": float(x.mean()), "yuzde95_bootstrap": aralik,
                        "iyilesen_gorsel": int((x < 0).sum()), "gorsel_sayisi": len(x)}
    return genel, etkiler


def bsds_yollari(klasor):
    manifest = json.loads(Path(__file__).with_name("bsds500_test_listesi.json").read_text())
    yollar = []
    for kayit in manifest["gorseller"]:
        p = klasor / kayit["ad"]
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != kayit["sha256"]:
            raise ValueError(f"Resmî test görüntüsü yok veya farklı: {p.name}")
        yollar.append((p.stem, str(p.resolve())))
    assert len(yollar) == 200
    return yollar


def main(args):
    if args.bsds_klasoru:
        mod, yollar = "bsds500_test", bsds_yollari(args.bsds_klasoru)
    elif args.pilot:
        mod, yollar = "pilot", [(ad, None) for ad in DEMO_GORSELLERI]
    elif args.gorsel:
        mod, yollar = "tek_gorsel", [(args.gorsel.stem, str(args.gorsel.resolve()))]
    else:
        mod, yollar = "ornek", [("coffee", None)]
    renkler = RENK_SAYILARI if mod in ("pilot", "bsds500_test") else (args.renk,)
    tohumlar = TOHUMLAR if mod in ("pilot", "bsds500_test") else (11,)
    args.cikti.mkdir(parents=True, exist_ok=False)
    gorevler = [(ad, yol, renkler, tohumlar, i == 0 and mod != "bsds500_test")
                for i, (ad, yol) in enumerate(yollar)]
    t = time.perf_counter()
    satirlar = []
    executor = (ProcessPoolExecutor(args.islem, mp_context=mp.get_context("spawn"))
                if args.islem > 1 else None)
    try:
        iterator = executor.map(gorsel_deneyi, gorevler) if executor else map(gorsel_deneyi, gorevler)
        for i, (rows, ornek) in enumerate(iterator, 1):
            satirlar.extend(rows)
            if ornek:
                ornek_kaydet(ornek, args.cikti)
            if i == len(yollar) or i % 20 == 0:
                print(f"{mod}: {i}/{len(yollar)} görüntü tamamlandı.", flush=True)
    finally:
        if executor:
            executor.shutdown(cancel_futures=True)
    assert len(satirlar) == len(yollar) * len(renkler) * len(tohumlar) * len(YONTEMLER)
    csv_yaz(args.cikti / "kosular.csv", satirlar)
    ortalamalar, farklar = ozetle(satirlar, args.cikti)
    bilgi = dict(mod=mod, gorsel=len(yollar), kosu=len(satirlar), renkler=renkler, tohumlar=tohumlar,
                 sure_s=time.perf_counter() - t, ortalamalar=ortalamalar, eslesik_farklar=farklar,
                 surumler={k: version(k) for k in ("numpy", "scipy", "scikit-learn", "scikit-image", "pillow")})
    (args.cikti / "sonuc.json").write_text(json.dumps(bilgi, indent=2, ensure_ascii=False), encoding="utf-8")
    for row in ortalamalar:
        print(f"{row['renk']:2d} renk | {ADLAR[row['yontem']]:24s} | "
              f"genel {row['de00_genel']:.3f} | kenar {row['de00_kenar']:.3f}")
    print(f"Sonuç klasörü: {args.cikti.resolve()}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--gorsel", type=Path, help="Kendi renkli görüntün")
    mode.add_argument("--pilot", action="store_true", help="Dört paket örneği")
    mode.add_argument("--bsds-klasoru", type=Path, help="BSDS500'ün resmî images/test klasörü")
    p.add_argument("--renk", type=int, choices=RENK_SAYILARI, default=8)
    p.add_argument("--islem", type=int, choices=range(1, 9), default=1, metavar="1-8")
    p.add_argument("--cikti", type=Path, default=Path("benim_sonucum"))
    main(p.parse_args())


