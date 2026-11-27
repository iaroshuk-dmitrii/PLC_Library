#!/usr/bin/env python3
# encoding: utf-8
# st_to_md.py
# plc_src/*.st (результат export_plc_src.py) -> markdown-файлы для graphify.
#
# graphify не умеет разбирать Structured Text, зато хорошо работает с
# markdown-документами и ссылками между ними. Скрипт для каждого .st файла
# создаёт .md с:
#   - паспортом (тип, устройство, путь),
#   - описанием из комментария в начале декларации,
#   - интерфейсом (VAR_INPUT / VAR_OUTPUT / VAR_IN_OUT, экземпляры FB, члены DUT/GVL),
#   - связями: EXTENDS / IMPLEMENTS, используемые типы, вызовы функций и методов,
#     вызовы экземпляров FB, чтение/запись GVL, прочие ссылки на объекты проекта,
#     "кем используется" (обратные ссылки),
#   - разделами для METHOD / PROPERTY / ACTION с собственными связями.
# Связи оформлены как markdown-ссылки на соседние .md -- по ним graphify строит рёбра.
#
# Запускается ОБЫЧНЫМ Python 3 (не внутри CODESYS):
#   python st_to_md.py                      # plc_src -> plc_graph_md рядом
#   python st_to_md.py D:\proj\plc_src      # вход указан явно
#   python st_to_md.py plc_src -o out_dir   # выходная папка
#   python st_to_md.py --code               # дополнительно включить исходный код в .md
#
# Выходная папка пересоздаётся при каждом запуске (удаляется только если её
# создал сам скрипт -- по файлу-маркеру .st_to_md_output).

from __future__ import print_function
import argparse
import io
import os
import re
import shutil
import sys
from collections import OrderedDict

MARKER = ".st_to_md_output"

# Тот же паспорт, что пишет export_plc_src.py / читает import_plc_src.py
HEADER_RE = re.compile(
    r"^\(\*[ \t]*\n"
    r"=+[ \t]*\n"
    r"[ \t]*Project[ \t]*:[ \t]*(?P<project>[^\n]*?)[ \t]*\n"
    r"[ \t]*Device[ \t]*:[ \t]*(?P<device>[^\n]*?)[ \t]*\n"
    r"[ \t]*Path[ \t]*:[ \t]*(?P<path>[^\n]*?)[ \t]*\n"
    r"[ \t]*Name[ \t]*:[ \t]*(?P<name>[^\n]*?)[ \t]*\n"
    r"[ \t]*Type[ \t]*:[ \t]*(?P<type>[^\n]*?)[ \t]*\n"
    r"=+[ \t]*\n"
    r"[ \t]*\*\)[ \t]*\n",
    re.MULTILINE,
)
IMPL_MARKER_RE = re.compile(r"\(\*\s*-{3,}\s*IMPLEMENTATION\s*-{3,}\s*\*\)")

END_KEYWORDS = {
    "PROGRAM": "END_PROGRAM",
    "FUNCTION_BLOCK": "END_FUNCTION_BLOCK",
    "FUNCTION": "END_FUNCTION",
    "INTERFACE": "END_INTERFACE",
    "METHOD": "END_METHOD",
    "PROPERTY": "END_PROPERTY",
    "ACTION": "END_ACTION",
}
POU_TYPES = ("PROGRAM", "FUNCTION_BLOCK", "FUNCTION", "INTERFACE")

PRIMITIVES = set("""
BOOL BYTE WORD DWORD LWORD SINT USINT INT UINT DINT UDINT LINT ULINT REAL LREAL
STRING WSTRING TIME LTIME DATE DT TOD LDT LTOD LDATE ARRAY OF POINTER TO REFERENCE
REF ANY ANY_NUM ANY_INT ANY_REAL ANY_BIT ANY_STRING ANY_DATE ANY_DERIVED
ANY_ELEMENTARY ANY_MAGNITUDE __XWORD __UXINT __XINT UNION STRUCT CONSTANT AT TRUE FALSE
""".split())

