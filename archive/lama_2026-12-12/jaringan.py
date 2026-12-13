"""
jaringan.py — Proyeksi jaringan dua mode (film–orang) menjadi jaringan satu mode orang–orang.

Masukan : hasil/bersih/film_orang.csv  (keluaran tahap C pipeline.py)
          kolom: film, tahun, id, nama, peran, urutan, studio
Keluaran: dataset/nodes.csv
          dataset/edges.csv
          dataset/edges_2011_2015.csv, dataset/edges_2016_2020.csv, dataset/edges_2021_2025.csv
          dataset/metadata.json

Definisi
  simpul : satu orang (sutradara atau salah satu dari maks. 5 pemeran teratas infobox).
  sisi   : dua orang pernah terlibat dalam film yang sama (tidak berarah).
  weight : jumlah film bersama; timestamp: tahun film bersama pertama;
  tahun_terakhir: tahun film bersama terakhir; film_bersama: daftar judul dipisah "; ".

Pemakaian
  python jaringan.py                                  # data penuh (hasil/bersih/film_orang.csv)
  python jaringan.py --input hasil/pilot/pilot_film_orang.csv --output dataset_pilot
"""
import argparse
import json
import os
import re
from collections import Counter
from datetime import date
from itertools import combinations

import pandas as pd

FOLDER = os.path.dirname(os.path.abspath(__file__))
PERIODE = [(2011, 2015), (2016, 2020), (2021, 2025)]
BATAS_UMUR = 19   # sama dengan pipeline.BATAS_UMUR
CACHE_UMUR = os.path.join(FOLDER, "hasil", "bersih", "cek_umur_penyatuan.json")

# Sisa templat/kolom infobox lain yang lolos parser pipeline.py dan terbaca sebagai "nama".
POLA_BUKAN_ORANG = re.compile(
    r"^(plain ?list|start ?plain ?list|end ?plain ?list|flat ?list|h ?list|ubl|unbulleted ?list|bulleted ?list|"
    r"br|nowrap|small|tba|tbd|n/?a|-+|lihat .*|dan|dll\.?)$"   # nama templat
    r"|=|<small>|^name\s*=|^lahir \d{4}\)?$",                    # kebocoran field lain / potongan "(lahir 1994)"
    re.IGNORECASE)
# Alias manual: kandidat simpul ganda yang TIDAK bisa digabung otomatis (kunci cocok ke >1 halaman wiki,
# atau ejaan berbeda). Diverifikasi manual 2026-12-02 dari kecocokan peran, judul film, studio, dan rekan main
# (mis. Abu & Tumming selalu tampil bersama di film komedi Makassar). Perlu dicek ulang anggota validasi data.
ALIAS_MANUAL = {
    "wiki:gareth_evans_(disambiguasi)": "wiki:gareth_evans_(sutradara)",  # The Raid 2 = sutradara The Raid
    "nama:gareth_evans": "wiki:gareth_evans_(sutradara)",
    "wiki:irhamachobahtiar": "wiki:irham_acho_bahtiar",
    "nama:irham_acho_bahtiar": "wiki:irham_acho_bahtiar",
    "wiki:mario_lawalata_(pemeran)": "wiki:mario_lawalata",
    "nama:muhammad_yusuf": "wiki:muhammad_yusuf_(sutradara)",           # sutradara horor Triple A Films
    "wiki:muhammad_yusuf": "wiki:muhammad_yusuf_(sutradara)",
    "wiki:nunung": "wiki:nunung_(pelawak)",
    "nama:ody_c._harahap": "wiki:ody_harahap",
    "nama:abu": "wiki:abu_(artis_makassar)",
    "wiki:abu_(aktor)": "wiki:abu_(artis_makassar)",
    "nama:tumming": "wiki:tumming_(artis_makassar)",
    "wiki:tumming": "wiki:tumming_(artis_makassar)",
    # "Dominique Sanda" = halaman disambiguasi; keempat filmnya film Indonesia -> aktris Indonesia lahir 1976
    "wiki:dominique_sanda": "wiki:dominique_sanda_(pemeran,_lahir_1976)",
}
POLA_KURUNG_TERPOTONG = re.compile(r"\s*\([^)]*$")             # "Teuku Ryan (pemeran" -> "Teuku Ryan"
POLA_DISAMBIGUASI = re.compile(r"\s*\([^)]*\)\s*$")           # "Polo (pelawak)" -> "Polo"


