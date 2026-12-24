# Optime: renkli görüntüde palet optimizasyonu

Renkli görüntüler için palet optimizasyonu. Fotoğrafı 8 veya 16 renkle temsil etmek için K-means ile oluşturulan palet yerel aramayla iyileştirilir. İki arama aynı renk değiştirme tekliflerini kullanır; birinde bütün pikseller eşit, diğerinde kenar pikselleri daha ağırlıklıdır.

## Makale ve deneyler

- [Makale taslağı](makale/MAKALE.md)
- [BSDS500 ve Kodak sonuçları, ham ölçümler ve çalıştırma yönergesi](makale/README.md)

## Başlangıç örnekleri

- [MATLAB kodu ve örnek çıktısı](#matlab-çalıştırma)
- [Python kodu, kurulum ve deney sonuçları](python/README.md)

## MATLAB çalıştırma

MATLAB'da bu klasörü açıp Command Window'a yaz:

```matlab
renkli_goruntu_matlab;
```

Kod `kahve.png` dosyasını 8 renkle işler; çıktıları `matlab_sonuc` klasörüne yazar. Kendi fotoğrafın için: `renkli_goruntu_matlab('fotograf.jpg', 16);`

- [MATLAB kodu](renkli_goruntu_matlab.m)
- [İndirilebilir vize paketi](Renkli_Goruntu_MATLAB_Vize.zip)
- [Örnek sonuç tablosu](ornek_sonuc_8renk/kosular.csv)

Paket örneği GNU Octave 9.4.0 ile çalıştırılmıştır. Fotoğraf: Rachel Michetti, CC0 (scikit-image `coffee`).

![Kahve fotoğrafı ve dört yöntemin 8 renkli çıktısı](ornek_sonuc_8renk/karsilastirma_etiketli.png)