IFACE_SECTIONS = ("VAR_INPUT", "VAR_OUTPUT", "VAR_IN_OUT", "VAR_GLOBAL", "STRUCT")

# ---------------------------------------------------------------- разбор текста

TOKEN_RE = re.compile(
    r"'(?:\$.|[^'$\n])*'|\"(?:\$.|[^\"$\n])*\"|\(\*.*?\*\)|//[^\n]*|\{[^}]*\}",
    re.S,
)


def clean(text):
    """Выбрасывает комментарии, прагмы и содержимое строк (сохраняя переводы строк)."""
    def repl(m):
        s = m.group(0)
        if s[0] in "'\"":
            return "''"
        return "\n" * s.count("\n") if s.startswith(("(*", "//")) else " "
    return TOKEN_RE.sub(repl, text)


def read_text(path):
    # newline="" -- без универсальной трансляции: лишние \r (\r\r\n) просто выбрасываем,
    # как normalize_newlines в import_plc_src.py
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        return f.read().replace("\r", "")


def split_body(body, type_label):
    """-> (declaration, implementation). Зеркало parse_block_text из import_plc_src.py."""
    body = body.strip("\n")
    kw = END_KEYWORDS.get(type_label)
    if kw:
        body = re.sub(r"\n\s*" + re.escape(kw) + r"\s*$", "", body, count=1)
    if type_label == "ACTION":
        parts = body.split("\n", 1)
        return "", (parts[1] if len(parts) > 1 else "")
    m = IMPL_MARKER_RE.search(body)
    if m:
        return body[:m.start()].strip("\n"), body[m.end():].strip("\n")
    return body, ""


def parse_file(path):
    raw = read_text(path)
    ms = list(HEADER_RE.finditer(raw))
    blocks = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(raw)
        h = m.groupdict()
        t = h["type"].strip()
        decl, impl = split_body(raw[m.end():end], t)
        blocks.append({
            "project": h["project"].strip(), "device": h["device"].strip(),
            "path": h["path"].strip(), "name": h["name"].strip(),
            "type": t, "decl": decl, "impl": impl,
        })
    return blocks


VAR_SECTION_RE = re.compile(
    r"^(VAR(?:_[A-Z_]+)?)((?:\s+(?:CONSTANT|PERSISTENT|RETAIN|NON_RETAIN))*)\s*$", re.I)
STRUCT_OPEN_RE = re.compile(r"(?:^|:)\s*STRUCT\s*$", re.I)
DECL_RE = re.compile(
    r"^([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*(?:AT\s+\S+\s*)?:\s*(.*?)\s*;?\s*$")


def parse_vars(decl_c):
    """-> [(секция, имя, тип)] из очищенной декларации."""
    out, section = [], None
    for line in decl_c.split("\n"):
        s = line.strip()
        if not s:
            continue
        up = s.upper()
        if up.startswith("END_VAR") or up.startswith("END_STRUCT"):
            section = None
            continue
        m = VAR_SECTION_RE.match(s)
        if m:
            mods = " ".join(m.group(2).upper().split())
            section = m.group(1).upper() + ((" " + mods) if mods else "")
            continue
        if STRUCT_OPEN_RE.search(s):
            section = "STRUCT"
            continue
        if section:
            dm = DECL_RE.match(s)
            if dm:
                type_str = dm.group(2).split(":=")[0].strip()
                for n in dm.group(1).split(","):
                    out.append((section, n.strip(), type_str))
    return out


def parse_enum(decl_c):
    m = re.search(r"\bTYPE\s+[\w.]+\s*:\s*\(", decl_c, re.I)
    if not m:
        return None
    depth, i, start = 1, m.end(), m.end()
    while i < len(decl_c) and depth:
        if decl_c[i] == "(":
            depth += 1
        elif decl_c[i] == ")":
            depth -= 1
        i += 1
    inner, members, level, cur = decl_c[start:i - 1], [], 0, ""
    for ch in inner + ",":
        if ch == "(":
            level += 1
        elif ch == ")":
            level -= 1
        if ch == "," and level == 0:
            mm = re.match(r"\s*([A-Za-z_]\w*)", cur)
            if mm:
                members.append(mm.group(1))
            cur = ""
        else:
            cur += ch
    return members


