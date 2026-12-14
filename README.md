# pylearn-tui

Aplikasi belajar Python di terminal (TUI) bergaya Duolingo, dibuat dengan
[Textual](https://textual.textualize.io/). Seluruh tampilan dan materi berbahasa Indonesia.
Butuh terminal dengan **Nerd Font** supaya ikonnya tampil.

## Menjalankan

    pip install -e ".[dev]"
    pylearn

Menjalankan test:

    pytest

## Struktur folder

    src/pylearn_tui/
    ├── __main__.py        titik masuk program (perintah `pylearn`)
    ├── app.py             kelas utama aplikasi, tema, dan penyimpanan progres
    ├── core/              logika murni (tanpa tampilan)
    │   ├── models.py        bentuk data pelajaran, soal, dan materi
    │   ├── progress.py      menentukan status: selesai / saat ini / terkunci
    │   └── sessions.py      nyawa, skor, dan langkah di tiap sesi belajar
    ├── services/          bagian yang berhubungan dengan dunia luar
    │   ├── runner.py        menjalankan kode pelajar dan memeriksa hasilnya
    │   └── store.py         menyimpan data pengguna ke file JSON
    ├── content/           isi pelajaran
    │   ├── loader.py        membaca file JSON
    │   ├── config.json      10 unit dan daftar pelajaran
    │   ├── pelajaran/NN_nama/NNMM_nama.json  soal
    │   └── materi/NN_nama/NNMM_nama.json     bahan bacaan
    └── ui/                tampilan (Textual)
        ├── app.tcss         gaya tampilan (CSS Textual)
        ├── theme.py         warna dan tema
        ├── icons.py         ikon
        ├── widgets.py       komponen tampilan yang dipakai bersama
        └── screens/         layar-layar aplikasi

## Catatan

`runner.py` menjalankan kode di proses terpisah dengan batas waktu dan daftar fungsi yang
dibatasi, tetapi **bukan** sandbox keamanan penuh.

## Format testcase

Soal coding (`code`, studio, ujian) dinilai lewat `daftar_cek` di file lesson:

    {"jenis": "testcase", "ekspresi": "grade(75)", "harapan": "Pass"}
    {"jenis": "testcase", "variabel": {"score": 40}, "keluaran": ["Retry"], "tersembunyi": true}
    {"jenis": "sintaks", "salah_satu": ["for", "while"]}
    {"jenis": "salah_satu", "daftar": [ ...cek lain... ]}

Semua cek di `daftar_cek` harus lolos. Pakai `salah_satu` / `semua` (boleh bersarang)
untuk kondisi lain, dan `"dilarang": true` pada `sintaks` untuk melarang sesuatu.
Isi `data` pada soal adalah blok terkunci yang dijalankan sebelum kode pelajar.

| Field         | Arti                                                             |
|---------------|------------------------------------------------------------------|
| `variabel`    | mengganti nilai variabel dari blok `data`            |
| `ekspresi`    | dievaluasi setelah kode jalan                                    |
| `harapan`     | nilai hasil `ekspresi`, tipe harus sama (`38` bukan `38.0`)      |
| `keluaran`    | daftar baris yang harus dicetak                                  |
| `tersembunyi` | input dan harapan tidak ditampilkan di aplikasi                  |

Jalankan `pytest tests/content` setelah menambah soal: solusi harus lolos, kode awal harus gagal.
