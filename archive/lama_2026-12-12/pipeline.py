import os
import re
import sys
import json
import time
from datetime import date

import pandas as pd
import requests

URL = "https://id.wikipedia.org/w/api.php"
URL_WIKIDATA = "https://www.wikidata.org/w/api.php"
KONTAK = "https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS"
HEADERS = {"User-Agent": f"TubesAJS-Kelompok10/1.0 (tugas kuliah SNA; {KONTAK})"}
JEDA = 2.0

TAHUN_AWAL, TAHUN_AKHIR = 2016, 2025
BATAS_UMUR = 19

FIELD_SUTRADARA = ["director", "sutradara"]
FIELD_PEMERAN = ["starring", "pemeran"]
FIELD_STUDIO = ["studio", "production_companies", "perusahaan_produksi"]
TEMPLATE_BUKAN_NAMA = {"ill", "interlanguage link", "nowrap", "small", "hlist", "flatlist", "flat list",
                       "plainlist", "plain list", "start plainlist", "end plainlist", "endplainlist",
                       "ubl", "unbulleted list", "bulleted list", "br", "tba", "tbd", "en", "id"}

# Templat daftar di infobox, semua variasi penulisan: "Plainlist", "Plain list", "plain list", "Ubl", dll.
POLA_TEMPLAT_DAFTAR = re.compile(
    r"\{\{\s*(start\s*plain\s*list|end\s*plain\s*list|plain\s*list|flat\s*list|h\s*list|"
    r"bulleted\s*list|unbulleted\s*list|ubl)\s*\|?", re.IGNORECASE)
# Tautan wiki: [[Judul]], [[Judul|Teks]], [[Judul#Bagian|Teks]]
POLA_LINK = re.compile(r"\[\[([^\]|#]+)(#[^\]|]*)?(\|[^\]]*)?\]\]")

FOLDER = os.path.dirname(os.path.abspath(__file__))
MENTAH = os.path.join(FOLDER, "hasil", "mentah")
BERSIH = os.path.join(FOLDER, "hasil", "bersih")
os.makedirs(MENTAH, exist_ok=True)
os.makedirs(BERSIH, exist_ok=True)

if KONTAK.startswith("ISI_"):
    print("PERINGATAN: KONTAK belum diisi")


def minta_api(params, url=URL):
    for percobaan in range(1, 6):
        try:
            res = requests.get(url, params=params, headers=HEADERS, timeout=30)
        except requests.RequestException as e:
            print("  koneksi gagal:", e)
            time.sleep(5)
            continue
        if res.status_code == 429:
            saran = res.headers.get("Retry-After", "")
            tunggu = int(saran) if saran.isdigit() else 5 * percobaan
            print(f"  kena limit (429), tunggu {tunggu} detik")
            time.sleep(tunggu)
            continue
        res.raise_for_status()
        time.sleep(JEDA)
        data = res.json()
        if "error" in data:
            print("  API error:", data["error"].get("info", data["error"]))
            return None
        return data
    print("  gagal setelah 5 percobaan")
    return None


def ambil_semua_judul(tahun):
    hasil = minta_api({"action": "query", "list": "categorymembers",
                       "cmtitle": f"Kategori:Film Indonesia tahun {tahun}",
                       "cmnamespace": 0, "cmlimit": 500, "format": "json"})
    if hasil is None:
        return []
    if "continue" in hasil:
        print(f"  PERINGATAN: kategori {tahun} lebih dari 500 artikel")
    judul = [h["title"] for h in hasil["query"]["categorymembers"]]
    return [j for j in judul if not j.lower().startswith("daftar")]


def ambil_wikitext(judul):
    hasil = minta_api({"action": "parse", "page": judul, "prop": "wikitext",
                       "section": 0, "format": "json", "formatversion": 2})
    if hasil is None or "parse" not in hasil:
        return ""
    return hasil["parse"]["wikitext"]


def ambil_isi_field(wikitext, daftar_field):
    for nama in daftar_field:
        pola = r"\|\s*" + nama + r"\s*=(.*?)(?=\n\s*\|\s*\w+\s*=|\n\}\})"
        cocok = re.search(pola, wikitext, re.DOTALL | re.IGNORECASE)
        if cocok:
            return cocok.group(1)
    return ""


