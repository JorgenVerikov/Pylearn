# AGENTS.md — Membangun `pylearn-tui` (instruksi untuk agent sesi berikutnya)

Tujuan: membuat ulang aplikasi web `LilYoopug/pylearn-prototype` (belajar Python gaya Duolingo) menjadi
**aplikasi TUI Python memakai Textual**, dengan struktur **monolith modular**. Seluruh teks antarmuka
berbahasa Indonesia (ikuti string dari repo asli). Bicara dengan user dalam bahasa Indonesia.

## 0. Urutan membaca (wajib sebelum menulis kode)

1. `AGENTS.md` (file ini): aturan, file tree, larangan, urutan kerja.
2. `docs/REPO_AUDIT.md`: fakta hasil audit repo asli + skema konten JSON.
3. `docs/DESIGN_SYSTEM.md`: sistem desain TUI (warna, ikon, widget, layout jalur belajar).
4. `docs/reference/learn_path_v2.py`: prototipe desain yang SUDAH jalan. Jalankan dulu
   (`pip install textual` lalu `python docs/reference/learn_path_v2.py`) untuk melihat tampilannya dan
   memastikan versi Textual cocok. Catat versi Textual yang dipakai di `pyproject.toml`.
5. `docs/file-tree.png`: gambar file tree target (sama dengan bagian 3).

## 1. LANGKAH PERTAMA: git clone repo sumber, lalu baca semuanya

```bash
git clone https://github.com/LilYoopug/pylearn-prototype.git /tmp/pylearn-source
```

- Pakai `git clone`, bukan web fetch (GitHub memblokir fetch otomatis untuk folder `src`). Jika jaringan
  menolak clone, minta user mengunggah zip repo. Jangan menebak isinya.
- **README repo asli sudah usang.** Ia menyebut Leaderboard, Profile, Avatar, Courses, sidebar kanan:
  semua itu TIDAK ada di kode. Percayai kode, bukan README.
- Baca SELURUH file ini sebelum menulis satu baris pun:
  `src/App.tsx`, `src/store/store.ts`, `src/data/curriculum.ts` (metadata unit/lesson saja),
  `src/data/classicLessons.ts`, `src/data/studioLessons.ts`, `src/data/exams.ts`, `src/data/slideTypes.ts`,
  `src/features/Materi/materiData.ts`, `src/features/**/*.tsx`, `src/lib/pythonRunner.ts` (terutama
  `runPython` dan `explainError`), `src/components/CodeEditor.tsx`, `src/components/Code.tsx`,
  `src/hooks/useLessonFlow.ts` (hanya untuk TAHU bahwa itu tidak terpakai), `src/fx/fx.tsx`.
- Repo sumber hanya referensi baca-saja. Jangan menyalin kode TS/React. Hanya DATA konten yang
  dikonversi ke JSON lewat `tools/port_content.py`.
- Jika temuanmu bertentangan dengan `docs/REPO_AUDIT.md`, kode repo yang menang. Catat selisihnya di
  `docs/DECISIONS.md` dan beri tahu user.

## 2. Keputusan yang sudah FINAL (jangan diubah tanpa bertanya ke user)