def parse_header(decl_c, type_label):
    kw = "TYPE" if type_label == "DUT" else type_label
    if kw in ("GVL", "ACTION"):
        return {}
    for line in decl_c.split("\n"):
        s = line.strip()
        if not s or not re.match(r"^" + kw + r"\b", s, re.I):
            continue
        h = {"extends": None, "implements": [], "returns": None}
        m = re.search(r"\bEXTENDS\s+([\w.]+)", s, re.I)
        if m:
            h["extends"] = m.group(1)
        m = re.search(r"\bIMPLEMENTS\s+([^;]+)", s, re.I)
        if m:
            h["implements"] = [x.strip() for x in m.group(1).split(",") if x.strip()]
        if kw in ("FUNCTION", "METHOD", "PROPERTY"):
            m = re.match(r"^\w+(?:\s+(?:ABSTRACT|FINAL|PUBLIC|PRIVATE|PROTECTED|INTERNAL))*"
                         r"\s+[\w.]+\s*:\s*(.+?)\s*;?\s*$", s, re.I)
            if m:
                h["returns"] = m.group(1)
        return h
    return {}


def leading_comment(decl_raw):
    m = re.search(r"\b(?:VAR(?:_[A-Z_]+)?|STRUCT)\b", decl_raw, re.I)
    head = decl_raw[:m.start()] if m else decl_raw
    parts = []
    for cm in re.finditer(r"\(\*(.*?)\*\)|//([^\n]*)", head, re.S):
        t = (cm.group(1) or cm.group(2) or "").strip()
        if t:
            parts.append(" ".join(t.split()))
    return " ".join(parts)[:600]


