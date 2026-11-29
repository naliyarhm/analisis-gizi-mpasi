import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Sistem Analisis Gizi Makanan MPASI",
    page_icon="🍎",
    layout="wide"
)

st.title("SISTEM ANALISIS GIZI MAKANAN MPASI")
st.write("Informasi Kandungan Nutrisi Makanan")

# Dataset harus berada dalam folder yang sama dengan app.py
NAMA_FILE = "data-gizi-mpasi.csv"

@st.cache_data
def muat_dataset():
    lokasi_file = Path(__file__).parent / NAMA_FILE
    data = pd.read_csv(lokasi_file)
    data.columns = data.columns.astype(str).str.strip()
    data = data.drop_duplicates()
    return data

try:
    df = muat_dataset()
except FileNotFoundError:
    st.error(
        f"File '{NAMA_FILE}' tidak ditemukan. "
        "Pastikan CSV sudah diunggah ke repository GitHub "
        "dengan nama yang sama persis."
    )
    st.stop()

# Mencari kolom nama makanan seperti pada program Google Colab
kolom_nama = next(
    (
        c for c in df.columns
        if any(k in c.lower() for k in
               ["nama", "bahan", "makanan", "pangan", "food"])
    ),
    None
)

if kolom_nama is None:
    st.error("Kolom nama makanan tidak ditemukan pada dataset.")
    st.write("Kolom yang tersedia:", df.columns.tolist())
    st.stop()

# Hanya dua menu sesuai program Google Colab
menu = st.selectbox(
    "Menu:",
    [
        "Pilih Menu",
        "Cari Informasi Makanan",
        "Bandingkan Makanan"
    ]
)

if menu == "Cari Informasi Makanan":
    st.subheader("Cari Informasi Makanan")
    nama = st.text_input(
        "Makanan:",
        placeholder="Masukkan nama makanan"
    )

    if st.button("Jalankan", type="primary"):
        if not nama.strip():
            st.warning("Masukkan nama makanan terlebih dahulu.")
        else:
            hasil = df[
                df[kolom_nama].astype(str).str.contains(
                    nama.strip(), case=False, na=False
                )
            ]

            if hasil.empty:
                st.warning("Data makanan tidak ditemukan.")
            else:
                st.subheader("INFORMASI KANDUNGAN GIZI MAKANAN")
                st.dataframe(
                    hasil,
                    use_container_width=True,
                    hide_index=True
                )

elif menu == "Bandingkan Makanan":
    st.subheader("Bandingkan Makanan")
    kolom1, kolom2 = st.columns(2)

    with kolom1:
        nama1 = st.text_input(
            "Makanan 1:",
            placeholder="Masukkan nama makanan"
        )

    with kolom2:
        nama2 = st.text_input(
            "Makanan 2:",
            placeholder="Masukkan nama makanan"
        )

    if st.button("Jalankan", type="primary"):
        if not nama1.strip() or not nama2.strip():
            st.warning("Masukkan kedua nama makanan.")
        else:
            data1 = df[
                df[kolom_nama].astype(str).str.contains(
                    nama1.strip(), case=False, na=False
                )
            ]

            data2 = df[
                df[kolom_nama].astype(str).str.contains(
                    nama2.strip(), case=False, na=False
                )
            ]

            if data1.empty or data2.empty:
                st.warning("Salah satu atau kedua makanan tidak ditemukan.")
            else:
                kolom_angka = df.select_dtypes(include="number").columns

                if len(kolom_angka) == 0:
                    st.warning("Tidak ada kolom angka untuk dibandingkan.")
                else:
                    perbandingan = pd.DataFrame({
                        "Kandungan Gizi": kolom_angka,
                        str(data1.iloc[0][kolom_nama]): [
                            data1.iloc[0][kolom] for kolom in kolom_angka
                        ],
                        str(data2.iloc[0][kolom_nama]): [
                            data2.iloc[0][kolom] for kolom in kolom_angka
                        ]
                    })

                    st.subheader("PERBANDINGAN KANDUNGAN GIZI")
                    st.write(
                        f"{data1.iloc[0][kolom_nama]} VS "
                        f"{data2.iloc[0][kolom_nama]}"
                    )
                    st.dataframe(
                        perbandingan,
                        use_container_width=True,
                        hide_index=True
                    )
