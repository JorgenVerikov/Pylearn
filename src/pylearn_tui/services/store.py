"""Menyimpan dan membaca data pengguna (progres, nama, tema) ke file JSON."""
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from platformdirs import user_data_dir

# Warna aksen yang bisa dipilih di Pengaturan
AKSEN = {
    "red": "#ff4b4b",
    "orange": "#ff9600",
    "amber": "#e0a000",
    "green": "#1b8fcd",
    "teal": "#14b8a6",
    "blue": "#fece37",
    "indigo": "#6366f1",
    "purple": "#a855f7",
    "pink": "#f472b6",
    "rose": "#f43f5e",
}


@dataclass
class DataPengguna:
    """Data yang disimpan untuk satu pengguna."""
    completed: list[str] = field(default_factory=list)  # id pelajaran yang selesai
    name: str = ""
    onboarded: bool = False
    theme: str = "dark"
    accent: str = "blue"


def lokasi_bawaan() -> Path:
    """Lokasi file simpanan bawaan (folder data pengguna di sistem operasi)."""
    return Path(user_data_dir("pylearn-tui")) / "state.json"


def muat(path: Path | None = None) -> DataPengguna:
    """Membaca data dari file. Kalau file tidak ada atau rusak, pakai data kosong."""
    if path is None:
        path = lokasi_bawaan()

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        awal = asdict(DataPengguna())

        # Ambil nilai dari file hanya kalau tipenya sama dengan nilai bawaan
        nilai = {}
        for kunci, nilai_awal in awal.items():
            value = raw.get(kunci)
            if type(value) is type(nilai_awal):
                nilai[kunci] = value
            else:
                nilai[kunci] = nilai_awal
        return DataPengguna(**nilai)
    except (OSError, ValueError, AttributeError):
        return DataPengguna()


def simpan(state: DataPengguna, path: Path | None = None) -> None:
    """Menyimpan data ke file.

    Ditulis dulu ke file sementara supaya file asli tidak rusak kalau
    program berhenti di tengah penulisan.
    """
    if path is None:
        path = lokasi_bawaan()

    path.parent.mkdir(parents=True, exist_ok=True)
    sementara = path.with_suffix(".tmp")
    teks = json.dumps(asdict(state), ensure_ascii=False, indent=2)
    sementara.write_text(teks, encoding="utf-8")
    sementara.replace(path)
