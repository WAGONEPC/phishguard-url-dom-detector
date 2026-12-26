from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

# Palet warna sesuai template Slidesgo ("Fonts & colors used")
INK = RGBColor(0x15, 0x11, 0x0E)        # #15110e
CREAM = RGBColor(0xFF, 0xFA, 0xF6)      # #fffaf6
SOFT_BLUE = RGBColor(0xC2, 0xE5, 0xF5)  # #c2e5f5
MED_BLUE = RGBColor(0x52, 0x96, 0xB8)   # #5296b8
DEEP_TEAL = RGBColor(0x13, 0x56, 0x69)  # #135669
WHITE = RGBColor(0xFF, 0xFF, 0xFF)      # #ffffff
MUTED = RGBColor(0x4B, 0x45, 0x40)

FONT = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]


def set_bg_image(slide, img_path):
    p = Path(img_path)
    if p.exists():
        pic = slide.shapes.add_picture(str(p), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
        # Ensure background stays behind everything
        slide.shapes._spTree.remove(pic._element)
        slide.shapes._spTree.insert(2, pic._element)
    else:
        bg = slide.background
        bg.fill.solid()
        bg.fill.fore_color.rgb = CREAM


def add_arrow(slide, left, top, length=Inches(0.95)):
    """Garis panah tipis minimalis khas template."""
    line = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, left, top, length, Inches(0.06))
    line.fill.solid()
    line.fill.fore_color.rgb = INK
    line.line.fill.background()


def add_text(slide, text, left, top, width, height, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_square_bullets(slide, items, left, top, width, height, size=15, space_after=12):
    """Daftar dengan kotak kecil berwarna #5296b8 seperti template."""
    y = top
    for item in items:
        sq = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, y + Inches(0.08), Inches(0.14), Inches(0.14))
        sq.fill.solid()
        sq.fill.fore_color.rgb = MED_BLUE
        sq.line.fill.background()

        if isinstance(item, tuple):
            lead, rest = item
            box = slide.shapes.add_textbox(left + Inches(0.28), y, width - Inches(0.28), Inches(0.75))
            tf = box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            r1 = p.add_run()
            r1.text = f"{lead} "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = INK
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = MUTED
            y += Inches(0.68)
        else:
            add_text(slide, item, left + Inches(0.28), y, width - Inches(0.28), Inches(0.55), size=size, color=MUTED)
            y += Inches(0.5)


