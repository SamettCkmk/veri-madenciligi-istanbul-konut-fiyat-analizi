"""Sunum üretir: python tools/build_slides.py  ->  reports/sunum.pptx"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
OUT = ROOT / "reports" / "sunum.pptx"

DARK, ACCENT, TINT = "0B3C49", "D9582B", "EEF3F4"
INK, MUTED, WHITE = "17262B", "5A6B70", "FFFFFF"
HEAD, BODY = "Cambria", "Calibri"


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


def text(slide, x, y, w, h, content, size=16, bold=False, color=INK, font=BODY,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, bullets=False, name=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    items = content if isinstance(content, list) else [content]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if bullets:
            p.space_after = Pt(10)
        r = p.add_run()
        r.text = ("•  " + item) if bullets else item
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, font
        r.font.color.rgb = rgb(color)
    return tb


def card(slide, x, y, w, h, fill=TINT, name=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.06
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


def title(slide, t):
    text(slide, 0.6, 0.5, 12.1, 0.8, t, size=34, bold=True, color=DARK, font=HEAD,
         anchor=MSO_ANCHOR.MIDDLE, name="Başlık")


def picture(slide, path, x, y, max_w, max_h):
    w, h = Image.open(path).size
    scale = min(max_w / w, max_h / h)
    pw, ph = w * scale, h * scale
    return slide.shapes.add_picture(str(path), Inches(x + (max_w - pw) / 2), Inches(y + (max_h - ph) / 2),
                                    Inches(pw), Inches(ph))


def table(slide, x, y, w, rows, col_w, size=14, row_h=0.55):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = shape.table
    tblPr = shape._element.graphic.graphicData.tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "0")
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(row_h)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.12)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(DARK if r == 0 else (TINT if r % 2 else WHITE))
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = val
            run.font.size, run.font.name = Pt(size), BODY
            run.font.bold = r == 0
            run.font.color.rgb = rgb(WHITE if r == 0 else INK)
    return shape


def notes(slide, t):
    slide.notes_slide.notes_text_frame.text = t


# 1 ─ Kapak
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, 0.9, 1.9, 11.5, 2.2, "İstanbul Konut Fiyatı Tahmini ve Piyasa Segmentasyonu",
     size=44, bold=True, color=WHITE, font=HEAD, anchor=MSO_ANCHOR.BOTTOM, name="Başlık")
text(s, 0.9, 4.4, 11.5, 0.6, "Veri Madenciliği dersi projesi", size=22, color="BFD4D9")
text(s, 0.9, 5.3, 11.5, 0.5, "Regresyon  ·  Kümeleme  ·  Birliktelik kuralları", size=18, bold=True, color=ACCENT)
notes(s, "Projede İstanbul'daki konut ilanları üzerinde üç temel veri madenciliği tekniğini uyguladık: "
         "fiyat tahmini (regresyon), piyasa segmentasyonu (kümeleme) ve fiyatla ilişkili özelliklerin keşfi (birliktelik kuralları).")

# 2 ─ Veri
s = prs.slides.add_slide(BLANK)
title(s, "24.767 ilan, 38 ilçe: veri ve temizleme")
stats = [("24.767", "konut ilanı"), ("38", "ilçe"), ("30", "sütun"), ("%0,49", "hatalı kayıt elendi")]
for i, (num, lab) in enumerate(stats):
    x = 0.6 + i * 3.1
    card(s, x, 1.7, 2.9, 1.9, name=f"Kart {i + 1}")
    text(s, x, 1.9, 2.9, 1.0, num, size=48, bold=True, color=ACCENT, font=HEAD, align=PP_ALIGN.CENTER)
    text(s, x, 3.0, 2.9, 0.4, lab, size=16, color=MUTED, align=PP_ALIGN.CENTER)
text(s, 0.6, 4.1, 12.1, 2.6, [
    "Kaynak: Kaggle, Mart 2026 ilanları (fiyat, m², oda, ilçe/mahalle, bina yaşı, ısıtma vb.)",
    "Hatalı ilanlar birim fiyat (TL/m²) bandıyla elendi; örnek: 92 m² için 10 milyar TL",
    "%55'e varan eksik sütunlar silinmedi, \"Missing\" kategorisi olarak modele verildi",
    "Veri sızıntısı önlendi: TL/m² özellik olarak kullanılmadı, train/test ayrımı önce yapıldı",
], size=18, bullets=True)
notes(s, "Ham veride 121 hatalı kayıt vardı, yani yüzde 0,49'u. Toplam fiyat yerine birim fiyat bandı kullanmamızın sebebi, "
         "600 m²'lik gerçek bir villayı hatalı bir kayıttan ayırabilmek. Eksik sütunları silmedik, eksiklik de bir bilgi.")

# 3 ─ Regresyon
s = prs.slides.add_slide(BLANK)
title(s, "Gradient Boosting fiyatın %83'ünü açıklıyor")
cd = CategoryChartData()
cd.categories = ["Linear Regression", "Random Forest", "Gradient Boosting"]
cd.add_series("R²", (0.728, 0.808, 0.833))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.6), Inches(6.2), Inches(4.4), cd)
gf.name = "R² grafiği"
ch = gf.chart
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "Test seti R²"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ch.chart_title.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(INK)
va, ca = ch.value_axis, ch.category_axis
va.minimum_scale, va.maximum_scale = 0, 1
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb("D8E0E2")
va.format.line.fill.background()
for ax in (va, ca):
    ax.tick_labels.font.size = Pt(14)
    ax.tick_labels.font.color.rgb = rgb(MUTED)
plot = ch.plots[0]
plot.gap_width = 60
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format, dl.number_format_is_linked = "0.000", False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size, dl.font.bold, dl.font.color.rgb = Pt(16), True, rgb(INK)
for i, pt_color in enumerate(["9DB3B9", "5F8E99", ACCENT]):
    pt = plot.series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = rgb(pt_color)
picture(s, FIG / "ozellik_onemi.png", 7.2, 1.6, 5.5, 4.0)
text(s, 7.2, 5.65, 5.5, 0.4, "En etkili özellikler: mahalle, brüt m², ilçe", size=14, color=MUTED, align=PP_ALIGN.CENTER)
text(s, 0.6, 6.3, 12.1, 0.5, "Ortalama yüzde hata (MAPE): Gradient Boosting %18,1  ·  Random Forest %19,8  ·  Linear %23,2",
     size=16, bold=True, color=DARK)
notes(s, "Hedef değişken fiyatın logaritması; metrikleri TL cinsinden raporladık. Gradient Boosting en iyi sonucu verdi: "
         "R² 0,833, RMSE yaklaşık 5,5 milyon TL, MAE yaklaşık 2,2 milyon TL. Özellik önemini permütasyon yöntemiyle ölçtük.")

# 4 ─ Kümeleme
s = prs.slides.add_slide(BLANK)
title(s, "Piyasa dört segmente ayrılıyor")
rows = [["Segment", "İlan", "Medyan fiyat", "Medyan m²", "TL/m²"],
        ["Eski, uygun fiyatlı", "9.634", "4,4 mn TL", "100", "50.625"],
        ["Yeni, orta segment", "7.347", "6,9 mn TL", "95", "88.750"],
        ["Büyük aile daireleri", "3.303", "9,4 mn TL", "190", "57.692"],
        ["Premium merkez", "4.362", "21,5 mn TL", "150", "176.372"]]
table(s, 0.6, 1.7, 7.3, rows, [2.5, 0.85, 1.5, 1.45, 1.0], size=15, row_h=0.62)
text(s, 0.6, 5.1, 7.3, 1.6, [
    "Premium segment: Kadıköy, Beşiktaş, Bakırköy",
    "K=4, elbow + silhouette ile seçildi (silhouette ≈ 0,28): segmentler net ayrık kümeler değil, yorumlanabilir dilimler",
], size=15, color=MUTED, bullets=True)
picture(s, FIG / "segmentler_pca.png", 8.2, 1.7, 4.6, 4.6)
notes(s, "K-Means'i fiyat, m², bina yaşı, oda sayısı ve TL/m² üzerinde çalıştırdık (log dönüşümü ve standartlaştırma ile). "
         "Silhouette değeri düşük, yani segmentler piyasanın sürekli yapısında yorumlanabilir dilimler. Bunu açıkça söylemek önemli.")

# 5 ─ Birliktelik
s = prs.slides.add_slide(BLANK)
title(s, "Yüksek fiyat: büyük alan + pahalı bölge")
rows = [["Kural  →  fiyat = Yüksek", "Güven", "Lift"],
        ["alan=Yüksek & bölge=Yüksek", "0,92", "2,77"],
        ["bölge=Yüksek & 4+ oda", "0,84", "2,51"],
        ["bölge=Yüksek & siteli", "0,82", "2,46"],
        ["alan=Yüksek & siteli", "0,76", "2,29"],
        ["bölge=Yüksek & sıfır bina", "0,73", "2,19"]]
table(s, 0.6, 1.7, 7.6, rows, [5.2, 1.2, 1.2], size=16, row_h=0.62)
text(s, 0.6, 5.7, 7.6, 1.0, "Düşük fiyat tarafı: alan=Düşük & bölge=Düşük → fiyat=Düşük (güven 0,83, lift 2,49)",
     size=15, color=MUTED)
card(s, 8.8, 1.7, 3.9, 2.0, name="Kart güven")
text(s, 8.8, 1.9, 3.9, 1.0, "%92", size=54, bold=True, color=ACCENT, font=HEAD, align=PP_ALIGN.CENTER)
text(s, 8.8, 3.0, 3.9, 0.4, "güven", size=16, color=MUTED, align=PP_ALIGN.CENTER)
card(s, 8.8, 3.9, 3.9, 2.0, name="Kart lift")
text(s, 8.8, 4.1, 3.9, 1.0, "2,77×", size=54, bold=True, color=ACCENT, font=HEAD, align=PP_ALIGN.CENTER)
text(s, 8.8, 5.2, 3.9, 0.4, "lift (rastlantıdan güçlü)", size=16, color=MUTED, align=PP_ALIGN.CENTER)
notes(s, "Apriori için sürekli değişkenleri terzillere (düşük/orta/yüksek) böldük. Güven, koşul sağlandığında sonucun görülme olasılığı; "
         "lift 1'den büyükse birliktelik rastlantıdan güçlü demek. Kural uzunluğunu 3 öğeyle sınırladık ki okunabilir kalsın.")

# 6 ─ Sonuç
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, 0.6, 0.5, 12.1, 0.8, "Sonuç ve sınırlılıklar", size=34, bold=True, color=WHITE, font=HEAD,
     anchor=MSO_ANCHOR.MIDDLE, name="Başlık")
points = [("Konum ve metrekare belirleyici", "Mahalle, brüt m² ve ilçe en etkili üç özellik; model R² = 0,83."),
          ("Piyasa dört dilime ayrılıyor", "Premium merkez segmentinin medyanı 21,5 mn TL; eski stok 4,4 mn TL."),
          ("Sınırlar", "Ortalama %18 hata. İlan fiyatı satış fiyatı değil; veri tek bir zaman dilimine (Mart 2026) ait.")]
for i, (h, d) in enumerate(points):
    x = 0.6 + i * 4.1
    card(s, x, 1.9, 3.9, 3.9, fill="14505F", name=f"Kart {i + 1}")
    text(s, x + 0.3, 2.2, 3.3, 1.2, h, size=22, bold=True, color=WHITE, font=HEAD)
    text(s, x + 0.3, 3.6, 3.3, 2.0, d, size=16, color="D5E3E6")
text(s, 0.6, 6.3, 12.1, 0.5, "Sonraki adım: zaman serisi verisiyle fiyat trendi ve tahmin", size=16, bold=True, color=ACCENT)
notes(s, "Özet: konum ve büyüklük fiyatı belirliyor, piyasa dört yorumlanabilir segmente ayrılıyor. Sınırlılıklar: ilan fiyatları pazarlık payı içerir "
         "ve veri tek bir döneme ait.")

OUT.parent.mkdir(exist_ok=True)
prs.save(OUT)
print("Kaydedildi:", OUT)
