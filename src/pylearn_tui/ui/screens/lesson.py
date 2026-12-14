"""Layar pelajaran: pelajaran klasik (slide), pelajaran studio (misi coding), dan hasilnya."""
import random

from rich.text import Text
from textual import on
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen, Screen
from textual.widgets import Button, Label, Static, TextArea

from pylearn_tui.content.loader import muat_kurikulum
from pylearn_tui.core.models import PETUNJUK_DI, SOLUSI_DI
from pylearn_tui.core.sessions import SesiKlasik, SesiStudio
from pylearn_tui.services.runner import jalankan_detail, jalankan_interaktif, periksa
from pylearn_tui.ui.icons import IKON, ikon
from pylearn_tui.ui.theme import BLUE, GREEN, NAVY, OK, RED, WHITE, YELLOW
from pylearn_tui.ui.widgets import (
    Bilah, Keping, BarisIsian, AreaKode, Opsi, KotakKeluaran, IsiTerminal, kotak_kode, panel_kode, jalankan_di_panel, bilah_atas, warnai_kode,
)

# Warna angka pada kotak statistik, dipilih lewat kode satu huruf
WARNA_STATISTIK = {
    "g": OK,
    "u": GREEN,
    "b": BLUE,
    "r": RED,
    "y": YELLOW,
    "n": "#ffffff",
}


# --------------------------------------------------------------------------- #
# Fungsi pembuat widget untuk halaman hasil dan review
# --------------------------------------------------------------------------- #
def kotak_statistik(big, small, color_key, glif):
    """Kotak statistik: ikon, angka besar, dan keterangan kecil."""
    teks = Text.assemble(
        (f"{glif}\n", "bold italic #8fa8bf"),
        (f"{big}\n", f"bold {WARNA_STATISTIK[color_key]}"),
        (small, "bold #8fa8bf"),
        justify="center",
    )
    return Static(teks, classes=f"stat {color_key}")


def gabung_data(data, kode):
    """Kode lengkap: baris data terkunci diikuti kode."""
    return f"{data}\n{kode}" if data else kode


def kartu_ulasan(nomor, item, penjelasan=True):
    """Kartu review satu soal.

    `item` adalah dict dengan kunci: question, mine, right, ok, why, code (daftar_cek untuk soal coding).
    """
    ok = item["ok"]

    # Baris judul: nomor + pertanyaan, dan label Benar / Salah
    if ok:
        penilaian = Static("Benar", classes="pill")
    else:
        penilaian = Static("Salah", classes="pill bad")
    soal = Static(Text(f"{nomor}. {item['question']}", style="bold"), classes="q")
    anak = [Horizontal(soal, penilaian, classes="qhead")]

    if item.get("code"):
        # Soal coding: tampilkan kode, hasil testcase, dan solusi
        jawabanku = str(item["mine"])
        data = item["data"]
        anak.append(kartu_kode("Kode Kamu", gabung_data(data, jawabanku), salin=False))

        output_tag = "Benar" if ok else None
        anak.append(kartu_keluaran(">_ Output Kamu", jalankan_detail(jawabanku, data, item.get("masukan"))[0], output_tag))

        solusi = str(item["right"])
        anak.append(kartu_kode("Solusi Referensi", gabung_data(data, solusi), salin=False))
        anak.append(kartu_keluaran(">_ Target Output", jalankan_detail(solusi, data, item.get("masukan"))[0]))
    else:
        # Soal biasa: tampilkan jawaban kamu dan jawaban yang benar
        warna_jawabanku = OK if ok else RED
        anak.append(Static(Text.assemble(("JAWABAN KAMU\n", warna_jawabanku), warnai_kode(str(item["mine"]))), classes="ans"))
        anak.append(Static(Text.assemble(("JAWABAN YANG BENAR\n", OK), warnai_kode(str(item["right"]))), classes="ans"))

    if penjelasan:
        anak.append(Static(Text(item["why"]), classes="why"))

    return Vertical(*anak, classes="card")


def kartu_kode(judul, kode, salin=True):
    """Panel kode dengan judul dan (opsional) tombol Salin."""
    kepala_kartu = [Static(judul, classes="kick-sm"), Static(classes="grow")]
    if salin:
        tombol = Button("Salin", classes="mini txt")
        tombol.kode = kode
        kepala_kartu.append(tombol)
    return Vertical(Horizontal(*kepala_kartu, classes="cardhead hdr"), kotak_kode(kode), classes="panel")


def kartu_keluaran(judul, teks, tag=None):
    """Panel output. Kalau ada `tag`, judulnya diberi label kecil di kanan."""
    if tag:
        kepala = Horizontal(
            Static(judul, classes="kick-sm"),
            Static(classes="grow"),
            Static(tag, classes="pill"),
            classes="cardhead hdr",
        )
    else:
        kepala = Static(judul, classes="outhead")

    teks_isi = teks.rstrip() or "(tidak ada output)"
    isi = Static(Text(teks_isi, style="bold #bcd9f2"), classes="outbody")
    return Vertical(kepala, isi, classes="panel")


