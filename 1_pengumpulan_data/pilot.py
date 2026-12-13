"""
pilot.py  (Syahdan, Tahap 1: bukti kelayakan)

Mengambil sampel kecil langsung dari API untuk membuktikan bahwa:
  1. sumber data bisa diakses,
  2. hasilnya minimal 50 simpul (syarat deskripsi tugas),
  3. ukuran dataset akhir bisa diperkirakan.

Sampel: 10 film ber-infobox per tahun, 2021-2025, dipilih acak dengan seed 42 agar bisa diulang.

Catatan: pilot mengambil data baru dari Wikipedia, jadi angkanya bisa sedikit berbeda
dari pilot 15 November 2026 di proposal (228 simpul, 523 sisi) karena Wikipedia terus diedit.

Keluaran: hasil/pilot/pilot_nodes.csv, pilot_edges.csv,
          potongan_50_simpul.csv, ringkasan_pilot.json
Cara menjalankan:  python pilot.py   (butuh internet, sekitar 5 menit)
"""
import os
import json
import random
from itertools import combinations

import pandas as pd

import ambil_data as ad

TAHUN_PILOT = range(2021, 2026)
FILM_PER_TAHUN = 10
SEED = 42
FOLDER_PILOT = os.path.join(ad.FOLDER, "hasil", "pilot")


def ambil_sampel(judul_per_tahun):
    """Ambil FILM_PER_TAHUN film ber-infobox secara acak dari setiap tahun pilot."""
    random.seed(SEED)
    baris, dicek, tanpa_infobox = [], 0, 0
    for tahun in TAHUN_PILOT:
        judul = list(judul_per_tahun[tahun])
        random.shuffle(judul)
        dapat = 0
        for j in judul:
            if dapat == FILM_PER_TAHUN:
                break
            dicek += 1
            hasil = ad.baca_film(j)
            if hasil is None:
                tanpa_infobox += 1
                continue
            dapat += 1
            sutradara, pemeran, studio = hasil
            for peran, orang in [("sutradara", sutradara), ("pemeran", pemeran)]:
                for urutan, (nama, ada_tautan) in enumerate(orang, start=1):
                    baris.append([j, tahun, nama, ada_tautan, peran, urutan, studio])
        print(f"{tahun}: {dapat} film")
    data = pd.DataFrame(baris, columns=["film", "tahun", "nama", "ada_link", "peran", "urutan", "studio"])
    return data, dicek, tanpa_infobox


def bersihkan_sampel(data):
    """Cara yang sama dengan langkah C di ambil_data.py: redirect, id, filter usia, hapus ganda."""
    judul_tautan = data.loc[data["ada_link"], "nama"].unique()
    peta = ad.samakan_redirect(judul_tautan)
    data["judul_wiki"] = [peta.get(n, n) if t else "" for n, t in zip(data["nama"], data["ada_link"])]
    data["id"] = [ad.buat_id(n, w, t) for n, w, t in zip(data["nama"], data["judul_wiki"], data["ada_link"])]

    lahir = data["judul_wiki"].map(ad.ambil_tahun_lahir(data.loc[data["ada_link"], "judul_wiki"].unique()))
    di_bawah_umur = (data["tahun"] - lahir) < ad.BATAS_UMUR
    log = {
        "nama_disamakan_redirect": sum(1 for j in judul_tautan if peta.get(j, j) != j),
        "orang_dikeluarkan_di_bawah_umur": int(data.loc[di_bawah_umur, "id"].nunique()),
    }
    data = data[~di_bawah_umur].drop_duplicates(subset=["film", "id", "peran"])
    return data, log


def buat_simpul_sisi(data):
    simpul = []
    for id_orang, grup in data.groupby("id"):
        peran = set(grup["peran"])
        simpul.append({
            "id": id_orang,
            "label": grup["nama"].iloc[0],
            "peran": "keduanya" if len(peran) > 1 else peran.pop(),
            "jumlah_film": grup["film"].nunique(),
        })
    simpul = pd.DataFrame(simpul)

    sisi = {}
    for film, grup in data.groupby("film"):
        for u, v in combinations(sorted(set(grup["id"])), 2):
            sisi[(u, v)] = sisi.get((u, v), 0) + 1
    sisi = pd.DataFrame([[u, v, w] for (u, v), w in sisi.items()], columns=["source", "target", "weight"])
    return simpul, sisi


def main():
    os.makedirs(FOLDER_PILOT, exist_ok=True)

    # jumlah judul semua tahun dibutuhkan untuk memperkirakan ukuran dataset akhir
    judul_per_tahun = {t: ad.ambil_judul(t) for t in range(ad.TAHUN_AWAL, ad.TAHUN_AKHIR + 1)}
    total_judul = sum(len(j) for j in judul_per_tahun.values())

    data, dicek, tanpa_infobox = ambil_sampel(judul_per_tahun)
    data, log = bersihkan_sampel(data)
    simpul, sisi = buat_simpul_sisi(data)

    # perkiraan ukuran akhir dari sampel
    film_sampel = data["film"].nunique()
    rasio_infobox = film_sampel / dicek                       # berapa persen judul yang punya infobox
    perkiraan_film = round(total_judul * rasio_infobox)
    orang_per_film = len(simpul) / film_sampel                # orang baru per film pada sampel

    ringkasan = {
        "judul_dicek": dicek,
        "film_ber_infobox": film_sampel,
        "film_tanpa_infobox": tanpa_infobox,
        **log,
        "jumlah_simpul": len(simpul),
        "jumlah_sisi": len(sisi),
        "syarat_minimal_50_simpul": len(simpul) >= 50,
        "total_judul_2016_2025": total_judul,
        "perkiraan_film_ber_infobox_2016_2025": perkiraan_film,
        "perkiraan_simpul_maksimum": round(perkiraan_film * orang_per_film),
        "catatan_perkiraan": ("Simpul maksimum menganggap setiap film membawa orang baru. "
                              "Jumlah sebenarnya lebih kecil karena banyak orang bermain di beberapa film."),
    }

    simpul.to_csv(os.path.join(FOLDER_PILOT, "pilot_nodes.csv"), index=False)
    sisi.to_csv(os.path.join(FOLDER_PILOT, "pilot_edges.csv"), index=False)
    simpul.head(50).to_csv(os.path.join(FOLDER_PILOT, "potongan_50_simpul.csv"), index=False)
    with open(os.path.join(FOLDER_PILOT, "ringkasan_pilot.json"), "w", encoding="utf-8") as f:
        json.dump(ringkasan, f, indent=2, ensure_ascii=False)
    print(json.dumps(ringkasan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
