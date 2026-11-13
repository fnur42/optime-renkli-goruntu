# Renkli görüntü deney planı

10 Kasım 2026. Ölçüm başlamadan önce sabitlenen kararlar.

Araştırma sorusu: Aynı başlangıç paleti, aday renk havuzu ve teklif sayısında, kenar piksellerine daha yüksek ağırlık vermek kenar bölgelerindeki renk hatasını azaltıyor mu? Bunun görüntü genelindeki hata ve palet üretim süresiyle birlikte değerlendirilmesi amaçlanır.

- Problem: en çok 8 veya 16 renk kullanan RGB görüntü nicemlemesi. Piksel, CIELAB'da en yakın palet rengine atanır.
- Boyut: uzun kenar en çok 256 piksel, Lanczos; oran korunur. Kenar maskesi, özgün yeniden boyutlanmış görüntünün üç Lab kanalındaki Sobel gradyanlarının kareleri toplamına göre en güçlü %10 pozitif pikseldir.
- Palet öğrenimi: tohum 11, 12 ve 13; eşit olasılıkla ve yerine koymadan en çok 3072 piksel. Bunlardaki farklı RGB renklerinden en çok 768 aday. Her koşul aynı örneklemi ve aday havuzunu kullanır. Örnekleme kenar pikseli içermiyorsa son örnek ilk kenar pikseliyle değiştirilir.
- Başlangıç: CIELAB K-means (3 başlangıç, en çok 100 iterasyon). Merkezler toplam kare mesafeyi en aza indiren eşleme ile farklı aday RGB renklerine atanır.
- Arama: başlangıç paletinden başlayarak 160 tek renk değişikliği teklifi. Eşit ve kenar ağırlıklı arama aynı konum ve renk tekliflerini kullanır. Teklifteki renk zaten paletteyse palet değişmez; değerlendirme sayılır. Yalnızca maliyet düşerse kabul edilir.
- Maliyet: piksel başına en yakın palete kare Lab mesafesi. J0 tüm örnek piksellerin ortalaması. J0,30 = 0,70 × tüm örnek ortalaması + 0,30 × örnek kenar pikselleri ortalaması.
- Dört koşul: K-means başlangıcı; eşit ağırlıklı arama; kenar ağırlıklı arama; aynı başlangıç merkezlerinden ve aynı kenar ağırlıklarından çalışan ağırlıklı K-means (en çok 100 iterasyon, tekrar aday renklere eşlenir). Aramalar başlangıç dahil 161 maliyet hesabı yapar; K-means süre ile karşılaştırılır.
- Pilot: scikit-image coffee, astronaut, chelsea, rocket. Ara sınav örneği coffee, 8 renk, tohum 11.
- Ana değerlendirme: resmî BSDS500 test bölümündeki 200 görüntünün tamamı, 8 ve 16 renk, üç tohum. Parametreler pilot veya ana sonuçlara bakılarak ayarlanmaz. BSDS500'ün bölümleme etiketleri ve ölçütleri kullanılmaz; fotoğraflar renk nicemleme değerlendirmesi içindir.
- Ölçüt: yeniden oluşturulan görüntünün tüm piksellerinde ve kenar maskesinde ortalama CIEDE2000 renk farkı. Küçük değer daha iyi. Palet üretim CPU süresi ayrıca raporlanır; hazırlık, görsel çıktı ve kalite hesabı hariç, ortak başlangıç ve yerel aramanın mesafe ön hesabı dahil.
- Birincil karşılaştırma: kenar ağırlıklı eksi eşit ağırlıklı aramanın kenar ΔE00 farkı. K ve tohumlar her fotoğraf içinde ortalanır; fotoğraflar eşit ağırlıklıdır. 5000 görüntü düzeyi eşlenmiş bootstrap, %95 yüzdelik aralık. Genel hata, süre ve ağırlıklı K-means karşılaştırması ikincildir. Pilot özetleri betimleyicidir.

