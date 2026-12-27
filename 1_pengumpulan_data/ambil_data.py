"""
ambil_data.py  (Syahdan, Tahap 1-2)

Mengambil data film Indonesia 2016-2025 dari Wikipedia bahasa Indonesia.

Langkah:
  A. Ambil daftar judul dari kategori "Film Indonesia tahun T".
  B. Baca infobox tiap film: sutradara, pemeran (beserta urutannya), dan studio.
  C. Samakan nama lewat redirect, keluarkan orang di bawah 19 tahun (Wikidata),
     lalu hapus baris ganda.

Bila hasil/bersih/film_orang.csv sudah ada, data itu dipakai ulang dan tidak ada yang diambil
dari internet. Untuk mengambil data baru, hapus berkas itu lalu jalankan ulang (sekitar 10 menit).

Keluaran:
  hasil/mentah/judul_per_tahun.csv
  hasil/mentah/film_orang_<tahun>.csv     (orang per film; nama orang di bawah umur disamarkan)
  hasil/mentah/film_dilewati_<tahun>.csv  (film tanpa infobox)
  hasil/bersih/film_orang.csv
  hasil/bersih/prapemrosesan.json         (ringkasan angka)

Cara menjalankan:  python ambil_data.py
"""
import os
import re
import json
import time
from datetime import date

import pandas as pd
import requests

# ---------------------------------------------------------------- pengaturan
URL_WIKIPEDIA = "https://id.wikipedia.org/w/api.php"
URL_WIKIDATA = "https://www.wikidata.org/w/api.php"
REPO = "https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS"
HEADERS = {"User-Agent": f"TubesAJS-Kelompok10/1.0 (tugas kuliah SNA; {REPO})"}
JEDA = 2.0            # detik antarpermintaan, supaya tidak membebani server

TAHUN_AWAL, TAHUN_AKHIR = 2016, 2025
# Orang di bawah 19 tahun saat film rilis dikeluarkan (perlindungan anak).
# Batasnya 19, bukan 18, karena Wikidata hanya memberi TAHUN lahir: orang dengan selisih
# tahun 18 bisa saja masih berumur 17 saat film rilis. Batas 19 memastikan tidak ada anak yang lolos.
BATAS_UMUR = 19
SAMARAN = "[di bawah umur]"    # pengganti nama mereka di data mentah

KOLOM_SUTRADARA = ["director", "sutradara"]
KOLOM_PEMERAN = ["starring", "pemeran"]
KOLOM_STUDIO = ["studio", "production_companies", "perusahaan_produksi"]

# Kata yang bukan nama orang (nama templat Wikipedia)
BUKAN_NAMA = {"ill", "interlanguage link", "nowrap", "small", "hlist", "flatlist", "flat list",
              "plainlist", "plain list", "start plainlist", "end plainlist", "endplainlist",
              "ubl", "unbulleted list", "bulleted list", "br", "tba", "tbd", "en", "id"}

# Awal infobox film. Wikipedia bahasa Indonesia memakai tiga nama templat untuk film.
POLA_INFOBOX = re.compile(r"\{\{\s*(infobox[ _](film|movie)|kotak info film)", re.IGNORECASE)
# Templat daftar dengan semua variasi tulisannya: {{Plainlist|, {{Plain list|, {{ubl| ...
POLA_TEMPLAT_DAFTAR = re.compile(
    r"\{\{\s*(start\s*plain\s*list|end\s*plain\s*list|plain\s*list|flat\s*list|h\s*list|"
    r"bulleted\s*list|unbulleted\s*list|ubl)\s*\|?", re.IGNORECASE)
# Tautan wiki: [[Judul]], [[Judul|Teks]], [[Judul#Bagian|Teks]]
POLA_TAUTAN = re.compile(r"\[\[([^\]|#]+)(#[^\]|]*)?(\|[^\]]*)?\]\]")

FOLDER = os.path.dirname(os.path.abspath(__file__))
MENTAH = os.path.join(FOLDER, "hasil", "mentah")
BERSIH = os.path.join(FOLDER, "hasil", "bersih")
FILE_HASIL = os.path.join(BERSIH, "film_orang.csv")


