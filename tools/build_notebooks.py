"""Notebook'ları üretir: python tools/build_notebooks.py"""
from pathlib import Path

import nbformat as nbf

OUT = Path(__file__).resolve().parents[1] / "notebooks"
SETUP = '''import sys, pathlib
ROOT = pathlib.Path.cwd().parent if pathlib.Path.cwd().name == "notebooks" else pathlib.Path.cwd()
sys.path.insert(0, str(ROOT))
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
from src import data, features, models, clustering, rules
sns.set_theme(style="whitegrid"); plt.rcParams["figure.dpi"] = 110
FIG = ROOT / "reports" / "figures"; FIG.mkdir(parents=True, exist_ok=True)
raw = data.load_raw(); df = data.clean(raw)
'''


def nb(name, cells):
    n = nbf.v4.new_notebook()
    n.cells = [nbf.v4.new_markdown_cell(c[1]) if c[0] == "md" else nbf.v4.new_code_cell(c[1]) for c in cells]
    n.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nbf.write(n, OUT / name)


nb("01_eda.ipynb", [
    ("md", "# 01 – Keşifsel Veri Analizi\nİstanbul konut ilanları (24.767 kayıt, 30 sütun). Amaç: veriyi tanımak, eksik ve hatalı kayıtları görmek."),
    ("code", SETUP),
    ("code", 'print("Ham:", raw.shape, "| Temiz:", df.shape, f"| Elenen: {len(raw)-len(df)} (%{(1-len(df)/len(raw))*100:.2f})")\nraw.head()'),
    ("md", "## Eksik değerler\nBazı sütunlar %50'den fazla eksik. Silmek yerine modelde `Missing` kategorisi / eksiklik göstergesi olarak kullanıyoruz."),
    ("code", 'miss = (raw.isna().mean()*100).sort_values(ascending=False); miss = miss[miss>0]\nax = miss.plot.barh(figsize=(7,5), color="#c0504d"); ax.set_xlabel("Eksik oranı (%)"); ax.invert_yaxis()\nplt.tight_layout(); plt.savefig(FIG/"eksik_degerler.png"); plt.show()'),
    ("md", "## Aykırı değerler\nToplam fiyat yerine **birim fiyat (TL/m²)** bandı kullanıldı; örn. 92 m²'lik bir daire için 10 milyar TL gibi hatalı ilanlar elenir."),
    ("code", 'fig, ax = plt.subplots(1, 2, figsize=(11,4))\nsns.histplot(np.log10(raw["price"]), bins=60, ax=ax[0], color="#999"); ax[0].set_title("Ham: log10(fiyat)")\nsns.histplot(np.log10(df["price"]), bins=60, ax=ax[1], color="#4f81bd"); ax[1].set_title("Temiz: log10(fiyat)")\nplt.tight_layout(); plt.savefig(FIG/"fiyat_dagilimi.png"); plt.show()'),
    ("md", "## İlçelere göre fiyat"),
    ("code", 'med = df.groupby("district")["price_per_sqm"].median().sort_values()\nax = med.plot.barh(figsize=(7,9), color="#4f81bd"); ax.set_xlabel("Medyan TL/m²")\nplt.tight_layout(); plt.savefig(FIG/"ilce_m2_fiyat.png"); plt.show()\nmed.tail(5), med.head(5)'),
    ("md", "## Korelasyon"),
    ("code", 'cols = ["price","gross_sqm","net_sqm","total_rooms","building_age","total_floors","bathroom_count","maintenance_fee"]\nplt.figure(figsize=(7,5.5)); sns.heatmap(df[cols].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0)\nplt.tight_layout(); plt.savefig(FIG/"korelasyon.png"); plt.show()'),
])

nb("02_regresyon.ipynb", [
    ("md", "# 02 – Fiyat Tahmini (Regresyon)\n**Hedef:** `price` (log dönüşümlü modellenir, TL ölçeğinde raporlanır).\n\nSızıntıyı önlemek için: `price_per_sqm` özellik olarak **kullanılmaz**, train/test ayrımı önce yapılır, tüm dönüşümler (imputation, one-hot, target encoding) `Pipeline` içinde train üzerinde öğrenilir."),
    ("code", SETUP),
    ("code", 'X_tr, X_te, y_tr, y_te = features.split(df)\nprint(X_tr.shape, X_te.shape)\ntable, fitted = models.evaluate_models(X_tr, y_tr, X_te, y_te)\ntable.round(3)'),
    ("md", "RMSE/MAE TL cinsindendir. MAPE ortalama yüzde hatayı gösterir. Aykırı değerlere duyarlı olduğu için RMSE, MAE'den büyüktür."),
    ("code", 'best = table["R2"].idxmax(); print("En iyi model:", best)\npred = fitted[best].predict(X_te)\nfig, ax = plt.subplots(1,2, figsize=(11,4.5))\nax[0].scatter(y_te/1e6, pred/1e6, s=4, alpha=.3); lim=[0, 40]; ax[0].plot(lim, lim, "r--"); ax[0].set(xlim=lim, ylim=lim, xlabel="Gerçek (milyon TL)", ylabel="Tahmin (milyon TL)", title=best)\nsns.histplot((pred-y_te)/y_te*100, bins=80, binrange=(-100,150), ax=ax[1]); ax[1].set(xlabel="Yüzde hata (%)", title="Hata dağılımı")\nplt.tight_layout(); plt.savefig(FIG/"tahmin_vs_gercek.png"); plt.show()'),
    ("md", "## Özellik önemi (permütasyon)\nİlk 2000 test satırı üzerinde, ham sütunlar karıştırılarak ölçülür."),
    ("code", 'from sklearn.inspection import permutation_importance\nidx = np.random.default_rng(42).choice(len(X_te), 2000, replace=False)\nimp = permutation_importance(fitted[best], X_te.iloc[idx], y_te.iloc[idx], n_repeats=5, random_state=42, scoring="r2")\ns = pd.Series(imp.importances_mean, index=X_te.columns).sort_values().tail(12)\nax = s.plot.barh(figsize=(7,5), color="#4f81bd"); ax.set_xlabel("R² düşüşü"); plt.tight_layout(); plt.savefig(FIG/"ozellik_onemi.png"); plt.show()'),
])

