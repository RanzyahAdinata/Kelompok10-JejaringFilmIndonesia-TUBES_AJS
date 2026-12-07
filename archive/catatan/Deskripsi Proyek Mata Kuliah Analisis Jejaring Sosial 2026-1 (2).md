**Deskripsi Proyek Mata Kuliah Analisis Jejaring Sosial** 

_Semester 2026-1  |  S1 Informatika dan S1 Data Science_ 

## **Topik: Membangun Korpus Jejaring Indonesia (konstruksi, analisis, dan dokumentasi dataset jejaring berkonteks Indonesia).** 

# **Tujuan** 

1. Mengaplikasikan konsep dan metode Social Network Analysis (SNA) untuk menganalisis hubungan antar-entitas dalam dataset yang dibangun sendiri. 

2. Melatih kemampuan mengonstruksi data jejaring dari sumber mentah: menetapkan definisi simpul dan sisi, mengumpulkan data, membersihkan, dan memformatnya. 

3. Menggunakan metode analisis jejaring untuk: (a) mengidentifikasi struktur jaringan, (b) menghitung metrik jaringan (centrality, density, diameter, dll.), (c) melakukan deteksi komunitas, atau (d) memodelkan difusi informasi. 

4. Menggunakan tools Python untuk implementasi, analisis, dan visualisasi. 

5. Menghasilkan dataset terdokumentasi (datasheet) yang memenuhi prinsip FAIR sehingga dapat digunakan ulang oleh peneliti lain. 

6. Menerapkan kaidah etika dan legalitas pengumpulan data, termasuk perlindungan data pribadi dan kepatuhan pada ketentuan layanan sumber data. 

7. Menghasilkan proposal, progress report, laporan akhir, dan presentasi yang menunjukkan hasil implementasi, analisis, interpretasi, dan kesimpulan. 

# **Ketentuan umum** 

1. Kelompok ditentukan oleh dosen kelas: setiap kelompok terdiri dari 2–3 orang. 2. Dataset wajib dibangun sendiri oleh kelompok dari sumber primer atau sumber terbuka yang belum berbentuk jaringan. Mengunduh dataset jaringan siap pakai (SNAP, KONECT, dan sejenisnya) tidak diperbolehkan sebagai dataset utama, tetapi boleh dipakai sebagai pembanding. 

3. Pembagian domain dataset ditentukan oleh dosen; setiap kelompok memperoleh domain yang berbeda. 

4. Ukuran minimum dataset: 200 simpul dan 500 sisi. Domain tertentu boleh lebih kecil apabila disertai justifikasi dan disetujui dosen. 

5. Tools yang digunakan: Python (NetworkX, Pandas, python-louvain atau igraph) serta Gephi untuk visualisasi. 

6. Seluruh proses pengumpulan dan analisis harus dapat diulang (reproducible) melalui notebook yang disertakan. 

7. Format proposal dan laporan: kertas A4, font Times New Roman 12pt, line spacing 1.0 spasi. 

8. Sistematika laporan: cover, daftar isi, pendahuluan, metodologi, hasil dan pembahasan, kesimpulan dan saran, daftar pustaka. 

9. Referensi minimal 5 buku/jurnal/prosiding dan diterbitkan setelah 2018. 

# **Luaran dataset** 

Agar seluruh dataset kelas dapat digabungkan menjadi satu korpus yang konsisten, setiap kelompok menyerahkan berkas dengan struktur dan penamaan yang sama persis seperti berikut. 

|**Berkas**|**Isi minimum**|**Keterangan**|
|---|---|---|
|nodes.csv|id, label, dan atribut simpul (mis. jenis, kategori, tahun,<br>wilayah)|Satu baris per simpul; id wajib<br>unik|
|edges.csv|source, target, weight, dan timestamp bila relasinya<br>bertanggal|Satu baris per sisi; arah<br>dijelaskan di metadata|
|metadata.json|nama dataset, domain, definisi simpul & sisi,<br>berarah/tidak, berbobot/tidak, jumlah simpul & sisi,<br>rentang waktu, sumber, lisensi|Dibaca otomatis saat korpus<br>digabungkan|
|datasheet.pdf|dokumentasi dataset mengikuti tujuh butir di bawah|Menjadi dasar penulisan data<br>paper|
|notebook.ipynb|kode pengumpulan, pembersihan, dan analisis yang<br>dapat dijalankan ulang|Sertakan versi pustaka yang<br>dipakai|
|README.md|ringkasan dataset, cara memakai, dan cara mengutip|Ditulis dalam bahasa<br>Indonesia dan Inggris|