| Topik | Keputusan |
|---|---|
| Framework | Textual (Python). Widget native saja; custom widget hanya subclass dari widget native (lihat DESIGN_SYSTEM). |
| Struktur | Monolith modular satu paket `pylearn_tui` (tree di bagian 3). Root paket hanya `__main__.py` dan `app.py`. |
| Format konten | JSON, satu file per lesson dan satu file per materi. Kode ditulis sebagai daftar baris. Cek jawaban ditulis deklaratif (data), bukan fungsi. |
| Lesson dan materi | Dipisah: `content/lessons/*.json` dan `content/materi/*.json`, terhubung hanya lewat id (`u1l1`). |
| Eksekusi kode pelajar | Python asli di subprocess dengan timeout dan whitelist builtin. JANGAN porting interpreter TS. |
| Navigasi | Tab bawah (Belajar, Materi, Pengaturan) seperti referensi. Tidak ada sidebar kiri. |
| Onboarding | Nama panggilan lalu pilih tingkat. Pemula: mulai dari awal. Menengah: ujian Unit 1 dengan lompat ke Unit 2. Mahir: ujian Unit 2 dengan lompat ke Unit 3. Tidak ada file data onboarding (konstanta `TIERS` di `ui/screens/onboarding.py`). |
| State yang disimpan | `completed`, `name`, `onboarded`, `theme`, `accent`, `muted`. Tidak ada yang lain. |
| Hearts | Classic: 5 nyawa. Ujian: 3 nyawa. Studio: tanpa nyawa (petunjuk terbuka setelah 3 kali salah). |
| Aset Duolingo | Jangan dipakai (ikon, mp3, Lottie, font DIN). README repo asli menyebut aset itu milik Duolingo. Pakai ikon kuadran buatan sendiri dan suara sendiri/bel terminal. |

## 3. File tree target

```
pylearn-tui/
├── pyproject.toml                 # textual (versi yang menjalankan referensi), pydantic, platformdirs
│                                  # dev: pytest, pytest-asyncio, textual-dev
├── README.md
├── AGENTS.md                      # salin file ini ke sini
├── docs/                          # salin folder docs/ dari handoff ini ke sini
├── src/pylearn_tui/
│   ├── __main__.py                # titik masuk: python -m pylearn_tui dan perintah `pylearn`
│   ├── app.py                     # PylearnApp: mode (onboarding, main), tema, tombol global
│   │
│   ├── core/                      # logika murni, TANPA impor Textual
│   │   ├── models.py              # Unit, Lesson, tipe slide, StudioLesson, ExamSpec, TopicMateri
│   │   ├── progress.py            # selesai/saat ini/terkunci, lompat ujian, penilaian jawaban
│   │   └── sessions.py            # ClassicSession, StudioSession, ExamSession
│   │
│   ├── services/                  # menyentuh dunia luar (juga tanpa Textual)
│   │   ├── runner.py              # jalankan kode pelajar di subprocess + penjelasan error
│   │   ├── store.py               # UserState, simpan/muat JSON (platformdirs), 10 aksen
│   │   └── audio.py               # suara benar/salah/selesai, mute, cadangan bel terminal
│   │
│   ├── content/
│   │   ├── curriculum.json        # 7 unit: id, title, hue, shade, lessons[{id,title,is_exam}]
│   │   ├── lessons/               # 70 file: u1l1.json … u7l10.json (kind: classic | studio | exam)
│   │   ├── materi/                # 70 file: u1l1.json … u7l10.json
│   │   └── loader.py              # baca + validasi (pydantic) + gabung baris kode
│   │
│   └── ui/                        # semua yang memakai Textual
│       ├── icons.py               # fungsi bentuk + icon() kuadran (dari referensi)
│       ├── theme.py               # Theme gelap/terang + 10 aksen
│       ├── screens/
│       │   ├── onboarding.py      # nama, tingkat (konstanta TIERS)
│       │   ├── main.py            # kerangka + tab bawah
│       │   ├── learn.py           # jalur belajar (port dari referensi, data dari curriculum)
│       │   ├── lesson.py          # classic + studio, hasil/review
│       │   ├── exam.py            # intro, kuis, studi kasus, lulus, gagal
│       │   ├── materi.py          # daftar topik + pembaca + playground
│       │   └── settings.py        # nama, tema, aksen, reset progres
│       ├── widgets.py             # Tile, Banner, LessonCard, hlink/vlink, hearts, kode, latihan, terminal
│       └── app.tcss               # semua gaya (pindahkan dari App.CSS di referensi)
│
├── tests/
│   ├── core/       test_progress.py, test_sessions.py
│   ├── services/   test_runner.py
│   └── content/    test_schema.py (semua JSON valid)
│                   test_links.py (setiap lesson punya materi, dan sebaliknya)
│                   test_solutions.py (setiap solusi studio/ujian lolos cek-nya sendiri)
└── tools/
    └── port_content.py            # konverter sekali pakai TS → JSON; bukan bagian aplikasi
```

