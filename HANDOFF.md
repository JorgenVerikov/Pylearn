# HANDOFF (baca ini setelah AGENTS.md)

## Status
- [x] M0 sebagian: features/**/*.tsx, CodeEditor.tsx, Code.tsx, fx.tsx belum dibaca penuh (wajib sebelum M5)
- [x] M1 model, loader, contoh konten
- [x] M2 runner, store, progress (services/audio.py belum)
- [ ] M3 core/sessions.py
- [ ] M4 ui/icons, theme, widgets, app.tcss, screens/main + learn, app.py, __main__.py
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

## Langsung kerjakan berikutnya (M3)
- core/sessions.py: classic 5 nyawa, ujian 3 nyawa + timer, studio petunjuk setelah 3x salah.
- Lompat ujian (ModuleExamPage applyPassToStore): selesaikan semua lesson unit sebelum unit target; tanpa lompat hanya id ujian.