# **Dokumentasi dataset (datasheet)** 

Datasheet adalah dokumen pendamping dataset yang menjawab pertanyaan mendasar tentang asal-usul dan batasan data. Dokumen inilah yang membedakan dataset yang sekadar ada dengan dataset yang dapat dipercaya dan dikutip orang lain. Susun datasheet dengan menjawab tujuh butir berikut. 

1. Motivasi: untuk menjawab pertanyaan apa dataset ini dibuat, dan mengapa jaringan ini belum tersedia sebelumnya. 

2. Komposisi: apa yang menjadi simpul, apa yang menjadi sisi, berapa jumlahnya, atribut apa saja yang tersedia, dan apakah ada data yang hilang. 

3. Proses pengumpulan: dari mana data diambil, kapan, dengan alat apa, serta berapa lama rentang waktunya. 

4. Prapemrosesan: pembersihan, penyatuan entitas ( _entity resolution_ ), penyaringan, dan pembobotan yang dilakukan. 

# **Analisis dasar wajib (baseline)** 

Selain analisis khas domainnya, setiap kelompok wajib menghitung kumpulan metrik yang sama. Keseragaman ini memungkinkan dataset antar-kelompok dibandingkan satu sama lain, dan menjadi nilai tambah utama korpus yang dihasilkan kelas. 

1. Statistik dasar: jumlah simpul, jumlah sisi, density, diameter, rata-rata panjang jalur, rata-rata clustering coefficient, dan jumlah komponen terhubung. 

2. Distribusi derajat beserta pembahasan apakah jaringan menyerupai pola scalefree atau tidak. 

3. Empat ukuran sentralitas: degree, closeness, betweenness, dan eigenvector, disertai daftar sepuluh simpul teratas untuk tiap ukuran. 

4. Deteksi komunitas dengan Louvain, dilengkapi nilai modularity. Untuk jaringan kecil, bandingkan pula dengan Girvan-Newman. 

5. Visualisasi jaringan dengan layout yang sesuai, diwarnai menurut komunitas dan diberi ukuran menurut sentralitas. 

# **Domain dataset** 

Setiap kelompok memperoleh satu domain yang berbeda. Seluruh domain di bawah ini sengaja dipilih karena datanya tersedia terbuka, berkonteks Indonesia, dan belum banyak tersedia dalam bentuk jaringan siap pakai. 

