from datetime import date, datetime
import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pengelolaan Jadwal Ronda", layout="wide")


FILE_JADWAL = "jadwal_ronda.csv"
FILE_IURAN = "iuran_ronda.csv"
FILE_ABSENSI = "absensi_ronda.csv"

KOLOM_JADWAL = [
    "id",
    "tanggal",
    "hari",
    "shift",
    "pos_ronda",
    "nama_warga",
    "blok_rumah",
    "status_jadwal",
    "keterangan",
]

KOLOM_IURAN = [
    "id",
    "tanggal_bayar",
    "periode",
    "nama_warga",
    "blok_rumah",
    "jumlah_iuran",
    "status_bayar",
    "keterangan",
]

KOLOM_ABSENSI = [
    "id",
    "id_jadwal",
    "tanggal",
    "shift",
    "pos_ronda",
    "nama_warga",
    "blok_rumah",
    "status_hadir",
    "jam_catat",
    "keterangan",
]

NAMA_HARI_INDO = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu",
}


def siapkan_csv():
    if not os.path.exists(FILE_JADWAL):
        pd.DataFrame(columns=KOLOM_JADWAL).to_csv(FILE_JADWAL, index=False)

    if not os.path.exists(FILE_IURAN):
        pd.DataFrame(columns=KOLOM_IURAN).to_csv(FILE_IURAN, index=False)

    if not os.path.exists(FILE_ABSENSI):
        pd.DataFrame(columns=KOLOM_ABSENSI).to_csv(FILE_ABSENSI, index=False)


def baca_csv_aman(nama_file, kolom_wajib):
    df = pd.read_csv(nama_file)
    for col in kolom_wajib:
        if col not in df.columns:
            df[col] = ""
    return df[kolom_wajib]


def baca_jadwal():
    return baca_csv_aman(FILE_JADWAL, KOLOM_JADWAL)


def simpan_jadwal(df):
    df[KOLOM_JADWAL].to_csv(FILE_JADWAL, index=False)


def baca_iuran():
    return baca_csv_aman(FILE_IURAN, KOLOM_IURAN)


def simpan_iuran(df):
    df[KOLOM_IURAN].to_csv(FILE_IURAN, index=False)


def baca_absensi():
    return baca_csv_aman(FILE_ABSENSI, KOLOM_ABSENSI)


def simpan_absensi(df):
    df[KOLOM_ABSENSI].to_csv(FILE_ABSENSI, index=False)


siapkan_csv()

st.title("🛡️ Pengelolaan Jadwal Ronda Warga")
st.write("Kelola jadwal ronda, absensi kehadiran, dan pembayaran iuran warga langsung melalui file CSV.")

password_admin = st.sidebar.text_input("Password Pengurus", type="password")
is_admin = password_admin == "ronda123"

if is_admin:
    st.sidebar.success("Mode Pengurus Aktif")
else:
    st.sidebar.info("Mode Lihat Data (Password pengurus: `ronda123`)")

menu = st.sidebar.selectbox(
    "Menu Utama",
    [
        "Daftar Jadwal Ronda",
        "Buat Jadwal Baru",
        "Ubah / Tukar / Hapus Jadwal",
        "Absensi Ronda",
        "Pembayaran Iuran",
    ],
)

df_jadwal = baca_jadwal()
df_iuran = baca_iuran()
df_absensi = baca_absensi()

