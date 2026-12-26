from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Palet warna profesional (Deep Navy + Teal + Coral accent)
NAVY = RGBColor(0x1B, 0x2A, 0x4A)
NAVY_DARK = RGBColor(0x11, 0x1B, 0x30)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
CORAL = RGBColor(0xE7, 0x6F, 0x51)
SLATE = RGBColor(0x4A, 0x55, 0x68)
LIGHT_BG = RGBColor(0xF7, 0xF9, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xD8, 0xE0, 0xEA)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

FONT = "Calibri"


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, line_color=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, left, top, width, height, size=16, bold=False, color=NAVY, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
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


def add_bullets(slide, items, left, top, width, height, size=15, color=SLATE, space_after=8):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"• {lead} "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"• {item}"
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return box


def add_header(slide, title, subtitle=None, page_num=None):
    set_bg(slide, LIGHT_BG)
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.1), TEAL)
    add_text(slide, title, Inches(0.7), Inches(0.32), Inches(11.5), Inches(0.55), size=26, bold=True, color=NAVY)
    if subtitle:
        add_text(slide, subtitle, Inches(0.7), Inches(0.85), Inches(11.5), Inches(0.35), size=13, color=SLATE)
    add_rect(slide, Inches(0.7), Inches(1.22), Inches(11.933), Inches(0.025), BORDER)
    if page_num:
        add_text(
            slide, f"Keamanan Siber berbasis Sistem Cerdas  |  Halaman {page_num}",
            Inches(0.7), Inches(7.05), Inches(11.933), Inches(0.3), size=10, color=SLATE, align=PP_ALIGN.RIGHT
        )


def add_card(slide, left, top, width, height, title, value, accent=TEAL, desc=None):
    add_rect(slide, left, top, width, height, WHITE, BORDER)
    add_rect(slide, left, top, Inches(0.08), height, accent)
    add_text(slide, title, left + Inches(0.22), top + Inches(0.18), width - Inches(0.35), Inches(0.3), size=12, bold=True, color=SLATE)
    add_text(slide, value, left + Inches(0.22), top + Inches(0.48), width - Inches(0.35), Inches(0.5), size=28, bold=True, color=NAVY)
    if desc:
        add_text(slide, desc, left + Inches(0.22), top + Inches(1.02), width - Inches(0.35), Inches(0.45), size=11, color=SLATE)


# ==================== SLIDE 1: COVER ====================
s1 = prs.slides.add_slide(blank_layout)
set_bg(s1, NAVY_DARK)
add_rect(s1, Inches(0), Inches(0), Inches(0.3), Inches(7.5), TEAL)
add_rect(s1, Inches(0.3), Inches(5.3), Inches(13.033), Inches(0.03), CORAL)

add_text(
    s1, "TUGAS KELOMPOK  •  KEAMANAN SIBER BERBASIS SISTEM CERDAS",
    Inches(0.95), Inches(1.3), Inches(11.5), Inches(0.4), size=13, bold=True, color=TEAL
)
add_text(
    s1, "Deteksi Situs Phishing Berdasarkan\nKarakteristik URL dan Halaman Web",
    Inches(0.95), Inches(1.95), Inches(11.2), Inches(1.9), size=42, bold=True, color=WHITE
)
add_text(
    s1, "Dataset: Phishing Websites (UCI Machine Learning Repository  •  Training Dataset.arff)",
    Inches(0.95), Inches(4.05), Inches(11.2), Inches(0.45), size=16, color=RGBColor(0xCB, 0xD5, 0xE1)
)
add_text(
    s1, "Kelompok: [Isi Kelompok A / B / C / D]\nAnggota: [Nama 1]  •  [Nama 2]  •  [Nama 3]  •  [Nama 4]",
    Inches(0.95), Inches(5.65), Inches(11.2), Inches(0.9), size=15, color=RGBColor(0xE2, 0xE8, 0xF0)
)

# ==================== SLIDE 2: MASALAH KEAMANAN ====================
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "1. Pemahaman Masalah Keamanan", "Mengapa deteksi otomatis situs phishing penting?", 2)

