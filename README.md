# İstanbul Konut Fiyatı Tahmini ve Piyasa Segmentasyonu

Veri Madenciliği dersi projesi. İstanbul'daki **24.767 konut ilanı** üzerinde üç temel veri madenciliği tekniği uygulanır:

| Teknik | Yöntem | Notebook |
|---|---|---|
| Regresyon | Linear Regression, Random Forest, Gradient Boosting | `02_regresyon` |
| Kümeleme | K-Means (elbow + silhouette) | `03_kumeleme` |
| Birliktelik kuralları | Apriori (support / confidence / lift) | `04_birliktelik` |

Keşifsel analiz ve temizleme: `01_eda`.

## Veri seti
- Kaynak: Kaggle — [brahimenesulusoy/istanbul-apartment-prices-2026](https://www.kaggle.com/datasets/brahimenesulusoy/istanbul-apartment-prices-2026) (38 ilçe, 30 sütun, Mart 2026 ilanları).
- Dosya, MIT lisanslı bir GitHub deposundan ([efekaravul/istanbul-housing-price-prediction](https://github.com/efekaravul/istanbul-housing-price-prediction)) alındı; lisansı `data/raw/LICENSE_kaynak_repo.txt`. Verinin telif hakkı orijinal yayıncıya aittir.

## Yöntem (özet)
- **Temizleme:** Birim fiyat (TL/m²) bandı, m² aralığı, bina yaşı ve oda sayısı kontrolleriyle 121 hatalı kayıt (%0,49) elendi → 24.646 ilan.
- **Eksik veri:** %55'e varan eksik sütunlar silinmedi; `Missing` kategorisi / eksiklik göstergesi olarak modele verildi.
- **Sızıntı önleme:** `price_per_sqm` özellik olarak kullanılmadı; train/test ayrımı (%80/%20, `random_state=42`) önce yapıldı; tüm dönüşümler `Pipeline` içinde.
- **Kodlama:** `district` one-hot, 500+ seviyeli `neighborhood` target encoding. Hedef `log1p(price)` ile modellendi, metrikler TL cinsinden.

## Sonuçlar
**Regresyon (test seti):**

| Model | RMSE (TL) | MAE (TL) | R² | MAPE |
|---|---|---|---|---|
| Linear Regression | 7.045.642 | 2.834.212 | 0,728 | %23,2 |
| Random Forest | 5.915.607 | 2.337.578 | 0,808 | %19,8 |
| **Gradient Boosting** | **5.518.907** | **2.198.295** | **0,833** | **%18,1** |

En etkili özellikler: mahalle, brüt m², ilçe, banyo sayısı (`reports/figures/ozellik_onemi.png`).

**Kümeleme:** K=4 segment — (0) eski ve uygun fiyatlı (medyan 4,4 mn TL), (3) sıfır/yeni orta segment (6,9 mn TL), (2) büyük aile daireleri (190 m², 9,4 mn TL), (1) premium merkezi bölgeler (Kadıköy, Beşiktaş, Bakırköy; 21,5 mn TL, ~176 bin TL/m²).

**Birliktelik kuralları:** Örn. `alan=Yüksek & bölge=Yüksek → fiyat=Yüksek` (confidence 0,92, lift 2,77); `bölge=Yüksek & 4+ oda → fiyat=Yüksek` (0,84, lift 2,51). Düşük fiyat tarafında `alan=Düşük & bölge=Düşük → fiyat=Düşük` (0,83, lift 2,49).

Not: Kümeleme silhouette değerleri düşüktür (~0,28); segmentler net ayrık kümeler değil, piyasanın sürekli yapısındaki yorumlanabilir dilimlerdir.

## Çalıştırma
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python tools/build_notebooks.py          # (isteğe bağlı) notebook'ları yeniden üret
cd notebooks
jupyter nbconvert --to notebook --execute --inplace *.ipynb
```

## Yapı
```
data/raw/            ham veri + kaynak lisansı
src/                 data.py, features.py, models.py, clustering.py, rules.py
tests/               pytest testleri
notebooks/           01_eda ... 04_birliktelik (çıktılarıyla birlikte)
reports/figures/     grafikler
docs/                tasarım ve uygulama planı
```
