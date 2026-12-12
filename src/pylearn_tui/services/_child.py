"""Dijalankan sebagai proses terpisah: kode pelajar lewat stdin, hasil JSON lewat stdout."""
import builtins
import contextlib
import io
import json
import sys
import traceback

ALLOWED = "print len range int float str bool abs round sum min max enumerate list any all type".split()


def main() -> None:
    code = sys.stdin.read()
    env = {"__builtins__": {n: getattr(builtins, n) for n in ALLOWED}}
    out = io.StringIO()
    error = None
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, "<pelajar>", "exec"), env)
    except SyntaxError as e:
        error = (type(e).__name__, e.msg, e.lineno)
    except BaseException as e:
        lines = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == "<pelajar>"]
        error = (type(e).__name__, str(e), lines[-1] if lines else None)
    values = {}
    for name, value in env.items():
        if name != "__builtins__":
            with contextlib.suppress(TypeError, ValueError, RecursionError):
                json.dumps(value)
                values[name] = value
    json.dump({"output": out.getvalue()[:20000], "error": error, "globals": values}, sys.stdout)


main()