add_card(s2, Inches(0.7), Inches(1.65), Inches(3.75), Inches(4.9), "ANCAMAN", "Phishing", CORAL,
         "Penyerang meniru situs resmi (bank, e-commerce, portal login) melalui manipulasi URL, sertifikat SSL palsu, atau elemen halaman web mencurigakan.")
add_card(s2, Inches(4.78), Inches(1.65), Inches(3.75), Inches(4.9), "DAMPAK", "Tinggi", NAVY,
         "Pencurian kredensial, kerugian finansial, pengambilalihan akun (account takeover), kebocoran data organisasi, dan menurunnya kepercayaan pengguna.")
add_card(s2, Inches(8.86), Inches(1.65), Inches(3.75), Inches(4.9), "TUJUAN DETEKSI", "Otomatis", TEAL,
         "Mengklasifikasikan situs phishing secara akurat menggunakan machine learning sekaligus menekan ancaman lolos (False Negative) dan alarm palsu (False Positive).")

# ==================== SLIDE 3: DATASET & MUTU DATA ====================
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "2. Dataset & Pemeriksaan Kualitas Data", "Sumber: UCI Machine Learning Repository (Mohammad, Thabtah, & McCluskey, 2015)", 3)

add_card(s3, Inches(0.7), Inches(1.55), Inches(2.8), Inches(1.5), "JUMLAH BARIS", "11.055", NAVY, "Situs web dalam ARFF")
add_card(s3, Inches(3.74), Inches(1.55), Inches(2.8), Inches(1.5), "JUMLAH FITUR", "30 Fitur", TEAL, "Diskret: -1, 0, 1")
add_card(s3, Inches(6.78), Inches(1.55), Inches(2.8), Inches(1.5), "MISSING VALUES", "0", TEAL, "Tidak ada data kosong")
add_card(s3, Inches(9.82), Inches(1.55), Inches(2.8), Inches(1.5), "BARIS DUPLIKAT", "5.206", CORAL, "47,09% (kombinasi identik)")

add_rect(s3, Inches(0.7), Inches(3.35), Inches(11.93), Inches(3.3), WHITE, BORDER)
add_text(s3, "Ringkasan Struktur & Pengolahan Awal", Inches(1.0), Inches(3.58), Inches(11.2), Inches(0.4), size=17, bold=True, color=NAVY)
add_bullets(s3, [
    ("Skala Fitur:", "Seluruh 30 fitur bertipe integer diskret: -1 (indikasi phishing), 0 (mencurigakan), dan 1 (sah/legitimate)."),
    ("Distribusi Kelas:", "Legitimate: 6.157 situs (55,7%)  |  Phishing: 4.898 situs (44,3%) — cukup seimbang."),
    ("Mapping Target:", "Untuk interpretasi keamanan siber, label diubah menjadi 1 = Phishing (positif/ancaman) dan 0 = Legitimate (aman)."),
    ("Penanganan Duplikat:", "Baris duplikat dipertahankan agar tetap mencerminkan distribusi asli dataset UCI."),
], Inches(1.0), Inches(4.1), Inches(11.2), Inches(2.4), size=15, space_after=10)

# ==================== SLIDE 4: EDA DISTRIBUSI & KORELASI ====================
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "3. Eksplorasi Data (EDA): Distribusi & Korelasi", "Keseimbangan kelas dan korelasi fitur terhadap target Phishing (1)", 4)

img_eda = Path("assets/eda_distribusi_korelasi.png")
if img_eda.exists():
    s4.shapes.add_picture(str(img_eda), Inches(0.7), Inches(1.5), width=Inches(11.9))

add_text(
    s4, "Insight: Distribusi kelas relatif seimbang (~55,7% Sah vs ~44,3% Phishing). Fitur SSLfinal_State dan URL_of_Anchor memiliki korelasi paling kuat terhadap phishing.",
    Inches(0.7), Inches(6.2), Inches(11.9), Inches(0.6), size=14, color=SLATE
)