# ---------------------------------------------------------------- akses API
def minta_api(params, url=URL_WIKIPEDIA):
    """Kirim satu permintaan ke API. Bila kena batas akses (HTTP 429), tunggu lalu coba lagi.
    Bila tetap gagal, skrip berhenti dengan error supaya tidak ada data yang hilang tanpa diketahui."""
    for percobaan in range(1, 6):
        try:
            res = requests.get(url, params=params, headers=HEADERS, timeout=30)
        except requests.RequestException as e:
            print("  koneksi gagal:", e)
            time.sleep(5)
            continue
        if res.status_code == 429:
            tunggu = 30 * percobaan
            print(f"  kena batas akses (429), tunggu {tunggu} detik")
            time.sleep(tunggu)
            continue
        res.raise_for_status()
        time.sleep(JEDA)
        data = res.json()
        if "error" in data:
            raise RuntimeError(f"API error: {data['error']}")
        return data
    raise RuntimeError("API tidak bisa diakses setelah 5 percobaan")


# ---------------------------------------------------------------- langkah A
def ambil_judul(tahun):
    """Daftar judul film pada kategori 'Film Indonesia tahun <tahun>'.
    API memberi maksimal 500 judul per halaman; bila lebih, ambil halaman berikutnya (cmcontinue)."""
    params = {"action": "query", "list": "categorymembers",
              "cmtitle": f"Kategori:Film Indonesia tahun {tahun}",
              "cmnamespace": 0, "cmlimit": 500, "format": "json"}
    judul = []
    while True:
        hasil = minta_api(params)
        judul += [h["title"] for h in hasil["query"]["categorymembers"]]
        if "continue" not in hasil:
            break
        params["cmcontinue"] = hasil["continue"]["cmcontinue"]     # lanjut ke halaman berikutnya
    return [j for j in judul if not j.lower().startswith("daftar")]   # buang halaman "Daftar film ..."


# ---------------------------------------------------------------- langkah B
def ambil_wikitext(daftar_judul):
    """Peta judul -> teks sumber halaman film."""
    daftar_judul = list(daftar_judul)
    teks = {}
    for i in range(0, len(daftar_judul), 50):          # API menerima 50 judul sekaligus
        hasil = minta_api({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                           "titles": "|".join(daftar_judul[i:i + 50]), "format": "json", "formatversion": 2})
        for halaman in hasil["query"]["pages"]:
            if "revisions" in halaman:
                teks[halaman["title"]] = halaman["revisions"][0]["slots"]["main"]["content"]
    return teks


def baca_infobox(teks):
    """Ubah infobox film menjadi {nama_kolom: isi}. None bila halaman tidak punya infobox film.

    Kolom infobox dipisah tanda |, tetapi tanda | juga dipakai di dalam tautan [[A|B]] dan
    templat lain {{A|B}}. Karena itu kedalaman kurung dihitung: | hanya dianggap pemisah kolom
    bila kedalamannya 1, artinya berada langsung di dalam infobox."""
    awal = POLA_INFOBOX.search(teks)
    if awal is None:
        return None

    bagian, kedalaman = [""], 0
    for potongan in re.split(r"(\{\{|\}\}|\[\[|\]\]|\|)", teks[awal.start():]):
        if potongan in ("{{", "[["):
            kedalaman += 1
        elif potongan in ("}}", "]]"):
            kedalaman -= 1
            if kedalaman == 0:                         # kurung penutup infobox
                break
        if potongan == "|" and kedalaman == 1:
            bagian.append("")                          # mulai kolom baru
        else:
            bagian[-1] += potongan

    kolom = {}
    for b in bagian:
        nama, _, isi = b.partition("=")
        if isi.strip():
            kolom.setdefault(nama.strip().lower(), isi)
    return kolom


def ambil_kolom(kolom, daftar_nama):
    """Isi kolom pertama yang terisi, misalnya 'starring' atau 'pemeran'."""
    for nama in daftar_nama:
        if nama in kolom:
            return kolom[nama]
    return ""


def pecah_nama(isi):
    """Ubah isi kolom infobox menjadi daftar (nama, ada_tautan)."""
    isi = re.sub(r"<!--.*?-->", "", isi, flags=re.DOTALL)              # buang komentar
    isi = re.sub(r"<ref.*?(/>|</ref>)", "", isi, flags=re.DOTALL)      # buang catatan kaki
    isi = isi.replace("&nbsp;", " ")
    isi = re.sub(r"\{\{\s*br\s*\}\}", "\n", isi, flags=re.IGNORECASE)
    isi = POLA_TEMPLAT_DAFTAR.sub("\n", isi)                           # {{Plain list| -> baris baru

    # Tautan diganti kode @@0@@, @@1@@, ... sebelum teks dipecah,
    # supaya koma di dalam [[...]] tidak memotong satu nama menjadi dua.
    daftar_tautan = []

    def simpan_tautan(cocok):
        daftar_tautan.append(cocok.group(1).strip())
        return f"@@{len(daftar_tautan) - 1}@@"

    isi = POLA_TAUTAN.sub(simpan_tautan, isi)

    orang = []
    for bagian in re.split(r"\n|\*|<br\s*/?>|\||,", isi):
        bagian = bagian.strip(" }{'")
        if not bagian:
            continue
        kode = re.search(r"@@(\d+)@@", bagian)
        if kode:
            nama, ada_tautan = daftar_tautan[int(kode.group(1))], True
        else:
            nama, ada_tautan = bagian.replace("@", "").strip(), False
        if "#" in nama or nama.lower().startswith("lihat") or len(nama) <= 2 or nama.lower() in BUKAN_NAMA:
            continue
        orang.append((nama, ada_tautan))
    return orang