|**No.**|**Domain**<br>**dataset**|**Simpul dan sisi**<br>**yang dibangun**|**Sumber dan cara**<br>**pengumpulan**|**Poin analisis utama**|
|---|---|---|---|---|
|1|Regulasi dan<br>kebijakan publik|<br>Simpul: peraturan<br>perundang-undangan<br>Sisi: rujukan antar<br>peraturan|<br>JDIH<br>kementerian/lembaga,<br>peraturan.go.id;<br>pengunduhan dokumen<br>resmi lalu ekstraksi<br>rujukan|Peraturan paling sentral,<br>klaster bidang hukum,<br>peraturan penghubung<br>antarsektor|
|2|Kolaborasi riset<br>Indonesia|Simpul: peneliti atau<br>institusi<br>Sisi: ko-autor publikasi|<br>OpenAlex API dengan<br>penyaring afiliasi<br>Indonesia; Garuda dan<br>Sinta sebagai pelengkap|Komunitas bidang keilmuan,<br>kolaborasi antar-perguruan<br>tinggi, author influence|
|3|Pengembangan<br>perangkat lunak<br>terbuka|Simpul: pengembang<br>atau repositori<br>Sisi: kontribusi pada<br>repositori yang sama|<br>GitHub REST/GraphQL<br>API dengan penyaring<br>lokasi Indonesia|Komunitas teknologi,<br>developer hub, difusi praktik<br>pemrograman|
|4|Pengetahuan<br>daring berbahasa<br>Indonesia|<br>Simpul: artikel atau<br>penyunting Wikipedia<br>Sisi: pranala antar-<br>artikel atau ko-<br>penyuntingan|MediaWiki API dan dump<br>Wikipedia bahasa<br>Indonesia|Struktur pengetahuan,<br>artikel jembatan<br>antarbidang, komunitas<br>topik|
|5|Percakapan<br>publik pada kanal<br>text/video|<br>Simpul: komentator,<br>text/video, atau kanal<br>Sisi: balasan komentar<br>atau ko-komentar|YouTube Data API v3<br>(kuota gratis), dengan<br>anonimisasi identitas<br>komentator|Akun berpengaruh,<br>polarisasi opini, komunitas<br>audiens|
|6|Media berita<br>daring Indonesia|Simpul: tokoh, lembaga,<br>atau topik<br>Sisi: ko-kemunculan<br>dalam satu artikel|RSS portal berita<br>nasional, lalu pengenalan<br>entitas (NER) berbahasa<br>Indonesia|Aktor sentral sebuah isu,<br>pergeseran agenda media,<br>klaster isu|
|7|Gastronomi<br>Nusantara|Simpul: bahan masakan<br>Sisi: ko-kemunculan<br>dalam satu resep|Situs resep daring<br>Indonesia dan buku<br>resep daerah|Klaster cita rasa<br>kedaerahan, bahan<br>penghubung antarmasakan|
|8|Pasar modal<br>Indonesia|Simpul: emiten tercatat<br>di BEI<br>Sisi: korelasi imbal hasil<br>di atas ambang tertentu|Data harga penutupan<br>publik (IDX, Yahoo<br>Finance) pada rentang<br>waktu tertentu|Klaster sektor, saham<br>sistemik, ketahanan<br>jaringan terhadap<br>guncangan|
|9|Perdagangan dan<br>logistik<br>antarwilayah|<br>Simpul: provinsi atau<br>kabupaten/kota<br>Sisi: arus komoditas<br>atau bongkar muat|BPS, Satu Data<br>Indonesia, dan data<br>terbuka Kementerian<br>Perdagangan|<br>Hub distribusi,<br>ketergantungan<br>antarwilayah, kerentanan<br>rantai pasok|
|10|Industri kreatif<br>Indonesia|<br>Simpul: pemeran,<br>sutradara, atau musisi<br>Sisi: pernah terlibat<br>dalam satu karya|<br>Basis data film dan musik<br>publik serta Wikipedia<br>bahasa Indonesia|<br>Komunitas produksi, figur<br>jembatan, perubahan<br>struktur industri|
|11|Kebahasaan<br>Nusantara|<br>Simpul: bahasa daerah<br>Sisi: kemiripan leksikal<br>antarbahasa|Wiktionary, daftar<br>Swadesh, dan korpus<br>bahasa daerah terbuka|Klaster rumpun bahasa,<br>bahasa jembatan,<br>pemetaan jarak linguistik|
|12|Layanan publik<br>dan tata kelola|Simpul: instansi<br>pemerintah<br>Sisi: rujukan dokumen<br>atau program bersama|Satu Data Indonesia,<br>laman resmi instansi, dan<br>dokumen perencanaan<br>terbuka|Koordinasi antarinstansi,<br>instansi sentral, gejala silo<br>organisasi|



_Catatan: kelompok boleh mengusulkan domain di luar daftar ini pada saat proposal, sepanjang memenuhi syarat orisinalitas, ketersediaan data, dan kelayakan etika._ 

# **Etika dan legalitas pengumpulan data** 

Dataset yang melanggar ketentuan di bawah tidak dapat dimasukkan ke dalam korpus. 

1. Gunakan API resmi bila tersedia. Scraping hanya dilakukan bila tidak ada API, dengan mengikuti ketentuan layanan situs. 

2. Batasi laju permintaan (rate limit) agar tidak membebani server sumber data. 