# ==================== SLIDE 5: MUTUAL INFO & FEATURE IMPORTANCE ====================
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "4. Analisis & Seleksi Fitur", "Fitur paling berpengaruh berdasarkan Mutual Information dan Random Forest", 5)

img_mi = Path("assets/eda_mutual_information.png")
img_fi = Path("assets/eval_feature_importance.png")
if img_mi.exists():
    s5.shapes.add_picture(str(img_mi), Inches(0.55), Inches(1.55), width=Inches(6.0))
if img_fi.exists():
    s5.shapes.add_picture(str(img_fi), Inches(6.75), Inches(1.55), width=Inches(6.0))

add_text(
    s5, "Top indikator utama: SSLfinal_State (MI=0,351), URL_of_Anchor (MI=0,335), Prefix_Suffix, web_traffic, dan having_Sub_Domain. Seluruh 30 fitur dipertahankan untuk pelatihan model.",
    Inches(0.7), Inches(6.2), Inches(11.9), Inches(0.55), size=14, color=SLATE
)

# ==================== SLIDE 6: PERBANDINGAN ALGORITMA ====================
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "5. Perbandingan 4 Algoritma", "Evaluasi pada data uji yang sama (80/20 stratified split — 2.211 data uji)", 6)

rows_data = [
    ["Model", "CV F1\n(5-fold)", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC", "FP\n(Palsu)", "FN\n(Luput)"],
    ["Random Forest ★", "0.9659", "0.9769", "0.9804", "0.9673", "0.9738", "0.9964", "19", "32"],
    ["Decision Tree", "0.9503", "0.9697", "0.9760", "0.9551", "0.9654", "0.9764", "23", "44"],
    ["Gradient Boosting", "0.9474", "0.9602", "0.9627", "0.9469", "0.9547", "0.9932", "36", "52"],
    ["Logistic Regression", "0.9180", "0.9281", "0.9344", "0.9010", "0.9174", "0.9785", "62", "97"],
]

tbl_shape = s6.shapes.add_table(5, 9, Inches(0.7), Inches(1.65), Inches(11.93), Inches(3.25))
tbl = tbl_shape.table
col_widths = [2.43, 1.15, 1.2, 1.2, 1.15, 1.2, 1.2, 1.2, 1.2]
for i, w in enumerate(col_widths):
    tbl.columns[i].width = Inches(w)

for r_idx, row in enumerate(rows_data):
    for c_idx, val in enumerate(row):
        cell = tbl.cell(r_idx, c_idx)
        cell.text = val
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        run = p.runs[0]
        run.font.name = FONT
        if r_idx == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = WHITE
        elif r_idx == 1:
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xF1)
            run.font.size = Pt(13)
            run.font.bold = True
            run.font.color.rgb = NAVY
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
            run.font.size = Pt(12)
            run.font.color.rgb = SLATE

add_rect(s6, Inches(0.7), Inches(5.25), Inches(11.93), Inches(1.35), WHITE, BORDER)
add_rect(s6, Inches(0.7), Inches(5.25), Inches(0.08), Inches(1.35), TEAL)
add_text(s6, "Temuan Utama", Inches(1.0), Inches(5.4), Inches(11.2), Inches(0.35), size=15, bold=True, color=NAVY)
add_text(
    s6, "Random Forest keluar sebagai model terbaik di seluruh metrik utama (Accuracy 97,69%, F1-Score 97,38%, ROC-AUC 0,9964) "
    "dengan jumlah kesalahan paling rendah (19 alarm palsu & 32 phishing luput dari 2.211 data uji).",
    Inches(1.0), Inches(5.78), Inches(11.2), Inches(0.65), size=14, color=SLATE
)

# ==================== SLIDE 7: CONFUSION MATRIX & ROC ====================
s7 = prs.slides.add_slide(blank_layout)
add_header(s7, "6. Evaluasi Visual: Confusion Matrix & Kurva ROC", "Perbandingan performa klasifikasi dan kemampuan pemisahan kelas", 7)