def baca_film(teks):
    """Sutradara, pemeran, dan studio dari infobox. None bila film tidak punya infobox."""
    kolom = baca_infobox(teks)
    if kolom is None:
        return None
    sutradara = pecah_nama(ambil_kolom(kolom, KOLOM_SUTRADARA))
    pemeran = pecah_nama(ambil_kolom(kolom, KOLOM_PEMERAN))
    studio = pecah_nama(ambil_kolom(kolom, KOLOM_STUDIO))
    return sutradara, pemeran, (studio[0][0] if studio else "")


# ---------------------------------------------------------------- langkah C
def samakan_redirect(daftar_judul):
    """Peta judul -> judul halaman asli. Contoh: 'Dian Sastro' -> 'Dian Sastrowardoyo'."""
    daftar_judul = list(daftar_judul)
    peta = {}
    for i in range(0, len(daftar_judul), 50):          # API menerima 50 judul sekaligus
        hasil = minta_api({"action": "query", "titles": "|".join(daftar_judul[i:i + 50]),
                           "redirects": 1, "format": "json"})
        for r in hasil["query"].get("normalized", []) + hasil["query"].get("redirects", []):
            peta[r["from"]] = r["to"]
    akhir = {}
    for judul in daftar_judul:
        t = judul
        while t in peta and peta[t] != t:              # ikuti redirect sampai halaman asli
            t = peta[t]
        akhir[judul] = t
    return akhir


def ambil_tahun_lahir(daftar_judul):
    """Peta judul halaman -> tahun lahir dari Wikidata (properti P569)."""
    daftar_judul = list(daftar_judul)
    judul_ke_qid = {}
    for i in range(0, len(daftar_judul), 50):
        hasil = minta_api({"action": "query", "prop": "pageprops", "ppprop": "wikibase_item",
                           "titles": "|".join(daftar_judul[i:i + 50]), "format": "json", "formatversion": 2})
        for halaman in hasil["query"]["pages"]:
            qid = halaman.get("pageprops", {}).get("wikibase_item")
            if qid:
                judul_ke_qid[halaman["title"]] = qid

    qid_ke_tahun = {}
    semua_qid = list(set(judul_ke_qid.values()))
    for i in range(0, len(semua_qid), 50):
        hasil = minta_api({"action": "wbgetentities", "ids": "|".join(semua_qid[i:i + 50]),
                           "props": "claims", "format": "json"}, url=URL_WIKIDATA)
        for qid, entitas in hasil.get("entities", {}).items():
            for klaim in entitas.get("claims", {}).get("P569", []):
                waktu = klaim["mainsnak"].get("datavalue", {}).get("value", {}).get("time", "")
                if re.match(r"^\+\d{4}", waktu):
                    qid_ke_tahun[qid] = int(waktu[1:5])
                    break
    return {j: qid_ke_tahun[q] for j, q in judul_ke_qid.items() if q in qid_ke_tahun}


def buat_id(nama, judul_wiki, ada_tautan):
    """'wiki:<judul_halaman>' bila bertautan, selain itu 'nama:<nama>'."""
    if ada_tautan:
        return "wiki:" + re.sub(r"\s+", "_", judul_wiki.strip().lower())
    return "nama:" + re.sub(r"\s+", "_", nama.strip().lower())


# ---------------------------------------------------------------- jalankan
def langkah_a():
    baris = []
    for tahun in range(TAHUN_AWAL, TAHUN_AKHIR + 1):
        judul = ambil_judul(tahun)
        print(f"Langkah A {tahun}: {len(judul)} judul")
        baris += [[tahun, j, str(date.today())] for j in judul]
    tabel = pd.DataFrame(baris, columns=["tahun", "judul", "tanggal_ambil"])
    tabel.to_csv(os.path.join(MENTAH, "judul_per_tahun.csv"), index=False)
    return tabel


