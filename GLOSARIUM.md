# Glosarium: nama Inggris → Indonesia

Dokumen ini membantu mencocokkan nama lama (Inggris) dengan nama baru (Indonesia).

## Kunci JSON (folder `content/`)

Kunci di file `pelajaran/*/*.json`, `materi/*/*.json`, dan `config.json` sekarang memakai nama Indonesia.
Nilai seperti `"study"`, `"choice"`, `"stdout"`, dan nama variabel di dalam `"vars"` tidak berubah.

| Lama | Baru | Keterangan |
|---|---|---|
| kind | jenis | jenis slide, soal, atau pelajaran |
| type | jenis | jenis pengecekan (cek kode) |
| title | judul | |
| body | isi | isi paragraf materi |
| code | kode | |
| tip | tips | |
| runnable | bisa_dijalankan | |
| prompt | soal | |
| options | opsi | pilihan jawaban |
| answer | jawaban | |
| why | penjelasan | alasan jawaban |
| tokens | potongan | potongan kode untuk disusun |
| goal | tujuan | |
| starter | awal | kode awal |
| expected_out | keluaran_harapan | |
| equals | harapan | nilai yang diharapkan |
| unordered | tanpa_urutan | |
| msg | pesan | |
| name | nama | pada pengecekan variabel |
| any | salah_satu | |
| vars | variabel | |
| stdout | keluaran | |
| expr | ekspresi | |
| last_line | baris_terakhir | |
| slides | daftar_slide | |
| learn_paras | paragraf_belajar | |
| bullets | poin | |
| mission_text | teks_misi | |
| example_code | kode_contoh | |
| mission_note | catatan_misi | |
| hint_text | teks_petunjuk | |
| solution_code | kode_solusi | |
| checks | daftar_cek | |
| success_msg | pesan_sukses | |
| unit_id | id_unit | |
| module_title | judul_modul | |
| target_module | modul_tujuan | |
| seconds | detik | durasi ujian |
| quizzes | daftar_kuis | |
| case_title | judul_kasus | |
| case_scenario | skenario_kasus | |
| objectives | daftar_objektif | |
| example | contoh | |
| desc | deskripsi | |
| items | butir | |
| pitfall | jebakan | |
| lessons | daftar_pelajaran | |
| hue | warna | |
| shade | nuansa | |
| is_exam | is_ujian | |
| synopsis | ringkasan | |
| tags | tag | |
| sections | daftar_bagian | |
| playground | area_coba | |

Tetap sama: `id` dan `label`.

## Kelas (contoh utama)

| Lama | Baru |
|---|---|
| ClassicSession / StudioSession / ExamSession | SesiKlasik / SesiStudio / SesiUjian |
| ReviewItem | ItemUlasan |
| RunResult | HasilJalan |
| UserState | DataPengguna |
| State | Pengaturan |
| Choice / Cloze / Arrange | PilihanGanda / IsianKosong / Susun |
| Study / CodeSlide | SlideMateri / SlideKode |
| ClassicLesson / StudioLesson / ExamSpec | PelajaranKlasik / PelajaranStudio / SpekUjian |
| Tile / Banner / Bar / Chip / Opt | Ubin / Spanduk / Bilah / Keping / Opsi |
| TermBody / CodeBox / CodeArea | IsiTerminal / KotakKode / AreaKode |
| LessonScreen / StudioScreen / ExamScreen | LayarPelajaran / LayarStudio / LayarUjian |
| MainScreen / Onboard / Tier | LayarUtama / LayarAwal / LayarTingkat |
| LearnView / MateriView / Reader | TampilanBelajar / TampilanMateri / PembacaMateri |

## Fungsi dan metode (contoh utama)

| Lama | Baru |
|---|---|
| statuses | hitung_status |
| exam_unlocks | selesai_setelah_ujian |
| run / run_detail / run_py | jalankan / jalankan_detail / jalankan_teks |
| passes | lolos |
| explain | jelaskan |
| load / save | muat / simpan |
| load_lesson / load_curriculum / load_materi | muat_pelajaran / muat_kurikulum / muat_materi |
| start_lesson / start_exam | mulai_pelajaran / mulai_ujian |
| answer() (sesi) | jawab() |
| note() (sesi) | catat_soal() |
| record() | catat() |
| advance() | maju() |
| submit() / submit_case() | kirim() / kirim_kasus() |
| execute() | jalankan_kode() |
| check_answer() | periksa_jawaban() |

## Atribut (contoh utama)

| Lama | Baru |
|---|---|
| index | indeks |
| hearts | nyawa |
| session | sesi |
| lesson | pelajaran |
| steps / step | daftar_langkah / langkah_ini |
| wrong / passed / failed / done | salah / lulus / gagal / selesai |
| accuracy | akurasi |
| time_left | sisa_waktu |

## Yang sengaja tidak diganti

- Nama API library: Textual (`on_mount`, `compose`, `render_lines`, `Button`, `Static`, dan lainnya), Rich, Pydantic, dan pytest.
- Nama file dan modul, misalnya `screens/exam.py` dan `core/sessions.py`.
- Kelas dan id CSS di `ui/app.tcss` (kecuali nama kelas tampilan yang sudah diperbarui di CSS).
- Kunci dict internal berbentuk string, misalnya `"title"` dan `"options"` di dict langkah, serta nilai status `"done"`, `"current"`, `"locked"`.
- Warna (`GREEN`, `RED`, dan lainnya) dan nilai tema di `state.json` (`dark`, `light`, `accent`).
