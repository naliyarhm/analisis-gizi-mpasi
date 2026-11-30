import streamlit as st
import pandas as pd
from pathlib import Path

# =========================================================
# SISTEM ANALISIS GIZI MAKANAN MPASI
# Data kandungan gizi pada CSV dihitung per 100 gram.
# =========================================================

st.set_page_config(
    page_title="Sistem Analisis Gizi MPASI",
    page_icon="🥣",
    layout="wide"
)

st.title("🥣 SISTEM ANALISIS GIZI MAKANAN MPASI")
st.caption("Informasi kandungan gizi, perbandingan bahan, dan kalkulator takaran MPASI")

# ---------- MEMBACA DATASET ----------
@st.cache_data
def muat_data():
    # Mengutamakan nama file dataset yang digunakan dalam proyek.
    kandidat = [
        Path(__file__).parent / "data-gizi-mpasi.csv",
        Path(__file__).parent / "115 data gizi.csv",
    ]

    file_csv = next((p for p in kandidat if p.exists()), None)

    # Jika nama file berbeda, gunakan satu file CSV yang tersedia di folder app.py.
    if file_csv is None:
        file_csv = next(iter(Path(__file__).parent.glob("*.csv")), None)

    if file_csv is None:
        return None, None

    data = pd.read_csv(file_csv)
    data.columns = data.columns.astype(str).str.strip()
    data = data.drop_duplicates()

    # Rapikan kolom teks agar pencarian dan pemilihan bahan lebih konsisten.
    if "Nama Bahan" in data.columns:
        data["Nama Bahan"] = data["Nama Bahan"].astype(str).str.strip()

    return data, file_csv.name


df, nama_file = muat_data()

if df is None:
    st.error(
        "Dataset CSV belum ditemukan. Letakkan file CSV di folder yang sama "
        "dengan app.py dan beri nama data-gizi-mpasi.csv."
    )
    st.stop()

kolom_nama = "Nama Bahan" if "Nama Bahan" in df.columns else None
if kolom_nama is None:
    st.error("Kolom 'Nama Bahan' tidak ditemukan pada dataset.")
    st.write("Kolom yang tersedia:", list(df.columns))
    st.stop()

# Kolom nutrisi yang digunakan pada dataset proyek.
kolom_gizi = [
    "Energi (kkal)",
    "Protein (g)",
    "Lemak (g)",
    "Karbohidrat (g)",
    "Zat besi (mg)",
    "Zinc (mg)",
    "Kalsium (mg)",
    "Vitamin A (mcg RAE)",
    "Vitamin C (mg)",
]
kolom_gizi_ada = [c for c in kolom_gizi if c in df.columns]

# Pastikan kolom nutrisi dapat dihitung sebagai angka.
for kolom in kolom_gizi_ada:
    df[kolom] = pd.to_numeric(df[kolom], errors="coerce").fillna(0)

st.info(
    f"Dataset aktif: **{nama_file}** · **{len(df)} bahan makanan**. "
    "Seluruh nilai kandungan gizi pada dataset merupakan nilai per 100 gram."
)