def langkah_b(tabel_judul):
    semua_orang, semua_lewat = [], []
    for tahun, daftar in tabel_judul.groupby("tahun")["judul"]:
        teks = ambil_wikitext(daftar)
        baris, lewat = [], []
        for judul in daftar:
            hasil = baca_film(teks[judul])             # berhenti dengan error bila ada halaman yang gagal diambil
            if hasil is None:
                lewat.append([judul, tahun])
                continue
            sutradara, pemeran, studio = hasil
            for peran, orang in [("sutradara", sutradara), ("pemeran", pemeran)]:
                for urutan, (nama, ada_tautan) in enumerate(orang, start=1):
                    baris.append([judul, tahun, nama, ada_tautan, peran, urutan, studio])
        print(f"Langkah B {tahun}: {len(daftar) - len(lewat)} ber-infobox, {len(lewat)} tanpa infobox")
        semua_orang += baris
        semua_lewat += lewat
        pd.DataFrame(lewat, columns=["film", "tahun"]).to_csv(os.path.join(MENTAH, f"film_dilewati_{tahun}.csv"), index=False)
    data = pd.DataFrame(semua_orang, columns=["film", "tahun", "nama", "ada_link", "peran", "urutan", "studio"])
    return data, len(semua_lewat)


def langkah_c(data, jumlah_judul, jumlah_tanpa_infobox):
    kolom_mentah = list(data.columns)
    baris_mentah = len(data)

    # 1. samakan nama bertautan lewat redirect, lalu beri id
    judul_tautan = data.loc[data["ada_link"], "nama"].unique()
    peta = samakan_redirect(judul_tautan)
    data["judul_wiki"] = [peta.get(n, n) if t else "" for n, t in zip(data["nama"], data["ada_link"])]
    data["id"] = [buat_id(n, w, t) for n, w, t in zip(data["nama"], data["judul_wiki"], data["ada_link"])]
    jumlah_redirect = sum(1 for j in judul_tautan if peta.get(j, j) != j)

    # 2. keluarkan orang yang berusia di bawah 19 tahun saat film rilis
    lahir = data["judul_wiki"].map(ambil_tahun_lahir(data.loc[data["ada_link"], "judul_wiki"].unique()))
    di_bawah_umur = (data["tahun"] - lahir) < BATAS_UMUR
    orang_di_bawah_umur = data.loc[di_bawah_umur, "id"].nunique()
    orang_tanpa_data_lahir = data.loc[lahir.isna(), "id"].nunique()

    # simpan data mentah dengan nama mereka disamarkan, supaya data anak tidak ikut tersebar
    mentah = data[kolom_mentah].copy()
    mentah.loc[di_bawah_umur, "nama"] = SAMARAN
    for tahun, tabel in mentah.groupby("tahun"):
        tabel.to_csv(os.path.join(MENTAH, f"film_orang_{tahun}.csv"), index=False)
    data = data[~di_bawah_umur]

    # 3. hapus baris ganda (tahun lahir tidak ikut disimpan)
    data = data[["film", "tahun", "id", "nama", "peran", "urutan", "studio"]]
    data = data.drop_duplicates(subset=["film", "id", "peran"]).reset_index(drop=True)
    data.to_csv(FILE_HASIL, index=False)

    ringkasan = {
        "tanggal_proses": str(date.today()),
        "judul_unik": jumlah_judul,
        "film_ber_infobox": int(data["film"].nunique()),
        "film_tanpa_infobox": jumlah_tanpa_infobox,
        "baris_mentah": baris_mentah,
        "baris_bersih": len(data),
        "judul_disamakan_redirect": jumlah_redirect,
        "orang_dikeluarkan_di_bawah_umur": int(orang_di_bawah_umur),
        "orang_tidak_bisa_dicek_umurnya": int(orang_tanpa_data_lahir),
        "orang_unik": int(data["id"].nunique()),
    }
    with open(os.path.join(BERSIH, "prapemrosesan.json"), "w", encoding="utf-8") as f:
        json.dump(ringkasan, f, indent=2, ensure_ascii=False)


def main():
    os.makedirs(MENTAH, exist_ok=True)
    os.makedirs(BERSIH, exist_ok=True)
    if os.path.exists(FILE_HASIL):
        print("Data sudah ada, dipakai ulang:", FILE_HASIL)
    else:
        judul = langkah_a()
        data, jumlah_tanpa_infobox = langkah_b(judul)
        langkah_c(data, judul["judul"].nunique(), jumlah_tanpa_infobox)
    with open(os.path.join(BERSIH, "prapemrosesan.json"), encoding="utf-8") as f:
        print(json.dumps(json.load(f), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
