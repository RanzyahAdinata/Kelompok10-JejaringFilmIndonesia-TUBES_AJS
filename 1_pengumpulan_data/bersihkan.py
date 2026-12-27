"""
bersihkan.py  (Syahdan, Tahap 2)

Membersihkan data hasil ambil_data.py sebelum dibentuk menjadi jaringan.

Langkah:
  1. Buang "nama" yang bukan orang (sisa templat infobox, potongan kolom lain).
  2. Rapikan nama yang kurungnya terpotong dan pecah "A dan B" menjadi dua orang.
  3. Penyatuan entitas: satu orang di dunia nyata = satu id.
       - otomatis: id 'nama:' digabung ke id 'wiki:' yang namanya sama
       - alias manual: kasus yang tidak bisa digabung otomatis, dicari dengan cari_alias.py
  4. Cek ulang usia orang yang baru digabung ke id 'wiki:'.
  5. Batas pemeran: semua sutradara + 6 pemeran teratas per film.

Masukan : hasil/bersih/film_orang.csv
Keluaran: hasil/bersih/film_orang_siap.csv
          hasil/bersih/log_penyatuan_entitas.json

Cara menjalankan:  python bersihkan.py
"""
import os
import re
import json

import pandas as pd

import ambil_data as ad

BATAS_PEMERAN = 6   # rata-rata pemeran di infobox (6,22) dibulatkan, lihat hitung_rata_pemeran.py

FILE_MASUKAN = os.path.join(ad.BERSIH, "film_orang.csv")
FILE_KELUARAN = os.path.join(ad.BERSIH, "film_orang_siap.csv")
FILE_LOG = os.path.join(ad.BERSIH, "log_penyatuan_entitas.json")
CACHE_UMUR = os.path.join(ad.BERSIH, "cek_umur_penyatuan.json")   # tahun lahir; hanya disimpan lokal (.gitignore)

# "Nama" yang sebenarnya sisa templat atau kebocoran kolom lain
POLA_BUKAN_ORANG = re.compile(
    r"^(plain ?list|start ?plain ?list|end ?plain ?list|flat ?list|h ?list|ubl|unbulleted ?list|bulleted ?list|"
    r"br|nowrap|small|tba|tbd|n/?a|-+|lihat .*|dan|dll\.?)$"
    r"|=|<small>|^name\s*=|^lahir \d{4}\)?$",
    re.IGNORECASE)
POLA_KURUNG_TERPOTONG = re.compile(r"\s*\([^)]*$")      # "Teuku Ryan (pemeran"  -> "Teuku Ryan"
POLA_KETERANGAN = re.compile(r"\s*\([^)]*\)\s*$")       # "Polo (pelawak)"       -> "Polo"

# Alias manual: dua id yang ternyata orang yang sama. Calonnya dicari dengan cari_alias.py,
# lalu diputuskan manusia dari halaman Wikipedia, peran, judul film, studio, dan rekan main.
ALIAS_MANUAL = {
    # tautan ke halaman yang bukan halaman orangnya (disambiguasi, tokoh fiksi, atau belum ada)
    "wiki:dominique_sanda": "wiki:dominique_sanda_(pemeran,_lahir_1976)",
    "wiki:mario_lawalata": "wiki:mario_lawalata_(pemeran)",
    "wiki:nunung": "wiki:nunung_(pelawak)",
    "wiki:tarzan": "wiki:tarzan_(pelawak)",                                # "Tarzan" = tokoh fiksi
    "wiki:joe_p._project": "wiki:joe_p_project",
    "wiki:abu_(aktor)": "wiki:abu_(artis_makassar)",                       # Abu dan Tumming selalu main bersama
    "wiki:tumming": "wiki:tumming_(artis_makassar)",
    # ditulis tanpa tautan, padahal orangnya sama dengan yang bertautan
    "nama:abu": "wiki:abu_(artis_makassar)",
    "nama:tumming": "wiki:tumming_(artis_makassar)",
    "nama:ody_c._harahap": "wiki:ody_harahap",                             # Ody Chandra Harahap
    "nama:fergie_giovanna_brittany": "wiki:fergie_brittany",
    "nama:macho_hungan": "wiki:macho_virgonta_hungan",
    # nama tengah disingkat
    "nama:iip_s._hanan": "nama:iip_sariful_hanan",                         # sama-sama sutradara MNC Pictures
    "nama:arwin_t._wardhana": "nama:arwin_tri_wardhana",
    "nama:surya_r._kusumah": "nama:surya_rangga_kusumah",
}


