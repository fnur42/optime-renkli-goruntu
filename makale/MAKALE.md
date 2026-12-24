# Renk nicemlemede kenar ağırlığı: BSDS500 ve Kodak üzerinde eşlenmiş bir karşılaştırma

Fatma Nur Uzun

## Öz

Bu çalışma, küçük renk paletlerinde kenar piksellerine verilen ağırlığın genel renk hatasıyla nasıl bir ödünleşim oluşturduğunu inceler. Beş ağırlık düzeyiyle yerel palet araması, ortak başlangıç paleti ve aynı renk değiştirme teklifleriyle karşılaştırılmıştır. K-means, ağırlıklı K-means ve median-cut paletleri de değerlendirmeye alınmıştır. BSDS500 test kümesinden 200, Kodak kümesinden 24 görüntü, iki palet boyutu ve üç tohumla değerlendirilmiştir. Her yöntem için genel ve kenar piksellerinde ortalama CIEDE2000 hatası ölçülmüştür. Kenar ağırlığı 0,30 olduğunda, eşit ağırlıklı aramaya göre kenar hatası BSDS500’de 0,0461, Kodak’ta 0,0291 azalmış, genel hata sırasıyla 0,0293 ve 0,0305 artmıştır. Daha yüksek kenar ağırlıkları, iki kümede de daha büyük kenar kazanımı ve daha yüksek genel hata üretmiştir. Bu sonuçlar, sabit aday havuzu ve arama bütçesinde kenar vurgusunun ortalama renk hatasını nasıl dağıttığını gösterir.

**Anahtar kelimeler:** renk nicemleme, palet optimizasyonu, kenar ağırlığı, yerel arama, CIEDE2000.

## Abstract

This study examines the trade-off between color error on edge pixels and on the full image when quantizing images to small palettes. Five edge-weight levels were compared using local palette search with identical initial palettes and replacement proposals. K-means, weighted K-means, and median-cut served as additional palette baselines. The evaluation covered 200 BSDS500 test images and 24 Kodak images, two palette sizes, and three seeds. Mean CIEDE2000 error was measured on all pixels and on a fixed edge mask. At an edge weight of 0.30, edge error fell by 0.0461 on BSDS500 and 0.0291 on Kodak relative to uniform local search, while overall error rose by 0.0293 and 0.0305, respectively. Larger weights produced larger mean edge gains and larger overall losses on both datasets. The results characterize how edge weights redistribute color error under a fixed candidate pool and search budget.

**Keywords:** color quantization, palette optimization, edge weighting, local search, CIEDE2000.

## 1. Giriş

Renk nicemlemede amaç, bir görüntüyü az sayıda renkle temsil etmektir. Palet küçük olduğunda geniş ve düz bölgelerdeki renklere iyi uyan bir çözüm, daha az piksel içeren renk geçişlerini aynı doğrulukla temsil edemeyebilir. Kenar piksellerine ek ağırlık vermek, palet seçiminde bu geçişleri daha etkili hâle getirir. Bu çalışmanın sorusu, sabit palet boyutu ve teklif bütçesi altında bu kazanımın ne kadar olduğu ve genel renk hatasının nasıl değiştiğidir.

Heckbert (1982), sınırlı palet üretimi ile görüntü renklerinin palete eşlenmesini ayrı adımlar olarak ele almıştır. Median-cut bu çalışmadaki klasik palet karşılaştırmasının temelidir. Çelebi (2011), K-means’in renk nicemlemedeki başarısının başlatma ve uygulama ayrıntılarına bağlı olduğunu göstermiştir. Bu nedenle eşit ve kenar ağırlıklı iki aramada başlatma, aday renkler ve teklif sırası eşlenmiştir. Mekânsal nicemleme ve yarı tonlama arasında doğrudan ilişki kuran yaklaşımlar da bulunmaktadır (Puzicha et al., 2000). Burada mekânsal bilgi, sadece özgün görüntüden hesaplanan kenar maskesi yoluyla amaç fonksiyonuna girmektedir. Çıktı aşamasında yarı tonlama kullanılmamıştır.

Çalışmanın katkısı, yeni bir renk farkı ölçütü geliştirmekten ziyade kenar ağırlığını nicemleme aramasında tek başına değiştirip genel ve bölgesel hatayı birlikte ölçmektir. Ağırlıklı K-means ile median-cut, aynı hata ölçeğinde iki ek karşılaştırma sağlar. Kodak deneyi, BSDS500’de kullanılan 0,30 ağırlığını yeniden ayarlamadan ayrı bir fotoğraf kümesine uygular.