# ---------- PENGELOMPOKAN BAHAN ----------
def kelompok_bahan(nama):
    nama = str(nama).lower()

    if any(x in nama for x in [
        "bubur beras", "nasi putih", "kentang rebus", "ubi jalar kukus",
        "singkong rebus", "jagung manis rebus", "oat matang",
        "nasi beras merah", "pasta matang", "bihun beras matang",
        "roti tawar/gandum"
    ]):
        return "Karbohidrat"

    elif any(x in nama for x in [
        "daging ayam matang", "daging sapi matang", "hati sapi matang",
        "telur ayam", "kuning telur ayam matang", "hati ayam matang",
        "jantung ayam matang", "ikan kembung", "ikan lele matang",
        "ikan salmon matang", "udang matang", "ikan patin matang",
        "ikan tuna matang", "ikan teri tawar matang", "ikan nila matang",
        "ikan gurame matang", "ikan gabus matang", "ikan bandeng matang",
        "ikan sarden matang", "belut sawah segar", "telur puyuh matang",
        "daging bebek matang", "daging kambing matang"
    ]):
        return "Protein Hewani"

    elif any(x in nama for x in [
        "tahu", "tempe", "kedelai rebus", "kacang merah rebus",
        "edamame rebus", "kacang hijau rebus", "kacang tanah halus",
        "kacang polong rebus", "lentil rebus", "kacang almond halus"
    ]):
        return "Protein Nabati"

    elif any(x in nama for x in [
        "wortel rebus", "bayam rebus", "brokoli rebus", "labu kuning",
        "buncis rebus", "kangkung rebus", "tomat", "sayur kol rebus",
        "labu siam rebus", "pakcoy rebus", "kembang kol rebus",
        "kacang panjang rebus", "terong rebus", "daun kelor segar",
        "oyong/gambas rebus", "zukini kukus"
    ]):
        return "Sayuran"

    elif any(x in nama for x in [
        "minyak sayur", "minyak kelapa", "minyak ayam/ lemak ayam",
        "extra virgin olive oil", "unsalted butter", "keju cheddar",
        "santan", "keju bayi rendah natrium", "yogurt plain"
    ]):
        return "Sumber Lemak"

    elif any(x in nama for x in [
        "alpukat", "pisang", "pepaya", "apel", "mangga", "pir",
        "jeruk manis", "buah naga", "melon", "jambu biji", "rambutan"
    ]):
        return "Buah"

    return "Lainnya"


# ---------- TAKARAN SIMULASI DARI NOTEBOOK ----------
# Angka ini dipertahankan dari notebook pengguna.
# Ini parameter simulasi proyek, bukan standar porsi medis.
aturan_takaran = {
    "6-8 bulan": {
        "Karbohidrat": 30,
        "Protein Hewani": 20,
        "Protein Nabati": 15,
        "Sayuran": 15,
        "Buah": 10,
        "Sumber Lemak": 5,
        "Lainnya": 10
    },
    "9-11 bulan": {
        "Karbohidrat": 40,
        "Protein Hewani": 25,
        "Protein Nabati": 20,
        "Sayuran": 20,
        "Buah": 15,
        "Sumber Lemak": 5,
        "Lainnya": 10
    },
    "12-23 bulan": {
        "Karbohidrat": 60,
        "Protein Hewani": 35,
        "Protein Nabati": 25,
        "Sayuran": 30,
        "Buah": 20,
        "Sumber Lemak": 5,
        "Lainnya": 15
    }
}

# ---------- MENU ----------
menu = st.sidebar.selectbox(
    "Pilih Menu",
    [
        "Cari Informasi Makanan",
        "Bandingkan Makanan",
        "Kalkulator Takaran MPASI"
    ]
)

# ---------- FITUR 1: PENCARIAN ----------
if menu == "Cari Informasi Makanan":
    st.header("🔎 Cari Informasi Kandungan Gizi")
    kata = st.text_input("Masukkan nama bahan makanan", placeholder="Contoh: wortel")

    if st.button("Cari", type="primary"):
        if not kata.strip():
            st.warning("Masukkan nama bahan makanan terlebih dahulu.")
        else:
            hasil = df[df[kolom_nama].str.contains(kata.strip(), case=False, na=False)]
            if hasil.empty:
                st.warning("Data makanan tidak ditemukan.")
            else:
                st.success(f"Ditemukan {len(hasil)} data.")
                st.dataframe(hasil, use_container_width=True, hide_index=True)

