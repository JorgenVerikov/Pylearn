# Sistem desain TUI
Acuan tunggal: `reference/learn_path_v2.py`. Jika dokumen ini berbeda, kode referensi yang menang.

- Warna gelap: primary #1cb0f6, success #58cc02, background #131f24, surface #1f2f37, panel #37464f.
  Terang: textual-light. Aksen: 10 warna dari store.ts.
- Ikon: fungsi bentuk + icon() kuadran 2x2. Tanpa emoji atau aset gambar.
- Widget: Tile(Button), Banner(Button), LessonCard(Vertical), hlink/vlink(Static).
- Jalur: grid 5 kolom @15 sel (ubin, link, ubin, link, ubin); lebar kolom 77, banner 75, kartu 61.
- Ubin tertahan memakai "-active" bawaan Button. Escape atau klik luar menutup kartu.
- Nav bawah tinggi 8, tiga tombol ikon; Footer menampilkan key binding. Minimal 80 kolom.