Aturan impor (arah ketergantungan):

- `core/` tidak mengimpor folder lain.
- `services/` dan `content/` boleh mengimpor `core/`.
- `ui/` boleh mengimpor semuanya. `app.py` hanya merakit layar dari `ui/`.
- Tidak ada Textual di luar `ui/`, `app.py`, dan `__main__.py`.
- Pecah file hanya jika melewati sekitar 300-400 baris (kandidat pertama: `ui/widgets.py`, `ui/screens/lesson.py`).

## 4. YANG TIDAK BOLEH DIMASUKKAN (tidak terpakai di repo asli)

Hasil audit impor/rute/pembacaan field. Jangan dibuat, jangan di-port, jangan ditambahkan "untuk jaga-jaga":

- Quest harian/bulanan, streak, gems, total XP, `monthly`, `qCounted`, `xpToday`, `lessonsToday`, `lastDay`.
  Semuanya hanya ditulis di `store.ts`, tidak pernah ditampilkan. Satu-satunya state yang berpengaruh: `completed`.
  (Teks "+15 XP" / "+5 XP" di popover hanyalah label tetap.)
- Fallback latihan biasa: komponen `Session` di `LessonPage`, `Exercise.tsx`, `useLessonFlow.ts`, dan seluruh
  array `exercises` di `curriculum.ts` beserta helper `c/f/a`. Tidak bisa terjangkau (level 1-4 classic, 5-9 studio, 10 ujian).
  Re-queue jawaban salah hanya ada di fallback itu. Classic TIDAK me-requeue.
- Field `Unit.blurb` dan `StudioLesson.badge` (tidak pernah dibaca).
- Runner: `PyTestCase`, `PyTraceStep`, trace baris/locals/changed. UI hanya membaca
  `ok, output, error, errorLine, explanation, globals`. Jangan buat trace stepper.
- Efek/suara: Lottie `STREAK_INCREMENT` dan `yellow_ring` (hanya `sparkle` yang dipakai), suara `completeLessonExtra`.
- Ikon `Bolt`, `Flame`, `Gem`, `CodeTag`, aset `bolt.svg`, `flame.svg`.
- Fitur dari README yang tidak ada di kode: Leaderboard, Profile, Avatar, Courses, sidebar kanan.
- Berkas non-aplikasi: `src/vite.config.ts` (duplikat), `tsconfig.tsbuildinfo`, `.agents/skills/impeccable`,
  `public/assets/aistudio/*.jpg`.
- Sidebar kiri (diganti tab bawah), animasi framer-motion/spring, `prefers-reduced-motion`.
- Semua aset Duolingo (lihat bagian 2).

**Aturan emas:** sebelum menambah fitur, field, ikon, suara, atau file apa pun yang tidak ada di tree
atau dokumen ini, `grep` repo sumber untuk membuktikan bahwa itu benar-benar dipakai. Jika ragu: jangan
masukkan, tanyakan ke user.

## 5. Aturan kode dan kualitas

- Python 3.11+, type hints di semua fungsi publik, `dataclass`/`pydantic` untuk model. Gunakan `match` untuk union slide.
- `core/` dan `services/` bisa dites tanpa terminal (tanpa impor Textual).
- JSON konten: UTF-8, `indent=2`, `ensure_ascii=False`. Semua jawaban dan opsi berupa string.
  Kode ditulis sebagai daftar baris dan digabung `"\n"` oleh `loader.py`.
- Cek jawaban tidak berupa fungsi. Gunakan bentuk deklaratif dari `docs/REPO_AUDIT.md` bagian 9.
  Jika ada cek yang tidak bisa dideklaratifkan, hentikan dan tanya user (jangan membuat jalur eval).
