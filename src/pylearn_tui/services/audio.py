"""Suara buatan sendiri (nada pendek). Tanpa pemutar audio, pakai bel terminal."""
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from collections.abc import Callable
from pathlib import Path

# nama -> urutan (frekuensi Hz, detik)
TONES = {
    "correct": ((660, 0.08), (880, 0.12)),
    "incorrect": ((300, 0.12), (220, 0.18)),
    "done": ((523, 0.1), (659, 0.1), (784, 0.1), (1047, 0.2)),
}
RATE = 22050


def _wav(name: str) -> Path:
    path = Path(tempfile.gettempdir()) / f"pylearn-{name}.wav"
    if not path.exists():
        frames = bytearray()
        for freq, seconds in TONES[name]:
            count = int(RATE * seconds)
            for i in range(count):
                fade = min(1, i / 200, (count - i) / 200)
                frames += struct.pack("<h", int(9000 * fade * math.sin(2 * math.pi * freq * i / RATE)))
        with wave.open(str(path), "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(RATE)
            out.writeframes(bytes(frames))
    return path


def play(name: str, muted: bool, bell: Callable[[], None]) -> None:
    """Putar tanpa menunggu. Gagal apa pun tidak boleh menghentikan aplikasi."""
    if muted:
        return
    try:
        if sys.platform == "win32":
            import winsound

            winsound.PlaySound(str(_wav(name)), winsound.SND_FILENAME | winsound.SND_ASYNC)
            return
        player = next(filter(None, map(shutil.which, ("afplay", "paplay", "aplay"))), None)
        if player:
            subprocess.Popen([player, str(_wav(name))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
    except (OSError, RuntimeError):
        pass
    bell()
