import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Sistem Analisis Gizi MPASI",
    page_icon="🥗",
    layout="wide"
)

st.title("Sistem Analisis Gizi Makanan MPASI")
st.caption("Informasi dan perbandingan kandungan nutrisi bahan makanan")

st.sidebar.header("Menu Utama")
menu = st.sidebar.selectbox(
    "Pilih menu",
    ["Beranda", "Cari Informasi Makanan", "Bandingkan Makanan", "Informasi Dataset"]
)

st.sidebar.divider()
file = st.sidebar.file_uploader("Unggah dataset CSV", type=["csv"])

if file is None:
    st.info("Silakan unggah file dataset CSV untuk mulai menggunakan sistem.")
    st.markdown("""
    ### Tentang Sistem
    Sistem ini digunakan untuk mencari dan membandingkan informasi kandungan
    gizi bahan makanan MPASI berdasarkan dataset yang diunggah.

    **Fitur:**
    - Pencarian informasi kandungan gizi makanan
    - Perbandingan kandungan gizi dua makanan
    - Informasi dan tampilan dataset
    """)
    st.stop()

try:
    df = pd.read_csv(file)
except Exception as e:
    st.error(f"Dataset tidak dapat dibaca. Periksa format file CSV. Detail: {e}")
    st.stop()

# Pembersihan dasar sesuai alur notebook
df.columns = df.columns.astype(str).str.strip()
df = df.drop_duplicates()

kolom_nama = next(
    (c for c in df.columns
     if any(k in c.lower() for k in
            ["nama", "bahan", "makanan", "pangan", "food"])),
    None
)

if kolom_nama is None:
    st.error(
        "Kolom nama makanan tidak ditemukan. Pastikan dataset memiliki "
        "kolom dengan nama yang mengandung kata nama, bahan, makanan, pangan, atau food."
    )
    st.write("Kolom yang tersedia:", list(df.columns))
    st.stop()

if menu == "Beranda":
    st.subheader("Beranda")
    st.write(
        "Selamat datang di Sistem Analisis Gizi Makanan MPASI. "
        "Gunakan menu di sebelah kiri untuk mencari atau membandingkan "
        "kandungan gizi bahan makanan."
    )
    c1, c2 = st.columns(2)
    c1.metric("Jumlah data makanan", len(df))
    c2.metric("Jumlah jenis informasi/kolom", len(df.columns))
    st.subheader("Pratinjau Dataset")
    st.dataframe(df.head(10), use_container_width=True)

elif menu == "Cari Informasi Makanan":
    st.subheader("Cari Informasi Makanan")
    nama = st.text_input("Masukkan nama makanan", placeholder="Contoh: beras")
    if st.button("Cari", type="primary"):
        if not nama.strip():
            st.warning("Masukkan nama makanan terlebih dahulu.")
        else:
            hasil = df[df[kolom_nama].astype(str).str.contains(
                nama.strip(), case=False, na=False
            )]
            if hasil.empty:
                st.warning("Data makanan tidak ditemukan.")
            else:
                st.success(f"Ditemukan {len(hasil)} data.")
                st.dataframe(hasil, use_container_width=True)

elif menu == "Bandingkan Makanan":
    st.subheader("Bandingkan Kandungan Gizi")
    pilihan = df[kolom_nama].dropna().astype(str).drop_duplicates().tolist()
    col1, col2 = st.columns(2)
    with col1:
        nama1 = st.selectbox("Pilih makanan pertama", pilihan, index=0, key="makanan1")
    with col2:
        nama2 = st.selectbox(
            "Pilih makanan kedua", pilihan,
            index=min(1, len(pilihan)-1), key="makanan2"
        ) if pilihan else None

    if st.button("Bandingkan", type="primary"):
        if not pilihan:
            st.warning("Tidak ada nama makanan yang tersedia dalam dataset.")
        elif nama1 == nama2:
            st.warning("Pilih dua makanan yang berbeda agar dapat dibandingkan.")
        else:
            data1 = df[df[kolom_nama].astype(str) == nama1].iloc[0]
            data2 = df[df[kolom_nama].astype(str) == nama2].iloc[0]
            kolom_angka = df.select_dtypes(include="number").columns.tolist()

            if not kolom_angka:
                st.warning("Tidak ditemukan kolom numerik untuk dibandingkan.")
            else:
                perbandingan = pd.DataFrame({
                    nama1: data1[kolom_angka],
                    nama2: data2[kolom_angka]
                })
                st.write(f"**{nama1} dibandingkan dengan {nama2}**")
                st.dataframe(perbandingan, use_container_width=True)

elif menu == "Informasi Dataset":
    st.subheader("Informasi Dataset")
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah baris", len(df))
    c2.metric("Jumlah kolom", len(df.columns))
    c3.metric("Data duplikat tersisa", int(df.duplicated().sum()))
    st.write("**Jumlah data kosong setiap kolom**")
    kosong = df.isnull().sum().rename("Jumlah Data Kosong").to_frame()
    st.dataframe(kosong, use_container_width=True)
    st.write("**Tabel Dataset**")
    st.dataframe(df, use_container_width=True)