nb("03_kumeleme.ipynb", [
    ("md", "# 03 – Konut Segmentasyonu (K-Means)\nDeğişkenler: fiyat, brüt m², bina yaşı, oda sayısı, TL/m² (log + standartlaştırma)."),
    ("code", SETUP),
    ("code", 'X = clustering.segment_matrix(df)\nks = clustering.choose_k(X, range(2, 9)); ks.round(3)'),
    ("code", 'fig, ax = plt.subplots(1,2, figsize=(10,3.8))\nks["inertia"].plot(marker="o", ax=ax[0], title="Elbow (inertia)"); ks["silhouette"].plot(marker="o", ax=ax[1], title="Silhouette", color="g")\nplt.tight_layout(); plt.savefig(FIG/"k_secimi.png"); plt.show()'),
    ("md", "Elbow ve silhouette birlikte değerlendirilerek `K` seçilir; yorumlanabilirlik için 4 segment kullanıldı."),
    ("code", 'K = 4\ndf["segment"] = clustering.fit_segments(X, K)\nprofile = df.groupby("segment").agg(ilan=("price","size"), medyan_fiyat=("price","median"), medyan_m2=("gross_sqm","median"),\n    medyan_yas=("building_age","median"), medyan_oda=("total_rooms","median"), medyan_TL_m2=("price_per_sqm","median")).round(0)\nprofile = profile.sort_values("medyan_fiyat"); profile'),
    ("code", 'from sklearn.decomposition import PCA\nxy = PCA(2, random_state=42).fit_transform(X)\nplt.figure(figsize=(7,5.5)); sns.scatterplot(x=xy[:,0], y=xy[:,1], hue=df["segment"], palette="tab10", s=6, alpha=.5)\nplt.title("Segmentler (PCA 2B)"); plt.tight_layout(); plt.savefig(FIG/"segmentler_pca.png"); plt.show()'),
    ("code", 'top = df.groupby("segment")["district"].agg(lambda s: ", ".join(s.value_counts().head(3).index))\ntop.to_frame("en_sik_ilceler")'),
])

nb("04_birliktelik.ipynb", [
    ("md", "# 04 – Birliktelik Kuralları (Apriori)\nSürekli değişkenler terzillere (Düşük/Orta/Yüksek) bölünür; kategorikler `sütun=değer` öğesine çevrilir. Amaç: **yüksek fiyatla birlikte görülen özellikleri** bulmak.\n\n- **Support:** kuralın veride görülme oranı\n- **Confidence:** koşul olduğunda sonucun gerçekleşme olasılığı\n- **Lift:** >1 ise birliktelik rastlantıdan güçlü"),
    ("code", SETUP),
    ("code", 'r = rules.mine_rules(df, min_support=0.05, min_confidence=0.6)\nfmt = lambda s: " & ".join(sorted(s))\nr["kural"] = r["antecedents"].map(fmt) + "  →  " + r["consequents"].map(fmt)\nprint(len(r), "kural bulundu")\nhigh = r[r["consequents"].map(lambda s: s == frozenset({"fiyat=Yüksek"}))]\nhigh[["kural","support","confidence","lift"]].head(15).round(3)'),
    ("code", 'low = r[r["consequents"].map(lambda s: s == frozenset({"fiyat=Düşük"}))]\nlow[["kural","support","confidence","lift"]].head(10).round(3)'),
    ("code", 'top = high.head(10)\nplt.figure(figsize=(9,4.5)); plt.barh(top["kural"][::-1], top["lift"][::-1], color="#4f81bd"); plt.xlabel("Lift"); plt.title("Yüksek fiyatla en güçlü birliktelikler")\nplt.tight_layout(); plt.savefig(FIG/"kurallar_lift.png"); plt.show()'),
])