# ---------- FITUR 2: PERBANDINGAN ----------
elif menu == "Bandingkan Makanan":
    st.header("⚖️ Bandingkan Kandungan Gizi")
    daftar_bahan = sorted(df[kolom_nama].dropna().unique().tolist())

    col1, col2 = st.columns(2)
    with col1:
        bahan1 = st.selectbox("Pilih bahan makanan pertama", daftar_bahan, key="bahan1")
    with col2:
        bahan2 = st.selectbox(
            "Pilih bahan makanan kedua",
            daftar_bahan,
            index=1 if len(daftar_bahan) > 1 else 0,
            key="bahan2"
        )

    if st.button("Bandingkan", type="primary"):
        if bahan1 == bahan2:
            st.warning("Pilih dua bahan makanan yang berbeda.")
        else:
            data1 = df[df[kolom_nama] == bahan1].iloc[0]
            data2 = df[df[kolom_nama] == bahan2].iloc[0]
            if not kolom_gizi_ada:
                st.error("Kolom kandungan gizi numerik tidak ditemukan.")
            else:
                perbandingan = pd.DataFrame({
                    "Kandungan Gizi (per 100 g)": kolom_gizi_ada,
                    bahan1: [data1[c] for c in kolom_gizi_ada],
                    bahan2: [data2[c] for c in kolom_gizi_ada],
                })
                st.dataframe(perbandingan, use_container_width=True, hide_index=True)

# ---------- FITUR 3: KALKULATOR TAKARAN ----------
elif menu == "Kalkulator Takaran MPASI":
    st.header("🥣 Kalkulator Takaran MPASI")
    st.write(
        "Pilih usia dan minimal tiga bahan makanan. Program akan memberikan "
        "takaran simulasi berdasarkan kelompok bahan, lalu menghitung nilai "
        "gizinya dari dataset per 100 gram."
    )

    usia = st.number_input("Usia (bulan)", min_value=6, max_value=23, value=8, step=1)

    if usia <= 8:
        kelompok_usia = "6-8 bulan"
    elif usia <= 11:
        kelompok_usia = "9-11 bulan"
    else:
        kelompok_usia = "12-23 bulan"

    st.caption(f"Kelompok usia yang digunakan: **{kelompok_usia}**")

    daftar_bahan = sorted(df[kolom_nama].dropna().unique().tolist())
    pilihan = st.multiselect(
        "Pilih minimal 3 bahan makanan (dapat memilih lebih dari 3)",
        options=daftar_bahan,
        max_selections=None,
        placeholder="Pilih bahan makanan..."
    )

    if st.button("Hitung Takaran dan Kandungan Gizi", type="primary"):
        if len(pilihan) < 3:
            st.warning("Silakan pilih minimal 3 bahan makanan.")
        elif not kolom_gizi_ada:
            st.error("Kolom kandungan gizi tidak ditemukan pada CSV.")
        else:
            hasil = []
            total_gizi = {c: 0.0 for c in kolom_gizi_ada}

            for nama in pilihan:
                baris = df[df[kolom_nama] == nama].iloc[0]
                kategori = kelompok_bahan(nama)
                takaran = aturan_takaran[kelompok_usia].get(kategori, 10)

                item = {
                    "Nama Bahan": nama,
                    "Kelompok Bahan": kategori,
                    "Takaran Simulasi (gram)": takaran
                }

                for kolom in kolom_gizi_ada:
                    nilai_per_100g = float(baris[kolom])
                    nilai_sesuai_takaran = nilai_per_100g * takaran / 100
                    item[kolom] = nilai_sesuai_takaran
                    total_gizi[kolom] += nilai_sesuai_takaran

                hasil.append(item)

            st.subheader("Takaran dan kandungan gizi setiap bahan")
            st.dataframe(
                pd.DataFrame(hasil).round(2),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Total kandungan gizi pilihan bahan")
            ringkasan = pd.DataFrame({
                "Kandungan Gizi": list(total_gizi.keys()),
                "Total": list(total_gizi.values())
            })
            st.dataframe(ringkasan.round(2), use_container_width=True, hide_index=True)

            if "Energi (kkal)" in total_gizi:
                st.metric("Total Energi", f"{total_gizi['Energi (kkal)']:.2f} kkal")

            st.caption(
                "Catatan: Takaran merupakan parameter simulasi yang diambil dari "
                "notebook proyek, bukan rekomendasi porsi individual atau standar "
                "medis. Nilai gizi dihitung dari data CSV per 100 gram dengan rumus "
                "(takaran gram ÷ 100) × nilai gizi CSV."
            )

st.divider()
st.caption("Sistem Analisis Gizi Makanan MPASI · Data sumber: dataset CSV proyek")
