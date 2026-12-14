"""Titik masuk aplikasi: dijalankan lewat perintah `pylearn`."""
from pylearn_tui.app import PyLearn


def utama() -> None:
    """Membuat aplikasi lalu menjalankannya."""
    PyLearn().run()


if __name__ == "__main__":
    utama()
