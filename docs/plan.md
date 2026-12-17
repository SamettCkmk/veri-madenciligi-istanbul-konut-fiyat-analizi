# İstanbul Konut Veri Madenciliği — Uygulama Planı

**Hedef:** İstanbul konut ilanları üzerinde regresyon, kümeleme ve birliktelik kuralları uygulayan, tekrar üretilebilir proje.
**Mimari:** `src/` altında test edilebilir modüller, `notebooks/` altında anlatım, `reports/figures` altında çıktılar.
**Teknoloji:** Python 3.12 (uv), pandas, scikit-learn, matplotlib, seaborn, mlxtend, jupyter, pytest.
**Spec:** `docs/design.md`

## Global kısıtlar
- Veri: `data/raw/istanbul_apartments.csv` (24.767 ilan, kaynak Kaggle `brahimenesulusoy/istanbul-apartment-prices-2026`, repo MIT; atıf README'de).
- Hedef değişken `price` (TL); log dönüşümü ile modellenir.
- Veri sızıntısı yok: train/test ayrımı önce, dönüşümler `Pipeline` içinde.

## Gözden geçirme odağı
1. Aykırı fiyat/m² kayıtları (hatalı ilanlar) temizlenmeli.
2. Eksik sütunlar (%55'e kadar) silinmeden ele alınmalı.
3. `price_per_sqm` hedefin türevidir: özellik olarak kullanılmamalı (sızıntı).
4. Apriori için sürekli değişkenler kategoriye çevrilmeli.
5. Rastgelelik: sabit `random_state=42`.

## Görevler
1. **Ortam + iskelet:** uv venv, `requirements.txt`, `.gitignore`, README iskeleti. Doğrulama: `python -c "import sklearn, mlxtend"`.
2. **`src/data.py`:** `load_raw() -> DataFrame`, `clean(df) -> DataFrame` (birim fiyat bandı ile aykırı eleme). Test: `tests/test_data.py` (aykırı satır elenir, sütunlar korunur).
3. **`src/features.py`:** `build_preprocessor() -> ColumnTransformer`, `split(df) -> (X_train, X_test, y_train, y_test)`; `price_per_sqm` hariç. Test: hedef sızıntısı yok, şekil doğru.
4. **`src/models.py`:** `evaluate_models(...) -> DataFrame` (Linear, RandomForest, GradientBoosting; RMSE/MAE/R²). Test: küçük sentetik veriyle metrik tablosu üretir.
5. **`src/clustering.py`:** `choose_k(X, ks) -> DataFrame` (inertia, silhouette), `fit_segments(X, k) -> labels`. Test: sentetik 3 küme için k=3 bulunur.
6. **`src/rules.py`:** `to_transactions(df) -> bool DataFrame`, `mine_rules(df, min_support, min_conf) -> DataFrame`. Test: bilinen birliktelik bulunur.
7. **Notebook'lar + figürler:** 01_eda, 02_regresyon, 03_kumeleme, 04_birliktelik; `nbconvert --execute` ile çalıştırılır.
8. **README + git:** Türkçe README (sonuçlar, atıf, çalıştırma), `git init`, commit'ler; push komutları kullanıcıya verilir.