def kartu_galat(daftar_galat):
    """Membuat satu kartu untuk setiap error di riwayat. `errors` berisi (kapan, error)."""
    for nomor, (kapan, error) in enumerate(daftar_galat, 1):
        if "Jalankan" in kapan:
            color = YELLOW
        else:
            color = RED

        kepala_kartu = Horizontal(
            Static(Text(f"{kapan} · Baris {error['line']}", style=f"bold {color}")),
            Static(Text(f"#{nomor}", style="dim"), classes="rnum"),
            classes="errhead",
        )
        pesan = Static(Text(f"Baris {error['line']}: {error['kind']}: {error['msg']}", style="bold"))
        reason = Static(Text(error["why"], style="#bcd9f2"))
        yield Vertical(kepala_kartu, pesan, reason, classes="card")


def judul_pelajaran(id_pelajaran):
    """Mencari judul pelajaran berdasarkan id-nya."""
    for unit in muat_kurikulum():
        for pelajaran in unit.daftar_pelajaran:
            if pelajaran.id == id_pelajaran:
                return pelajaran.judul


def acak(daftar, tolak=None):
    """Salinan `daftar` dengan urutan diacak.

    Isi file konten selalu menulis jawaban benar di depan; kalau urutannya dibawa
    mentah ke layar, jawabannya tinggal ditebak dari posisi. `tolak` = urutan yang
    tidak boleh muncul (mis. susunan yang kebetulan sudah benar).
    """
    hasil = list(daftar)
    for _ in range(20):
        random.shuffle(hasil)
        if tolak is None or hasil[:len(tolak)] != list(tolak):
            break
    return hasil


def ke_langkah(slide):
    """Mengubah satu slide/soal menjadi dict "langkah" yang mudah dipakai layar pelajaran.

    Kunci yang selalu ada : type, why, prompt, good
    - study  : title, text, code
    - choice : code, options, answer (nomor pilihan yang benar)
    - cloze  : pre, post, chips, answer, code
    - arrange: tokens, answer (daftar potongan)
    - code   : checks, start, goal
    """
    langkah = {
        "type": slide.jenis,
        "why": getattr(slide, "penjelasan", None) or "",
        "prompt": getattr(slide, "soal", ""),
        "good": "Tepat!",  # pesan saat jawaban benar
    }

    if slide.jenis == "study":
        teks = slide.isi
        if slide.tips:
            teks += f"\n\n{slide.tips}"
        langkah["title"] = slide.judul
        langkah["text"] = teks
        langkah["code"] = slide.kode

    elif slide.jenis == "choice":
        langkah["code"] = slide.kode or ""
        pilihan = acak(slide.opsi)
        langkah["options"] = pilihan
        langkah["answer"] = pilihan.index(slide.jawaban)

    elif slide.jenis == "cloze":
        daftar_baris = slide.kode.split("\n")

        # Cari baris yang berisi bagian kosong ___
        blank_line = 0
        for nomor, baris in enumerate(daftar_baris):
            if "___" in baris:
                blank_line = nomor
                break

        # Pisahkan teks sebelum dan sesudah ___
        pre, post = daftar_baris[blank_line].split("___", 1)

        # Baris lain (selain baris kosong) ditampilkan sebagai kotak kode terpisah
        other_lines = daftar_baris[:blank_line] + daftar_baris[blank_line + 1:]
        langkah["pre"] = pre
        langkah["post"] = post
        langkah["chips"] = acak(slide.opsi)
        langkah["answer"] = slide.jawaban
        langkah["code"] = slide.kode if other_lines else ""

    elif slide.jenis == "arrange":
        langkah["tokens"] = acak(slide.potongan, tolak=slide.jawaban)
        langkah["answer"] = slide.jawaban

    else:  # slide kode
        langkah["checks"] = slide.daftar_cek
        langkah["data"] = slide.data
        langkah["masukan"] = slide.masukan
        langkah["start"] = slide.awal
        langkah["prompt"] = slide.soal
        langkah["goal"] = slide.tujuan

    return langkah


def teks_nyawa(nyawa):
    """Teks ikon hati + jumlah nyawa."""
    return ikon("heart", RED) + Text(f" {nyawa}", style=f"bold {RED}")


class MixinSalin:
    """Tambahan untuk layar yang punya tombol 'Salin' (kelas 'mini')."""

    @on(Button.Pressed, ".mini")
    def tombol_salin(self, event):
        kode = getattr(event.button, "kode", None)
        if kode is not None:
            try:
                self.app.copy_to_clipboard(kode)
            except Exception:
                pass  # tidak semua terminal mendukung clipboard
            self.app.notify("Kode disalin")