img_cm = Path("assets/eval_confusion_matrix.png")
img_roc = Path("assets/eval_roc_curve.png")
if img_cm.exists():
    s7.shapes.add_picture(str(img_cm), Inches(0.55), Inches(1.5), width=Inches(6.2))
if img_roc.exists():
    s7.shapes.add_picture(str(img_roc), Inches(6.95), Inches(1.65), width=Inches(5.8))

# ==================== SLIDE 8: ANALISIS ERROR & PROTOTIPE ====================
s8 = prs.slides.add_slide(blank_layout)
add_header(s8, "7. Analisis Kesalahan & Prototipe Deteksi", "Dampak FP/FN dan hasil pengujian fungsi deteksi_phishing() di notebook", 8)

add_rect(s8, Inches(0.7), Inches(1.6), Inches(5.75), Inches(4.95), WHITE, BORDER)
add_rect(s8, Inches(0.7), Inches(1.6), Inches(5.75), Inches(0.08), CORAL)
add_text(s8, "Analisis Alarm Palsu (FP) & Ancaman Luput (FN)", Inches(1.0), Inches(1.85), Inches(5.2), Inches(0.4), size=16, bold=True, color=NAVY)
add_bullets(s8, [
    ("False Positive (19 situs — 1,54%):", "Situs sah ditandai phishing → mengganggu pengalaman pengguna dan reputasi situs."),
    ("False Negative (32 situs — 3,27%):", "Situs phishing lolos → lebih berbahaya karena berisiko pencurian kredensial & kerugian finansial."),
    ("Pola Kasus Luput:", "Situs phishing yang lolos umumnya sudah memakai HTTPS valid (SSLfinal_State = 1) sehingga menyerupai situs sah."),
    ("Mitigasi:", "Menurunkan threshold keputusan (mis. 0,50 → 0,35) jika sistem memprioritaskan Recall maksimum."),
], Inches(1.0), Inches(2.35), Inches(5.2), Inches(3.9), size=14, space_after=10)

add_rect(s8, Inches(6.85), Inches(1.6), Inches(5.78), Inches(4.95), WHITE, BORDER)
add_rect(s8, Inches(6.85), Inches(1.6), Inches(5.78), Inches(0.08), TEAL)
add_text(s8, "Demo Prototipe: deteksi_phishing()", Inches(7.15), Inches(1.85), Inches(5.2), Inches(0.4), size=16, bold=True, color=NAVY)
add_bullets(s8, [
    ("Skenario 1 — Phishing Jelas:", "Status: PHISHING  |  Prob: 97,0%  |  Risiko: TINGGI\nAksi: Blokir akses & tampilkan peringatan keras."),
    ("Skenario 2 — Situs Sah:", "Status: LEGITIMATE  |  Prob: 2,5%  |  Risiko: RENDAH\nAksi: Izinkan akses."),
    ("Skenario 3 — Mencurigakan:", "Status: PHISHING  |  Prob: 81,0%  |  Risiko: TINGGI\nAksi: Blokir akses & tampilkan peringatan keras."),
], Inches(7.15), Inches(2.4), Inches(5.2), Inches(3.7), size=14, space_after=14)

# ==================== SLIDE 9: KESIMPULAN ====================
s9 = prs.slides.add_slide(blank_layout)
add_header(s9, "8. Kesimpulan & Rekomendasi", "Ringkasan hasil analisis dan langkah pengembangan selanjutnya", 9)

add_rect(s9, Inches(0.7), Inches(1.65), Inches(11.93), Inches(4.75), WHITE, BORDER)
add_rect(s9, Inches(0.7), Inches(1.65), Inches(0.1), Inches(4.75), NAVY)
add_bullets(s9, [
    ("Model Terbaik:", "Random Forest menghasilkan performa tertinggi dengan Accuracy 97,69%, Precision 98,04%, Recall 96,73%, F1-Score 97,38%, dan ROC-AUC 0,9964."),
    ("Fitur Kunci:", "SSLfinal_State, URL_of_Anchor, Prefix_Suffix, web_traffic, dan having_Sub_Domain menjadi indikator utama pendeteksi phishing."),
    ("Keamanan Operasional:", "Untuk menekan phishing yang lolos (FN = 32), ambang batas (threshold) dapat disesuaikan sesuai toleransi risiko sistem."),
    ("Pengembangan Lanjutan:", "Integrasi ekstraksi fitur URL & HTML secara real-time (ekstensi peramban / API gateway) serta pelatihan ulang berkala."),
], Inches(1.15), Inches(2.1), Inches(11.0), Inches(3.8), size=16, space_after=16)