# 1. Daftar Jadwal Ronda
if menu == "Daftar Jadwal Ronda":
    st.subheader("Daftar Jadwal Ronda")

    if len(df_jadwal) == 0:
        st.warning("Belum ada jadwal ronda di `jadwal_ronda.csv`.")
    else:
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            pilihan_hari = st.selectbox(
                "Filter Hari",
                ["Semua"] + sorted(df_jadwal["hari"].dropna().astype(str).unique().tolist()),
            )
        with col_f2:
            pilihan_pos = st.selectbox(
                "Filter Pos Ronda",
                ["Semua"] + sorted(df_jadwal["pos_ronda"].dropna().astype(str).unique().tolist()),
            )
        with col_f3:
            pilihan_shift = st.selectbox(
                "Filter Shift",
                ["Semua"] + sorted(df_jadwal["shift"].dropna().astype(str).unique().tolist()),
            )

        df_tampil = df_jadwal.copy()
        if pilihan_hari != "Semua":
            df_tampil = df_tampil[df_tampil["hari"].astype(str) == pilihan_hari]
        if pilihan_pos != "Semua":
            df_tampil = df_tampil[df_tampil["pos_ronda"].astype(str) == pilihan_pos]
        if pilihan_shift != "Semua":
            df_tampil = df_tampil[df_tampil["shift"].astype(str) == pilihan_shift]

        total_jadwal = len(df_tampil)
        total_aktif = 0
        for stt in df_tampil["status_jadwal"]:
            if str(stt) == "Aktif":
                total_aktif += 1

        k1, k2 = st.columns(2)
        k1.metric("Jumlah Jadwal Ditampilkan", total_jadwal)
        k2.metric("Jadwal Aktif", total_aktif)

        st.dataframe(df_tampil, use_container_width=True, hide_index=True)

# 2. Buat Jadwal Baru
elif menu == "Buat Jadwal Baru":
    if not is_admin:
        st.error("Masukkan password pengurus di sidebar untuk membuat jadwal baru.")
    else:
        st.subheader("Buat Jadwal Ronda Baru")

        tanggal = st.date_input("Tanggal Ronda", value=date.today())
        hari_otomatis = NAMA_HARI_INDO[tanggal.weekday()]
        st.text_input("Hari (otomatis)", value=hari_otomatis, disabled=True)

        shift = st.selectbox(
            "Shift Ronda",
            ["Shift 1 (22:00 - 01:00)", "Shift 2 (01:00 - 04:00)"],
        )
        pos_ronda = st.selectbox("Pos Ronda", ["Pos RT 01", "Pos RT 02", "Pos Utama"])
        nama_warga = st.text_input("Nama Warga")
        blok_rumah = st.text_input("Blok / No. Rumah")
        status_jadwal = st.selectbox("Status Jadwal", ["Aktif", "Tukar Jadwal", "Libur"])
        keterangan = st.text_input("Keterangan Jadwal (opsional)")

        if st.button("Simpan Jadwal"):
            if nama_warga.strip() == "" or blok_rumah.strip() == "":
                st.warning("Nama warga dan blok/nomor rumah wajib diisi.")
            else:
                id_baru = 1 if len(df_jadwal) == 0 else int(pd.to_numeric(df_jadwal["id"], errors="coerce").max() or 0) + 1
                baris_baru = {
                    "id": int(id_baru),
                    "tanggal": str(tanggal),
                    "hari": hari_otomatis,
                    "shift": shift,
                    "pos_ronda": pos_ronda,
                    "nama_warga": nama_warga.strip(),
                    "blok_rumah": blok_rumah.strip(),
                    "status_jadwal": status_jadwal,
                    "keterangan": keterangan.strip(),
                }
                df_jadwal = pd.concat([df_jadwal, pd.DataFrame([baris_baru])], ignore_index=True)
                simpan_jadwal(df_jadwal)
                st.success("Jadwal baru berhasil ditambahkan ke `jadwal_ronda.csv`!")

