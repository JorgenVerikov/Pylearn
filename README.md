# pylearn-tui

Belajar Python gaya Duolingo di terminal. 7 unit, 70 lesson, 70 materi.

## Pasang dan jalankan

Butuh Python 3.11+ dan terminal minimal 80 kolom.

```bash
pip install -e .
pylearn            # atau: python -m pylearn_tui
```

## Tombol

| Tombol | Fungsi |
|---|---|
| `d` | tema gelap/terang |
| `m` | suara nyala/mati |
| `q` | keluar |
| `Esc` | tutup kartu; di lesson/ujian tekan dua kali untuk keluar |

Saat kursor ada di editor kode, huruf diketik ke editor, bukan dijalankan sebagai tombol.

## Suara

Nada dibuat sendiri. Diputar lewat `winsound` (Windows), `afplay` (macOS), `paplay`/`aplay` (Linux).
Jika tidak ada pemutar, dipakai bel terminal.

## Data

Progres disimpan di `state.json` pada folder data pengguna (platformdirs).

## Keamanan

Runner bukan sandbox keamanan penuh. Jangan jalankan kode dari sumber yang tidak dipercaya.

## Pengembangan

```bash
pip install -e ".[dev]" && pytest
```
