"""Jalankan kode pelajar (subprocess + timeout) dan nilai cek deklaratif. Bukan sandbox keamanan penuh."""
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pylearn_tui.core import models as m

CHILD = Path(__file__).with_name("_child.py")


@dataclass
class RunResult:
    ok: bool
    output: str = ""
    error: str | None = None
    error_line: int | None = None
    explanation: str | None = None
    globals: dict[str, Any] = field(default_factory=dict)


def explain(kind: str, message: str) -> str:
    if kind in ("IndentationError", "TabError"):
        return "Python mengelompokkan blok seperti if, for, dan def menggunakan spasi yang konsisten (biasanya 4 spasi), bukan kurung kurawal."
    if kind == "SyntaxError" and "':'" in message:
        return "Di Python, pernyataan pembuka blok (if, elif, else, for, while, def) wajib diakhiri titik dua (:)."
    return {
        "TypeError": "Kamu mencampur tipe data yang tidak cocok—misalnya menjumlahkan int dan str. Ubah dulu dengan int() atau str().",
        "NameError": "Python tidak menemukan nama variabel atau fungsi itu. Cek ejaan atau pastikan sudah diisi sebelum dipakai.",
        "IndexError": "Ingat, index list di Python mulai dari 0, jadi list berisi 3 item hanya punya index 0, 1, dan 2.",
        "ZeroDivisionError": "Pembagian atau modulo dengan 0 tidak terdefinisi—periksa pembaginya dulu dengan if.",
    }.get(kind, "Periksa baris yang ditandai untuk salah ketik, titik dua yang hilang, atau tanda kutip/kurung yang tidak berpasangan.")


def run(code: str, timeout: float = 2.0) -> RunResult:
    try:
        proc = subprocess.run([sys.executable, "-I", "-X", "utf8", str(CHILD)], input=code,
                              capture_output=True, encoding="utf-8", timeout=timeout)
        data = json.loads(proc.stdout)
    except subprocess.TimeoutExpired:
        return RunResult(False, error="Waktu habis: mungkin ada loop tanpa akhir.")
    except json.JSONDecodeError:
        return RunResult(False, error="Kode tidak bisa dijalankan.")
    result = RunResult(data["error"] is None, data["output"].strip(), globals=data["globals"])
    if data["error"]:
        kind, message, line = data["error"]
        result.error, result.error_line = f"{kind}: {message}", line
        result.explanation = explain(kind, message)
    return result


def passes(check: m.Check, code: str, result: RunResult) -> bool:
    match check:
        case m.CodeContains():
            return any(text in code for text in check.any)
        case m.Stdout():
            return result.ok and result.output == check.equals.strip()
        case m.Global():
            if not result.ok or check.name not in result.globals:
                return False
            got, want = result.globals[check.name], check.equals
            if check.unordered and isinstance(got, list):
                return sorted(map(repr, got)) == sorted(map(repr, want))
            # type() ikut dicek agar True tidak dianggap sama dengan 1
            return got == want and isinstance(got, bool) == isinstance(want, bool)
        case m.RunWith():
            body = code
            for name in check.vars:
                body = re.sub(rf"(?m)^[ \t]*{re.escape(name)}[ \t]*=(?!=).*$", "", body)
            head = "".join(f"{k} = {v!r}\n" for k, v in check.vars.items())
            again = run(head + body)
            return again.ok and again.output == check.stdout.strip()
        case m.Call():
            again = run(f"{code}\nprint({check.expr})")
            return again.ok and again.output.splitlines()[-1:] == [check.last_line]
    return False