def pecah_nama(isi):
    isi = re.sub(r"<!--.*?-->", "", isi, flags=re.DOTALL)
    isi = re.sub(r"<ref.*?(/>|</ref>)", "", isi, flags=re.DOTALL)
    isi = isi.replace("&nbsp;", " ")
    isi = re.sub(r"\{\{\s*br\s*\}\}", "\n", isi, flags=re.IGNORECASE)
    isi = POLA_TEMPLAT_DAFTAR.sub("\n", isi)

    # Setiap tautan diganti nomor (@@0@@, @@1@@, ...) SEBELUM teks dipecah,
    # supaya koma di dalam [[...]] tidak ikut memecah satu nama menjadi dua.
    daftar_link = []

    def simpan_link(cocok):
        daftar_link.append(cocok.group(1).strip())
        return f"@@{len(daftar_link) - 1}@@"

    isi = POLA_LINK.sub(simpan_link, isi)

    orang = []
    for bagian in re.split(r"\n|\*|<br\s*/?>|\||,", isi):
        bagian = bagian.strip(" }{'")
        if not bagian:
            continue
        link = re.search(r"@@(\d+)@@", bagian)
        if link:
            nama, ada_link = daftar_link[int(link.group(1))], True
        else:
            nama, ada_link = bagian.replace("@", "").strip(), False
        if "#" in nama or nama.lower().startswith("lihat") or len(nama) <= 2 or nama.lower() in TEMPLATE_BUKAN_NAMA:
            continue
        orang.append((nama, ada_link))
    return orang


def baca_film(judul):
    teks = ambil_wikitext(judul)
    if not re.search(r"\{\{\s*(infobox[ _]film|kotak info film)", teks, re.IGNORECASE):
        return None
    sutradara = pecah_nama(ambil_isi_field(teks, FIELD_SUTRADARA))
    pemeran = pecah_nama(ambil_isi_field(teks, FIELD_PEMERAN))
    studio = pecah_nama(ambil_isi_field(teks, FIELD_STUDIO))
    return sutradara, pemeran, (studio[0][0] if studio else "")


def samakan_redirect(daftar_judul):
    daftar_judul = list(daftar_judul)
    peta = {}
    for i in range(0, len(daftar_judul), 50):
        hasil = minta_api({"action": "query", "titles": "|".join(daftar_judul[i:i + 50]),
                           "redirects": 1, "format": "json"})
        if hasil is None:
            continue
        for r in hasil["query"].get("normalized", []) + hasil["query"].get("redirects", []):
            peta[r["from"]] = r["to"]
    akhir = {}
    for j in daftar_judul:
        t = j
        while t in peta and peta[t] != t:
            t = peta[t]
        akhir[j] = t
    return akhir


def ambil_tahun_lahir(daftar_judul):
    daftar_judul = list(daftar_judul)
    judul_ke_qid = {}
    for i in range(0, len(daftar_judul), 50):
        hasil = minta_api({"action": "query", "prop": "pageprops", "ppprop": "wikibase_item",
                           "titles": "|".join(daftar_judul[i:i + 50]), "format": "json", "formatversion": 2})
        if hasil is None:
            continue
        for hal in hasil["query"]["pages"]:
            qid = hal.get("pageprops", {}).get("wikibase_item")
            if qid:
                judul_ke_qid[hal["title"]] = qid

    qid_ke_tahun = {}
    semua_qid = list(set(judul_ke_qid.values()))
    for i in range(0, len(semua_qid), 50):
        hasil = minta_api({"action": "wbgetentities", "ids": "|".join(semua_qid[i:i + 50]),
                           "props": "claims", "format": "json"}, url=URL_WIKIDATA)
        if hasil is None:
            continue
        for qid, entitas in hasil.get("entities", {}).items():
            for klaim in entitas.get("claims", {}).get("P569", []):
                waktu = klaim["mainsnak"].get("datavalue", {}).get("value", {}).get("time", "")
                if re.match(r"^\+\d{4}", waktu):
                    qid_ke_tahun[qid] = int(waktu[1:5])
                    break

    return {j: qid_ke_tahun[q] for j, q in judul_ke_qid.items() if q in qid_ke_tahun}


def tahap_a():
    file = os.path.join(MENTAH, "judul_per_tahun.csv")
    if os.path.exists(file):
        print("Tahap A: daftar judul sudah ada, tidak diambil ulang")
        return pd.read_csv(file)
    baris = []
    for tahun in range(TAHUN_AWAL, TAHUN_AKHIR + 1):
        judul = ambil_semua_judul(tahun)
        print(f"{tahun}: {len(judul)} film" + ("" if judul else "  <- KOSONG, cek lagi"))
        baris += [[tahun, j, str(date.today())] for j in judul]
    df = pd.DataFrame(baris, columns=["tahun", "judul", "tanggal_ambil"])
    df.to_csv(file, index=False)
    print("Tahap A: total judul", len(df))
    return df


