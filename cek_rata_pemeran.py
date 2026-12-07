import os
import re
import json

import pandas as pd

from pipeline import minta_api, ambil_isi_field, pecah_nama, FIELD_PEMERAN, FOLDER

KELUAR = os.path.join(FOLDER, "hasil_analisis")
BUKAN_NAMA = re.compile(r"plain ?list|startplainlist|endplainlist|producer|name=|^lahir |<small>", re.IGNORECASE)


def ambil_wikitext_banyak(judul):
    hasil = {}
    for i in range(0, len(judul), 50):
        data = minta_api({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                          "titles": "|".join(judul[i:i + 50]), "redirects": 1,
                          "format": "json", "formatversion": 2})
        if data is None:
            continue
        balik = {r["to"]: r["from"] for r in data["query"].get("redirects", [])}
        for hal in data["query"]["pages"]:
            if "revisions" in hal:
                asal = balik.get(hal["title"], hal["title"])
                hasil[asal] = hal["revisions"][0]["slots"]["main"]["content"]
        print(f"  {min(i + 50, len(judul))}/{len(judul)} film")
    return hasil


def main():
    film = pd.read_csv(os.path.join(FOLDER, "hasil", "bersih", "film_orang.csv"))[["film", "tahun"]].drop_duplicates()
    teks = ambil_wikitext_banyak(film["film"].tolist())
    film["jumlah_pemeran_infobox"] = [
        sum(1 for nama, _ in pecah_nama(ambil_isi_field(teks.get(j, ""), FIELD_PEMERAN)) if not BUKAN_NAMA.search(nama))
        for j in film["film"]]
    film = film[film["film"].isin(teks)]
    ada = film[film["jumlah_pemeran_infobox"] > 0]["jumlah_pemeran_infobox"]

    ringkasan = {
        "film_dicek": int(len(film)),
        "film_dengan_daftar_pemeran": int(len(ada)),
        "rata_rata": round(float(ada.mean()), 2),
        "median": float(ada.median()),
        "modus": int(ada.mode().iloc[0]),
        "persen_film_lebih_dari_5": round(100 * float((ada > 5).mean()), 1),
        "persen_film_5_atau_kurang": round(100 * float((ada <= 5).mean()), 1),
        "distribusi": {int(k): int(v) for k, v in ada.value_counts().sort_index().items()},
    }
    film.to_csv(os.path.join(KELUAR, "jumlah_pemeran_infobox.csv"), index=False)
    with open(os.path.join(KELUAR, "ringkasan_jumlah_pemeran.json"), "w", encoding="utf-8") as f:
        json.dump(ringkasan, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in ringkasan.items() if k != "distribusi"}, indent=2))


if __name__ == "__main__":
    main()
