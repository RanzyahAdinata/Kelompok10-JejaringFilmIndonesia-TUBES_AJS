"""
cek_infobox.py  (Syahdan, Tahap 3: validasi dataset)

Memeriksa ulang film yang datanya kosong, untuk memastikan ambil_data.py tidak salah melewatkan film:
  1. film TANPA INFOBOX film -> benar tidak punya, atau memakai infobox jenis lain?
  2. film TANPA PEMERAN      -> kolom pemerannya memang kosong?

Skrip ini tidak mengubah dataset. Keluaran: hasil/bersih/cek_infobox.csv
Cara menjalankan:  python cek_infobox.py   (butuh internet, sekitar 1 menit)
"""
import os
import re

import pandas as pd

import ambil_data as ad

FILE_KELUARAN = os.path.join(ad.BERSIH, "cek_infobox.csv")
# templat apa pun yang namanya memuat "infobox" atau "kotak info"
POLA_INFOBOX_LAIN = re.compile(r"\{\{\s*([^|{}\n]*(?:infobox|kotak info)[^|{}\n]*)", re.IGNORECASE)


def gabung_mentah(awalan):
    tahun = range(ad.TAHUN_AWAL, ad.TAHUN_AKHIR + 1)
    return pd.concat([pd.read_csv(os.path.join(ad.MENTAH, f"{awalan}_{t}.csv")) for t in tahun])


def main():
    orang = gabung_mentah("film_orang")
    tanpa_infobox = gabung_mentah("film_dilewati")["film"].unique()
    berpemeran = set(orang.loc[orang["peran"] == "pemeran", "film"])
    tanpa_pemeran = [f for f in orang["film"].unique() if f not in berpemeran]

    teks = ad.ambil_wikitext([*tanpa_infobox, *tanpa_pemeran])
    baris = []
    for film in tanpa_infobox:
        lain = POLA_INFOBOX_LAIN.search(teks[film])
        baris.append([film, "tanpa infobox film", f"memakai {lain.group(1).strip()}" if lain else "tidak punya infobox"])
    for film in tanpa_pemeran:
        isi = ad.ambil_kolom(ad.baca_infobox(teks[film]), ad.KOLOM_PEMERAN)
        baris.append([film, "tanpa pemeran", "kolom pemeran: " + (" ".join(isi.split())[:80] or "kosong")])

    tabel = pd.DataFrame(baris, columns=["film", "masalah", "hasil_cek"])
    tabel.to_csv(FILE_KELUARAN, index=False)
    print(tabel.groupby(["masalah", "hasil_cek"]).size().to_string())


if __name__ == "__main__":
    main()