def kunci_nama(teks):
    """Kunci pencocokan: tanpa keterangan dalam kurung, huruf kecil, hanya huruf dan angka."""
    teks = POLA_KETERANGAN.sub("", str(teks).replace("_", " "))
    return re.sub(r"[^a-z0-9]", "", teks.lower())


def id_nama(nama):
    return "nama:" + re.sub(r"\s+", "_", nama.strip().lower())


# ---------------------------------------------------------------- langkah 1-2
def buang_bukan_orang(data, log):
    bukan = data["nama"].map(lambda n: bool(POLA_BUKAN_ORANG.search(n)))
    log["baris_bukan_orang_dibuang"] = int(bukan.sum())
    log["nilai_bukan_orang"] = sorted(data.loc[bukan, "nama"].unique().tolist())
    data = data[~bukan].copy()

    # nama tanpa tautan yang kurungnya terpotong
    terpotong = data["id"].str.startswith("nama:") & data["nama"].str.contains(POLA_KURUNG_TERPOTONG)
    log["nama_kurung_terpotong_dirapikan"] = sorted(data.loc[terpotong, "nama"].unique().tolist())
    data.loc[terpotong, "nama"] = data.loc[terpotong, "nama"].str.replace(POLA_KURUNG_TERPOTONG, "", regex=True)
    data.loc[terpotong, "id"] = data.loc[terpotong, "nama"].map(id_nama)

    # "A dan B" pada nama tanpa tautan dipecah menjadi dua baris
    ganda = data["id"].str.startswith("nama:") & data["nama"].str.contains(r"\s+dan\s+")
    log["nama_ganda_dipecah"] = sorted(data.loc[ganda, "nama"].unique().tolist())
    baris_baru = []
    for _, baris in data[ganda].iterrows():
        for bagian in re.split(r"\s+dan\s+", baris["nama"]):
            baris_baru.append({**baris.to_dict(), "nama": bagian.strip(), "id": id_nama(bagian)})
    return pd.concat([data[~ganda], pd.DataFrame(baris_baru, columns=data.columns)], ignore_index=True)


# ---------------------------------------------------------------- langkah 3
def satukan_entitas(data, log):
    """Satu orang bisa punya id 'wiki:' (di film yang menautkan namanya) dan 'nama:' (di film lain).
    Id 'nama:' digabung ke id 'wiki:' bila kunci namanya cocok dengan TEPAT SATU id 'wiki:'.
    Bila cocok dengan lebih dari satu, tidak digabung (ambigu) dan diselesaikan lewat alias manual."""
    unik = data.drop_duplicates("id")[["id", "nama"]]

    # kunci nama -> himpunan id 'wiki:'
    wiki = unik[unik["id"].str.startswith("wiki:")]
    kunci_ke_wiki = {}
    for i, n in zip(wiki["id"], wiki["nama"]):
        for k in {kunci_nama(i[5:]), kunci_nama(n)}:
            kunci_ke_wiki.setdefault(k, set()).add(i)

    peta, ambigu, kunci_ke_nama = {}, [], {}
    hitung = data["id"].value_counts()
    id_teks = unik[unik["id"].str.startswith("nama:")]["id"]
    for i in sorted(id_teks, key=lambda x: (-hitung[x], x)):       # id tersering diproses dulu
        k = kunci_nama(i[5:])
        cocok = kunci_ke_wiki.get(k, set())
        if len(cocok) == 1:
            peta[i] = next(iter(cocok))              # gabung ke id 'wiki:'
        elif len(cocok) > 1:
            ambigu.append(i)                         # lebih dari satu kandidat, jangan ditebak
        elif k in kunci_ke_nama:
            peta[i] = kunci_ke_nama[k]               # varian tulisan dari id 'nama:' lain
        else:
            kunci_ke_nama[k] = i

    log["id_nama_digabung_ke_wiki"] = sum(1 for v in peta.values() if v.startswith("wiki:"))
    log["id_nama_digabung_ke_varian_nama"] = sum(1 for v in peta.values() if v.startswith("nama:"))

    semua_id = set(unik["id"])
    for asal, tujuan in ALIAS_MANUAL.items():
        if asal in semua_id:
            peta[asal] = tujuan
    log["alias_manual_diterapkan"] = sorted(a for a in ALIAS_MANUAL if a in semua_id)
    log["id_nama_ambigu_tidak_digabung"] = [a for a in ambigu if a not in ALIAS_MANUAL]
    log["peta_penyatuan"] = dict(sorted(peta.items()))

    data = data.copy()
    data["id_asal"] = data["id"]
    data["id"] = data["id"].map(lambda x: peta.get(x, x))
    return data


