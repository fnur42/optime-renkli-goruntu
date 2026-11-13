OPTİMİZASYON DERSİ — MATLAB VİZE KODU

Amaç: Bir fotoğrafı 8 veya 16 renkle temsil edecek paleti seçmek.
Görüntüdeki her piksel, paletin kendisine en yakın rengiyle değiştirilir.

İLK ÇALIŞTIRMA

1. ZIP'i tamamen çıkar. Kahve örneğinin çalışması için kahve.png ile
   renkli_goruntu_matlab.m aynı klasörde kalsın.
2. MATLAB'da Current Folder (Geçerli Klasör) olarak çıkardığın
   Renkli_Goruntu_MATLAB klasörünü aç.
3. Command Window'a şu komutu yazıp Enter'a bas:

   renkli_goruntu_matlab;

Kod kahve örneğini 8 renkle işler. Sonuçları matlab_sonuc klasörüne
kaydeder; o klasör varsa bir sonraki boş adı kullanır. Ek araç kutusu
gerekmez.

Kendi fotoğrafını denemek için dosyayı aynı klasöre koy:

   renkli_goruntu_matlab('fotograf.jpg', 16);

Kahve örneğini 16 renkle denemek için:

   renkli_goruntu_matlab([], 16, 'kahve_16');

SONUCA NEREDEN BAKILIR?

- ornek_karsilastirma.png: Üst sırada orijinal, kenar maskesi ve K-means;
  alt sırada eşit ağırlıklı arama, kenar ağırlıklı arama ve ağırlıklı K-means.
- kosular.csv: Dört yöntemin genel ve kenar renk farkı (ΔE00), kabul
  edilen değişiklik sayısı, renkler ve palet oluşturma süresi.
- arama_izi.csv: Başlangıç (teklif sayısı 0) ve 160 deneme boyunca her iki
  aramanın o ana kadarki en düşük maliyeti.

VİZEDE KODDA GÖSTERİLECEK YER

renkli_goruntu_matlab.m içinde paleti_iyilestir fonksiyonunu bul.
Paletten bir rengi değiştiriyoruz. Amaç maliyeti azalırsa yeni paleti
saklıyoruz. K-means başlangıcı, teklif sırası ve renk sayısı iki aramada
aynı. Birinde örnek pikseller eşit ağırlıkta; diğerinde maliyetin %30'u
kenar piksellerinin ortalama hatasına ayrılıyor. Aramanın kabul ölçüsü
kare Lab uzaklığı; sonuç tablosunda CIEDE2000 renk farkı raporlanıyor.

PAKETTEKİ GERÇEK ÖRNEK ÇIKTI

ornek_sonuc_8renk, GNU Octave 9.4.0'da 11 tohumu ile çalıştırıldı.
karsilastirma_etiketli.png aynı koşunun okunaklı, etiketli görselidir.
Eşit ağırlıklı aramadan kenar ağırlıklı aramaya geçildiğinde bu örnekte
kenar ΔE00 değeri 6,191'den 6,051'e düştü; genel değer 4,853'ten 4,926'ya
yükseldi. Kenar ağırlıklı arama 160 teklifin ikisini kabul etti.
Python sürümünün ve farklı çalışma ortamlarının rastgele seçimleri
değişebildiği için örnek değerler bire bir eşleşmeyebilir.

Fotoğraf: Rachel Michetti, CC0 (scikit-image coffee örneği).
CIEDE2000: Sharma, Wu ve Dalal (2005), doi:10.1002/col.20070.