- `runner.py`: subprocess terpisah, timeout pendek (sekitar 2 detik), whitelist builtin yang dipakai konten
  (bukan `import`, `open`, `exec`, `eval`, `__import__`). Catat di README bahwa ini bukan sandbox keamanan penuh.
- UI mengikuti `docs/DESIGN_SYSTEM.md`. Jangan membuat gaya baru jika ada yang sudah di referensi.
- Terminal minimal 80 kolom. Jika lebih sempit, tampilkan pesan "Perbesar terminal (minimal 80 kolom)".
- Setiap milestone: jalankan `pytest`, jalankan aplikasi, lalu commit dengan pesan jelas.
- Tes wajib: `test_solutions.py` menjalankan SETIAP `solution_code` studio dan ujian lewat runner dan memastikan
  cek lolos. Ini menangkap selisih antara interpreter subset TS dan Python asli.

## 6. Urutan kerja (milestone)

| # | Hasil | Selesai jika |
|---|---|---|
| M0 | Clone repo, baca semua, jalankan referensi | Ringkasan temuan ditulis ke user; versi Textual dicatat |
| M1 | `core/models.py`, `content/loader.py`, 3 JSON contoh (classic, studio, ujian) + 1 materi | `test_schema.py` hijau |
| M2 | `services/` (runner, store, audio), `core/progress.py` | Tes runner/progress/store hijau |
| M3 | `core/sessions.py` | Tes sessions hijau (hearts, hint 3x salah, timer ujian, lompat ujian) |
| M4 | `ui/icons.py`, `ui/theme.py`, `ui/widgets.py`, `ui/app.tcss`, `screens/main.py`, `screens/learn.py` | Jalur belajar tampil sama dengan referensi, data dari `curriculum.json` |
| M5 | `screens/lesson.py` (classic + studio), hasil/review, nyawa habis, konfirmasi keluar | Satu lesson classic dan satu studio bisa diselesaikan sampai tersimpan di `completed` |
| M6 | `screens/exam.py` | Ujian jalan, lompat membuka semua lesson sebelumnya |
| M7 | `screens/materi.py`, `settings.py`, `onboarding.py` | Semua rute di REPO_AUDIT bagian 2 terpenuhi |
| M8 | `tools/port_content.py`, konversi 70 lesson + 70 materi | `test_links.py` dan `test_solutions.py` hijau untuk seluruh konten |
| M9 | Polish: audio, pesan terminal sempit, README, `pylearn` console script | Dijalankan dari awal sampai akhir tanpa error |

Berhenti dan lapor ke user di akhir tiap milestone (ringkas: apa yang jadi, apa yang diputuskan, apa yang butuh jawaban).

## 7. Cara bekerja dengan user

- Bahasa Indonesia, singkat, tanpa basa-basi. Tanyakan hanya hal yang benar-benar menghalangi.
- Keputusan baru yang tidak ada di dokumen: tulis di `docs/DECISIONS.md` (tanggal, keputusan, alasan) dan beri tahu user.
- Jangan mengubah keputusan final (bagian 2) atau melanggar daftar larangan (bagian 4) tanpa persetujuan eksplisit.
- Jangan mengklaim sesuatu "sudah selesai" sebelum dijalankan dan dites.

## 8. Pertanyaan terbuka (tanyakan ke user saat sampai di bagian terkait)

1. Ikon banner per unit: v1 memakai ikon `term` untuk semua unit (seperti referensi). Mau ikon berbeda per unit?
2. Warna per unit (`hue`/`shade` di curriculum): v1 memakai warna tema (success/primary). Terapkan warna unit di banner dan ubin?
3. Library audio opsional (mis. `pygame-ce` sebagai extra `audio`), atau cukup bel terminal?
4. Penjelasan error memakai tabel `explainError` asli: cukup, atau mau diperluas?