def kunci_nama(teks):
    """Kunci pencocokan entitas: tanpa keterangan disambiguasi, huruf kecil, hanya huruf/angka."""
    teks = POLA_DISAMBIGUASI.sub("", str(teks).replace("_", " "))
    return re.sub(r"[^a-z0-9]", "", teks.lower())


def _id_nama(nama):
    return "nama:" + re.sub(r"\s+", "_", nama.strip().lower())


def bersihkan(df, log):
    """Buang baris bukan-orang, rapikan nama terpotong, pecah 'A dan B' pada nama tanpa tautan."""
    bukan = df["nama"].map(lambda n: bool(POLA_BUKAN_ORANG.search(n)))
    log["baris_bukan_orang_dibuang"] = int(bukan.sum())
    log["nilai_bukan_orang"] = sorted(df.loc[bukan, "nama"].unique().tolist())
    df = df[~bukan].copy()

    terpotong = df["id"].str.startswith("nama:") & df["nama"].str.contains(POLA_KURUNG_TERPOTONG)
    log["nama_kurung_terpotong_dirapikan"] = sorted(df.loc[terpotong, "nama"].unique().tolist())
    df.loc[terpotong, "nama"] = df.loc[terpotong, "nama"].str.replace(POLA_KURUNG_TERPOTONG, "", regex=True)
    df.loc[terpotong, "id"] = df.loc[terpotong, "nama"].map(_id_nama)

    ganda = df["id"].str.startswith("nama:") & df["nama"].str.contains(r"\s+dan\s+")
    log["nama_ganda_dipecah"] = sorted(df.loc[ganda, "nama"].unique().tolist())
    baris_baru = []
    for _, r in df[ganda].iterrows():
        for bagian in re.split(r"\s+dan\s+", r["nama"]):
            baris_baru.append({**r.to_dict(), "nama": bagian.strip(), "id": _id_nama(bagian)})
    return pd.concat([df[~ganda], pd.DataFrame(baris_baru, columns=df.columns)], ignore_index=True)


def satukan_entitas(df, log):
    """Penyatuan entitas tambahan.
    pipeline.py membentuk id 'wiki:' hanya bila nama ditautkan di infobox film itu; orang yang sama di film lain
    tanpa tautan menjadi 'nama:'. Di sini setiap id 'nama:' dipetakan ke satu-satunya id 'wiki:' dengan kunci nama
    yang sama (huruf kecil, tanpa tanda baca/spasi, tanpa keterangan disambiguasi), dan varian 'nama:' dengan kunci
    sama digabung. Bila satu kunci cocok dengan >1 id 'wiki:' (mis. dua halaman berbeda), tidak digabung."""
    unik = df.drop_duplicates("id")[["id", "nama"]]
    wiki = unik[unik["id"].str.startswith("wiki:")]
    kunci_wiki = {}
    for i, n in zip(wiki["id"], wiki["nama"]):
        for k in {kunci_nama(i[5:]), kunci_nama(n)}:
            kunci_wiki.setdefault(k, set()).add(i)
    peta, ambigu = {}, []
    nama_ids = unik[unik["id"].str.startswith("nama:")]
    hitung = df["id"].value_counts()
    kanon_nama = {}
    for i in sorted(nama_ids["id"], key=lambda x: (-hitung[x], x)):   # id 'nama:' tersering jadi kanonik
        k = kunci_nama(i[5:])
        cocok = kunci_wiki.get(k, set())
        if len(cocok) == 1:
            peta[i] = next(iter(cocok))
        elif len(cocok) > 1:
            ambigu.append(i)
        elif k in kanon_nama:
            peta[i] = kanon_nama[k]
        else:
            kanon_nama[k] = i
    log["id_nama_digabung_ke_wiki"] = sum(1 for v in peta.values() if v.startswith("wiki:"))
    log["id_nama_digabung_ke_varian_nama"] = sum(1 for v in peta.values() if v.startswith("nama:"))
    log["id_nama_ambigu_tidak_digabung"] = ambigu
    for asal, tujuan in ALIAS_MANUAL.items():
        if asal in set(unik["id"]):
            peta[asal] = tujuan
    log["alias_manual_diterapkan"] = sorted(a for a in ALIAS_MANUAL if a in set(unik["id"]))
    log["id_nama_ambigu_tidak_digabung"] = [a for a in ambigu if a not in ALIAS_MANUAL]
    log["peta_penyatuan"] = dict(sorted(peta.items()))
    df = df.copy()
    df["id_asal"] = df["id"]
    df["id"] = df["id"].map(lambda x: peta.get(x, x))
    return df


