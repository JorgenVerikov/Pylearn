# HANDOFF (baca ini setelah AGENTS.md)

## Status
- [x] M0 sebagian: features/**/*.tsx, CodeEditor.tsx, Code.tsx, fx.tsx belum dibaca penuh (wajib sebelum M5)
- [x] M1 model, loader, contoh konten
- [x] M2 runner, store, progress (services/audio.py belum)
- [x] M3 core/sessions.py
- [x] M4 ui jalur belajar (tab Materi/Pengaturan dan tombol kartu masih placeholder)
- [x] M5 lesson (halaman review jawaban belum)
- [x] M6 exam
- [ ] M7 materi, settings, onboarding
- [ ] M8 tools/port_content.py (70 lesson + 70 materi)  - [ ] M9 polish

## Cara lanjut
    git clone https://github.com/LilYoopug/pylearn-prototype.git /tmp/pylearn-source
    pip install -e ".[dev]" && pytest
Acuan UI: docs/reference/learn_path_v2.py. Aturan dan bentuk cek: docs/REPO_AUDIT.md. Keputusan: docs/DECISIONS.md.

## Catatan untuk M8
- Konversi data TS: bundel dengan esbuild lalu jalankan di node (cek TS berupa fungsi, terjemahkan manual ke `checks`).
- 35 studio + 7 ujian. Ujian tidak punya solution_code, tulis sendiri.
- u1l5: harapan output 38.0 (bukan 38).


## Berikutnya: M8 dulu (agar semua lesson bisa dimainkan), lalu M7 dan M9
- M8: tools/port_content.py. Terjemahkan fungsi cek TS ke `checks` (bentuk di REPO_AUDIT bagian 9); tambah tests/content/test_links.py dan test_solutions.py. 6 solusi ujian (u2-u7) harus ditulis.
- M7: materi (daftar, pembaca, playground), settings (nama, tema, aksen, reset), onboarding (TIERS). Baca halaman aslinya dulu.
- M9: audio, pesan terminal < 80 kolom, halaman review, README.
- Belum dicek: isi CodeEditor.tsx, Code.tsx, MateriKodeLessonPage.tsx secara penuh; layar M5/M6 belum dibandingkan visual dengan aslinya.