## 2. Veri ve yöntem

### 2.1. Görüntüler ve kenar maskesi

BSDS500’ün 200 görüntülük resmî test bölümü kullanılmıştır (Arbeláez et al., 2011). Bağımsız görüntüler Kodak Lossless True Color Image Suite’teki 24 PNG dosyasından alınmıştır (Franzen, t.y.). Her iki kümede de uzun kenar en çok 256 piksel olacak biçimde en-boy oranı korunarak Lanczos yeniden boyutlandırma yapılmış ve görüntü CIELAB uzayına dönüştürülmüştür. BSDS500 insan segmentasyon etiketleri değerlendirmeye alınmamıştır.

Özgün görüntünün her Lab kanalı için yatay ve düşey Sobel gradyanlarının kareleri toplanmıştır. En yüksek puanlı yaklaşık %10 piksel arasından pozitif gradyanlı olanlar kenar maskesine girmiştir. Bir görüntüde bütün yöntemler aynı maskede ölçülmüştür. Dolayısıyla kenar hatası, nicemleme sonrası yeniden hesaplanan bir kenar algılama başarısı değildir.

### 2.2. Palet ve arama amacı

Palet boyutları 8 ve 16, tohumlar 11, 12 ve 13’tür. Her tohumda en çok 3.072 piksel, yerine koymadan örneklenmiştir. Örneklemde kenar pikseli yoksa son seçilen piksel bir kenar pikseliyle değiştirilmiştir. En çok 768 farklı örnek RGB rengi aday havuzunu oluşturur. Standart K-means’in Lab merkezleri, toplam kare uzaklığı en aza indiren bire bir atamayla bu adaylara eşlenir.

Bir pikselin palete uzaklığı, en yakın palet renginin kare Öklid Lab uzaklığıdır. Denklem (1), bütün örnek piksellerin ve kenar örnek piksellerinin katkısını birleştirir.

$$
 J_alpha(P)=(1-alpha)rac{1}{|S|}sum_{iin S}d_i(P)
             +alpharac{1}{|E|}sum_{iin E}d_i(P),quad
 d_i(P)=min_{pin P}|ell_i-p|_2^2. 	ag{1}
$$

Burada $P$ Lab cinsinden palet, $ell_i$ pikselin Lab değeri, $S$ örneklenen pikseller, $E$ ise örneklem içindeki kenar pikselleridir. $E$, $S$’nin alt kümesi olduğu için $alpha$, kenar hatasına ayrılan ek ağırlığı ifade eder. Eşit ağırlıklı arama $alpha=0$ kullanır. Önceki ana deneyin değeri $alpha=0,30$’dur. Ek taramada 0,10, 0,50 ve 0,70 denenmiştir.

Her yerel arama aynı sıradaki 160 tek renk değiştirme teklifini değerlendirir. Önerilen renk palette zaten varsa palet korunur. Aksi hâlde ilgili renk değiştirilir ve amaç değeri sayısal toleranstan (10⁻¹⁰) daha fazla düştüğünde teklif kabul edilir. Başlangıç maliyetiyle birlikte 161 değerlendirme kaydedilir. Farklı bir kabul kararı sonraki teklifin uygulanacağı paleti değiştirebilir. Eşleme, başlangıç paleti ve teklif dizisi içindir.

### 2.3. Karşılaştırma yöntemleri

| Yöntem | Başlangıç ve palet üretimi |
|---|---|
| Standart K-means | Lab uzayında üç başlatma, en çok 100 iterasyon ve RGB adaylarına eşleme |
| Beş yerel arama | Aynı K-means paleti ve 160 teklif. Kenar ağırlığı 0, 0,10, 0,30, 0,50 veya 0,70 |
| Ağırlıklı K-means | Aynı adaylara eşlenmiş başlangıç merkezleri, 0,30 ağırlığı, tek başlatma ve en çok 100 iterasyon |
| Median-cut | Pillow MEDIANCUT ile küçültülmüş RGB görüntünün tamamından palet çıkarma ve titreşimleme kullanmadan renk indirgeme |

Median-cut için Pillow çıktısında kullanılan RGB renklerinden palet çıkarılmıştır. Diğer yöntemlerle aynı değerlendirme kuralını uygulamak için bu palet de Lab uzayına dönüştürülmüş ve pikseller en yakın Lab rengine yeniden atanmıştır. Dolayısıyla karşılaştırma Pillow’un varsayılan piksel atamasından ziyade **ürettiği palet** üzerindedir. Median-cut deterministik olduğu için üç tohumun temsil ettiği satırlar aynı paleti kullanır. Tohumlar ayrı fotoğraflar olarak değerlendirilmemiştir.

