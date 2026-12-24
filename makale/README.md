# Makale deneyi

[Makale taslağı](MAKALE.md) · [Ağırlık grafiği](agirlik_dengesi.png)

Eski BSDS500 deneyini aynı ayarlarla yeniden çalıştırdık. Ek olarak median-cut paletini, üç yeni kenar ağırlığını ve Kodak kümesini kullandık. BSDS500 ve Kodak sonuçları ayrı CSV'lerde tutulur.

| Veri kümesi | Görüntü | Yöntem kaydı | Çıktılar |
|---|---:|---:|---|
| BSDS500 test | 200 | 9.600 | [Özet](sonuclar/bsds500/yontem_ozeti.csv), [eşlenmiş farklar](sonuclar/bsds500/eslenik_farklar.csv), [ham ölçümler](sonuclar/bsds500/kosular.csv.gz) |
| Kodak | 24 | 1.152 | [Özet](sonuclar/kodak/yontem_ozeti.csv), [eşlenmiş farklar](sonuclar/kodak/eslenik_farklar.csv), [ham ölçümler](sonuclar/kodak/kosular.csv.gz) |

Her veri klasöründeki `gorsel_farklari.csv.gz`, bootstrap hesabına giren görüntü bazındaki farkları içerir. `.csv.gz` dosyalarını bir arşiv aracıyla açabilir ya da Python'un `gzip` modülüyle okuyabilirsin. Hata ölçüleri küçüldükçe renk farkı azalır. Eşlenmiş farklar ilgili yöntem eksi eşit ağırlıklı yerel aramadır.

## Deneyi yeniden çalıştırma

BSDS500 arşivinden `BSR/BSDS500/data/images/test` klasörünü çıkar. Kodak için `kodim01.png`–`kodim24.png` dosyalarını aynı klasöre indir. Betik her iki veri kümesinde dosyaları SHA-256 listesine göre kontrol eder.

- [BSDS500 resmî arşivi](https://www2.eecs.berkeley.edu/Research/Projects/CS/vision/grouping/BSR/BSR_bsds500.tgz)
- [Kodak fotoğrafları](https://r0k.us/graphics/kodak/)

Depo kökünde, Python 3.12 ile:

```shell
python -m pip install -r python/requirements.txt
python python/makale_deneyi.py --bsds BSR/BSDS500/data/images/test --cikti bsds_tekrar --islem 4
python python/makale_deneyi.py --kodak kodak --cikti kodak_tekrar --islem 4
python python/makale_grafigi.py --bsds bsds_tekrar --kodak kodak_tekrar --cikti agirlik_dengesi.png
```

Her komut için yeni bir çıktı klasörü adı kullan. Paket sürümleri `ortam.json` dosyalarında kayıtlıdır. Palet CPU süreleri çalışma ortamına göre değişebilir.