# --------------------------------------------------------------------------- #
# Dialog konfirmasi keluar
# --------------------------------------------------------------------------- #
class DialogKeluar(ModalScreen):
    """Dialog: yakin ingin keluar dari pelajaran? (hasilnya True = keluar)."""

    def compose(self) -> ComposeResult:
        with Vertical(id="dlg"):
            yield Static(ikon("info", YELLOW), classes="bigicon")
            yield Label("Tunggu! Progres pelajaran ini akan hilang jika kamu keluar sekarang", classes="h1 c")
            yield Button("LANJUT BELAJAR", variant="primary", id="stay")
            yield Button("AKHIRI PELAJARAN", id="quit")

    @on(Button.Pressed, "#stay")
    def tetap(self):
        self.dismiss(False)

    @on(Button.Pressed, "#quit")
    def keluar(self):
        self.dismiss(True)


def tanya_keluar(screen):
    """Menampilkan dialog keluar; kalau pelajar setuju, layar `screen` ditutup."""
    def after_answer(leave):
        if leave:
            screen.app.pop_screen()

    screen.app.push_screen(DialogKeluar(), after_answer)


# --------------------------------------------------------------------------- #
# Pelajaran klasik
# --------------------------------------------------------------------------- #
class LayarPelajaran(Screen):
    """Layar pelajaran klasik: menampilkan satu slide per langkah."""

    def __init__(self, pelajaran):
        super().__init__()
        self.pelajaran = pelajaran

        if pelajaran:
            self.sesi = SesiKlasik(pelajaran)
            self.daftar_langkah = [ke_langkah(slide) for slide in pelajaran.daftar_slide]
        else:  # dipakai oleh ExamScreen, yang mengisi sendiri
            self.sesi = None
            self.daftar_langkah = []

        self.pilihan = None        # nomor pilihan yang dipilih (pilihan ganda)
        self.isian = None       # potongan yang dipilih (isian)
        self.susunan = []          # potongan yang sudah disusun (susun kode)
        self.tersedia = []         # potongan yang masih tersedia (susun kode)
        self.fase = "answer"  # "answer" = menjawab, "feedback" = melihat hasil jawaban

    @property
    def nomor(self):
        """Nomor langkah saat ini."""
        return self.sesi.indeks

    @property
    def nyawa(self):
        return self.sesi.nyawa

    @property
    def langkah_ini(self):
        """Dict langkah yang sedang ditampilkan."""
        return self.current

    def compose(self) -> ComposeResult:
        with Vertical(classes="col"):
            yield Horizontal(bilah_atas(), Bilah(id="lbar"), Static(id="lheart"), classes="topbar")
            yield VerticalScroll(id="lbody")
        with Container(id="lfoot"):
            with Horizontal(id="lin"):
                with Vertical(id="fbtext"):
                    yield Label(id="fb-title")
                    yield Static(id="fb-msg")
                yield Button("", id="lgo", variant="primary")

    async def on_mount(self):
        await self.tampilkan()

    # ---- Menampilkan langkah ----
    async def tampilkan(self):
        """Menampilkan langkah saat ini sesuai jenisnya."""
        langkah = self.daftar_langkah[self.nomor]
        self.current = langkah
        jenis_langkah = langkah["type"]

        # Reset keadaan
        self.pilihan = None
        self.isian = None
        self.fase = "answer"
        self.susunan = []
        self.tersedia = list(langkah.get("tokens", []))

        footer = self.query_one("#lfoot")
        footer.remove_class("ok", "bad")
        self.query_one("#lbar", Bilah).value = self.nomor / len(self.daftar_langkah)
        self.query_one("#lheart", Static).update(teks_nyawa(self.nyawa))

        # Tombol utama: label dan status aktif sesuai jenis langkah
        tombol_lanjut = self.query_one("#lgo", Button)
        tombol_lanjut.variant = "primary"
        if jenis_langkah == "study":
            tombol_lanjut.label = "PAHAM, LANJUT"
        else:
            tombol_lanjut.label = "PERIKSA"
        tombol_lanjut.disabled = jenis_langkah not in ("study", "code")

        isi = self.query_one("#lbody")
        await isi.remove_children()

        daftar_widget = []

        if jenis_langkah == "study":
            daftar_widget = [
                Label(langkah["title"], classes="h1"),
                Static(langkah["text"], classes="sub"),
                kotak_kode(langkah["code"]),
                Button(ikon("play", WHITE) + Text("  Jalankan Contoh"), classes="run-ex"),
                KotakKeluaran(classes="outbox hidden"),
            ]

        elif jenis_langkah == "choice":
            daftar_widget = [Label(langkah["prompt"], classes="h1")]
            if langkah["code"]:
                daftar_widget.append(kotak_kode(langkah["code"]))
            for nomor, opsi in enumerate(langkah["options"]):
                daftar_widget.append(Opsi(opsi, nomor))

        elif jenis_langkah == "cloze":
            daftar_widget = [Label(langkah["prompt"], classes="h1")]
            if langkah["code"]:
                daftar_widget.append(kotak_kode(langkah["code"]))
            daftar_widget.append(self.baris_isian())
            chips = [Keping(teks, teks) for teks in langkah["chips"]]
            daftar_widget.append(Horizontal(*chips, classes="chips"))

        elif jenis_langkah == "arrange":
            daftar_widget = [
                Label(langkah["prompt"], classes="h1"),
                Static("Ketuk potongan sesuai urutan", classes="sub"),
                Horizontal(id="ans", classes="chips line"),
                Horizontal(id="pool", classes="chips"),
            ]

        elif jenis_langkah == "code":
            daftar_widget = [
                Label(langkah["prompt"], classes="h1"),
                Static(Text(langkah["goal"]), classes="sub"),
                AreaKode(langkah["start"], data=langkah["data"], id="editor", show_line_numbers=True),
                Button(ikon("play", NAVY) + Text("  JALANKAN"), id="ed-run", variant="primary"),
                KotakKeluaran(classes="outbox hidden", id="ed-out"),
            ]

        await isi.mount(*daftar_widget)

        if jenis_langkah == "arrange":
            await self.gambar_ulang_susun()
        if jenis_langkah == "code":
            self.query_one("#editor", TextArea).focus()

    def baris_isian(self):
        """Satu baris kode dengan bagian kosong yang bisa diisi."""
        langkah = self.langkah_ini
        if self.isian:
            blank = Static(warnai_kode(self.isian), id="blank", classes="filled")
        else:
            blank = Static("____", id="blank", classes="")

        return BarisIsian(
            Static("1", classes="cl-num"),
            Static(warnai_kode(langkah["pre"].rstrip()), classes="cl-txt"),
            blank,
            Static(warnai_kode(langkah["post"]), classes="cl-txt"),
            classes="clozeline",
        )

    async def gambar_ulang_susun(self):
        """Menggambar ulang potongan jawaban (atas) dan potongan tersedia (bawah)."""
        baris_jawaban = self.query_one("#ans")
        baris_tersedia = self.query_one("#pool")
        await baris_jawaban.remove_children()
        await baris_tersedia.remove_children()
        await baris_jawaban.mount(*[Keping(teks, teks) for teks in self.susunan])
        await baris_tersedia.mount(*[Keping(teks, teks) for teks in self.tersedia])
        self.query_one("#lgo", Button).disabled = not self.susunan

    # ---- Input pengguna ----
    @on(Button.Pressed, "#lx")
    def tekan_tutup(self):
        tanya_keluar(self)

    @on(Button.Pressed, ".run-ex")
    def jalankan_contoh(self, event):
        """Menjalankan contoh kode pada slide materi lalu menampilkan outputnya."""
        box = event.button.parent.query_one(".outbox", KotakKeluaran)
        jalankan_di_panel(box, self.langkah_ini["code"])

    @on(Button.Pressed, "#ed-run")
    def jalankan_editor(self):
        """Menjalankan kode di editor soal coding."""
        box = self.query_one("#ed-out", KotakKeluaran)
        kode = self.query_one("#editor", AreaKode).kode_pelajar
        jalankan_di_panel(box, kode, self.langkah_ini["data"])
        self.query_one("#lgo", Button).disabled = False

    @on(Button.Pressed, ".opt")
    def pilih(self, event):
        """Memilih satu jawaban pilihan ganda."""
        if self.fase != "answer":
            return
        self.pilihan = event.button.indeks
        for opsi in self.query(Opsi):
            if opsi is event.button:
                opsi.variant = "primary"
            else:
                opsi.variant = "default"
        self.query_one("#lgo", Button).disabled = False

    @on(Button.Pressed, ".chip")
    async def tekan_keping(self, event):
        """Menekan potongan: mengisi bagian kosong, atau memindahkan potongan susunan."""
        if self.fase != "answer":
            return

        jenis_langkah = self.langkah_ini["type"]
        value = event.button.value

        if jenis_langkah == "cloze":
            self.isian = value
            self.query_one("#blank", Static).update(warnai_kode(self.isian))
            self.query_one("#blank").add_class("filled")
            self.query_one("#lgo", Button).disabled = False

        elif jenis_langkah == "arrange":
            if event.button.parent.id == "pool":
                # Dari daftar tersedia pindah ke susunan jawaban
                self.tersedia.remove(value)
                self.susunan.append(value)
            else:
                # Dari susunan jawaban kembali ke daftar tersedia
                self.susunan.remove(value)
                self.tersedia.append(value)
            await self.gambar_ulang_susun()

    @on(TextArea.Changed, "#editor")
    def diedit(self, event):
        self.query_one("#lgo", Button).disabled = False

    def periksa_jawaban(self):
        """Memeriksa jawaban pelajar.

        Mengembalikan (benar_atau_tidak, jawaban_pelajar, catatan, error).
        """
        langkah = self.langkah_ini
        jenis_langkah = langkah["type"]
        catatan = langkah["good"]
        error = None

        if jenis_langkah == "choice":
            ok = self.pilihan == langkah["answer"]
            jawabanku = langkah["options"][self.pilihan]
        elif jenis_langkah == "cloze":
            ok = self.isian == langkah["answer"]
            jawabanku = self.isian
        elif jenis_langkah == "arrange":
            ok = self.susunan == langkah["answer"]
            jawabanku = " ".join(self.susunan)
        else:  # soal coding
            jawabanku = self.query_one("#editor", AreaKode).kode_pelajar
            hasil = periksa(langkah["checks"], jawabanku, langkah["data"], langkah.get("masukan"))
            ok = all(h.lolos for h in hasil)
            _, error, _ = jalankan_detail(jawabanku, langkah["data"], langkah.get("masukan"))
            if error:
                catatan = error["why"] or error["msg"]

        return ok, jawabanku, catatan, error

    @on(Button.Pressed, "#lgo")
    async def lanjut(self):
        """Tombol utama: PERIKSA, LANJUT, atau PAHAM."""
        langkah = self.langkah_ini
        jenis_langkah = langkah["type"]

        # Sudah melihat hasil, atau slide materi: langsung lanjut
        if self.fase == "feedback" or jenis_langkah == "study":
            await self.maju()
            return

        ok, jawabanku, catatan, error = self.periksa_jawaban()
        self.catat(jawabanku, ok)

        # Soal coding yang salah: pelajar boleh mencoba lagi, cukup tampilkan peringatan
        if jenis_langkah == "code" and not ok and not self.sesi.gagal:
            self.query_one("#lheart", Static).update(teks_nyawa(self.nyawa))
            if error:
                pesan = catatan
            else:
                pesan = langkah["why"]
            self.app.notify(pesan, severity="warning", markup=False)
            return

        # Tampilkan hasil jawaban di bilah bawah
        self.fase = "feedback"
        footer = self.query_one("#lfoot")
        footer.add_class("ok" if ok else "bad")

        if ok:
            self.query_one("#fb-title", Label).update("Benar!")
            self.query_one("#fb-msg", Static).update(catatan)
        else:
            self.query_one("#fb-title", Label).update("Kurang tepat")
            self.query_one("#fb-msg", Static).update(langkah["why"])

        tombol_lanjut = self.query_one("#lgo", Button)
        tombol_lanjut.label = "LANJUT"
        tombol_lanjut.variant = "success" if ok else "error"
        self.query_one("#lheart", Static).update(teks_nyawa(self.nyawa))

        # Pilihan ganda: warnai pilihan benar (hijau) dan pilihan salah (merah)
        if jenis_langkah == "choice":
            for opsi in self.query(Opsi):
                if opsi.indeks == langkah["answer"]:
                    opsi.variant = "success"
                elif opsi.indeks == self.pilihan:
                    opsi.variant = "error"
                else:
                    opsi.variant = "default"

    def catat(self, jawabanku, ok):
        """Mencatat jawaban ke sesi."""
        self.sesi.catat_soal(jawabanku, ok)
        self.sesi.jawaban(ok)

    async def maju(self):
        """Pindah ke langkah berikutnya, layar hasil, atau layar gagal."""
        sesi = self.sesi

        if self.langkah_ini["type"] == "study" and self.fase == "answer":
            sesi.maju()

        if sesi.gagal:
            # Diimpor di sini (bukan di atas file) supaya tidak saling impor dengan exam.py
            from pylearn_tui.ui.screens.exam import LayarGagalUjian

            pelajaran = self.pelajaran

            def try_again():
                self.app.switch_screen(LayarPelajaran(pelajaran))

            self.app.switch_screen(LayarGagalUjian(
                "Nyawa Habis", "Pelajari lagi materinya, lalu coba lagi.", try_again, "ULANGI",
            ))
        elif sesi.selesai:
            self.app.switch_screen(LayarHasil(self.pelajaran, sesi))
        else:
            await self.tampilkan()