def set_cell_border(cell, color="15110E", width="12700"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        existing = tcPr.find(qn(f"a:{edge}"))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", width)
        solid = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", color)
        solid.append(srgb)
        ln.append(solid)
        tcPr.append(ln)


def style_table(tbl, col_widths, rows_data, header_bg=MED_BLUE, highlight_row=None):
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = Inches(w)
    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_border(cell, color="15110E", width="9525")
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            run = p.runs[0]
            run.font.name = FONT
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_bg
                run.font.size = Pt(12.5)
                run.font.bold = True
                run.font.color.rgb = WHITE
            elif highlight_row is not None and r_idx == highlight_row:
                cell.fill.solid()
                cell.fill.fore_color.rgb = SOFT_BLUE
                run.font.size = Pt(12.5)
                run.font.bold = True
                run.font.color.rgb = INK
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE
                run.font.size = Pt(12)
                run.font.bold = (c_idx == 0)
                run.font.color.rgb = INK


# ==================== SLIDE 1: COVER ====================
s1 = prs.slides.add_slide(blank_layout)
set_bg_image(s1, "assets/bg_cover.png")
add_arrow(s1, Inches(0.85), Inches(0.88), Inches(0.85))
add_text(
    s1, "Keamanan Siber berbasis Sistem Cerdas",
    Inches(7.3), Inches(0.75), Inches(5.2), Inches(0.45), size=16, bold=True, color=INK, align=PP_ALIGN.RIGHT
)
add_text(
    s1, "PhishGuard\nDeteksi Phishing",
    Inches(0.85), Inches(2.55), Inches(9.5), Inches(2.6), size=66, bold=True, color=INK
)
add_text(
    s1, "Analisis karakteristik URL dan halaman web menggunakan Machine Learning\nKelompok [A / B / C / D]  |  Universitas Darma Persada",
    Inches(0.85), Inches(5.45), Inches(10.5), Inches(0.95), size=16, color=MUTED
)

# ==================== SLIDE 2: TABLE OF CONTENTS ====================
s2 = prs.slides.add_slide(blank_layout)
set_bg_image(s2, "assets/bg_content_bl.png")
add_text(s2, "Daftar Isi", Inches(0.85), Inches(0.75), Inches(8.0), Inches(0.8), size=38, bold=True, color=INK)

toc_left = [
    ("01", "Latar belakang dan\nmasalah keamanan"),
    ("02", "Alur sistem\n8 tahap"),
    ("03", "Dataset dan\npemeriksaan mutu"),
    ("04", "Eksplorasi data\n(EDA) dan fitur"),
]
toc_right = [
    ("05", "Eksperimen 1:\nUCI ARFF (30 fitur)"),
    ("06", "Evaluasi model:\nConfusion Matrix & ROC"),
    ("07", "Eksperimen 2:\nKaggle + UCI + SMOTE"),
    ("08", "Kesimpulan dan\nrekomendasi"),
]

for idx, (num, title) in enumerate(toc_left):
    yy = Inches(2.05 + idx * 1.18)
    add_text(s2, num, Inches(1.1), yy, Inches(0.8), Inches(0.5), size=24, bold=True, color=MED_BLUE)
    add_text(s2, title, Inches(1.95), yy - Inches(0.02), Inches(4.0), Inches(0.85), size=18, bold=True, color=INK)

for idx, (num, title) in enumerate(toc_right):
    yy = Inches(2.05 + idx * 1.18)
    add_text(s2, num, Inches(6.9), yy, Inches(0.8), Inches(0.5), size=24, bold=True, color=MED_BLUE)
    add_text(s2, title, Inches(7.75), yy - Inches(0.02), Inches(4.3), Inches(0.85), size=18, bold=True, color=INK)

# ==================== SLIDE 3: MASALAH KEAMANAN ====================
s3 = prs.slides.add_slide(blank_layout)
set_bg_image(s3, "assets/bg_content_tr.png")
add_text(s3, "01  Masalah keamanan", Inches(0.85), Inches(0.72), Inches(10.0), Inches(0.75), size=34, bold=True, color=INK)

add_text(s3, "Ancaman phishing", Inches(0.85), Inches(2.05), Inches(4.5), Inches(0.5), size=22, bold=True, color=INK)
add_text(
    s3, "Penyerang membuat situs palsu menyerupai layanan resmi (perbankan, e-commerce, portal login) dengan manipulasi URL, sertifikat SSL palsu, atau elemen HTML mencurigakan.",
    Inches(0.85), Inches(2.6), Inches(10.5), Inches(1.0), size=16, color=MUTED
)

add_text(s3, "Dampak dan tujuan deteksi", Inches(0.85), Inches(3.9), Inches(5.5), Inches(0.5), size=22, bold=True, color=INK)
add_square_bullets(s3, [
    ("Dampak:", "Pencurian kredensial, kerugian finansial, account takeover, dan kebocoran data."),
    ("Tujuan:", "Membangun detektor otomatis berbasis machine learning dengan akurasi tinggi."),
    ("Fokus keamanan:", "Menekan ancaman luput (False Negative) dan alarm palsu (False Positive)."),
], Inches(0.85), Inches(4.5), Inches(10.8), Inches(2.2), size=16)

# ==================== SLIDE 4: ALUR SISTEM 8 TAHAP ====================
s4 = prs.slides.add_slide(blank_layout)
set_bg_image(s4, "assets/bg_content_bl.png")
add_text(s4, "02  Alur sistem 8 tahap", Inches(0.85), Inches(0.55), Inches(10.0), Inches(0.65), size=32, bold=True, color=INK)
img_flow = Path("assets/alur_sistem_8_tahap.png")
if img_flow.exists():
    s4.shapes.add_picture(str(img_flow), Inches(3.45), Inches(1.22), height=Inches(5.95))

# ==================== SLIDE 5: BIG NUMBERS DATASET ====================
s5 = prs.slides.add_slide(blank_layout)
set_bg_image(s5, "assets/bg_content_tr.png")
add_arrow(s5, Inches(0.85), Inches(0.85), Inches(0.8))
add_text(s5, "03  Skala dataset yang diuji", Inches(2.0), Inches(0.65), Inches(8.5), Inches(0.6), size=24, bold=True, color=INK)

add_text(s5, "11,055 situs", Inches(0.85), Inches(1.75), Inches(10.0), Inches(0.95), size=58, bold=True, color=INK)
add_text(
    s5, "UCI Phishing Websites (Training Dataset.arff) dengan 30 fitur lengkap URL, SSL, dan DOM/HTML. 0 missing values.",
    Inches(0.85), Inches(2.75), Inches(10.8), Inches(0.6), size=16, color=MUTED
)

add_text(s5, "652,174 URL", Inches(0.85), Inches(4.15), Inches(10.0), Inches(0.95), size=58, bold=True, color=MED_BLUE)
add_text(
    s5, "Dataset gabungan Kaggle malicious_phish.csv (641,119 unik) ditambah UCI ARFF pada 8 fitur leksikal URL bersama dengan SMOTE 50:50.",
    Inches(0.85), Inches(5.15), Inches(11.0), Inches(0.7), size=16, color=MUTED
)

# ==================== SLIDE 6: EDA DISTRIBUSI & KORELASI ====================
s6 = prs.slides.add_slide(blank_layout)
set_bg_image(s6, "assets/bg_content_bl.png")
add_text(s6, "04  EDA: distribusi dan korelasi", Inches(0.85), Inches(0.6), Inches(10.0), Inches(0.65), size=32, bold=True, color=INK)
img_eda = Path("assets/eda_distribusi_korelasi.png")
if img_eda.exists():
    s6.shapes.add_picture(str(img_eda), Inches(0.85), Inches(1.5), width=Inches(11.6))
add_text(
    s6, "Distribusi kelas UCI relatif seimbang (55,7% Legitimate vs 44,3% Phishing). SSLfinal_State dan URL_of_Anchor memiliki korelasi tertinggi.",
    Inches(0.85), Inches(6.25), Inches(11.6), Inches(0.6), size=15, color=MUTED
)

# ==================== SLIDE 7: MUTUAL INFO & FEATURE IMPORTANCE ====================
s7 = prs.slides.add_slide(blank_layout)
set_bg_image(s7, "assets/bg_content_tr.png")
add_text(s7, "04  Analisis fitur utama", Inches(0.85), Inches(0.6), Inches(10.0), Inches(0.65), size=32, bold=True, color=INK)
img_mi = Path("assets/eda_mutual_information.png")
img_fi = Path("assets/eval_feature_importance.png")
if img_mi.exists():
    s7.shapes.add_picture(str(img_mi), Inches(0.65), Inches(1.48), width=Inches(5.9))
if img_fi.exists():
    s7.shapes.add_picture(str(img_fi), Inches(6.75), Inches(1.48), width=Inches(5.9))
add_text(
    s7, "Top indikator: SSLfinal_State (MI 0,351), URL_of_Anchor (MI 0,335), Prefix_Suffix, web_traffic, dan having_Sub_Domain.",
    Inches(0.85), Inches(6.28), Inches(11.6), Inches(0.55), size=15, color=MUTED
)

# ==================== SLIDE 8: EKSPERIMEN 1 TABEL ====================
s8 = prs.slides.add_slide(blank_layout)
set_bg_image(s8, "assets/bg_content_bl.png")
add_text(s8, "05  Eksperimen 1: UCI ARFF (30 fitur)", Inches(0.85), Inches(0.65), Inches(11.0), Inches(0.65), size=32, bold=True, color=INK)

rows_exp1 = [
    ["Model", "CV F1", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC", "FP", "FN"],
    ["Random Forest", "0.9659", "0.9769", "0.9804", "0.9673", "0.9738", "0.9964", "19", "32"],
    ["Decision Tree", "0.9503", "0.9697", "0.9760", "0.9551", "0.9654", "0.9764", "23", "44"],
    ["Gradient Boosting", "0.9474", "0.9602", "0.9627", "0.9469", "0.9547", "0.9932", "36", "52"],
    ["Logistic Regression", "0.9180", "0.9281", "0.9344", "0.9010", "0.9174", "0.9785", "62", "97"],
]
tbl1 = s8.shapes.add_table(5, 9, Inches(0.85), Inches(1.85), Inches(11.63), Inches(3.4)).table
style_table(tbl1, [2.63, 1.15, 1.2, 1.2, 1.1, 1.2, 1.25, 0.95, 0.95], rows_exp1, highlight_row=1)

add_text(
    s8, "Random Forest unggul di seluruh metrik utama pada 2.211 data uji murni (80/20 stratified split) dengan hanya 19 alarm palsu dan 32 phishing luput.",
    Inches(0.85), Inches(5.65), Inches(11.6), Inches(0.75), size=16, color=MUTED
)

# ==================== SLIDE 9: CONFUSION MATRIX & ROC ====================
s9 = prs.slides.add_slide(blank_layout)
set_bg_image(s9, "assets/bg_content_tr.png")
add_text(s9, "06  Confusion Matrix dan kurva ROC", Inches(0.85), Inches(0.6), Inches(10.5), Inches(0.65), size=32, bold=True, color=INK)
img_cm = Path("assets/eval_confusion_matrix.png")
img_roc = Path("assets/eval_roc_curve.png")
if img_cm.exists():
    s9.shapes.add_picture(str(img_cm), Inches(0.6), Inches(1.5), width=Inches(6.15))
if img_roc.exists():
    s9.shapes.add_picture(str(img_roc), Inches(6.95), Inches(1.68), width=Inches(5.75))

# ==================== SLIDE 10: EKSPERIMEN 2 GABUNGAN + SMOTE ====================
s10 = prs.slides.add_slide(blank_layout)
set_bg_image(s10, "assets/bg_content_bl.png")
add_text(s10, "07  Eksperimen 2: Kaggle + UCI + SMOTE", Inches(0.85), Inches(0.6), Inches(11.5), Inches(0.65), size=32, bold=True, color=INK)

img_smote = Path("assets/combined_smote.png")
if img_smote.exists():
    s10.shapes.add_picture(str(img_smote), Inches(0.75), Inches(1.55), width=Inches(5.85))

rows_exp2 = [
    ["Model", "Accuracy", "F1-Score", "ROC-AUC"],
    ["HistGradientBoosting", "0.7097", "0.6345", "0.7508"],
    ["Random Forest", "0.7097", "0.6345", "0.7508"],
    ["Decision Tree", "0.7096", "0.6345", "0.7508"],
    ["Logistic Regression", "0.7101", "0.6277", "0.7489"],
]
tbl2 = s10.shapes.add_table(5, 4, Inches(6.85), Inches(1.65), Inches(5.65), Inches(2.55)).table
style_table(tbl2, [2.65, 1.0, 1.0, 1.0], rows_exp2, highlight_row=1)

add_text(s10, "Temuan riset", Inches(6.85), Inches(4.55), Inches(4.0), Inches(0.45), size=19, bold=True, color=DEEP_TEAL)
add_text(
    s10, "Meski data naik 59x lipat (11K menjadi 652K), tanpa fitur SSL, trafik, dan DOM/HTML performa mentok di sekitar 71% Accuracy. Kualitas fitur lebih menentukan daripada jumlah baris.",
    Inches(6.85), Inches(5.05), Inches(5.65), Inches(1.3), size=14.5, color=MUTED
)

# ==================== SLIDE 11: KESIMPULAN ====================
s11 = prs.slides.add_slide(blank_layout)
set_bg_image(s11, "assets/bg_content_tr.png")
add_text(s11, "08  Kesimpulan dan rekomendasi", Inches(0.85), Inches(0.7), Inches(11.0), Inches(0.7), size=34, bold=True, color=INK)

concl_rows = [
    ["01", "02", "03", "04"],
    [
        "Random Forest terbaik pada dataset UCI (30 fitur) dengan Accuracy 97,69% dan ROC-AUC 0,9964.",
        "SSLfinal_State dan URL_of_Anchor menjadi indikator utama pendeteksi situs phishing.",
        "Kualitas dan kelengkapan fitur (URL + SSL + DOM/HTML) lebih berpengaruh daripada volume data saja.",
        "Model tersimpan sebagai .joblib dan telah diuji langsung dengan input URL pada notebook dan CLI.",
    ],
]
tbl_c = s11.shapes.add_table(2, 4, Inches(0.85), Inches(1.95), Inches(11.63), Inches(3.85)).table
for i, w in enumerate([2.907, 2.907, 2.907, 2.907]):
    tbl_c.columns[i].width = Inches(w)
tbl_c.rows[0].height = Inches(0.9)
tbl_c.rows[1].height = Inches(2.95)
for c_idx in range(4):
    c0 = tbl_c.cell(0, c_idx)
    c0.text = concl_rows[0][c_idx]
    c0.fill.solid()
    c0.fill.fore_color.rgb = MED_BLUE
    c0.vertical_anchor = MSO_ANCHOR.MIDDLE
    set_cell_border(c0, color="15110E", width="9525")
    p0 = c0.text_frame.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.runs[0].font.name = FONT
    p0.runs[0].font.size = Pt(22)
    p0.runs[0].font.bold = True
    p0.runs[0].font.color.rgb = WHITE

    c1 = tbl_c.cell(1, c_idx)
    c1.text = concl_rows[1][c_idx]
    c1.fill.solid()
    c1.fill.fore_color.rgb = WHITE
    c1.vertical_anchor = MSO_ANCHOR.MIDDLE
    set_cell_border(c1, color="15110E", width="9525")
    p1 = c1.text_frame.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    p1.runs[0].font.name = FONT
    p1.runs[0].font.size = Pt(14.5)
    p1.runs[0].font.color.rgb = MUTED

# ==================== SLIDE 12: THANKS! ====================
s12 = prs.slides.add_slide(blank_layout)
set_bg_image(s12, "assets/bg_closing.png")
add_arrow(s12, Inches(0.85), Inches(0.9), Inches(0.85))
add_text(
    s12, "Terima kasih!",
    Inches(0.85), Inches(4.55), Inches(7.5), Inches(1.4), size=68, bold=True, color=INK
)
add_text(
    s12, "Ada pertanyaan?\n\ngithub.com/WAGONEPC/phishguard-url-dom-detector\nKeamanan Siber berbasis Sistem Cerdas",
    Inches(6.9), Inches(1.15), Inches(5.6), Inches(2.5), size=16, color=INK
)

out_pptx = Path("Presentasi_Deteksi_Phishing.pptx")
prs.save(out_pptx)
print(f"Presentasi baru sesuai template berhasil dibuat: {out_pptx.resolve()} ({len(prs.slides)} slide)")