### 2.4. Ölçüm ve istatistik

Bütün pikseller ve sabit kenar maskesi için ortalama CIEDE2000 ($Delta E_{00}$) ayrı hesaplanmıştır (Sharma et al., 2005). Bu ölçüm nicemleme maliyetindeki kare Lab uzaklığından farklıdır. Tüm renkler küçük bir palete atandığından kullanılan benzersiz renk sayısı da kaydedilmiştir.

Her fotoğrafta, aynı palet boyutu ve tohuma ait yöntem farkları eşlenmiştir. Ana karşılaştırma için iki palet boyutu ve üç tohuma ait farkların ortalaması alınmış, böylece her fotoğraf tek bir gözlem olarak kullanılmıştır. %95 yüzdelik bootstrap aralıkları fotoğraf düzeyinde 5.000 yerine koymalı çekimle hesaplanmıştır (Efron & Tibshirani, 1993). İki veri kümesinin aralıkları ayrı tutulmuştur. Ağırlık taraması ve ek karşılaştırmalar betimleyicidir. Aralıklar çoklu karşılaştırmaya göre düzeltilmemiştir.

## 3. Bulgular

Genişletilmiş deney BSDS500’de 9.600, Kodak’ta 1.152 yöntem kaydı üretmiştir. BSDS500’de eşit ve 0,30 kenar ağırlıklı arama arasındaki görüntü bazlı genel ve kenar farklarının 400’ü de önceki deney kayıtlarıyla birebir örtüşmüştür. Bu kontrol yalnızca renk hatası farklarına aittir. Palet üretim süresi donanım ve çalışma yüküyle değişebildiğinden birincil sonuç olarak kullanılmamıştır.

**Tablo 1. Kenar ağırlığı 0,30 olan arama eksi eşit ağırlıklı arama**

| Veri kümesi | Kenar ΔE₀₀ farkı [%95 aralık] | Genel ΔE₀₀ farkı [%95 aralık] | Kenar hatası azalan görüntü |
|---|---:|---:|---:|
| BSDS500 | −0,0461 [−0,0542, −0,0383] | +0,0293 [+0,0243, +0,0347] | 178/200 |
| Kodak | −0,0291 [−0,0493, −0,0137] | +0,0305 [+0,0172, +0,0458] | 18/24 |

Tablo 1’de negatif değer kenar ağırlıklı yöntemde daha küçük hata anlamına gelir. Her iki kümede de kenar hatasının ortalama azalışına genel hatada bir artış eşlik etmiştir. Kodak’taki aralık, 24 fotoğrafın oluşturduğu daha küçük örnekleme dayanır. İki palet boyutundaki sonuçlar ayrıca CSV dosyalarında yer almaktadır.

**Tablo 2. Ağırlık taraması ve diğer paletlerin eşit aramaya göre ortalama farkları**

| Yöntem | BSDS500 kenar | BSDS500 genel | Kodak kenar | Kodak genel |
|---|---:|---:|---:|---:|
| Yalnız K-means | +0,0006 | +0,0003 | −0,0006 | +0,0014 |
| Yerel arama, 0,10 | −0,0090 | +0,0030 | −0,0039 | +0,0041 |
| Yerel arama, 0,30 | −0,0461 | +0,0293 | −0,0291 | +0,0305 |
| Yerel arama, 0,50 | −0,1124 | +0,1226 | −0,0875 | +0,1123 |
| Yerel arama, 0,70 | −0,1787 | +0,3152 | −0,1292 | +0,2673 |
| Ağırlıklı K-means | −0,2376 | +0,1065 | −0,2315 | +0,1131 |
| Median-cut | +1,0223 | +0,6882 | +1,2718 | +0,8257 |

Tablo 2 ve Şekil 1’de, yerel arama içinde ağırlık yükseldikçe ortalama kenar hatasının azaldığı ve ortalama genel hatanın arttığı görülmektedir. Kodak’ta en düşük ağırlıktaki kenar farkı için aralık [−0,0101, +0,0014] olup sıfırı içerir. Ağırlıklı K-means, iki veri kümesinde de en düşük ortalama kenar hatasını vermiştir. 0,30 ağırlıklı yerel arama ise ona göre daha az genel hata üretmiştir. Median-cut, bu uygulama ve değerlendirme koşullarında iki ölçütte de eşit aramadan daha yüksek ortalama hata vermiştir.