def type_tokens(type_str):
    s = re.sub(r"\[[^\]]*\]", " ", type_str)
    s = re.sub(r"\([^)]*\)", " ", s)
    return re.findall(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", s)


def object_kind(block):
    t = block["type"]
    if t == "DUT":
        c = clean(block["decl"])
        if re.search(r"\bSTRUCT\b", c, re.I):
            return "STRUCT"
        if parse_enum(c) is not None:
            return "ENUM"
        if re.search(r"\bUNION\b", c, re.I):
            return "UNION"
        return "ALIAS"
    return t


# ---------------------------------------------------------------- реестр и связи

def slug(s):
    return re.sub(r"[^\w\- ]", "", s.lower()).replace(" ", "-")


def lookup(registry, name, device):
    cands = registry.get(name.lower().split(".")[-1])
    if not cands:
        return None
    for e in cands:
        if e["device"] == device:
            return e
    for e in cands:
        if e["device"] == "-":
            return e
    return cands[0]


def resolve_type_entry(type_str, registry, device):
    for tok in type_tokens(type_str):
        if tok.upper() in PRIMITIVES:
            continue
        e = lookup(registry, tok, device)
        if e:
            return e
    return None


class Rel(object):
    def __init__(self):
        self.extends = OrderedDict()
        self.implements = OrderedDict()
        self.types = OrderedDict()
        self.calls = OrderedDict()    # (md, label) -> (entry, label, anchor, "call"|"invoke")
        self.gvl_r = OrderedDict()    # md -> [entry, OrderedDict(vars)]
        self.gvl_w = OrderedDict()
        self.refs = OrderedDict()
        self.external = OrderedDict()

    def merge(self, o):
        self.extends.update(o.extends)
        self.implements.update(o.implements)
        self.types.update(o.types)
        self.calls.update(o.calls)
        self.refs.update(o.refs)
        self.external.update(o.external)
        for mine, theirs in ((self.gvl_r, o.gvl_r), (self.gvl_w, o.gvl_w)):
            for md, (e, vs) in theirs.items():
                mine.setdefault(md, [e, OrderedDict()])[1].update(vs)

    def entries(self):
        for coll in (self.extends, self.implements, self.types, self.refs):
            for e in coll.values():
                yield e
        for e, _l, _a, _k in self.calls.values():
            yield e
        for coll in (self.gvl_r, self.gvl_w):
            for e, _vs in coll.values():
                yield e


GVL_REF_RE = re.compile(r"(?<![\w.])([A-Za-z_]\w*)\.([A-Za-z_]\w*)")
GVL_CALL_RE = re.compile(r"(?<![\w.])([A-Za-z_]\w*)\.([A-Za-z_]\w*)\^?\.([A-Za-z_]\w*)\s*\(")
METHOD_CALL_RE = re.compile(r"(?<![\w.])([A-Za-z_]\w*)\^?\.([A-Za-z_]\w*)\s*\(")
PLAIN_CALL_RE = re.compile(r"(?<![\w.])([A-Za-z_]\w*)\s*\(")
BARE_RE = re.compile(r"(?<![\w.])([A-Za-z_]\w*)")
WRITE_TAIL_RE = re.compile(r"(?:\s*\[[^\]]*\]|\s*\^|\s*\.\w+)*\s*:=")


def analyze_block(b, registry, gvl_index, self_entry, owner_vars, base_entry):
    device = b["device"]
    decl_c, impl_c = clean(b["decl"]), clean(b["impl"])
    vars_ = parse_vars(decl_c)
    varmap = dict(owner_vars)
    for _s, n, t in vars_:
        varmap[n.lower()] = t
    info = {"kind": object_kind(b), "vars": vars_, "varmap": varmap,
            "desc": leading_comment(b["decl"]), "enum": None, "returns": None,
            "base_entry": base_entry, "rel": Rel()}
    rel = info["rel"]
    covered = set([self_entry["md_rel"]])

    def global_var(lname):
        """Кандидаты (gvl_entry, имя, тип) для переменной, вызванной БЕЗ квалификатора GVL."""
        cands = gvl_index.get(lname) or []
        same = [c for c in cands if c[0]["device"] == device]
        return same or [c for c in cands if c[0]["device"] == "-"]

    def add_call(e, label, anchor, kind):
        if e["md_rel"] == self_entry["md_rel"]:
            return
        rel.calls[(e["md_rel"], label)] = (e, label, anchor, kind)
        covered.add(e["md_rel"])

    # --- заголовок: EXTENDS / IMPLEMENTS / return type
    h = parse_header(decl_c, b["type"])
    info["returns"] = h.get("returns")
    if h.get("extends"):
        e = lookup(registry, h["extends"], device)
        if e:
            rel.extends[e["md_rel"]] = e
            info["base_entry"] = e
            covered.add(e["md_rel"])
        else:
            rel.external[h["extends"]] = True
    for name in h.get("implements", []):
        e = lookup(registry, name, device)
        if e:
            rel.implements[e["md_rel"]] = e
            covered.add(e["md_rel"])
        else:
            rel.external[name] = True
    if info["kind"] == "ENUM":
        info["enum"] = parse_enum(decl_c)

    # --- типы в декларациях
    type_strs = [t for _s, _n, t in vars_]
    if info["returns"]:
        type_strs.append(info["returns"])
    for ts in type_strs:
        for tok in type_tokens(ts):
            if tok.upper() in PRIMITIVES:
                continue
            e = lookup(registry, tok, device)
            if e:
                if e["md_rel"] != self_entry["md_rel"]:
                    rel.types[e["md_rel"]] = e
                    covered.add(e["md_rel"])
            else:
                rel.external[tok] = True

    # --- вызовы
    for m in PLAIN_CALL_RE.finditer(impl_c):
        name = m.group(1)
        if name.lower() in varmap:                       # вызов экземпляра FB: inst(...)
            e = resolve_type_entry(varmap[name.lower()], registry, device)
            if e:
                add_call(e, name, None, "invoke")
        elif global_var(name.lower()):                   # глобальный экземпляр без квалификатора
            e = resolve_type_entry(global_var(name.lower())[0][2], registry, device)
            if e:
                add_call(e, name, None, "invoke")
        else:
            e = lookup(registry, name, device)
            if e and e["kind"] in ("FUNCTION", "PROGRAM", "FUNCTION_BLOCK"):
                add_call(e, e["name"], None, "call")

    for m in METHOD_CALL_RE.finditer(impl_c):            # inst.Method(...), SUPER^.Method(...)
        inst, meth = m.group(1), m.group(2)
        li = inst.lower()
        e = None
        if li == "super":
            e = info["base_entry"]
        elif li != "this":
            t = varmap.get(li)
            if t is None and global_var(li):
                t = global_var(li)[0][2]
            e = resolve_type_entry(t, registry, device) if t else None
        if e:
            add_call(e, "%s.%s" % (e["name"], meth), "method-" + slug(meth), "call")

    for m in GVL_CALL_RE.finditer(impl_c):               # GVL.inst.Method(...)
        g = lookup(registry, m.group(1), device)
        if g and g["kind"] == "GVL":
            t = g["gvl_vars"].get(m.group(2).lower())
            e = resolve_type_entry(t, registry, device) if t else None
            if e:
                add_call(e, "%s.%s" % (e["name"], m.group(3)),
                         "method-" + slug(m.group(3)), "call")

    # --- глобальные переменные
    for text, allow_w in ((decl_c, False), (impl_c, True)):
        for m in GVL_REF_RE.finditer(text):
            g = lookup(registry, m.group(1), device)
            if not g or g["kind"] != "GVL" or g["md_rel"] == self_entry["md_rel"]:
                continue
            covered.add(g["md_rel"])
            is_w = allow_w and WRITE_TAIL_RE.match(text, m.end())
            target = rel.gvl_w if is_w else rel.gvl_r
            target.setdefault(g["md_rel"], [g, OrderedDict()])[1][m.group(2)] = True

    # --- глобальные переменные БЕЗ квалификатора (GVL без qualified_only).
    # Локальные переменные/параметры (varmap) перекрывают глобальные.
    for text, allow_w in ((decl_c, False), (impl_c, True)):
        for m in BARE_RE.finditer(text):
            ln = m.group(1).lower()
            if ln in varmap:
                continue
            for g, vname, _t in global_var(ln):
                if g["md_rel"] == self_entry["md_rel"]:
                    continue
                covered.add(g["md_rel"])
                is_w = allow_w and WRITE_TAIL_RE.match(text, m.end())
                target = rel.gvl_w if is_w else rel.gvl_r
                target.setdefault(g["md_rel"], [g, OrderedDict()])[1][vname] = True

    # --- прочие упоминания объектов проекта (enum/struct в коде и т.п.)
    for tok in sorted(set(re.findall(r"[A-Za-z_]\w*", decl_c + "\n" + impl_c))):
        e = registry.get(tok.lower()) and lookup(registry, tok, device)
        if e and e["md_rel"] not in covered:
            rel.refs[e["md_rel"]] = e
    return info


# ---------------------------------------------------------------- вывод markdown

def md_link(text, from_md, entry, anchor=None):
    url = os.path.relpath(entry["md_rel"], os.path.dirname(from_md) or ".")
    url = url.replace(os.sep, "/").replace(" ", "%20")
    if anchor:
        url += "#" + anchor
    return "[%s](%s)" % (text, url)


def rel_lines(rel, from_md):
    L = []

    def lnk(e):
        return md_link("`%s`" % e["name"], from_md, e)

    if rel.extends:
        L.append("- Extends: " + ", ".join(lnk(e) for e in rel.extends.values()))
    if rel.implements:
        L.append("- Implements: " + ", ".join(lnk(e) for e in rel.implements.values()))
    if rel.types:
        L.append("- Uses types: " + ", ".join(lnk(e) for e in rel.types.values()))
    calls = [v for v in rel.calls.values() if v[3] == "call"]
    if calls:
        L.append("- Calls: " + ", ".join(md_link("`%s`" % lb, from_md, e, an)
                                          for e, lb, an, _k in calls))
    inv = [v for v in rel.calls.values() if v[3] == "invoke"]
    if inv:
        L.append("- Invokes FB instances: " + ", ".join(
            "`%s` (%s)" % (lb, lnk(e)) for e, lb, _an, _k in inv))
    for title, coll in (("Reads globals", rel.gvl_r), ("Writes globals", rel.gvl_w)):
        if coll:
            L.append("- %s: " % title + ", ".join(
                "%s (%s)" % (lnk(e), ", ".join("`%s`" % v for v in vs))
                for e, vs in coll.values()))
    if rel.refs:
        L.append("- Also references: " + ", ".join(
            "%s (%s)" % (lnk(e), e["kind"]) for e in rel.refs.values()))
    if rel.external:
        L.append("- External/library types: " + ", ".join("`%s`" % n for n in rel.external))
    return L


def iface_lines(info, is_sub):
    groups = OrderedDict()
    for sec, n, t in info["vars"]:
        base = sec.split(" ")[0]
        if is_sub:
            show = base in ("VAR_INPUT", "VAR_OUTPUT", "VAR_IN_OUT")
        else:
            show = (base in IFACE_SECTIONS or info["kind"] in ("GVL", "STRUCT")
                    or any(tok.upper() not in PRIMITIVES for tok in type_tokens(t)))
        if show:
            groups.setdefault(sec, []).append("`%s : %s`" % (n, " ".join(t.split())))
    L = ["- %s: %s" % (sec, ", ".join(items)) for sec, items in groups.items()]
    if info["enum"]:
        L.append("- Enum members: " + ", ".join("`%s`" % m for m in info["enum"]))
    return L


def code_block(b):
    code = b["decl"] + ("\n\n" + b["impl"] if b["impl"].strip() else "")
    return ["", "### Code", "", "```pascal", code, "```"]


def render_file(fi, infos, total, used_by, with_code):
    md = fi["md_rel"]
    main = fi["blocks"][0]
    minfo = infos[0]
    L = ["# %s" % main["name"], "",
         "- Kind: %s" % minfo["kind"],
         "- Project: %s" % main["project"],
         "- Device: %s" % main["device"],
         "- Path: %s" % main["path"],
         "- Source file: `%s`" % fi["src"]]
    if minfo["desc"]:
        L += ["", "Description: " + minfo["desc"]]
    if minfo["returns"]:
        L += ["", "Returns: `%s`" % minfo["returns"]]

    L += ["", "## Relations", ""]
    rl = rel_lines(total, md)
    ub = used_by.get(md)
    if ub:
        rl.append("- Used by: " + ", ".join(md_link("`%s`" % e["name"], md, e)
                                           for e in ub.values()))
    L += rl or ["- (no links to other project objects found)"]

    il = iface_lines(minfo, False)
    if il:
        L += ["", "## Interface", ""] + il
    if with_code:
        L += code_block(main)

    for b, info in zip(fi["blocks"][1:], infos[1:]):
        L += ["", "## %s %s" % (b["type"], b["name"]), ""]
        if info["desc"]:
            L += ["Description: " + info["desc"], ""]
        if info["returns"]:
            L.append("- Returns: `%s`" % info["returns"])
        L += iface_lines(info, True)
        L += rel_lines(info["rel"], md)
        if with_code:
            L += code_block(b)
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- main

def find_st_files(root):
    res = []
    for dirpath, _d, files in os.walk(root):
        for fn in files:
            if fn.lower().endswith(".st"):
                res.append(os.path.join(dirpath, fn))
    return sorted(res)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="plc_src (.st) -> markdown для graphify")
    ap.add_argument("input", nargs="?", default="plc_src", help="папка plc_src (по умолчанию ./plc_src)")
    ap.add_argument("-o", "--output", default=None, help="выходная папка (по умолчанию plc_graph_md рядом с входной)")
    ap.add_argument("--code", action="store_true", help="включать исходный код в .md")
    args = ap.parse_args()

    in_root = os.path.abspath(args.input)
    if not os.path.isdir(in_root):
        print("ОШИБКА: папка не найдена: %s" % in_root)
        return 1
    out_root = os.path.abspath(args.output or os.path.join(os.path.dirname(in_root), "plc_graph_md"))

    # 1) разбор файлов и реестр объектов
    files, registry = [], {}
    for path in find_st_files(in_root):
        blocks = parse_file(path)
        if not blocks:
            print("  (пропущено, паспорт не найден): %s" % path)
            continue
        src = os.path.relpath(path, in_root).replace(os.sep, "/")
        md_rel = os.path.splitext(src)[0] + ".md"
        m = blocks[0]
        entry = {"name": m["name"], "kind": object_kind(m), "device": m["device"],
                 "md_rel": md_rel, "gvl_vars": {}, "gvl_names": {},
                 "qualified_only": bool(re.search(r"qualified_only", m["decl"], re.I))}
        if entry["kind"] == "GVL":
            for _s, n, t in parse_vars(clean(m["decl"])):
                entry["gvl_vars"][n.lower()] = t
                entry["gvl_names"][n.lower()] = n
        registry.setdefault(m["name"].lower(), []).append(entry)
        files.append({"src": src, "md_rel": md_rel, "blocks": blocks, "entry": entry})

    # индекс глобальных переменных для обращений без квалификатора
    # (GVL с атрибутом qualified_only в индекс не попадают -- там голое имя недопустимо)
    gvl_index = {}
    for cands in registry.values():
        for e in cands:
            if e["kind"] == "GVL" and not e["qualified_only"]:
                for ln, t in e["gvl_vars"].items():
                    gvl_index.setdefault(ln, []).append((e, e["gvl_names"][ln], t))

    # 2) анализ связей
    analyzed, used_by = [], {}
    for fi in files:
        infos, owner_vars, base = [], {}, None
        for idx, b in enumerate(fi["blocks"]):
            info = analyze_block(b, registry, gvl_index, fi["entry"], owner_vars if idx else {}, base)
            if idx == 0:
                owner_vars, base = info["varmap"], info["base_entry"]
            infos.append(info)
        total = Rel()
        for info in infos:
            total.merge(info["rel"])
        analyzed.append((fi, infos, total))
        for e in total.entries():
            if e["md_rel"] != fi["md_rel"]:
                used_by.setdefault(e["md_rel"], OrderedDict())[fi["md_rel"]] = fi["entry"]

    # 3) запись
    if os.path.exists(out_root):
        if os.path.exists(os.path.join(out_root, MARKER)):
            shutil.rmtree(out_root)
        elif os.listdir(out_root):
            print("ОШИБКА: %s не пуста и создана не этим скриптом -- укажи другую папку (-o)." % out_root)
            return 1
    os.makedirs(out_root, exist_ok=True)
    with io.open(os.path.join(out_root, MARKER), "w", encoding="utf-8") as f:
        f.write(u"generated by st_to_md.py\n")

    for fi, infos, total in analyzed:
        out_path = os.path.join(out_root, *fi["md_rel"].split("/"))
        d = os.path.dirname(out_path)
        if not os.path.isdir(d):
            os.makedirs(d)
        with io.open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(render_file(fi, infos, total, used_by, args.code))

    edges = sum(1 for _fi, _i, t in analyzed for _e in t.entries())
    print("--- Готово: %d файлов -> %s (связей: %d) ---" % (len(analyzed), out_root, edges))
    return 0


if __name__ == "__main__":
    sys.exit(main())