def tahap_b(judul_df, ulang):
    for tahun, daftar in judul_df.groupby("tahun")["judul"]:
        file_orang = os.path.join(MENTAH, f"film_orang_{tahun}.csv")
        file_lewat = os.path.join(MENTAH, f"film_dilewati_{tahun}.csv")
        if os.path.exists(file_orang) and tahun not in ulang:
            print(f"{tahun}: sudah ada, dilewati")
            continue
        print(f"\n=== {tahun}: {len(daftar)} film ===")
        mulai = time.time()
        baris, lewat = [], []
        for i, judul in enumerate(daftar, start=1):
            hasil = baca_film(judul)
            if hasil is None:
                lewat.append([judul, tahun])
                continue
            sutradara, pemeran, studio = hasil
            for peran, orang in [("sutradara", sutradara), ("pemeran", pemeran)]:
                for urutan, (nama, ada_link) in enumerate(orang, start=1):
                    baris.append([judul, tahun, nama, ada_link, peran, urutan, studio])
            if i % 25 == 0:
                print(f"  {i}/{len(daftar)}")
        pd.DataFrame(baris, columns=["film", "tahun", "nama", "ada_link", "peran", "urutan", "studio"]).to_csv(file_orang, index=False)
        pd.DataFrame(lewat, columns=["film", "tahun"]).to_csv(file_lewat, index=False)
        print(f"  {len(daftar) - len(lewat)} ber-infobox, {len(lewat)} tanpa infobox, "
              f"{len(baris)} baris, {(time.time() - mulai) / 60:.1f} menit")


def tahap_c():
    tahun_semua = range(TAHUN_AWAL, TAHUN_AKHIR + 1)
    df = pd.concat([pd.read_csv(os.path.join(MENTAH, f"film_orang_{t}.csv")) for t in tahun_semua], ignore_index=True)
    lewat = pd.concat([pd.read_csv(os.path.join(MENTAH, f"film_dilewati_{t}.csv")) for t in tahun_semua], ignore_index=True)
    df["studio"] = df["studio"].fillna("")
    n_awal = len(df)

    judul_link = df.loc[df["ada_link"], "nama"].unique()
    peta = samakan_redirect(judul_link)
    df["judul_wiki"] = [peta.get(n, n) if l else "" for n, l in zip(df["nama"], df["ada_link"])]
    df["id"] = [
        ("wiki:" + re.sub(r"\s+", "_", w.strip().lower())) if l else ("nama:" + re.sub(r"\s+", "_", n.strip().lower()))
        for n, w, l in zip(df["nama"], df["judul_wiki"], df["ada_link"])
    ]
    n_redirect = sum(1 for j in judul_link if peta.get(j, j) != j)

    lahir = df["judul_wiki"].map(ambil_tahun_lahir(df.loc[df["ada_link"], "judul_wiki"].unique()))
    di_bawah_umur = (df["tahun"] - lahir) < BATAS_UMUR
    n_orang_anak = df.loc[di_bawah_umur, "id"].nunique()
    n_tidak_dicek = df.loc[lahir.isna(), "id"].nunique()
    df = df[~di_bawah_umur]
    del lahir

    df = df[["film", "tahun", "id", "nama", "peran", "urutan", "studio"]]
    df = df.drop_duplicates(subset=["film", "id", "peran"]).reset_index(drop=True)
    df.to_csv(os.path.join(BERSIH, "film_orang.csv"), index=False)

    log = {
        "tanggal_proses": str(date.today()),
        "film_ber_infobox": int(df["film"].nunique()),
        "film_tanpa_infobox": int(len(lewat)),
        "baris_mentah": n_awal,
        "baris_bersih": len(df),
        "judul_disamakan_redirect": n_redirect,
        "orang_dikeluarkan_di_bawah_umur": int(n_orang_anak),
        "orang_tidak_bisa_dicek_umurnya": int(n_tidak_dicek),
        "orang_unik": int(df["id"].nunique()),
    }
    with open(os.path.join(BERSIH, "prapemrosesan.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)
    print("\nTahap C:")
    print(json.dumps(log, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    ulang = [int(t) for t in sys.argv[1:]]
    tahap_b(tahap_a(), ulang)
    tahap_c()
    print("\nSelesai. Hasil bersih ada di", BERSIH)