3. Jangan mengumpulkan atribut sensitif seperti agama, afiliasi politik pribadi, orientasi seksual, kondisi kesehatan, atau data anak di bawah umur. 

4. Tuliskan bagian keterbatasan dan potensi bias data secara jujur, termasuk bias pengambilan sampel dan keterwakilan data. 

# **Tahapan proyek** 

## **Tahap 1 — Proposal Proyek (Pekan 10, bobot 5%) Deadline pengumpulan proposal: Pekan 10 (16 November 2026) Isi proposal:** 

1. Latar belakang dan urgensi masalah. 

2. Rumusan masalah. 

3. Tujuan. 

4. Rancangan dataset: definisi simpul dan sisi, sumber data, cara pengumpulan, perkiraan jumlah simpul dan sisi, serta atribut yang akan diambil. 

5. Bukti kelayakan pengumpulan data: potongan data percobaan minimal 50 simpul yang berhasil diambil, sebagai bukti sumber data benar-benar dapat diakses. 

6. Kajian etika dan legalitas: status ketentuan layanan sumber data, rencana anonimisasi, dan lisensi yang akan dipakai. 

7. Metode analisis yang akan digunakan (metrik, algoritma, analisis). 

8. Rencana kerja dan pembagian tugas anggota. 

9. Lampiran: bukti pelaksanaan responsi dengan AsDos. 

## **Output:** 

1. Dokumen proposal (maks. 4 halaman). 

2. Presentasi. 

## **Rubrikasi penilaian Tahap 1** 

|**Komponen Penilaian**|**Sangat Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|
|Latar belakang &<br>rumusan masalah|Tidak jelas, tidak<br>relevan, atau<br>tidak ada.|Cukup jelas<br>namun kurang<br>mendalam,<br>rumusan masalah<br>kurang spesifik.|Jelas dan relevan,<br>rumusan masalah<br>spesifik.|Sangat jelas dan<br>relevan,<br>menunjukkan<br>urgensi, serta<br>menjelaskan<br>mengapa jaringan<br>ini belum pernah<br>dibangun.|
|Rancangan dataset &<br>bukti kelayakan|Definisi simpul<br>dan sisi tidak<br>jelas; tidak ada<br>bukti data dapat<br>diambil.|Definisi simpul<br>dan sisi ada<br>namun kabur;<br>bukti pilot belum<br>meyakinkan.|Definisi simpul dan<br>sisi jelas; pilot<br>berhasil dan<br>sumber data<br>terbukti dapat<br>diakses.|Definisi sangat<br>jelas dan<br>dijustifikasi; pilot<br>rapi, terukur, serta<br>memperlihatkan<br>perkiraan ukuran<br>akhir yang realistis.|
|Kajian etika & legalitas|Tidak dibahas<br>sama sekali.|Disinggung<br>sekilas tanpa<br>rencana konkret.|Status ketentuan<br>layanan,<br>anonimisasi, dan<br>lisensi dijelaskan<br>dengan benar.|Pembahasan<br>menyeluruh,<br>termasuk antisipasi<br>risiko privasi dan<br>pilihan lisensi yang<br>beralasan.|
|Metode analisis|Metode yang<br>diusulkan tidak<br>sesuai atau tidak<br>relevan.|Metode relevan<br>namun kurang<br>terperinci.|Metode relevan,<br>terperinci, dan<br>sesuai dengan<br>tujuan.|Metode sangat<br>relevan dan<br>terperinci,<br>menunjukkan<br>pemahaman|



|**Komponen Penilaian**|**Sangat Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|
|||||mendalam serta<br>kesesuaian dengan<br>sifat jaringannya.|
|Rencana kerja &<br>pembagian tugas|Tidak ada<br>rencana kerja dan<br>pembagian tugas<br>yang jelas.|Rencana kerja<br>dan pembagian<br>tugas ada, namun<br>tidak realistis.|Rencana kerja dan<br>pembagian tugas<br>realistis dan jelas.|Rencana kerja<br>sangat realistis dan<br>terstruktur, dengan<br>pembagian tugas<br>yang proporsional<br>antaranggota.|
|Kualitas dokumen &<br>presentasi|Dokumen tidak<br>memenuhi format<br>yang ditentukan.<br>Presentasi tidak<br>fokus.|Dokumen dan<br>presentasi<br>memenuhi<br>sebagian kriteria<br>format.|Dokumen dan<br>presentasi<br>memenuhi semua<br>kriteria format.|Dokumen dan<br>presentasi sangat<br>profesional,<br>informatif, dan<br>ringkas.|



