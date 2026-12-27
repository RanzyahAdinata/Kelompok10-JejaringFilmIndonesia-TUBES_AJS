"""
cari_alias.py  (Syahdan, Tahap 3: validasi alias manual)

Mencari CALON orang yang tercatat dengan dua id, sebagai dasar ALIAS_MANUAL di bersihkan.py.
Kode hanya menunjukkan calon. Keputusan apakah orangnya sama dibuat manusia dengan melihat
halaman Wikipedia, peran, judul film, dan studio yang ikut ditampilkan.

Dua aturan pencarian:
  1. nama sama  : nama sama persis, tetapi tertaut ke lebih dari satu halaman Wikipedia.
  2. ejaan mirip: kata pertama dan terakhir sama, tetapi tulisannya berbeda.
                  Contoh: "Ody Harahap" dan "Ody C. Harahap".

Kolom status:
  alias manual: sudah digabung lewat ALIAS_MANUAL
  otomatis    : sudah digabung otomatis oleh bersihkan.py
  belum       : belum digabung, perlu diputuskan

Skrip ini tidak mengubah dataset. Keluaran: hasil/bersih/calon_alias.csv
Cara menjalankan:  python cari_alias.py   (setelah bersihkan.py)
"""
import os
import re
import json

import pandas as pd

import ambil_data as ad
import bersihkan as bs

FILE_KELUARAN = os.path.join(ad.BERSIH, "calon_alias.csv")


def kata_awal_akhir(id_orang):
    """'nama:ody_c._harahap' -> 'ody harahap'. Kosong bila namanya hanya satu kata."""
    nama = bs.POLA_KETERANGAN.sub("", id_orang[5:].replace("_", " ")).lower()
    kata = re.sub(r"[^a-z0-9 ]", " ", nama).split()
    return f"{kata[0]} {kata[-1]}" if len(kata) > 1 else ""


def cari_calon(daftar_id):
    """Daftar (aturan, kelompok id) yang perlu dicek manusia."""
    nama_sama, ejaan_mirip = {}, {}
    for i in daftar_id:
        nama_sama.setdefault(bs.kunci_nama(i[5:]), []).append(i)
        if kata_awal_akhir(i):
            ejaan_mirip.setdefault(kata_awal_akhir(i), []).append(i)

    calon = []
    for kelompok in nama_sama.values():
        if sum(i.startswith("wiki:") for i in kelompok) > 1:
            calon.append(("nama sama", kelompok))
    for kelompok in ejaan_mirip.values():
        if len({bs.kunci_nama(i[5:]) for i in kelompok}) > 1:
            calon.append(("ejaan mirip", kelompok))
    return calon


def status_id(i, peta):
    """Apakah id ini sudah digabung, dan lewat cara apa."""
    if i in bs.ALIAS_MANUAL or i in bs.ALIAS_MANUAL.values():
        return "alias manual"
    if i in peta or i in peta.values():
        return "otomatis"
    return "belum"


def main():
    data = pd.read_csv(bs.FILE_MASUKAN, keep_default_na=False)
    data = bs.buang_bukan_orang(data, {})
    with open(bs.FILE_LOG, encoding="utf-8") as f:
        peta = json.load(f)["peta_penyatuan"]

    baris = []
    for nomor, (aturan, kelompok) in enumerate(cari_calon(data["id"].unique()), start=1):
        for i in kelompok:
            milik = data[data["id"] == i]
            baris.append({
                "kelompok": nomor, "aturan": aturan, "id": i,
                "status": status_id(i, peta),
                "peran": "; ".join(sorted(set(milik["peran"]))),
                "film": "; ".join(f"{f} ({t})" for f, t in zip(milik["film"], milik["tahun"])),
                "studio": "; ".join(sorted(set(milik["studio"]) - {""})),
            })
    tabel = pd.DataFrame(baris)
    tabel.to_csv(FILE_KELUARAN, index=False)
    print(tabel[["kelompok", "aturan", "id", "status", "peran"]].to_string(index=False))
    print("Alias yang tidak ada di data:", [a for a in bs.ALIAS_MANUAL if a not in set(data["id"])])


if __name__ == "__main__":
    main()
