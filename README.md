# İstanbul Konut Fiyatı Tahmini ve Piyasa Segmentasyonu

**Veri Madenciliği dersi projesi.** İstanbul'daki **24.767 konut ilanı** üzerinde üç temel veri madenciliği tekniği uçtan uca uygulanır: fiyat tahmini (regresyon), piyasa segmentasyonu (kümeleme) ve fiyatla ilişkili özelliklerin keşfi (birliktelik kuralları).

| Teknik | Soru | Yöntem | Notebook |
|---|---|---|---|
| Regresyon | Bir dairenin fiyatı özelliklerinden ne kadar iyi tahmin edilir? | Linear Regression, Random Forest, Gradient Boosting | [`02_regresyon`](notebooks/02_regresyon.ipynb) |
| Kümeleme | İstanbul konut piyasası hangi doğal gruplara ayrılır? | K-Means (elbow + silhouette) | [`03_kumeleme`](notebooks/03_kumeleme.ipynb) |
| Birliktelik kuralları | Hangi özellikler yüksek (veya düşük) fiyatla birlikte görülür? | Apriori (support / confidence / lift) | [`04_birliktelik`](notebooks/04_birliktelik.ipynb) |

Keşifsel analiz ve temizleme: [`01_eda`](notebooks/01_eda.ipynb). Sunum: [`reports/sunum.pptx`](reports/sunum.pptx).

## Öne çıkan sonuçlar

- **Gradient Boosting** test setinde fiyat değişiminin **%83'ünü** açıklıyor (R² = 0,833, ortalama yüzde hata %18,1).
- Fiyatı en çok **mahalle, brüt m² ve ilçe** belirliyor.
- Piyasa **4 segmente** ayrılıyor; premium merkez segmentinin medyan fiyatı **21,5 milyon TL**, eski stok segmentininki 4,4 milyon TL.
- En güçlü kural: **büyük alan + pahalı bölge → yüksek fiyat** (güven %92, lift 2,77).

## Veri seti

