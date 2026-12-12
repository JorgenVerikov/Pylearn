# HANDOFF (baca ini setelah AGENTS.md)

## Status
- [x] M0 sebagian: features/**/*.tsx, CodeEditor.tsx, Code.tsx, fx.tsx belum dibaca penuh (wajib sebelum M5)
- [x] M1 model, loader, contoh konten
- [x] M2 runner, store, progress (services/audio.py belum)
- [x] M3 core/sessions.py
- [x] M4 ui jalur belajar (tab Materi/Pengaturan dan tombol kartu masih placeholder)
- [ ] M5 lesson  - [ ] M6 exam  - [ ] M7 materi, settings, onboarding
- [ ] M8 tools/port_content.py (70 lesson + 70 materi)  - [ ] M9 polish

## Cara lanjut
    git clone https://github.com/LilYoopug/pylearn-prototype.git /tmp/pylearn-source
    pip install -e ".[dev]" && pytest
Acuan UI: docs/reference/learn_path_v2.py. Aturan dan bentuk cek: docs/REPO_AUDIT.md. Keputusan: docs/DECISIONS.md.

## Catatan untuk M8
- Konversi data TS: bundel dengan esbuild lalu jalankan di node (cek TS berupa fungsi, terjemahkan manual ke `checks`).
- 35 studio + 7 ujian. Ujian tidak punya solution_code, tulis sendiri.
- u1l5: harapan output 38.0 (bukan 38).


## Berikutnya: M5
- Buat ui/screens/lesson.py di atas core/sessions.py; sambungkan di MainScreen.card_go (tile.lesson_id, tile.jump_to; simpan self.held sebelum action_close_card).
- Baru ada konten u1l1 dan u1l6; konversi sisanya (M8) bisa dimajukan.
- Baca dulu ClassicLessonPage.tsx, MateriKodeLessonPage.tsx, CodeEditor.tsx, Code.tsx.
