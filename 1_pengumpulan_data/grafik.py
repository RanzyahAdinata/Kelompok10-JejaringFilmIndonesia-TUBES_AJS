"""
grafik.py  (Syahdan, Tahap 1-2)

Membuat tiga gambar untuk proposal dan laporan progres. Semua angka dibaca dari hasil,
tidak ditulis manual, jadi gambar selalu cocok dengan data.

  1. alur_pengumpulan.png   : alur dari sumber data sampai dataset
  2. film_per_tahun.png     : jumlah judul per tahun, ber-infobox dan tanpa infobox
  3. jumlah_pemeran.png     : sebaran jumlah pemeran di infobox dan dasar batas 6 pemeran

Jalankan setelah bentuk_jaringan.py:  python grafik.py
Keluaran: hasil/gambar/
"""
import os
import json

import pandas as pd
import matplotlib.pyplot as plt

import ambil_data as ad
import bersihkan as bs
from hitung_rata_pemeran import jumlah_pemeran_per_film

FOLDER_GAMBAR = os.path.join(ad.FOLDER, "hasil", "gambar")
BIRU, ORANYE = "#257de0", "#f47230"
plt.rcParams["font.family"] = "Times New Roman"


def ribu(n):
    """1234 -> '1.234' (format angka Indonesia)."""
    return f"{n:,}".replace(",", ".")


def baca_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def gambar_alur():
    prapros = baca_json(os.path.join(ad.BERSIH, "prapemrosesan.json"))
    log = baca_json(bs.FILE_LOG)
    meta = baca_json(os.path.join(os.path.dirname(ad.FOLDER), "metadata.json"))
    total_judul = prapros["film_ber_infobox"] + prapros["film_tanpa_infobox"]   # 1.092 + 167 = 1.259

    kotak = [
        ("Sumber data (API resmi)", "MediaWiki API Wikipedia bahasa Indonesia\nWikidata API (tahun lahir)"),
        ("Pengumpulan - ambil_data.py",
         f"{ribu(total_judul)} judul film 2016-2025\n{ribu(prapros['film_ber_infobox'])} film ber-infobox"),
        ("Pembersihan dan etika - ambil_data.py",
         f"{prapros['judul_disamakan_redirect']} nama disamakan lewat redirect\n"
         f"{prapros['orang_dikeluarkan_di_bawah_umur']} orang di bawah 19 tahun dikeluarkan"),
        ("Penyatuan entitas - bersihkan.py",
         f"{log['id_nama_digabung_ke_wiki']} id nama: digabung ke wiki:\n"
         f"{len(log['alias_manual_diterapkan'])} alias manual, batas {bs.BATAS_PEMERAN} pemeran per film"),
        ("Pembentukan jaringan - bentuk_jaringan.py",
         f"nodes.csv ({ribu(meta['jumlah_simpul'])} simpul), edges.csv ({ribu(meta['jumlah_sisi'])} sisi)\n"
         "gabungan + 3 periode pandemi"),
    ]
    fig, ax = plt.subplots(figsize=(8, 9))
    ax.axis("off")
    tinggi = 1 / len(kotak)
    for i, (judul, isi) in enumerate(kotak):
        y = 1 - (i + 0.5) * tinggi                     # titik tengah kotak, dari atas ke bawah
        ax.text(0.5, y, f"{judul}\n{isi}", ha="center", va="center", fontsize=12,
                bbox=dict(boxstyle="round,pad=0.8", facecolor="#e8eef7", edgecolor=BIRU, linewidth=2))
        if i < len(kotak) - 1:                         # panah ke kotak berikutnya
            ax.annotate("", xy=(0.5, y - 0.55 * tinggi), xytext=(0.5, y - 0.38 * tinggi),
                        arrowprops=dict(arrowstyle="->", color="gray", linewidth=2))
    fig.savefig(os.path.join(FOLDER_GAMBAR, "alur_pengumpulan.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def gambar_film_per_tahun():
    judul = pd.read_csv(os.path.join(ad.MENTAH, "judul_per_tahun.csv"))
    ada, tanpa = [], []
    tahun_semua = list(range(ad.TAHUN_AWAL, ad.TAHUN_AKHIR + 1))
    for t in tahun_semua:
        jumlah_tanpa = len(pd.read_csv(os.path.join(ad.MENTAH, f"film_dilewati_{t}.csv")))
        tanpa.append(jumlah_tanpa)
        ada.append((judul["tahun"] == t).sum() - jumlah_tanpa)      # ber-infobox = semua judul - tanpa infobox

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(tahun_semua, ada, color=BIRU, label="Ber-infobox (dipakai)")
    ax.bar(tahun_semua, tanpa, bottom=ada, color=ORANYE, label="Tanpa infobox (tidak dipakai)")
    for t, a, b in zip(tahun_semua, ada, tanpa):
        ax.text(t, a + b + 2, str(a + b), ha="center", fontsize=11)
    ax.set_xticks(tahun_semua)
    ax.set_ylabel("Jumlah judul")
    ax.set_title("Jumlah judul film per tahun rilis (2016-2025)")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(os.path.join(FOLDER_GAMBAR, "film_per_tahun.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def gambar_jumlah_pemeran():
    jumlah = jumlah_pemeran_per_film()
    sebaran = jumlah.clip(upper=15).value_counts().sort_index()   # 15 ke atas digabung menjadi satu batang
    label = [str(k) if k < 15 else "≥15" for k in sebaran.index]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(label, sebaran.values, color=BIRU)
    for x, v in zip(label, sebaran.values):
        ax.text(x, v + 3, str(v), ha="center", fontsize=10)
    rata = jumlah.mean()
    ax.axvline(rata - 1, color="black", linestyle="--")          # batang pertama (1 pemeran) ada di posisi 0
    ax.text(rata - 0.8, sebaran.max(), f"rata-rata {rata:.2f}".replace(".", ",") + " -> batas 6 pemeran", fontsize=11)
    ax.set_xlabel("Jumlah pemeran yang tercantum di infobox")
    ax.set_ylabel("Jumlah film")
    ax.set_title(f"Sebaran jumlah pemeran pada infobox film 2016-2025 ({ribu(len(jumlah))} film)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(os.path.join(FOLDER_GAMBAR, "jumlah_pemeran.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(FOLDER_GAMBAR, exist_ok=True)
    gambar_alur()
    gambar_film_per_tahun()
    gambar_jumlah_pemeran()
    print("Gambar disimpan di", FOLDER_GAMBAR)


if __name__ == "__main__":
    main()