## **Tahap 2 — Laporan progres Proyek (Pekan 12, bobot 10%)** 

## **Deadline: 30 November 2026 Isi draft:** 

1. Dataset mentah hasil pengumpulan beserta catatan proses dan kendalanya. 

2. Hasil implementasi dan prapemrosesan data: pembersihan, penyatuan entitas, serta pembentukan edge list atau adjacency matrix. 

3. Deskripsi awal struktur jaringan: jumlah simpul, sisi, density, dan diameter. 

4. Perhitungan metrik awal: degree, betweenness, closeness, eigenvector, PageRank, komunitas, atau difusi. 

5. Visualisasi awal dengan Gephi atau NetworkX. 

6. Draf datasheet yang sudah terisi minimal pada butir motivasi, komposisi, dan proses pengumpulan. 

7. Temuan awal dan catatan perbaikan. 

8. Bukti pelaksanaan responsi dengan AsDos. 

## **Rubrikasi penilaian Tahap 2** 

|**Komponen Penilaian**|**Sangat Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|
|Kualitas dataset yang<br>dibangun|Dataset belum<br>terbentuk atau<br>jauh di bawah<br>ukuran minimum.|Dataset terbentuk<br>namun di bawah<br>ukuran minimum,<br>atau masih<br>banyak duplikasi<br>dan simpul<br>ganda.|Dataset memenuhi<br>ukuran minimum,<br>bersih, dan<br>konsisten dengan<br>definisi simpul<br>serta sisi.|Dataset melampaui<br>ukuran minimum,<br>sangat bersih,<br>beratribut kaya,<br>dan penyatuan<br>entitasnya<br>dilakukan dengan<br>cermat.|
|Implementasi &<br>prapemrosesan data|Tidak ada<br>implementasi atau<br>prapemrosesan<br>data.|Implementasi dan<br>prapemrosesan<br>dilakukan, namun<br>banyak kesalahan<br>atau tidak<br>terdokumentasi.|Implementasi dan<br>prapemrosesan<br>akurat dan<br>lengkap.|Implementasi<br>sangat akurat dan<br>efisien,<br>terdokumentasi<br>dalam notebook<br>yang dapat<br>dijalankan ulang.|
|Analisis & perhitungan<br>awal|Tidak ada<br>perhitungan<br>metrik awal.|Beberapa metrik<br>dihitung, namun<br>ada kesalahan<br>atau tidak<br>diinterpretasikan.|Perhitungan metrik<br>awal akurat dan<br>sudah<br>diinterpretasikan.|Perhitungan sangat<br>akurat dan<br>terperinci, dengan<br>interpretasi yang<br>mengaitkan angka<br>pada konteks<br>domainnya.|
|Visualisasi awal|Tidak ada<br>visualisasi.|Visualisasi kurang<br>jelas atau tidak<br>relevan.|Visualisasi awal<br>jelas dan relevan.|Visualisasi sangat<br>jelas dan informatif,<br>serta mendukung|



|**Komponen Penilaian**|**Sangat Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|
|||||temuan yang<br>disampaikan.|
|Draf datasheet &<br>temuan awal|Tidak ada draf<br>datasheet<br>maupun temuan.|Draf datasheet<br>sangat ringkas;<br>temuan awal<br>kurang<br>substansial.|Draf datasheet<br>terisi pada butir<br>utama; temuan<br>awal substansial<br>dan catatan<br>perbaikannya<br>spesifik.|Draf datasheet<br>lengkap dan jujur<br>mengenai<br>keterbatasan;<br>temuan awal<br>mendalam dan<br>terarah.|



