"""
hitung_rata_pemeran.py  (Syahdan, Tahap 2)

Menghitung rata-rata jumlah pemeran yang tercantum di infobox, sebagai dasar batas pemeran.
Dihitung dari data MENTAH, karena yang ingin diketahui adalah berapa pemeran yang biasanya
ditulis di infobox sebelum dibatasi.

Hanya film yang mencantumkan minimal satu pemeran yang dihitung.
Hasil 6 Desember 2026: 1.055 film, rata-rata 6,22 -> dibulatkan menjadi 6.

Cara menjalankan:  python hitung_rata_pemeran.py
"""
import os
import re

import pandas as pd

import ambil_data as ad

# sisa templat yang masih terbaca sebagai nama pemeran
BUKAN_NAMA = re.compile(r"plain ?list|startplainlist|endplainlist|producer|name=|^lahir |<small>", re.IGNORECASE)


def jumlah_pemeran_per_film():
    """Banyaknya pemeran yang tercantum di infobox untuk setiap film."""
    tabel = []
    for tahun in range(ad.TAHUN_AWAL, ad.TAHUN_AKHIR + 1):
        tabel.append(pd.read_csv(os.path.join(ad.MENTAH, f"film_orang_{tahun}.csv")))
    data = pd.concat(tabel, ignore_index=True)

    pemeran = data[(data["peran"] == "pemeran") & ~data["nama"].astype(str).str.contains(BUKAN_NAMA)]
    # satu film bisa masuk dua kategori tahun; hitung dari tahun pertamanya saja
    tahun_pertama = pemeran.groupby("film")["tahun"].transform("min")
    pemeran = pemeran[pemeran["tahun"] == tahun_pertama]
    return pemeran.groupby("film").size()


def main():
    jumlah = jumlah_pemeran_per_film()
    rata = jumlah.mean()
    print(f"Film dengan daftar pemeran : {len(jumlah)}")
    print(f"Rata-rata pemeran per film : {rata:.2f}")
    print(f"Batas pemeran (dibulatkan) : {round(rata)}")


if __name__ == "__main__":
    main()