def cek_umur_hasil_penyatuan(df, log, online=True):
    """Baris 'nama:' yang kini menjadi 'wiki:' belum pernah dicek usianya di pipeline.py.
    Tahun lahir (Wikidata P569) diambil lewat pipeline.minta_api (User-Agent & jeda 2 detik yang sama),
    disimpan di cache agar run ulang tidak perlu jaringan. Tahun lahir tidak masuk ke dataset."""
    perlu = df[(df["id_asal"] != df["id"]) & df["id"].str.startswith("wiki:")]
    log["baris_digabung_perlu_cek_umur"] = int(len(perlu))
    if perlu.empty:
        return df
    cache = json.load(open(CACHE_UMUR, encoding="utf-8")) if os.path.exists(CACHE_UMUR) else {}
    belum = sorted(set(perlu["id"]) - set(cache))
    if belum and online:
        import pipeline  # hanya bila perlu jaringan
        judul = {}
        for i in belum:  # judul halaman: nama yang ditautkan pada baris 'wiki:' asli orang tsb.
            asli = df[(df["id_asal"] == i)]["nama"]
            judul[i] = asli.mode().iloc[0] if len(asli) else i[5:].replace("_", " ")
        ke_qid = {}
        daftar = list(judul.items())
        for j in range(0, len(daftar), 50):
            potong = daftar[j:j + 50]
            hasil = pipeline.minta_api({"action": "query", "prop": "pageprops", "ppprop": "wikibase_item", "redirects": 1,
                                        "titles": "|".join(t for _, t in potong), "format": "json", "formatversion": 2})
            if not hasil:
                continue
            alih = {r["from"]: r["to"] for r in hasil["query"].get("normalized", []) + hasil["query"].get("redirects", [])}
            qid_judul = {h["title"]: h.get("pageprops", {}).get("wikibase_item") for h in hasil["query"]["pages"]}
            for i, t in potong:
                while t in alih and alih[t] != t:
                    t = alih[t]
                ke_qid[i] = qid_judul.get(t)
        qids = sorted({q for q in ke_qid.values() if q})
        lahir = {}
        for j in range(0, len(qids), 50):
            hasil = pipeline.minta_api({"action": "wbgetentities", "ids": "|".join(qids[j:j + 50]), "props": "claims",
                                        "format": "json"}, url=pipeline.URL_WIKIDATA)
            for q, ent in (hasil or {}).get("entities", {}).items():
                for kl in ent.get("claims", {}).get("P569", []):
                    w = kl["mainsnak"].get("datavalue", {}).get("value", {}).get("time", "")
                    if re.match(r"^\+\d{4}", w):
                        lahir[q] = int(w[1:5]); break
        for i in belum:
            cache[i] = lahir.get(ke_qid.get(i))
        os.makedirs(os.path.dirname(CACHE_UMUR), exist_ok=True)
        json.dump(cache, open(CACHE_UMUR, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    th_lahir = df["id"].map(cache)
    anak = (df["id_asal"] != df["id"]) & th_lahir.notna() & ((df["tahun"] - th_lahir) < BATAS_UMUR)
    log["baris_dibuang_di_bawah_umur_setelah_penyatuan"] = int(anak.sum())
    log["orang_dibuang_di_bawah_umur_setelah_penyatuan"] = int(df.loc[anak, "id"].nunique())
    return df[~anak]


def baca_film_orang(path, log=None, online=True):
    log = {} if log is None else log
    df = pd.read_csv(path)
    wajib = {"film", "tahun", "id", "nama", "peran", "studio"}
    kurang = wajib - set(df.columns)
    if kurang:
        raise ValueError(f"Kolom hilang di {path}: {kurang}")
    df["studio"] = df["studio"].fillna("").astype(str).str.strip()
    df["nama"] = df["nama"].astype(str).str.strip()
    df["tahun"] = df["tahun"].astype(int)
    log["baris_masukan"] = int(len(df))
    log["orang_unik_masukan"] = int(df["id"].nunique())
    df = bersihkan(df, log)
    df = satukan_entitas(df, log)
    df = cek_umur_hasil_penyatuan(df, log, online=online)
    # satu baris per (film, orang, peran); seseorang bisa sutradara sekaligus pemeran di film yang sama
    df = df.drop_duplicates(subset=["film", "id", "peran"]).drop(columns="id_asal").reset_index(drop=True)
    log["baris_akhir"] = int(len(df))
    log["orang_unik_akhir"] = int(df["id"].nunique())
    return df


def _studio_utama(studios):
    studios = [s for s in studios if s]
    if not studios:
        return ""
    c = Counter(studios)
    teratas = max(c.values())
    return sorted(s for s, n in c.items() if n == teratas)[0]  # seri -> alfabetis (deterministik)


def _label(nama):
    c = Counter(POLA_DISAMBIGUASI.sub("", n) or n for n in nama)
    teratas = max(c.values())
    return sorted(n for n, k in c.items() if k == teratas)[0]


def buat_nodes(df):
    baris = []
    for node_id, g in df.groupby("id", sort=True):
        peran_set = set(g["peran"])
        peran = "keduanya" if len(peran_set) > 1 else peran_set.pop()
        # studio dihitung per film (bukan per baris) agar orang yang sutradara+pemeran tidak terhitung ganda
        per_film = g.drop_duplicates("film")
        baris.append({
            "id": node_id,
            "label": _label(g["nama"]),
            "peran": peran,
            "jumlah_film": int(g["film"].nunique()),
            "tahun_pertama": int(g["tahun"].min()),
            "studio_utama": _studio_utama(per_film["studio"]),
        })
    return pd.DataFrame(baris, columns=["id", "label", "peran", "jumlah_film", "tahun_pertama", "studio_utama"])


def buat_edges(df):
    film_tahun = df.drop_duplicates("film").set_index("film")["tahun"].to_dict()
    kumpulan = {}
    for film, g in df.groupby("film", sort=True):
        orang = sorted(set(g["id"]))
        for u, v in combinations(orang, 2):  # sorted -> u < v, tanpa self-loop
            kumpulan.setdefault((u, v), []).append(film)
    baris = []
    for (u, v), films in kumpulan.items():
        tahun = [film_tahun[f] for f in films]
        films_urut = sorted(films, key=lambda f: (film_tahun[f], f))
        baris.append({
            "source": u, "target": v, "weight": len(films),
            "timestamp": min(tahun), "tahun_terakhir": max(tahun),
            "film_bersama": "; ".join(films_urut),
        })
    kolom = ["source", "target", "weight", "timestamp", "tahun_terakhir", "film_bersama"]
    out = pd.DataFrame(baris, columns=kolom)
    return out.sort_values(["source", "target"]).reset_index(drop=True)


def validasi(nodes, edges, nama=""):
    pesan = []
    assert nodes["id"].is_unique, f"{nama}: id simpul tidak unik"
    assert not (edges["source"] == edges["target"]).any(), f"{nama}: ada self-loop"
    assert (edges["source"] < edges["target"]).all(), f"{nama}: source harus < target"
    assert not edges.duplicated(["source", "target"]).any(), f"{nama}: ada sisi duplikat"
    id_set = set(nodes["id"])
    assert set(edges["source"]).issubset(id_set) and set(edges["target"]).issubset(id_set), \
        f"{nama}: ada sisi yang merujuk simpul tak dikenal"
    assert (edges["weight"] >= 1).all()
    assert (edges["timestamp"] <= edges["tahun_terakhir"]).all()
    # kandidat simpul ganda: label sama (abaikan huruf besar/tanda baca/spasi) tetapi id berbeda (mis. wiki:x dan nama:x)
    kunci = nodes["label"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    ganda = nodes.assign(_k=kunci.values)
    ganda = ganda[ganda["_k"].duplicated(keep=False)].sort_values("_k")
    pesan.append(f"{nama}: {len(nodes)} simpul, {len(edges)} sisi; lolos cek id unik, tanpa self-loop, "
                 f"tanpa sisi duplikat (source<target).")
    if len(ganda):
        pesan.append(f"{nama}: PERINGATAN {len(ganda)} simpul berlabel sama dengan id berbeda "
                     f"(kandidat simpul ganda, perlu cek manual): {ganda['id'].tolist()}")
    else:
        pesan.append(f"{nama}: tidak ada label ganda antar-id (tidak terdeteksi simpul ganda).")
    return pesan


def buat_metadata(df, nodes, edges, per_periode, sumber_input, log):
    return {
        "nama_dataset": "Jejaring Kolaborasi Perfilman Indonesia 2011-2025 (Kelompok 10)",
        "domain": "Industri kreatif Indonesia (perfilman)",
        "definisi_simpul": ("Individu sutradara atau pemeran (maks. 5 pemeran teratas pada infobox) film "
                            "berkategori 'Film Indonesia tahun <T>' di Wikipedia bahasa Indonesia, 2011-2025. "
                            "id = 'wiki:<judul_halaman>' bila punya halaman Wikipedia (setelah resolusi redirect), "
                            "atau 'nama:<nama_ternormalisasi>' bila tidak."),
        "definisi_sisi": ("Dua individu pernah terlibat dalam satu film yang sama. weight = jumlah film bersama; "
                          "timestamp = tahun film bersama pertama; tahun_terakhir = tahun film bersama terakhir; "
                          "film_bersama = judul film dipisah '; '."),
        "berarah": False,
        "berbobot": True,
        "bertanggal": True,
        "jumlah_simpul": int(len(nodes)),
        "jumlah_sisi": int(len(edges)),
        "jumlah_film": int(df["film"].nunique()),
        "rentang_waktu": {"awal": int(df["tahun"].min()), "akhir": int(df["tahun"].max())},
        "periode": {f"{a}-{b}": {"berkas": f"edges_{a}_{b}.csv",
                                  "jumlah_sisi": int(len(e)),
                                  "jumlah_simpul_bersisi": int(len(set(e["source"]) | set(e["target"])))}
                    for (a, b), e in per_periode.items()},
        "atribut_simpul": {
            "id": "pengenal unik", "label": "nama yang paling sering tercantum (tanpa keterangan disambiguasi)",
            "peran": "sutradara / pemeran / keduanya", "jumlah_film": "jumlah film unik 2011-2025",
            "tahun_pertama": "tahun film pertama dalam rentang 2011-2025",
            "studio_utama": "rumah produksi yang paling sering muncul pada film-filmnya (kosong bila tak tercatat)"},
        "atribut_sisi": {"source": "id simpul (leksikografis lebih kecil)", "target": "id simpul",
                         "weight": "jumlah film bersama", "timestamp": "tahun film bersama pertama",
                         "tahun_terakhir": "tahun film bersama terakhir", "film_bersama": "judul film bersama"},
        "sumber": ["Wikipedia bahasa Indonesia via MediaWiki API (https://id.wikipedia.org/w/api.php)",
                   "Wikidata via Wikidata API (https://www.wikidata.org/w/api.php) — hanya untuk filter usia"],
        "lisensi": "CC BY-SA 4.0",
        "pembersihan_tambahan_jaringan_py": {k: v for k, v in log.items() if k != "peta_penyatuan"},
        "berkas_masukan": os.path.relpath(sumber_input, FOLDER),
        "tanggal_dibuat": str(date.today()),
        "pembuat": "Kelompok 10 Analisis Jejaring Sosial, S1 Informatika Telkom University",
    }


def bangun(inp, out):
    """Bangun seluruh berkas dataset dari film_orang.csv; kembalikan (df, nodes, edges, laporan)."""
    os.makedirs(out, exist_ok=True)
    log = {}
    df = baca_film_orang(inp, log)
    nodes = buat_nodes(df)
    edges = buat_edges(df)
    laporan = [f"Pembersihan: {json.dumps({k: v for k, v in log.items() if k != 'peta_penyatuan'}, ensure_ascii=False)}"]
    laporan += validasi(nodes, edges, "gabungan")

    per_periode = {}
    for awal, akhir in PERIODE:
        sub = df[(df["tahun"] >= awal) & (df["tahun"] <= akhir)]
        e = buat_edges(sub)
        if len(e):
            laporan += validasi(buat_nodes(sub), e, f"{awal}-{akhir}")[:1]
        e.to_csv(os.path.join(out, f"edges_{awal}_{akhir}.csv"), index=False)
        per_periode[(awal, akhir)] = e

    nodes.to_csv(os.path.join(out, "nodes.csv"), index=False)
    edges.to_csv(os.path.join(out, "edges.csv"), index=False)
    with open(os.path.join(out, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(buat_metadata(df, nodes, edges, per_periode, inp, log), f, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "log_penyatuan_entitas.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)
    return df, nodes, edges, laporan


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default=os.path.join(FOLDER, "hasil", "bersih", "film_orang.csv"))
    ap.add_argument("--output", default=os.path.join(FOLDER, "dataset"))
    a = ap.parse_args()
    out = a.output if os.path.isabs(a.output) else os.path.join(FOLDER, a.output)
    inp = a.input if os.path.isabs(a.input) else os.path.join(FOLDER, a.input)
    _, _, _, laporan = bangun(inp, out)
    print("\n".join(laporan))
    print("Keluaran ditulis ke", out)


if __name__ == "__main__":
    main()