## **Tahap 3 — Finalisasi Proyek (Pekan 15-16, bobot 25%) Deadline laporan akhir: Pekan 15 (21 Desember 2026) Presentasi: Pekan 16 (28 Desember 2026)** 

## **Isi laporan final (20%):** 

1. Analisis struktur jaringan secara lengkap. 

2. Analisis komunitas dengan algoritma Girvan-Newman atau Louvain, disertai nilai modularity. 

3. Visualisasi akhir jaringan dengan layout yang tepat beserta interpretasinya. 

4. Analisis tambahan (difusi informasi atau network dynamics) bila relevan dengan domain. 

5. Diskusi hasil, keterbatasan analisis, dan potensi bias dataset. 

6. Dataset final lengkap sesuai struktur berkas standar, termasuk datasheet yang sudah final. 

7. Bukti pelaksanaan responsi dengan AsDos. 

## **Rubrikasi penilaian Tahap 3 (Laporan)** 

|**Komponen**<br>**Penilaian**|**Persentase**|**Sangat**<br>**Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|---|
|Analisis lengkap|25%|Analisis tidak<br>lengkap atau<br>tidak sesuai.|Analisis<br>lengkap namun<br>kurang<br>mendalam;<br>tidak semua<br>metrik dan<br>algoritma<br>dipakai.|Analisis struktur<br>jaringan dan<br>komunitas<br>dilakukan<br>dengan benar<br>dan lengkap.|Analisis sangat<br>lengkap dan<br>mendalam,<br>memakai<br>beragam metrik<br>serta<br>membandingkan<br>hasil<br>antaralgoritma.|
|Kualitas dataset &<br>datasheet|25%|Dataset tidak<br>memenuhi<br>struktur berkas<br>standar;<br>datasheet tidak<br>ada.|Dataset<br>memenuhi<br>sebagian<br>struktur;<br>datasheet terisi<br>sebagian.|Dataset lengkap<br>sesuai struktur<br>standar dan<br>datasheet terisi<br>seluruh butir.|Dataset bersih,<br>berukuran<br>memadai,<br>terdokumentasi<br>sangat baik, dan<br>siap digunakan<br>ulang peneliti lain<br>tanpa penjelasan<br>tambahan.|
|Visualisasi &<br>interpretasi|20%|Visualisasi<br>buruk, tidak<br>ada<br>interpretasi.|Visualisasi ada<br>namun kurang<br>informatif;<br>interpretasi<br>kurang<br>mendalam.|Visualisasi akhir<br>jelas dan<br>informatif,<br>interpretasinya<br>relevan.|Visualisasi sangat<br>berkualitas dan<br>mudah dipahami,<br>interpretasinya<br>tajam dan terkait<br>konteks domain.|
|Diskusi hasil &<br>keterbatasan|15%|Tidak ada<br>diskusi hasil<br>atau<br>keterbatasan.|Diskusi kurang<br>terperinci;<br>keterbatasan<br>tidak<br>dicantumkan.|Diskusi hasil<br>dan<br>keterbatasan<br>analisis relevan<br>dan jelas.|Diskusi<br>komprehensif,<br>mencakup<br>implikasi temuan|



|**Komponen**<br>**Penilaian**|**Persentase**|**Sangat**<br>**Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|---|
||||||serta bias dan<br>keterwakilan data.|
|Struktur &<br>referensi|15%|Struktur tidak<br>sesuai format.<br>Referensi<br>kurang dari 5<br>atau tidak<br>relevan.|Struktur<br>laporan kurang<br>rapi; referensi<br>minimal 5<br>namun kurang<br>mutakhir.|Struktur laporan<br>sesuai format;<br>referensi<br>minimal 5 dan<br>terbit setelah<br>2018.|Struktur sangat<br>baik dan koheren;<br>referensi lebih<br>dari 5, relevan,<br>dan mutakhir.|



## **Presentasi Proyek (5%), Individu** 

## **Kegiatan:** 

1. Presentasi hasil proyek 

2. Menjawab pertanyaan dosen. 

## **Rubrikasi penilaian Tahap 3 (Presentasi)** 