# --------------------------------------------------------------------------- #
# Hasil pelajaran klasik
# --------------------------------------------------------------------------- #
class LayarHasil(Screen):
    """Layar hasil setelah menyelesaikan pelajaran klasik."""

    def __init__(self, pelajaran, sesi):
        super().__init__()
        self.pelajaran = pelajaran

        self.salah = 0
        self.daftar_hasil = []
        for item in sesi.ulasan:
            self.salah += item.salah
            self.daftar_hasil.append({
                "question": item.soal,
                "mine": item.jawaban,
                "right": item.jawaban_benar,
                "ok": item.lulus and not item.salah,
                "why": item.penjelasan or "",
                "code": item.daftar_cek,
                "data": item.data,
                "masukan": item.masukan,
            })

    def on_mount(self):
        self.app.tandai_selesai([self.pelajaran.id])

    def compose(self) -> ComposeResult:
        daftar_hasil = self.daftar_hasil
        total = len(daftar_hasil)

        coba_pertama = 0  # jumlah soal yang langsung benar
        for item in daftar_hasil:
            if item["ok"]:
                coba_pertama += 1

        if total:
            akurasi = round(100 * coba_pertama / total)
        else:
            akurasi = 100

        if self.salah:
            subjudul = f"Ada {self.salah} percobaan salah pada sesi ini."
        else:
            subjudul = "Sempurna, tanpa salah!"

        with Vertical(classes="col"):
            with VerticalScroll():
                yield Static(ikon("trophy", GREEN), classes="bigicon")
                yield Label(f"{judul_pelajaran(self.pelajaran.id)} selesai", classes="h1 c")
                yield Label(subjudul, classes="sub c")

                with Horizontal(classes="stats"):
                    yield kotak_statistik(f"{akurasi}%", "Akurasi\n", "g", IKON["target"])
                    yield kotak_statistik(f"{coba_pertama}/{total}", "Langsung\nbenar", "u", IKON["check"])
                    yield kotak_statistik(str(self.salah), "Percobaan\nsalah", "r", IKON["cross"])

                yield Label("Review Hasil Jawaban", classes="card-title pad")
                for nomor, item in enumerate(daftar_hasil, 1):
                    yield kartu_ulasan(nomor, item)

                yield Horizontal(
                    Button("KEMBALI", id="res-retry"),
                    Button("LANJUT", id="res-next", variant="primary"),
                    classes="two end",
                )

    @on(Button.Pressed, "#res-retry")
    def kembali(self):
        self.app.pop_screen()

    @on(Button.Pressed, "#res-next")
    def berikutnya(self):
        self.app.lanjut_berikutnya(self.pelajaran.id)


