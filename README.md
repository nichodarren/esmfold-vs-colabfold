# ESMFold vs ColabFold: dashboard hasil

Dashboard hasil tugas akhir Computational Biology. Membandingkan dua cara memprediksi
struktur 3D protein dari urutan asam amino:

* **ColabFold** (AlphaFold2 + pencarian MSA cepat) yang mencari kerabat protein saat diminta menebak,
* **ESMFold** (model bahasa protein ESM-2) yang tidak mencari apa pun,
* dan **ColabFold tanpa MSA** sebagai ablasi, untuk mengukur berapa besar sebetulnya sumbangan MSA.

Tujuh protein, dipilih supaya perbedaan kedua pendekatan kelihatan: dari ubiquitin dengan
belasan ribu kerabat sampai protein rancangan 2026 yang nyaris tidak punya kerabat sama sekali.
Semua prediksi dijalankan sendiri di satu GPU Tesla T4 (Google Colab), 19 Desember 2026.

## Isi

Tujuh halaman, satu ide per halaman: latar dan daftar protein, hasil TM-score, bedah
per protein dengan penampil struktur 3D, tiga temuan utama, dan penutup berisi klaim yang
lolos audit beserta keterbatasannya.

## Menjalankan sendiri

```
pip install -r requirements.txt
streamlit run app.py
```

## Data

`data/dashboard.json` berisi seluruh angka dan `data/structures/` berisi struktur prediksi
yang sudah disuperposisi ke struktur asli dari eksperimen. Keduanya diturunkan dari tabel
hasil run kami; tidak ada angka yang ditulis tangan di `app.py`.

Metrik: TM-score, RMSD dan lDDT dihitung terhadap struktur eksperimen dari PDB, hanya pada
residu yang teramati. pLDDT adalah nilai keyakinan yang dikeluarkan tool itu sendiri.