# 3. Ubah / Tukar / Hapus Jadwal (Digabung)
elif menu == "Ubah / Tukar / Hapus Jadwal":
    if not is_admin:
        st.error("Masukkan password pengurus di sidebar untuk mengubah atau menghapus jadwal.")
    else:
        st.subheader("Ubah / Tukar atau Hapus Jadwal Ronda")

        if len(df_jadwal) == 0:
            st.info("Belum ada jadwal di `jadwal_ronda.csv`.")
        else:
            daftar_label = [
                f"ID {r['id']} | {r['tanggal']} ({r['hari']}) - {r['nama_warga']} [{r['shift']}]"
                for _, r in df_jadwal.iterrows()
            ]
            label_dipilih = st.selectbox("Pilih Jadwal", daftar_label)
            id_dipilih = int(label_dipilih.split(" | ")[0].replace("ID ", ""))

            baris_lama = df_jadwal[df_jadwal["id"] == id_dipilih].iloc[0]

            st.markdown("#### Ubah / Tukar Jadwal")
            tanggal_baru = st.date_input(
                "Tanggal Baru",
                value=date.fromisoformat(str(baris_lama["tanggal"])),
            )
            hari_baru = NAMA_HARI_INDO[tanggal_baru.weekday()]
            shift_baru = st.selectbox(
                "Shift Baru",
                ["Shift 1 (22:00 - 01:00)", "Shift 2 (01:00 - 04:00)"],
                index=0 if "Shift 1" in str(baris_lama["shift"]) else 1,
            )
            pos_baru = st.selectbox(
                "Pos Ronda Baru",
                ["Pos RT 01", "Pos RT 02", "Pos Utama"],
                index=["Pos RT 01", "Pos RT 02", "Pos Utama"].index(baris_lama["pos_ronda"])
                if baris_lama["pos_ronda"] in ["Pos RT 01", "Pos RT 02", "Pos Utama"]
                else 0,
            )
            status_baru = st.selectbox(
                "Status Jadwal",
                ["Aktif", "Tukar Jadwal", "Libur"],
                index=["Aktif", "Tukar Jadwal", "Libur"].index(baris_lama["status_jadwal"])
                if baris_lama["status_jadwal"] in ["Aktif", "Tukar Jadwal", "Libur"]
                else 0,
            )
            ket_baru = st.text_input("Keterangan", value=str(baris_lama["keterangan"] or ""))

            if st.button("Simpan Perubahan Jadwal"):
                idx = df_jadwal.index[df_jadwal["id"] == id_dipilih][0]
                df_jadwal.loc[idx, "tanggal"] = str(tanggal_baru)
                df_jadwal.loc[idx, "hari"] = hari_baru
                df_jadwal.loc[idx, "shift"] = shift_baru
                df_jadwal.loc[idx, "pos_ronda"] = pos_baru
                df_jadwal.loc[idx, "status_jadwal"] = status_baru
                df_jadwal.loc[idx, "keterangan"] = ket_baru.strip()
                simpan_jadwal(df_jadwal)
                st.success(f"Jadwal ID {id_dipilih} berhasil diperbarui!")

            st.divider()
            st.markdown("#### Hapus Jadwal Terpilih")
            if st.button("Hapus Jadwal Ini"):
                df_jadwal = df_jadwal[df_jadwal["id"] != id_dipilih]
                simpan_jadwal(df_jadwal)
                st.success(f"Jadwal ID {id_dipilih} berhasil dihapus dari `jadwal_ronda.csv`.")