- **Kaynak:** Kaggle — [brahimenesulusoy/istanbul-apartment-prices-2026](https://www.kaggle.com/datasets/brahimenesulusoy/istanbul-apartment-prices-2026) (38 ilçe, 30 sütun, Mart 2026 ilanları).
- Dosya, MIT lisanslı bir GitHub deposundan ([efekaravul/istanbul-housing-price-prediction](https://github.com/efekaravul/istanbul-housing-price-prediction)) alındı; lisansı [`data/raw/LICENSE_kaynak_repo.txt`](data/raw/LICENSE_kaynak_repo.txt). Verinin telif hakkı orijinal yayıncıya aittir.
- **Önemli:** Bunlar ilan fiyatlarıdır, gerçekleşen satış fiyatları değildir (pazarlık payı içerir). Veri tek bir döneme (Mart 2026) aittir.

Başlıca sütunlar: `price` (hedef), `gross_sqm`, `net_sqm`, `rooms`, `total_rooms`, `building_age`, `floor`, `total_floors`, `district`, `neighborhood`, `heating_type`, `building_condition`, `furnished`, `usage_status`, `deed_status`, `credit_eligible`, `maintenance_fee`.

## Yöntem akışı

```
ham veri (24.767) ─► temizleme (24.646) ─► özellik mühendisliği ─► train/test (%80/%20)
                                                        │
                    ┌───────────────────────────────────┼──────────────────────────────┐
                    ▼                                   ▼                              ▼
          Regresyon (log fiyat)             K-Means (4 segment)             Apriori (terzil + kategorik)
```

### 1. Keşifsel analiz ve temizleme

**Aykırı değerler.** Toplam fiyat yerine **birim fiyat (TL/m²)** bandı kullanıldı. Örneğin 92 m²'lik bir daire için 10 milyar TL gibi hatalı ilanlar ancak böyle ayırt edilebilir; 600 m²'lik gerçek bir villa ise korunur.

| Kural | Sınır |
|---|---|
| Birim fiyat | 10.000 – 600.000 TL/m² |
| Brüt m² | 20 – 600 |
| Net m² | ≤ brüt m² |
| Bina yaşı | ≤ 100 |
| Toplam oda | ≤ 10 |

Sonuç: **121 kayıt (%0,49) elendi → 24.646 ilan.**

| Fiyat dağılımı (ham ve temiz) | Eksik değerler |
|---|---|
| ![Fiyat dağılımı](reports/figures/fiyat_dagilimi.png) | ![Eksik değerler](reports/figures/eksik_degerler.png) |

**Eksik veri.** Bazı sütunlar %70'e varan oranda eksik (`floor_category` %70, `maintenance_fee` %64, `building_type` %59). Bu sütunlar **silinmedi**: eksiklik de bir bilgi olabilir. Kategorikler `Missing` sınıfı olarak, `maintenance_fee` ise ayrıca bir "eksik mi?" göstergesiyle modele verildi.

**İlçeler arası fark.** Medyan TL/m² en yüksek ilçeler Kadıköy (212.500), Beşiktaş (199.444) ve Sarıyer (180.000); en düşükler Esenyurt (32.593), Sultangazi (43.500) ve Beylikdüzü (44.660). Aradaki fark yaklaşık **6,5 kat**.

![İlçe medyan TL/m²](reports/figures/ilce_m2_fiyat.png)

**Korelasyon.** Fiyat en çok brüt m² (0,60), net m² (0,55) ve banyo sayısı (0,47) ile ilişkili. Bina yaşıyla doğrusal ilişki neredeyse yok (−0,02), yani yaş fiyatı doğrusal değil, konumla etkileşerek etkiliyor. Brüt ve net m² birbirine çok yakın (0,97).

![Korelasyon matrisi](reports/figures/korelasyon.png)

### 2. Regresyon

**Hedef:** `price`. Fiyat sağa çarpık olduğu için model `log1p(price)` üzerinde eğitilir, metrikler TL ölçeğinde raporlanır.

**Veri sızıntısını önlemek için:**
- `price_per_sqm` hedefin türevi olduğundan **özellik olarak kullanılmadı**.
- Train/test ayrımı (`random_state=42`) önce yapıldı.
- Eksik değer doldurma, ölçekleme, one-hot ve target encoding gibi öğrenilen dönüşümlerin hepsi `Pipeline` içinde, yalnızca train üzerinde fit edilir.
- `district` (38 sınıf) one-hot, `neighborhood` (500+ sınıf) target encoding ile kodlandı.

| Model | RMSE (TL) | MAE (TL) | R² | MAPE |
|---|---|---|---|---|
| Linear Regression | 7.045.642 | 2.834.212 | 0,728 | %23,2 |
| Random Forest | 5.915.607 | 2.337.578 | 0,808 | %19,8 |
| **Gradient Boosting** | **5.518.907** | **2.198.295** | **0,833** | **%18,1** |

Gradient Boosting hem doğrusal modeli hem Random Forest'ı geçiyor: fiyat–özellik ilişkisi doğrusal değil ve özellikler (konum, alan, yaş) birbiriyle etkileşiyor.

| Tahmin ve gerçek fiyat | Özellik önemi |
|---|---|
| ![Tahmin vs gerçek](reports/figures/tahmin_vs_gercek.png) | ![Özellik önemi](reports/figures/ozellik_onemi.png) |

- **Sol grafik:** Noktalar kırmızı çizgiye (mükemmel tahmin) yakın toplanıyor; hata dağılımı sıfır etrafında yaklaşık simetrik (hafif sağ kuyruklu), ama **pahalı ilanlarda sapma artıyor**.
- **Sağ grafik (permütasyon önemi):** Bir özelliği karıştırınca R²'nin ne kadar düştüğü. Mahalle ve brüt m² açık farkla önde (her biri ~0,44), ardından ilçe (~0,17) ve banyo sayısı (~0,08).

### 3. Kümeleme (segmentasyon)

K-Means; fiyat, brüt m², bina yaşı, oda sayısı ve TL/m² üzerinde çalıştırıldı (log dönüşümü + standartlaştırma).

![K seçimi](reports/figures/k_secimi.png)

K seçiminde elbow eğrisi belirgin bir dirsek vermiyor. Silhouette en yüksek k=2'de (0,31); k=4 ise yerel bir tepe (0,285). **Yorumlanabilirlik için K=4 seçildi**; bu bir tercihtir, matematiksel olarak tek doğru küme sayısı değil.

| Segment | İlan | Medyan fiyat | Medyan m² | Medyan yaş | TL/m² | Yorum |
|---|---|---|---|---|---|---|
| 0 | 9.634 | 4,4 mn TL | 100 | 16 | 50.625 | Eski, uygun fiyatlı (Esenyurt, Şişli, Fatih) |
| 3 | 7.347 | 6,9 mn TL | 95 | 0 | 88.750 | Sıfır / yeni, orta segment (Maltepe, Bahçelievler, Kağıthane) |
| 2 | 3.303 | 9,4 mn TL | 190 | 6 | 57.692 | Büyük aile daireleri (Beylikdüzü, Bahçelievler, Küçükçekmece) |
| 1 | 4.362 | 21,5 mn TL | 150 | 8 | 176.372 | Premium merkez (Kadıköy, Beşiktaş, Bakırköy) |

![Segmentler PCA](reports/figures/segmentler_pca.png)

PCA grafiğinde segmentler birbirine geçiyor. Bu beklenen bir şey: konut piyasası net sınırlı kümelerden değil **sürekli bir yapıdan** oluşuyor ve silhouette de düşük (~0,28). Segmentler "kesin gruplar" değil, piyasayı anlamak için **yorumlanabilir dilimler** olarak okunmalı.

### 4. Birliktelik kuralları (Apriori)

Sürekli değişkenler terzillere (Düşük / Orta / Yüksek) bölündü, kategorikler `sütun=değer` öğelerine çevrildi. `bölge` ilçenin medyan fiyat terzilidir. Parametreler: min. support 0,05, min. confidence 0,6, kural uzunluğu en fazla 3 öğe (okunabilirlik için). Toplam **1.839 kural** bulundu.

- **Support:** Kuralın veride görülme oranı
- **Confidence (güven):** Koşul sağlandığında sonucun görülme olasılığı
- **Lift:** > 1 ise birliktelik rastlantıdan güçlü

**Yüksek fiyatla en güçlü birliktelikler:**

| Kural | Support | Güven | Lift |
|---|---|---|---|
| alan=Yüksek & bölge=Yüksek → fiyat=Yüksek | 0,126 | 0,92 | 2,77 |
| bölge=Yüksek & 4+ oda → fiyat=Yüksek | 0,159 | 0,84 | 2,51 |
| bölge=Yüksek & siteli → fiyat=Yüksek | 0,054 | 0,82 | 2,46 |
| alan=Yüksek & siteli → fiyat=Yüksek | 0,078 | 0,76 | 2,29 |
| bölge=Yüksek & sıfır bina → fiyat=Yüksek | 0,063 | 0,73 | 2,19 |

**Düşük fiyat tarafı:** `alan=Düşük & bölge=Düşük → fiyat=Düşük` (güven 0,83, lift 2,49); `bölge=Düşük & 10+ yıllık bina → fiyat=Düşük` (güven 0,73, lift 2,20).

![Kurallar lift](reports/figures/kurallar_lift.png)

Regresyonla tutarlı sonuç: konum ve büyüklük hem tahmin modelinde hem kurallarda öne çıkıyor.

## Sınırlılıklar

- İlan fiyatları satış fiyatı değildir; pazarlık payı içerir.
- Veri tek bir zaman dilimine aittir; zamansal trend incelenemez.
- Pahalı ilanlarda tahmin hatası artıyor (nadir ve heterojen gruplar).
- Kümeleme silhouette değeri düşük; segmentler yorumlayıcı dilimlerdir.
- Birliktelik kuralları nedensellik değil, birlikte görülme gösterir.

## Çalıştırma

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
cd notebooks
jupyter nbconvert --to notebook --execute --inplace *.ipynb
```

İsteğe bağlı: `python tools/build_notebooks.py` (notebook'ları yeniden üretir), `python tools/build_slides.py` (sunumu yeniden üretir).

## Proje yapısı

```
data/raw/            ham veri ve kaynak lisansı
src/                 data.py, features.py, models.py, clustering.py, rules.py
tests/               pytest testleri (temizleme, sızıntı, modeller, kümeleme, kurallar)
notebooks/           01_eda ... 04_birliktelik (çıktılarıyla birlikte)
reports/figures/     grafikler
reports/sunum.pptx   sunum
tools/               notebook ve sunum üreticileri
docs/                tasarım ve uygulama planı
```

**Teknolojiler:** Python, pandas, scikit-learn, mlxtend, matplotlib, seaborn, python-pptx, pytest.