# --------------------------------------------------------------------------- #
# Pelajaran studio (misi coding)
# --------------------------------------------------------------------------- #
class LayarStudio(MixinSalin, Screen):
    """Layar pelajaran studio: tab Materi (penjelasan + misi) dan tab Kode (editor)."""

    def __init__(self, pelajaran):
        super().__init__()
        self.pelajaran = pelajaran
        self.sesi = SesiStudio()
        self.daftar_galat = []   # riwayat error: daftar (kapan, error)
        self.last_out = ""

        # Gabungkan paragraf penjelasan dan poin-poin menjadi satu teks
        paragraphs = list(pelajaran.paragraf_belajar)
        for bullet in pelajaran.poin:
            paragraphs.append("• " + bullet)

        self.isi = {
            "title": pelajaran.judul,
            "example": pelajaran.kode_contoh,
            "mission": pelajaran.teks_misi,
            "expect": pelajaran.catatan_misi,
            "data": pelajaran.data,
            "masukan": pelajaran.masukan,
            "start": pelajaran.awal,
            "solution": pelajaran.kode_solusi,
            "hint": pelajaran.teks_petunjuk,
            "text": "\n\n".join(paragraphs),
        }

    @property
    def salah(self):
        """Jumlah percobaan salah."""
        return self.sesi.salah

    def compose(self) -> ComposeResult:
        d = self.isi

        with Vertical(classes="col wide"):
            bilah = Bilah()
            bilah.value = 0.35
            yield Horizontal(bilah_atas(), bilah, classes="topbar")

            with Horizontal(id="stabs"):
                yield Button("Materi", id="tab-learn", variant="primary")
                yield Button("Kode", id="tab-code")

            with Horizontal(id="sgrid"):
                # Tab Materi
                with VerticalScroll(id="pane-learn", classes="pane"):
                    with Vertical(classes="lesson"):
                        yield Static(ikon("book", BLUE) + Text(f"  {d['title']}", style="bold"))
                        yield Static(d["text"], classes="sub pad")
                        yield panel_kode("Contoh · python", d["example"])
                    with Vertical(classes="mission"):
                        yield Label("Misi", classes="kick")
                        yield Static(d["mission"])
                        yield Static(d["expect"], classes="sub pad")
                    yield Label("BANTUAN & PETUNJUK", classes="kick pad helphead")
                    yield Static(id="hint-card", classes="card")
                    yield Static(id="sol-card", classes="card")

                # Tab Kode
                with VerticalScroll(id="pane-code", classes="pane off"):
                    with Vertical(classes="card edcard"):
                        yield Horizontal(
                            Static("script.py", classes="fname"),
                            Static(classes="grow"),
                            Button("Salin", id="s-copy", classes="mini txt"),
                            Button("Reset", id="s-reset", classes="mini txt"),
                            classes="cardhead",
                        )
                        yield AreaKode(d["start"], data=d["data"], id="sed", show_line_numbers=True)
                        yield Static("Baris 1, Kol 1 · 4 baris", id="spos", classes="sub")
                        yield Horizontal(
                            Button(ikon("play", NAVY) + Text("  JALANKAN"), id="s-run", variant="primary"),
                            Button(ikon("check", NAVY) + Text("  KIRIM"), id="s-send", variant="primary"),
                            classes="two",
                        )
                    with Vertical(id="sterm", classes="term"):
                        yield Static(">_ Terminal", classes="outhead")
                        yield IsiTerminal("Tekan Jalankan untuk melihat output programmu.", id="tout")

    def on_mount(self):
        self.perbarui_bantuan()
        self.query_one("#sed", TextArea).focus()

    # ---- Kartu petunjuk dan solusi ----
    def teks_bantuan(self, name, buka_di, content, kode=False):
        """Teks kartu bantuan: terkunci (dengan hitungan mundur) atau terbuka (dengan isinya)."""
        sisa = buka_di - self.salah
        teks = Text()

        if sisa > 0:
            # Masih terkunci
            teks.append(f" {IKON['lock']}  {name}", style="bold")
            teks.append("   ")
            teks.append("▬ " * min(self.salah, buka_di), style=f"bold {YELLOW}")
            teks.append("▭ " * sisa, style="dim")
            teks.append(f"\n   {sisa} percobaan salah lagi untuk membuka", style="dim")
        else:
            # Sudah terbuka
            teks.append(f" {IKON['check']}  {name}\n", style=f"bold {GREEN}")
            if kode:
                for baris in warnai_kode(content).split("\n", allow_blank=True):
                    teks.append("   ")
                    teks.append_text(baris)
                    teks.append("\n")
                teks.rstrip()
            else:
                teks.append("   " + content.replace("\n", "\n   "))
        return teks

    def perbarui_bantuan(self):
        """Memperbarui kartu Petunjuk dan Solusi sesuai jumlah percobaan salah."""
        petunjuk = self.teks_bantuan("Petunjuk", PETUNJUK_DI, self.isi["hint"])
        solusi = self.teks_bantuan("Solusi", SOLUSI_DI, self.isi["solution"], kode=True)
        self.query_one("#hint-card", Static).update(petunjuk)
        self.query_one("#sol-card", Static).update(solusi)

    # ---- Input pengguna ----
    @on(Button.Pressed, "#lx")
    def tekan_tutup(self):
        tanya_keluar(self)

    @on(Button.Pressed, "#tab-learn, #tab-code")
    def ganti_tab(self, event):
        """Berpindah antara tab Materi dan tab Kode."""
        tampil_kode = event.button.id == "tab-code"

        self.query_one("#pane-learn").set_class(tampil_kode, "off")
        self.query_one("#pane-code").set_class(not tampil_kode, "off")

        if tampil_kode:
            self.query_one("#tab-code", Button).variant = "primary"
            self.query_one("#tab-learn", Button).variant = "default"
        else:
            self.query_one("#tab-code", Button).variant = "default"
            self.query_one("#tab-learn", Button).variant = "primary"

    @on(TextArea.SelectionChanged, "#sed")
    def posisi(self, event):
        """Menampilkan posisi kursor dan jumlah baris."""
        baris, kol = event.selection.end
        line_count = event.text_area.document.line_count
        self.query_one("#spos", Static).update(f"Baris {baris + 1}, Kol {kol + 1} · {line_count} baris")

    @on(Button.Pressed, "#s-copy")
    def salin(self):
        try:
            self.app.copy_to_clipboard(self.query_one("#sed", TextArea).text)
        except Exception:
            pass  # tidak semua terminal mendukung clipboard
        self.app.notify("Kode disalin")

    @on(Button.Pressed, "#s-reset")
    def atur_ulang(self):
        self.query_one("#sed", AreaKode).muat(self.isi["data"], self.isi["start"])

    def jalankan_kode(self, kapan):
        """Menjalankan kode di editor lalu menampilkan hasilnya di terminal.

        Mengembalikan (output, error).
        """
        kode = self.query_one("#sed", AreaKode).kode_pelajar
        self.query_one("#tout", IsiTerminal).berhenti()
        keluaran, error, _ = jalankan_detail(kode, self.pelajaran.data, self.pelajaran.masukan)
        self.last_code = kode
        if error:
            error["line"] += self.query_one("#sed", AreaKode).terkunci
        self.last_out = keluaran

        self.query_one("#sterm").set_class(bool(error), "err")
        self.query_one("#tout", IsiTerminal).tampilkan(keluaran, error)

        if error:
            self.daftar_galat.append((kapan, error))
        return keluaran, error

    @on(Button.Pressed, "#s-run")
    def tekan_jalankan(self):
        area = self.query_one("#sed", AreaKode)
        kode, galat_baris = area.kode_pelajar, area.terkunci
        panel = self.query_one("#tout", IsiTerminal)

        def jalan(masukan):
            keluaran, error, butuh = jalankan_interaktif(kode, self.pelajaran.data, masukan)
            if error:
                error["line"] += galat_baris
                self.daftar_galat.append(("Saat Jalankan", error))
            self.last_code, self.last_out = kode, keluaran
            self.query_one("#sterm").set_class(bool(error), "err")
            panel.tampilkan(keluaran or ("Menunggu ketikan..." if butuh else ""), error)
            return butuh

        panel.mulai(jalan)

    @on(Button.Pressed, "#s-send")
    def kirim(self):
        """Mengirim jawaban: jalankan kode lalu periksa semua pengecekan."""
        keluaran, error = self.jalankan_kode("Saat Kirim")
        kode = self.last_code
        daftar_hasil = periksa(self.pelajaran.daftar_cek, kode, self.pelajaran.data, self.pelajaran.masukan)
        lulus = all(h.lolos for h in daftar_hasil)

        self.sesi.kirim(lulus)

        if lulus:
            self.app.tandai_selesai([self.pelajaran.id])
            self.app.switch_screen(LayarHasilStudio(self.pelajaran, self.isi, kode, keluaran, self.salah, self.daftar_galat))
            return

        if not error:
            self.query_one("#tout", IsiTerminal).tampilkan(keluaran, None, catatan="Belum sesuai dengan misi.")
            self.query_one("#sterm").add_class("err")

        self.perbarui_bantuan()
        self.app.notify("Belum tepat, coba lagi.", severity="warning")


