"""
cek_angka_datasheet.py  (Syahdan, Tahap 3: dataset dan datasheet final)

Menghitung ulang angka rinci yang tertulis di datasheet langsung dari berkas dataset,
lalu membandingkannya. Skrip ini hanya membaca data, tidak mengubah apa pun.

Cara menjalankan:  python cek_angka_datasheet.py
"""
import os

import pandas as pd

import ambil_data as ad

FOLDER_REPO = os.path.dirname(ad.FOLDER)


def persen(kondisi):
    """Persentase baris yang memenuhi syarat, satu angka di belakang koma."""
    return round(100 * float(kondisi.mean()), 1)


def main():
    simpul = pd.read_csv(os.path.join(FOLDER_REPO, "nodes.csv"), keep_default_na=False)
    sisi = pd.read_csv(os.path.join(FOLDER_REPO, "edges.csv"), keep_default_na=False)
    film_orang = pd.read_csv(os.path.join(ad.BERSIH, "film_orang.csv"), keep_default_na=False)
    judul = pd.read_csv(os.path.join(ad.MENTAH, "judul_per_tahun.csv"), keep_default_na=False)
    peran = simpul["peran"].value_counts()

    # (keterangan, angka yang tertulis di datasheet, angka hasil hitung)
    daftar = [
        ("Jumlah simpul", 2134, len(simpul)),
        ("Jumlah sisi", 13554, len(sisi)),
        ("Film ber-infobox", 1102, film_orang["film"].nunique()),
        ("Entri judul di kategori", 1270, len(judul)),
        ("Judul unik di kategori", 1263, judul["judul"].nunique()),
        ("Simpul punya halaman Wikipedia (%)", 73.5, persen(simpul["id"].str.startswith("wiki:"))),
        ("Peran pemeran", 1706, peran["pemeran"]),
        ("Peran sutradara", 375, peran["sutradara"]),
        ("Peran keduanya", 53, peran["keduanya"]),
        ("Film terbanyak satu orang", 35, simpul["jumlah_film"].max()),
        ("Orang dengan satu film (%)", 58.8, persen(simpul["jumlah_film"] == 1)),
        ("Orang dengan 10 film atau lebih", 126, (simpul["jumlah_film"] >= 10).sum()),
        ("Orang tanpa studio utama", 131, (simpul["studio_utama"] == "").sum()),
        ("Sisi berbobot 1 (%)", 93.7, persen(sisi["weight"] == 1)),
        ("Bobot sisi terbesar", 12, sisi["weight"].max()),
    ]
    tabel = pd.DataFrame(daftar, columns=["keterangan", "datasheet", "hasil_hitung"])
    tabel["cocok"] = ["ya" if a == b else "TIDAK" for _, a, b in daftar]
    print(tabel.to_string(index=False))

    terkuat = sisi.loc[sisi["weight"].idxmax()]
    print(f"\nPasangan dengan bobot terbesar: {terkuat['source']} - {terkuat['target']}")
    print(f"Tidak cocok: {(tabel['cocok'] == 'TIDAK').sum()} dari {len(tabel)}")


if __name__ == "__main__":
    main()
