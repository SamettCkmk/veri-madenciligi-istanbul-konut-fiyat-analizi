# İstanbul Konut Fiyatı Tahmini ve Piyasa Segmentasyonu — Tasarım

## Amaç
Veri madenciliği dersi için, gerçek bir emlak ilan veri seti üzerinde üç temel tekniği (regresyon, kümeleme, birliktelik kuralları) uçtan uca uygulayan, tekrar üretilebilir bir proje.

## Hedefler
- Temizlenmiş veri + özellik mühendisliği
- Fiyat tahmini: Linear Regression, Random Forest, Gradient Boosting karşılaştırması (RMSE, MAE, R²)
- K-Means ile konut segmentleri (elbow + silhouette)
- Apriori ile birliktelik kuralları (yüksek fiyatla ilişkili özellikler)
- Açıklamalı Türkçe notebook + README + grafikler

## Hedef olmayanlar
Web arayüzü, canlı veri çekme, derin öğrenme.

## Kısıtlar
- Python; Kaggle hesabı gerektirmeyen veya veri setini repoya koyabileceğimiz açık lisanslı bir veri seti.
- Tek komutla çalışır olmalı (`requirements.txt`).
- Hocanın şartları (zorunlu teknik/format) sonradan gelirse uyarlanır.

## Yaklaşımlar
1. **Tek büyük notebook** — basit ama düzensiz ve test edilemez.
2. **Modüler `src/` + ince notebook'lar (seçilen)** — temizleme/model kodu `src/` içinde, notebook sadece anlatım ve grafik. Tekrar üretilebilir, GitHub'da düzenli görünür.
3. **Sadece script + rapor** — notebook yok; ders için daha az açıklayıcı.

## Yapı
```
data/raw, data/processed
src/ (data.py, features.py, models.py, clustering.py, rules.py)
notebooks/ (01_eda, 02_regresyon, 03_kumeleme, 04_birliktelik)
reports/figures
tests/
README.md, requirements.txt
```

## Builder'a bırakılanlar
Veri seti seçimi (erişilebilirlik ve lisans doğrulanarak), hiperparametreler, grafik stili.