![Eşit aramaya göre genel ve kenar ΔE00 farkları.](agirlik_dengesi.png)

**Şekil 1.** Yerel arama ağırlıkları için genel ve kenar hatasının değişimi. Eşit arama başlangıç noktasıdır. Sağa doğru genel hata artar, aşağı doğru kenar hatası azalır. Kare işaret ağırlıklı K-means’i gösterir. Median-cut, Şekil 1’in eksenlerini sıkıştırmamak için Tablo 2’de ayrı gösterilmiştir.

## 4. Tartışma

Eşlenmiş teklif düzeni, kenar ağırlığı değiştiğinde hangi sonucun ortaya çıktığını aynı arama ailesi içinde görmeye olanak vermiştir. BSDS500 ve Kodak’ta aynı yönde gözlenen değişim, 0,30 ayarının değerlendirilen iki fotoğraf kümesinde benzer bir ödünleşim ürettiğini gösterir. Etki mutlak renk hatasına göre küçüktür. Bu büyüklüğün kullanıcı tarafından ayırt edilip edilmeyeceği ayrı bir algı değerlendirmesi gerektirir.

Ağırlıklı K-means’in kenar ölçütünde daha iyi olması, yerel aramanın kendi ağırlık taraması içindeki eğilimini geçersiz kılmaz. İki algoritma farklı güncellemeler yapar ve farklı sonuç dengeleri sunar. Örneğin genel hatanın düşük kalması daha önemliyse, güçlü kenar ağırlığıyla elde edilen ek kazanımın karşılığında ödün verilen genel doğruluğun da hesaba katılması gerekir. Median-cut sonucunun yorumunda kullanılan kütüphane uygulaması, RGB palet üretimi ve ortak Lab yeniden ataması birlikte göz önünde tutulmalıdır.

Sonuçlar iki küçük palet, tek yeniden boyutlandırma ölçeği ve tek kenar maskesi tanımıyla sınırlıdır. Hata ölçüsü, özgün görüntüde belirlenen piksellerin renk doğruluğunu ölçer. Bölütleme performansı, kenar geometrisi veya insan tercihi hakkında doğrudan çıkarım sağlamaz. Ağırlık taraması, uygulama gereksiniminden bağımsız bir en iyi ağırlık belirlemek için kullanılmamıştır.

## 5. Sonuç

Eşit ve 0,30 kenar ağırlıklı yerel arama karşılaştırmasında, küçük bir kenar hatası azalımı her iki görüntü kümesinde de genel hata artışıyla birlikte ortaya çıkmıştır. Ek ağırlıklar bu ödünleşimin büyüklüğünü, ağırlıklı K-means ve median-cut karşılaştırmaları da başka palet üreticilerinin aynı ölçülerdeki yerini göstermiştir. Sonuçlar, küçük bir paletle renk nicemlemede yöntemin değerlendirilmesi için genel ve kenar hatalarının birlikte raporlanması gerektiğini desteklemektedir.

## Veri ve kod erişimi

Python kodu, dosya doğrulama listeleri, ham ölçümler ve özet tablolar [deney yönergesinde](README.md) bulunur. Görüntü dosyaları kaynak sitelerinden temin edilir.

## Kaynakça

- Arbeláez, P., Maire, M., Fowlkes, C., & Malik, J. (2011). Contour detection and hierarchical image segmentation. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 33*(5), 898–916. https://doi.org/10.1109/TPAMI.2010.161
- Celebi, M. E. (2011). Improving the performance of k-means for color quantization. *Image and Vision Computing, 29*(4), 260–271. https://doi.org/10.1016/j.imavis.2010.10.002
- Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall.
- Franzen, R. (t.y.). *Kodak lossless true color image suite*. https://r0k.us/graphics/kodak/
- Heckbert, P. S. (1982). Color image quantization for frame buffer display. *ACM SIGGRAPH Computer Graphics, 16*(3), 297–307. https://doi.org/10.1145/965145.801294
- Puzicha, J., Held, M., Ketterer, J., Buhmann, J. M., & Fellner, D. W. (2000). On spatial quantization of color images. *IEEE Transactions on Image Processing, 9*(4), 666–682. https://doi.org/10.1109/83.841942
- Sharma, G., Wu, W., & Dalal, E. N. (2005). The CIEDE2000 color-difference formula: Implementation notes, supplementary test data, and mathematical observations. *Color Research & Application, 30*(1), 21–30. https://doi.org/10.1002/col.20070