class LayarHasilStudio(MixinSalin, Screen):
    """Layar hasil setelah menyelesaikan pelajaran studio."""

    def __init__(self, pelajaran, d, kode, keluaran, salah, daftar_galat):
        super().__init__()
        self.pelajaran = pelajaran
        self.isi = d
        self.kode = kode
        self.keluaran = keluaran
        self.salah = salah
        self.daftar_galat = daftar_galat

    def compose(self) -> ComposeResult:
        d = self.isi
        akurasi = max(0, 100 - 15 * self.salah)

        if self.salah:
            subjudul = (f"Selesai setelah {self.salah} percobaan salah. "
                        "Bandingkan kodemu dengan solusi dan cek riwayat error di bawah.")
        else:
            subjudul = "Sempurna, langsung benar! Bandingkan kodemu dengan solusi di bawah."

        with Vertical(classes="col"):
            with VerticalScroll():
                yield Static(ikon("trophy", GREEN), classes="bigicon")
                yield Label(f"{d['title']} selesai", classes="h1 c")
                yield Label(subjudul, classes="sub c")

                with Horizontal(classes="stats"):
                    yield kotak_statistik(f"{akurasi}%", "Akurasi", "g", IKON["target"])
                    yield kotak_statistik(f"{self.salah}x", "Percobaan\nsalah", "r", IKON["cross"])
                    yield kotak_statistik(str(len(self.daftar_galat)), "Riwayat\nerror", "y", IKON["info"])

                yield Label("Perbandingan Kode", classes="card-title pad")
                yield kartu_kode("Kode Kamu · script.py", gabung_data(d["data"], self.kode))
                yield kartu_keluaran(">_ Output Kodemu", self.keluaran, "Benar")
                yield kartu_kode("Solusi Referensi", gabung_data(d["data"], d["solution"]))
                yield kartu_keluaran(">_ Output Benar", jalankan_detail(d["solution"], d["data"], d.get("masukan"))[0])

                yield Horizontal(
                    Label("Riwayat Salah & Error", classes="card-title"),
                    Static(classes="grow"),
                    Static(f"{self.salah}x salah", classes="pill bad"),
                    classes="cardhead pad rwh",
                )

                if self.daftar_galat:
                    yield from kartu_galat(self.daftar_galat)
                else:
                    pesan = Text(f"{IKON['check']}  Tidak ada error sebelumnya.", style=f"bold {GREEN}")
                    yield Static(pesan, classes="card")

                yield Horizontal(
                    Button("KEMBALI", id="sr-retry"),
                    Button("LANJUT", id="sr-next", variant="primary"),
                    classes="two end",
                )

    @on(Button.Pressed, "#sr-retry")
    def kembali(self):
        self.app.pop_screen()

    @on(Button.Pressed, "#sr-next")
    def berikutnya(self):
        self.app.lanjut_berikutnya(self.pelajaran.id)
