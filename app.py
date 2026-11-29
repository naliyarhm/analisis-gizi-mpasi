import streamlit as st
import pandas as pd
from pathlib import Path

# Konfigurasi halaman
st.set_page_config(
    page_title="Sistem Analisis Gizi Makanan MPASI",
    page_icon="🍎",
    layout="wide"
)

st.title("Sistem Analisis Gizi Makanan MPASI")
st.write("Informasi dan perbandingan kandungan nutrisi bahan makanan.")

# Membaca dataset yang berada dalam satu folder dengan app.py
NAMA_FILE = "data-gizi-mpasi.csv"

@st.cache_data
def muat_dataset():
    lokasi_file = Path(__file__).parent / NAMA_FILE
    if not lokasi_file.exists():
        return None
    data = pd.read_csv(lokasi_file)
    data.columns = data.columns.astype(str).str.strip()
    data = data.drop_duplicates()
    return data

df = muat_dataset()

if df is None:
    st.error(
        f"File dataset '{NAMA_FILE}' tidak ditemukan. "
        "Pastikan file CSV sudah diunggah ke repository GitHub "
        "dan namanya sama persis."
    )
    st.stop()

# Menentukan kolom yang berisi nama bahan/makanan
kolom_nama = next(
    (
        kolom for kolom in df.columns
        if any(kata in kolom.lower() for kata in
               ["nama", "bahan", "makanan", "pangan", "food"])
    ),
    None
)

if kolom_nama is None:
    st.error(
        "Kolom nama makanan tidak ditemukan. "
        "Periksa nama kolom pada dataset CSV."
    )
    st.write("Kolom yang tersedia:", df.columns.tolist())
    st.stop()

# Menu utama
menu = st.sidebar.selectbox(
    "Pilih Menu",
    [
        "Cari Informasi Makanan",
        "Bandingkan Makanan",
        "Informasi Dataset"
    ]
)

if menu == "Cari Informasi Makanan":
    st.header("Cari Informasi Kandungan Gizi")
    nama = st.text_input(
        "Masukkan nama makanan",
        placeholder="Contoh: beras"
    )

    if st.button("Cari", type="primary"):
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
                st.success(f"Ditemukan {len(hasil)} data makanan.")
                st.dataframe(hasil, use_container_width=True, hide_index=True)

elif menu == "Bandingkan Makanan":
    st.header("Perbandingan Kandungan Gizi")
    kolom1, kolom2 = st.columns(2)

    with kolom1:
        nama1 = st.text_input(
            "Makanan 1",
            placeholder="Masukkan nama makanan pertama"
        )

    with kolom2:
        nama2 = st.text_input(
            "Makanan 2",
            placeholder="Masukkan nama makanan kedua"
        )

    if st.button("Bandingkan", type="primary"):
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
                st.warning(
                    "Salah satu atau kedua makanan tidak ditemukan. "
                    "Periksa kembali nama makanan."
                )
            else:
                kolom_angka = df.select_dtypes(include="number").columns

                if len(kolom_angka) == 0:
                    st.warning(
                        "Tidak ada kolom numerik yang dapat dibandingkan "
                        "pada dataset."
                    )
                else:
                    hasil_banding = pd.DataFrame({
                        "Kandungan Gizi": kolom_angka,
                        str(data1.iloc[0][kolom_nama]): [
                            data1.iloc[0][kolom] for kolom in kolom_angka
                        ],
                        str(data2.iloc[0][kolom_nama]): [
                            data2.iloc[0][kolom] for kolom in kolom_angka
                        ]
                    })
                    st.dataframe(
                        hasil_banding,
                        use_container_width=True,
                        hide_index=True
                    )

elif menu == "Informasi Dataset":
    st.header("Informasi Dataset")
    st.write("Ringkasan dataset bahan makanan MPASI.")
    metrik1, metrik2 = st.columns(2)
    metrik1.metric("Jumlah Data", len(df))
    metrik2.metric("Jumlah Kolom", len(df.columns))

    st.subheader("Nama Kolom")
    st.write(df.columns.tolist())

    st.subheader("Data Dataset")
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Pemeriksaan Data Kosong")
    st.dataframe(
        df.isnull().sum().rename("Jumlah Data Kosong").to_frame(),
        use_container_width=True
    )

st.sidebar.caption("Sumber data: dataset CSV yang disediakan pengguna.")
