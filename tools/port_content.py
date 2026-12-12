"""Konversi konten TS -> JSON (sekali pakai).  Pakai: python tools/port_content.py /tmp/pylearn-source
Perlu node/npx (esbuild)."""
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).parents[1] / "src/pylearn_tui/content"
SRC = Path(sys.argv[1]).resolve() / "src"
DUMP = f"""
import {{units}} from "{SRC}/data/curriculum";
import {{CLASSIC_SLIDES as c}} from "{SRC}/data/classicLessons";
import {{STUDIO_LESSONS as s}} from "{SRC}/data/studioLessons";
import {{MODULE_EXAMS as e}} from "{SRC}/data/exams";
import {{MATERI_CONTENT as t}} from "{SRC}/features/Materi/materiData";
console.log(JSON.stringify({{units,c,s,e,t}}, (k,v)=>typeof v==="function"?v.toString():v));
"""


def camel(key: str) -> str:
    return re.sub(r"[A-Z]", lambda m: "_" + m[0].lower(), key)


def conv(value):
    if isinstance(value, list):
        return [conv(v) for v in value]
    if isinstance(value, dict):
        code = ("code", "starter", "expectedOut", "playground", "exampleCode", "solutionCode")
        return {camel(k): v.split("\n") if k in code else conv(v) for k, v in value.items()}
    return value


def run_with(cases):
    return [{"type": "run_with", "vars": v, "stdout": [o]} for v, o in cases]


def call(cases):
    return [{"type": "call", "expr": e, "last_line": o} for e, o in cases]


# cek yang menjalankan ulang kode: ditulis tangan
MANUAL = {
    "u2l5": run_with([({"score": 95}, "A"), ({"score": 80}, "B"), ({"score": 50}, "C")]),
    "u2l6": run_with([({"age": 20, "has_id": True}, "Enter"), ({"age": 20, "has_id": False}, "Wait")]),
    "u2l7": [{"type": "code_contains", "any": ["not "]}] + run_with([({"banned": False}, "Play"), ({"banned": True}, "Blocked")]),
    "u2l8": run_with([({"has_key": True, "power": True}, "Open"), ({"has_key": True, "power": False}, "No Power")]),
    "u2l9": run_with([({"score": 72}, "Pass"), ({"score": 40}, "Fail")]),
    "u5l6": call([("grade(-1)", "Invalid"), ("grade(75)", "Pass"), ("grade(30)", "Fail")]),
    "u5l7": [{"type": "stdout", "equals": ["2"]}] + call([("count_high([10, 50, 90, 49])", "2")]),
}

SOLUTIONS = {
    "u1": 'item = "Espresso"\nprice_text = "15"\ndiscount = 2\nfinal_price = int(price_text) - discount\nprint(f"{item}: {final_price}")',
    "u2": 'def gate_status(age, vip):\n    if vip:\n        return "VIP"\n    if age >= 18:\n        return "Adult"\n    return "Youth"',
    "u3": "scores = [70, 55, 85]\nscores.append(100)\nscores.sort()\ntotal = sum(scores)",
    "u4": "count = 0\ntotal = 0\nfor s in [45, 72, 88, 59, 60, 95]:\n    if s >= 60:\n        count += 1\n        total += s",
    "u5": "def calc_bill(price, qty=1, discount=0):\n    return price * qty - discount",
    "u6": 'def clean_user(name):\n    return name.strip().lower().replace(" ", "_")',
    "u7": 'cart = [{"name": "pen", "price": 3, "qty": 4}, {"name": "book", "price": 10, "qty": 2}, {"name": "pen", "price": 3, "qty": 1}]\ntotal_value = 0\nseen = []\nfor item in cart:\n    total_value += item["price"] * item["qty"]\n    if item["name"] not in seen:\n        seen.append(item["name"])',
}


def value_of(js: str):
    return {"true": True, "false": False, "null": None}[js] if js in ("true", "false", "null") else ast.literal_eval(js)


def checks_of(source: str) -> list:
    """Terjemahkan fungsi cek TS yang polanya sederhana."""
    checks = []
    contains = re.findall(r"""code\.includes\(("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')\)""", source)
    if contains:
        any_of = [ast.literal_eval(c) for c in contains]
        groups = [[c] for c in any_of] if "||" in source.split(".includes")[1] else [any_of]
        checks += [{"type": "code_contains", "any": g} for g in groups]
    if calls := re.findall(r'print\((.+)\)`\);[\s\S]*?=== "(.*?)"', source):
        return checks + call(calls)
    for name, raw in re.findall(r"res\.globals\.(\w+) === (-?[\d.]+|true|false|null|\"[^\"]*\")", source):
        checks.append({"type": "global", "name": name, "equals": value_of(raw)})
    for name, raw in re.findall(r"JSON\.stringify\(res\.globals\.(\w+)\) === JSON\.stringify\((\[.*?\])\)", source):
        checks.append({"type": "global", "name": name, "equals": json.loads(raw)})
    if "res.globals.seen" in source:
        checks.append({"type": "global", "name": "seen", "equals": ["pen", "book"], "unordered": True})
    for raw in re.findall(r'(?:out|\.trim\(\)) === ("(?:[^"\\]|\\.)*")', source):
        checks.append({"type": "stdout", "equals": json.loads(raw).split("\n")})
    return checks


def write(path: str, data) -> None:
    (OUT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "d.ts").write_text(DUMP)
        subprocess.run("npx -y esbuild@0.25.0 d.ts --bundle --platform=node --charset=utf8 --log-level=error --outfile=d.js",
                       shell=True, cwd=tmp, check=True)
        d = json.loads(subprocess.check_output(["node", "d.js"], cwd=tmp))
    write("curriculum.json", [{**{k: u[k] for k in ("id", "title", "hue", "shade")},
                               "lessons": [{"id": x["id"], "title": x["title"], "is_exam": x.get("isExam", False)} for x in u["lessons"]]}
                              for u in d["units"]])
    for i, slides in d["c"].items():
        write(f"lessons/{i}.json", {"kind": "classic", "id": i, "slides": conv(slides)})
    for i, raw in d["s"].items():
        source = raw.pop("check")
        raw.pop("badge")
        success = re.search(r'ok: true, msg: ("(?:[^"\\]|\\.)*")', source)
        data = {"kind": "studio", "id": i, **conv(raw), "checks": MANUAL.get(i) or checks_of(source),
                "success_msg": json.loads(success[1]) if success else "Lulus!"}
        if i == "u1l5":  # Python asli mencetak 38.0
            data["mission_note"] = data["mission_note"].replace("38", "38.0")
            for check in data["checks"]:
                if check["type"] == "stdout":
                    check["equals"] = ["38.0"]
        write(f"lessons/{i}.json", data)
    for unit, raw in d["e"].items():
        objectives = [{"label": o["label"], "checks": checks_of(o["check"])} for o in raw.pop("objectives")]
        i = raw.pop("examLessonId")
        write(f"lessons/{i}.json", {"kind": "exam", "id": i, **conv(raw), "solution_code": SOLUTIONS[unit].split("\n"),
                                    "objectives": objectives})
    for i, topic in d["t"].items():
        write(f"materi/{i}.json", {"id": i, **conv(topic)})


if __name__ == "__main__":
    main()