|**Kriteria**<br>**Penilaian**|**Persentase**|**Sangat**<br>**Kurang**<br>**(0-40)**|**Cukup**<br>**(41-60)**|**Baik**<br>**(61-80)**|**Sangat Baik**<br>**(81-100)**|
|---|---|---|---|---|---|
|Akurasi, struktur,<br>alur &<br>kelengkapan|20%|Presentasi<br>tidak akurat,<br>tidak<br>terstruktur,<br>atau tidak<br>lengkap.|Cukup akurat<br>dan<br>terstruktur,<br>namun ada<br>bagian yang<br>terlewat.|Akurat,<br>terstruktur, dan<br>lengkap,<br>mencakup<br>semua poin<br>penting.|Sangat akurat<br>dan<br>komprehensif,<br>menunjukkan<br>penguasaan<br>menyeluruh atas<br>proyeknya.|
|Kualitas<br>visualisasi & slide|20%|Visualisasi<br>tidak jelas<br>atau tidak<br>ada.|Visualisasi<br>ada namun<br>kurang<br>menarik atau<br>sulit<br>dipahami.|Visualisasi<br>berkualitas,<br>jelas, dan<br>mendukung<br>penjelasan.|Visualisasi<br>sangat<br>berkualitas dan<br>efektif<br>menyampaikan<br>informasi.|
|Kedalaman<br>analisis &<br>interpretasi|30%|Interpretasi<br>dangkal atau<br>tidak relevan.|Interpretasi<br>ada namun<br>kurang<br>mendalam.|Interpretasi<br>mendalam dan<br>relevan<br>dengan hasil.|Interpretasi<br>sangat<br>mendalam dan<br>kritis,<br>menunjukkan<br>pemahaman<br>konsep yang<br>kuat.|
|Kemampuan<br>menjawab<br>pertanyaan|30%|Tidak dapat<br>menjawab<br>atau jawaban<br>tidak relevan.|Menjawab<br>dengan<br>jawaban yang<br>kurang tepat.|Menjawab<br>dengan baik<br>dan percaya<br>diri.|Menjawab<br>sangat baik dan<br>terperinci,<br>menunjukkan<br>penguasaan<br>materi.|



# **Jalur publikasi (opsional, di luar bobot nilai)** 

Korpus yang dihasilkan kelas ini dirancang agar layak dipublikasikan. Partisipasi bersifat sukarela dan terbuka bagi kelompok yang datasetnya memenuhi standar. 

|**Tahap**|**Kegiatan**|**Keterangan**|
|---|---|---|
|Seleksi|Dosen memilih dataset yang memenuhi<br>standar kualitas dan kelengkapan datasheet|Dilakukan setelah Pekan 16|
|Deposit|Dataset diunggah ke repositori data (Zenodo<br>atau Mendeley Data) dan memperoleh DOI|Dataset menjadi dapat dikutip secara<br>permanen|



|**Tahap**|**Kegiatan**|**Keterangan**|
|---|---|---|
|Penulisan|Penyusunan naskah: data paper untuk<br>korpus gabungan, atau artikel analisis untuk<br>satu domain|Kelompok yang bersedia melanjutkan<br>menjadi penulis|
|Target luaran|Data paper: Data in Brief, Data (MDPI).<br>Artikel analisis: Jurnal RESTI, JUTI, IJAIT,<br>atau konferensi ICoICT/ICoDSA|Pemilihan menyesuaikan kualitas dan<br>kebaruan temuan|



## **Ketentuan kepenulisan:** 

1. Urutan penulis ditentukan berdasarkan besarnya kontribusi nyata pada pengumpulan data, analisis, dan penulisan naskah, didampingi oleh dosen kelas. 

2. Anggota kelompok yang datasetnya dipakai dicantumkan sebagai penulis, sepanjang bersedia terlibat dalam proses revisi. 

3. Dosen pengampu berperan sebagai corresponding author dan penanggung jawab akhir naskah. 

4. Mahasiswa yang memilih tidak melanjutkan tetap dicantumkan pada bagian ucapan terima kasih dan tetap tercantum sebagai kontributor dataset. 

