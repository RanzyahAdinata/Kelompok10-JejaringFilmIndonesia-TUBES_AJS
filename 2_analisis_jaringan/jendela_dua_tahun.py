"""Pemeriksaan tambahan Rumusan Masalah 4: apakah perbedaan antarperiode hanya akibat panjang periode?

Periode selama pandemi hanya 2 tahun, sedangkan dua periode lain 4 tahun. Skrip ini membentuk jaringan
dari lima jendela yang sama panjang (2 tahun) lalu membandingkan ukuran yang sama dengan bagian E.
modularity_acak = modularity rata-rata 5 graf acak film-orang dengan susunan film yang sama.

Keluaran: hasil/jendela_dua_tahun.csv
"""
import os

import pandas as pd

import komunitas  # noqa: F401  (menambahkan folder karakterisasi.py ke sys.path)
import struktur
from karakterisasi import deteksi_louvain

JENDELA = [(2016, 2017), (2018, 2019), (2020, 2021), (2022, 2023), (2024, 2025)]


def tabel_jendela(simpan=True):
    semua = pd.read_csv(struktur.FILE_FILM_ORANG, keep_default_na=False)
    baris = []
    for awal, akhir in JENDELA:
        data = semua[semua["tahun"].between(awal, akhir)]
        G = struktur.proyeksi(data)
        ukur = struktur._ukur(G)
        acak = [deteksi_louvain(struktur.acak_film_orang(struktur.SEED + i, data))[1] for i in range(5)]
        baris.append({"jendela": f"{awal}-{akhir}", "film": data["film"].nunique(), "orang": len(G),
                      "persen_komponen_terbesar": ukur["persen_komponen_terbesar"],
                      "panjang_lintasan": ukur["panjang_lintasan"], "clustering": ukur["clustering"],
                      "modularity": deteksi_louvain(G)[1], "modularity_acak": sum(acak) / len(acak)})
    tabel = pd.DataFrame(baris).set_index("jendela")
    if simpan:
        tabel.to_csv(os.path.join(struktur.HASIL_DIR, "jendela_dua_tahun.csv"))
    return tabel


if __name__ == "__main__":
    print(tabel_jendela().round(3).to_string())
