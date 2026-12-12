# HANDOFF (baca ini setelah AGENTS.md)

## Status
- [x] M0 sebagian: features/**/*.tsx, CodeEditor.tsx, Code.tsx, fx.tsx belum dibaca penuh (wajib sebelum M5)
- [x] M1 model, loader, contoh konten
- [x] M2 runner, store, progress
- [x] M3 core/sessions.py
- [x] M4 ui jalur belajar (tab Materi/Pengaturan dan tombol kartu masih placeholder)
- [x] M5 lesson (halaman review jawaban belum)
- [x] M6 exam
- [x] M7 materi, settings, onboarding materi, settings, onboarding
- [x] M8 konversi 70 lesson + 70 materi (tools/port_content.py)
- [x] M9 pesan terminal sempit, halaman review, README

## Cara lanjut
    git clone https://github.com/LilYoopug/pylearn-prototype.git /tmp/pylearn-source
    pip install -e ".[dev]" && pytest
Acuan UI: docs/reference/learn_path_v2.py. Aturan dan bentuk cek: docs/REPO_AUDIT.md. Keputusan: docs/DECISIONS.md.

Tanpa audio (permintaan user). Jangan ditambahkan lagi.

## Sisa (opsional)
- Belum dicek di terminal asli: tampilan halaman review.
- Belum ada: tombol "Lanjut ke lesson berikutnya" di halaman review.
- Belum dibandingkan visual dengan aslinya: layar M5/M6; CodeEditor.tsx, Code.tsx, MateriKodeLessonPage.tsx belum dibaca penuh.