add_text(
    s9, "Terima Kasih  •  Sesi Tanya Jawab",
    Inches(0.7), Inches(6.6), Inches(11.93), Inches(0.4), size=16, bold=True, color=TEAL, align=PP_ALIGN.CENTER
)

# ==================== SLIDE 10: ALUR SISTEM 8 TAHAP ====================
s_flow = prs.slides.add_slide(blank_layout)
add_header(s_flow, "9. Alur Sistem 8 Tahap (Pipeline Gabungan + SMOTE)", "Arsitektur end-to-end dari akuisisi data hingga inferensi URL baru", 10)
img_flow = Path("assets/alur_sistem_8_tahap.png")
if img_flow.exists():
    s_flow.shapes.add_picture(str(img_flow), Inches(3.35), Inches(1.32), height=Inches(5.6))

# ==================== SLIDE 11: EKSPERIMEN 2 GABUNGAN + SMOTE ====================
s_exp2 = prs.slides.add_slide(blank_layout)
add_header(s_exp2, "10. Eksperimen 2: Gabungan Kaggle + UCI + SMOTE", "652.174 baris (8 fitur leksikal URL bersama) • Data uji murni: 130.435 baris", 11)

img_smote = Path("assets/combined_smote.png")
if img_smote.exists():
    s_exp2.shapes.add_picture(str(img_smote), Inches(0.65), Inches(1.55), width=Inches(5.9))

rows_exp2 = [
    ["Model", "Acc", "F1", "AUC"],
    ["HistGradientBoosting ★", "0.7097", "0.6345", "0.7508"],
    ["Random Forest", "0.7097", "0.6345", "0.7508"],
    ["Decision Tree", "0.7096", "0.6345", "0.7508"],
    ["Logistic Regression", "0.7101", "0.6277", "0.7489"],
]
t2_shape = s_exp2.shapes.add_table(5, 4, Inches(6.85), Inches(1.65), Inches(5.8), Inches(2.5))
t2 = t2_shape.table
for i, w in enumerate([2.7, 1.0, 1.0, 1.1]):
    t2.columns[i].width = Inches(w)
for r_idx, row in enumerate(rows_exp2):
    for c_idx, val in enumerate(row):
        cell = t2.cell(r_idx, c_idx)
        cell.text = val
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        run = p.runs[0]
        run.font.name = FONT
        if r_idx == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = WHITE
        elif r_idx == 1:
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xF1)
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = NAVY
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
            run.font.size = Pt(11.5)
            run.font.color.rgb = SLATE

add_rect(s_exp2, Inches(6.85), Inches(4.45), Inches(5.8), Inches(1.85), WHITE, BORDER)
add_rect(s_exp2, Inches(6.85), Inches(4.45), Inches(0.08), Inches(1.85), CORAL)
add_text(s_exp2, "Temuan Riset Utama", Inches(7.1), Inches(4.62), Inches(5.3), Inches(0.35), size=14, bold=True, color=NAVY)
add_text(
    s_exp2, "Meskipun data naik 59× lipat (11K → 652K), tanpa fitur SSL, trafik, dan DOM/HTML performa mentok di ~71% Acc / 0,75 AUC. Kualitas fitur jauh lebih menentukan dari jumlah baris.",
    Inches(7.1), Inches(5.02), Inches(5.3), Inches(1.15), size=12.5, color=SLATE
)

out_pptx = Path("Presentasi_Deteksi_Phishing.pptx")
prs.save(out_pptx)
print(f"Presentasi berhasil dibuat: {out_pptx.resolve()} ({len(prs.slides)} slide)")