# 4. Absensi Ronda
elif menu == "Absensi Ronda":
    st.subheader("Absensi Kehadiran Ronda Warga")

    total_hadir = sum(1 for stt in df_absensi["status_hadir"] if str(stt) == "Hadir") if len(df_absensi) > 0 else 0
    total_tidak_hadir = (
        sum(1 for stt in df_absensi["status_hadir"] if str(stt) != "Hadir") if len(df_absensi) > 0 else 0
    )

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Catatan Absensi", len(df_absensi))
    k2.metric("Hadir", total_hadir)
    k3.metric("Izin / Sakit / Alpa / Digantikan", total_tidak_hadir)

    st.divider()
    st.markdown("#### Catat Absensi Ronda")

    if not is_admin:
        st.info("Masukkan password pengurus di sidebar untuk mencatat absensi ronda.")
    elif len(df_jadwal) == 0:
        st.warning("Belum ada jadwal ronda di `jadwal_ronda.csv`. Tambahkan jadwal terlebih dahulu.")
    else:
        daftar_label_absen = [
            f"ID {r['id']} | {r['tanggal']} ({r['hari']}) - {r['nama_warga']} [{r['shift']}]"
            for _, r in df_jadwal.iterrows()
        ]
        label_absen = st.selectbox("Pilih Jadwal Warga", daftar_label_absen)
        id_jadwal_absen = int(label_absen.split(" | ")[0].replace("ID ", ""))
        row_jadwal = df_jadwal[df_jadwal["id"] == id_jadwal_absen].iloc[0]

        col_a1, col_a2 = st.columns(2)
        with col_a1:
            status_hadir = st.selectbox(
                "Status Kehadiran",
                ["Hadir", "Izin", "Sakit", "Tanpa Keterangan (Alpa)", "Digantikan"],
            )
        with col_a2:
            ket_absen = st.text_input(
                "Keterangan Absensi (opsional)",
                placeholder="Contoh: Hadir tepat waktu / diganti Pak Budi",
            )

        if st.button("Simpan Absensi"):
            id_absen_baru = 1 if len(df_absensi) == 0 else int(pd.to_numeric(df_absensi["id"], errors="coerce").max() or 0) + 1
            jam_sekarang = datetime.now().strftime("%H:%M:%S")
            baris_absen = {
                "id": int(id_absen_baru),
                "id_jadwal": id_jadwal_absen,
                "tanggal": str(row_jadwal["tanggal"]),
                "shift": row_jadwal["shift"],
                "pos_ronda": row_jadwal["pos_ronda"],
                "nama_warga": row_jadwal["nama_warga"],
                "blok_rumah": row_jadwal["blok_rumah"],
                "status_hadir": status_hadir,
                "jam_catat": jam_sekarang,
                "keterangan": ket_absen.strip(),
            }
            df_absensi = pd.concat([df_absensi, pd.DataFrame([baris_absen])], ignore_index=True)
            simpan_absensi(df_absensi)
            st.success(f"Absensi untuk {row_jadwal['nama_warga']} ({status_hadir}) berhasil dicatat ke `absensi_ronda.csv`!")

    st.divider()
    st.markdown("#### Riwayat Absensi Ronda")
    if len(df_absensi) > 0:
        st.dataframe(df_absensi, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada data absensi tercatat di `absensi_ronda.csv`.")

# 5. Pembayaran Iuran
elif menu == "Pembayaran Iuran":
    st.subheader("Pembayaran Iuran Ronda Warga")

    if len(df_iuran) > 0:
        total_transaksi = len(df_iuran)
        total_nominal = 0
        for nom in df_iuran["jumlah_iuran"]:
            total_nominal += int(pd.to_numeric(nom, errors="coerce") or 0)

        k1, k2 = st.columns(2)
        k1.metric("Jumlah Catatan Iuran", total_transaksi)
        k2.metric("Total Iuran Tercatat (Rp)", f"{total_nominal:,}".replace(",", "."))

        st.dataframe(df_iuran, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada catatan pembayaran iuran di `iuran_ronda.csv`.")

    st.divider()
    st.markdown("#### Catat Pembayaran Iuran Baru")

    if not is_admin:
        st.warning("Masukkan password pengurus di sidebar untuk mencatat pembayaran iuran.")
    else:
        tanggal_bayar = st.date_input("Tanggal Bayar", value=date.today())
        periode = st.text_input("Periode Iuran", placeholder="Contoh: Desember 2026")
        nama_warga_iuran = st.text_input("Nama Warga (Iuran)")
        blok_rumah_iuran = st.text_input("Blok / No. Rumah (Iuran)")
        jumlah_iuran = st.number_input("Jumlah Iuran (Rp)", min_value=0, step=5000, value=25000)
        status_bayar = st.selectbox("Status Pembayaran", ["Lunas", "Cicilan / Sebagian", "Belum Lunas"])
        ket_iuran = st.text_input("Keterangan Iuran (opsional)")

        if st.button("Simpan Pembayaran Iuran"):
            if periode.strip() == "" or nama_warga_iuran.strip() == "" or blok_rumah_iuran.strip() == "":
                st.warning("Periode, nama warga, dan blok/nomor rumah wajib diisi.")
            else:
                id_iuran_baru = 1 if len(df_iuran) == 0 else int(pd.to_numeric(df_iuran["id"], errors="coerce").max() or 0) + 1
                baris_iuran = {
                    "id": int(id_iuran_baru),
                    "tanggal_bayar": str(tanggal_bayar),
                    "periode": periode.strip(),
                    "nama_warga": nama_warga_iuran.strip(),
                    "blok_rumah": blok_rumah_iuran.strip(),
                    "jumlah_iuran": int(jumlah_iuran),
                    "status_bayar": status_bayar,
                    "keterangan": ket_iuran.strip(),
                }
                df_iuran = pd.concat([df_iuran, pd.DataFrame([baris_iuran])], ignore_index=True)
                simpan_iuran(df_iuran)
                st.success("Pembayaran iuran berhasil disimpan ke `iuran_ronda.csv`!")
