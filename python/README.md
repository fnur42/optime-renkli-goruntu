# Renkli görüntülerde palet optimizasyonu

Optimizasyon dersi. Ara sınavda tek bir renkli görüntünün sekiz renge nasıl indirildiğini ve bir palet rengini değiştirmenin hatayı nasıl etkilediğini göster.

## İlk çalıştırma

Depoyu indirip bu `python` klasöründe PowerShell aç. Python 3.12 ile:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\renkli_goruntu.py
```

Son komut, paketle gelen kahve görüntüsünü 8 renkle işler ve benim_sonucum klasörüne sonuç yazar. Klasör varsa --cikti ile başka bir ad ver. İlk bakılacak dosya ornek_karsilastirma.png. kosular.csv içinde dört yöntemin ölçümleri, arama_izi.csv içinde her teklif sonrasındaki en iyi maliyet var.

## Kodun ilk okunacak yeri

renkli_goruntu.py içindeki paleti_iyilestir fonksiyonundan başla. Döngüde başlangıç paletinin bir rengini değiştirip maliyeti yeniden hesaplıyoruz:

```python
denenen = palet.copy()
denenen[yer] = yeni_renk
hata = maliyet(denenen, uzaklik, agirlik)
if hata < en_iyi:
    palet, en_iyi = denenen, hata
```

Asıl dosyada aday renk zaten palette varsa değişiklik yapılmaz. Bir piksel, Lab uzayında kendisine en yakın palet rengiyle temsil edilir. Eşit ağırlıklı aramada tüm örnek pikseller aynı önemdedir. Kenar ağırlıklı aramada amaç fonksiyonunun %30'u kenar piksellerinin ortalama hatasına ayrılır.

CIEDE2000 (ΔE00), orijinal ve oluşturulan görüntü arasındaki renk farkını ölçer. Küçük değer daha iyi. Kodun kabul kararı için kullandığı maliyet ise kare Lab mesafesidir. İkisi farklı ölçüler olduğu için maliyetin düşmesi, her ΔE00 ölçümünün mutlaka düşeceği anlamına gelmez.

## Ara sınavda nasıl gösterebilirsin?

1. `ornek_karsilastirma.png` dosyasında orijinal fotoğrafı ve sekiz renkli çıktıları aç. Optimizasyonda karar verdiğimiz şey, palete hangi sekiz rengin gireceği.
2. `paleti_iyilestir` fonksiyonunda bir aday rengi denediğimiz ve maliyet azalırsa değişikliği tuttuğumuz satırları göster. Kahve örneğinde kenar ağırlıklı arama 160 tekliften birini kabul etti: `#c27e4d` yerine `#c27e51`. Aramanın kendi maliyeti 83,45'ten 82,93'e indi.
3. `kosular.csv` dosyasında kahve görüntüsünün iki arama sonucunu karşılaştır. Kenardaki renk hatası 6,166'dan 6,147'ye inerken tüm görüntüdeki hata 4,899'dan 4,938'e çıktı. Kenarlara daha çok önem vermenin bedelini bu iki sayıyla anlatabilirsin.

## Diğer çalıştırmalar

```powershell
.\.venv\Scripts\python.exe .\renkli_goruntu.py --gorsel ".\fotograf.png" --renk 16 --cikti benim_fotografim
.\.venv\Scripts\python.exe .\renkli_goruntu.py --pilot --cikti benim_pilotum
```

Pilot: dört örnek görüntü, 8 ve 16 renk, üç tohum. Örnek görseli ve gerçek kayıtları [sonuclar/pilot](sonuclar/pilot/) klasöründe inceleyebilirsin.

Final deneyi için [resmî BSDS500 arşivini](https://www2.eecs.berkeley.edu/Research/Projects/CS/vision/grouping/BSR/BSR_bsds500.tgz) indirip çıkar. BSR/BSDS500/data/images/test klasörünü göster:

```powershell
.\.venv\Scripts\python.exe .\renkli_goruntu.py --bsds-klasoru ".\BSR\BSDS500\data\images\test" --islem 4 --cikti benim_bsds_sonucum
```

BSDS500'ün 200 test fotoğrafı paketle dağıtılmaz. bsds500_test_listesi.json dosyasında kaynak ve SHA-256 kontrolleri var. Bu çalışmada fotoğraflar renk farkını ölçmek için kullanıldı. Bölütleme etiketleri kullanılmadı.

DENEY_PLANI.md parametreleri ve birincil karşılaştırmayı kaydeder. Ana deneyin ham sonuçları [sonuclar/bsds500_test](sonuclar/bsds500_test/) klasöründedir. Süreler çalıştırılan bilgisayara göre değişir.

Görsel: scikit-image coffee örneği; fotoğraf Rachel Michetti, CC0. Diğer pilot kaynakları ve yöntem kaynakları makale taslağında belirtilmiştir.