# ---------------------------------------------------------------- langkah 4
def ambil_lahir(data, daftar_id):
    """Tahun lahir (Wikidata) untuk setiap id 'wiki:', lewat judul halaman yang ditautkan di infobox."""
    judul = {}
    for i in daftar_id:
        nama = data.loc[data["id_asal"] == i, "nama"]
        judul[i] = nama.iloc[0] if len(nama) else i[5:].replace("_", " ")
    halaman = ad.samakan_redirect(judul.values())
    lahir = ad.ambil_tahun_lahir(set(halaman.values()))
    return {i: lahir.get(halaman[j]) for i, j in judul.items()}


def cek_umur_setelah_penyatuan(data, log):
    """Baris 'nama:' yang kini menjadi 'wiki:' belum pernah dicek usianya di ambil_data.py."""
    perlu = data[(data["id_asal"] != data["id"]) & data["id"].str.startswith("wiki:")]
    log["baris_digabung_perlu_cek_umur"] = int(len(perlu))
    if perlu.empty:
        return data
    cache = {}
    if os.path.exists(CACHE_UMUR):
        with open(CACHE_UMUR, encoding="utf-8") as f:
            cache = json.load(f)
    belum = sorted(set(perlu["id"]) - set(cache))
    if belum:
        cache.update(ambil_lahir(data, belum))
        with open(CACHE_UMUR, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=1, ensure_ascii=False)
    tahun_lahir = data["id"].map(cache)
    anak = (data["id_asal"] != data["id"]) & tahun_lahir.notna() & ((data["tahun"] - tahun_lahir) < ad.BATAS_UMUR)
    log["baris_dibuang_di_bawah_umur_setelah_penyatuan"] = int(anak.sum())
    log["orang_dibuang_di_bawah_umur_setelah_penyatuan"] = int(data.loc[anak, "id"].nunique())
    return data[~anak]


# ---------------------------------------------------------------- langkah 5
def batasi_pemeran(data, log):
    """Sutradara selalu diambil; pemeran hanya urutan 1 sampai BATAS_PEMERAN di infobox."""
    dipakai = (data["peran"] == "sutradara") | (data["urutan"] <= BATAS_PEMERAN)
    log["batas_pemeran"] = BATAS_PEMERAN
    log["baris_pemeran_di_luar_batas"] = int((~dipakai).sum())
    return data[dipakai]


def main():
    log = {}
    data = pd.read_csv(FILE_MASUKAN)
    data["studio"] = data["studio"].fillna("").astype(str).str.strip()
    data["nama"] = data["nama"].astype(str).str.strip()
    data["tahun"] = data["tahun"].astype(int)
    log["baris_masukan"] = int(len(data))
    log["orang_unik_masukan"] = int(data["id"].nunique())

    data = buang_bukan_orang(data, log)
    data = satukan_entitas(data, log)
    data = cek_umur_setelah_penyatuan(data, log)
    # satu baris per (film, orang, peran); seseorang bisa sutradara sekaligus pemeran di film yang sama
    data = data.drop_duplicates(subset=["film", "id", "peran"]).drop(columns="id_asal").reset_index(drop=True)
    log["baris_akhir"] = int(len(data))
    log["orang_unik_akhir"] = int(data["id"].nunique())

    data = data[(data["tahun"] >= ad.TAHUN_AWAL) & (data["tahun"] <= ad.TAHUN_AKHIR)]
    data = batasi_pemeran(data, log)

    data.to_csv(FILE_KELUARAN, index=False)
    with open(FILE_LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)

    print(f"Bukan orang dibuang        : {log['baris_bukan_orang_dibuang']} baris")
    print(f"Digabung ke id wiki        : {log['id_nama_digabung_ke_wiki']} id")
    print(f"Alias manual diterapkan    : {len(log['alias_manual_diterapkan'])}")
    print(f"Pemeran di luar batas {BATAS_PEMERAN}    : {log['baris_pemeran_di_luar_batas']} baris")
    print(f"Hasil: {len(data)} baris, {data['id'].nunique()} orang, {data['film'].nunique()} film")


if __name__ == "__main__":
    main()
