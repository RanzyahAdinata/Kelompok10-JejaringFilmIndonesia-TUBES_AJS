import os
import json

import jaringan

TAHUN_AWAL = 2016
TAHUN_AKHIR = 2025
BATAS_PEMERAN = 6  # rata-rata jumlah pemeran di infobox (6,22 dari 1.055 film), dibulatkan
PERIODE = {
    "sebelum_pandemi": (2016, 2019),
    "selama_pandemi": (2020, 2021),
    "sesudah_pandemi": (2022, 2025),
}

FILE_MASUKAN = os.path.join(jaringan.FOLDER, "hasil", "bersih", "film_orang.csv")
FOLDER_DATASET = os.path.join(jaringan.FOLDER, "dataset")


def ambil_rentang(data, awal, akhir):
    return data[(data["tahun"] >= awal) & (data["tahun"] <= akhir)]


def ambil_pemeran_teratas(data, log):
    # sutradara selalu diambil; pemeran hanya urutan 1 sampai BATAS_PEMERAN di infobox
    dipakai = (data["peran"] == "sutradara") | (data["urutan"] <= BATAS_PEMERAN)
    log["batas_pemeran"] = BATAS_PEMERAN
    log["baris_pemeran_di_luar_batas"] = int((~dipakai).sum())
    return data[dipakai]


def simpan_csv(tabel, nama_file):
    tabel.to_csv(os.path.join(FOLDER_DATASET, nama_file), index=False)


def simpan_json(isi, nama_file):
    with open(os.path.join(FOLDER_DATASET, nama_file), "w", encoding="utf-8") as f:
        json.dump(isi, f, indent=2, ensure_ascii=False)


def buat_periode(data):
    ringkasan = {}
    sisi_per_periode = {}
    for nama, (awal, akhir) in PERIODE.items():
        data_periode = ambil_rentang(data, awal, akhir)
        simpul = jaringan.buat_nodes(data_periode)
        sisi = jaringan.buat_edges(data_periode)
        jaringan.validasi(simpul, sisi, nama)

        simpan_csv(simpul, f"nodes_{awal}_{akhir}.csv")
        simpan_csv(sisi, f"edges_{awal}_{akhir}.csv")
        sisi_per_periode[(awal, akhir)] = sisi
        ringkasan[nama] = {
            "tahun": f"{awal}-{akhir}",
            "jumlah_film": int(data_periode["film"].nunique()),
            "jumlah_simpul": len(simpul),
            "jumlah_sisi": len(sisi),
        }
    return ringkasan, sisi_per_periode


def buat_metadata(data, simpul, sisi, ringkasan, sisi_per_periode, log):
    rentang = f"{TAHUN_AWAL}-{TAHUN_AKHIR}"
    metadata = jaringan.buat_metadata(data, simpul, sisi, sisi_per_periode, FILE_MASUKAN, log)
    metadata["nama_dataset"] = f"Jejaring Kolaborasi Perfilman Indonesia {rentang} (Kelompok 10)"
    metadata["definisi_simpul"] = (metadata["definisi_simpul"].replace("2011-2025", rentang)
                                   .replace("maks. 5 pemeran", f"maks. {BATAS_PEMERAN} pemeran"))
    metadata["atribut_simpul"]["jumlah_film"] = f"jumlah film unik {rentang}"
    metadata["atribut_simpul"]["tahun_pertama"] = f"tahun film pertama dalam rentang {rentang}"
    metadata["periode"] = ringkasan
    metadata["dasar_periode"] = (
        "Sebelum pandemi 2016-2019; selama pandemi 2020-2021 (produksi dan penayangan film terhenti "
        "sejak April 2020); sesudah pandemi 2022-2025."
    )
    return metadata


def main():
    os.makedirs(FOLDER_DATASET, exist_ok=True)

    log = {}
    semua_data = jaringan.baca_film_orang(FILE_MASUKAN, log)
    data = ambil_rentang(semua_data, TAHUN_AWAL, TAHUN_AKHIR)
    data = ambil_pemeran_teratas(data, log)

    simpul = jaringan.buat_nodes(data)
    sisi = jaringan.buat_edges(data)
    hasil_cek = jaringan.validasi(simpul, sisi, "gabungan")

    ringkasan, sisi_per_periode = buat_periode(data)
    metadata = buat_metadata(data, simpul, sisi, ringkasan, sisi_per_periode, log)

    simpan_csv(simpul, "nodes.csv")
    simpan_csv(sisi, "edges.csv")
    simpan_json(metadata, "metadata.json")
    simpan_json(log, "log_penyatuan_entitas.json")

    print("\n".join(hasil_cek))
    print(f"Gabungan {TAHUN_AWAL}-{TAHUN_AKHIR}: {len(simpul)} simpul, {len(sisi)} sisi")
    for nama, isi in ringkasan.items():
        print(f"{nama} ({isi['tahun']}): {isi['jumlah_film']} film, "
              f"{isi['jumlah_simpul']} simpul, {isi['jumlah_sisi']} sisi")
    print("Dataset disimpan di", FOLDER_DATASET)


if __name__ == "__main__":
    main()
