#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared content loader with code-level overrides.

`load(name)` reads content/<name> and then applies content/_overrides.json on
top — so anything set there is fixed IN CODE and the Google-Sheet sync can never
revert it. This is the "do it purely in code" fallback: edit _overrides.json,
commit, done; the value wins over whatever the Sheet says.

content/_overrides.json shape — per file, dotted paths (numbers index lists):

    {
      "services.json": { "items.1.price": "4 999 ₴" },
      "site.json":     { "phone": "+380 00 000 00 00" },
      "faq.json":      { "items.5.a": "..." }
    }

(Here items.1 is the 2nd service, items.5 the 6th FAQ — zero-based.)
"""

import json
import os
import pathlib
import re

CONTENT = pathlib.Path(__file__).parent / "content"


def _set_path(obj, dotted, value):
    keys = dotted.split(".")
    for k in keys[:-1]:
        obj = obj[int(k)] if isinstance(obj, list) else obj.setdefault(k, {})
    last = keys[-1]
    if isinstance(obj, list):
        obj[int(last)] = value
    else:
        obj[last] = value


def _overrides():
    f = CONTENT / "_overrides.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return {}


LANG = os.environ.get("SITE_LANG", "uk")
_NUM = re.compile(r"\d[\d\u00a0 ]*\d|\d")
_RU = {}
SEEN = {}          # every Ukrainian string asked for while building the Russian pages
if LANG == "ru":
    _RU = json.loads((CONTENT / "ru.json").read_text(encoding="utf-8")) if (CONTENT / "ru.json").exists() else {}


def _key(t):
    """Numbers are taken out, so a changed price does not lose its translation."""
    return _NUM.sub("#", t.replace("\u2060", "").replace("\u00a0", " ")).strip()


def _compile(src, dst):
    nums = [m.group().replace("\u00a0", " ") for m in _NUM.finditer(src)]
    used = set()

    def slot(m):
        v = m.group().replace("\u00a0", " ")
        for i, n in enumerate(nums):
            if n == v and i not in used:
                used.add(i)
                return "\x00%d\x00" % i
        return m.group()
    return _NUM.sub(slot, dst)


_TABLE = {_key(k): _compile(k, v) for k, v in _RU.get("strings", {}).items()}


def money(n):
    return f"{n:,}".replace(",", "\u00a0") + "\u00a0₴"


def bundle(web, ads, pack):
    """What the site and Google Ads cost apart and how much the package saves; None when it saves nothing."""
    if not all("₴" in p for p in (web, ads, pack)):
        return None
    w, a, p = (int(re.sub(r"\D", "", x)) for x in (web, ads, pack))
    return (money(w + a), money(w + a - p)) if w + a > p else None


def tr(t):
    """Ukrainian -> Russian by content/ru.json; unknown strings stay as they are and are reported."""
    if LANG != "ru" or not isinstance(t, str) or not re.search("[а-яіїєґ]", t, re.I):
        return t
    hit = _TABLE.get(_key(t))
    if hit is None:
        SEEN[t] = 1
        return t
    nums = [m.group() for m in _NUM.finditer(t)]
    return re.sub("\x00(\\d+)\x00", lambda m: nums[int(m.group(1))], hit)


def _walk(v):
    if isinstance(v, str):
        return tr(v)
    if isinstance(v, list):
        return [_walk(i) for i in v]
    if isinstance(v, dict):
        return {k: (i if k == "_help" else _walk(i)) for k, i in v.items()}
    return v


def ui(html):
    """Fixed interface words that live in build.py / parts.py."""
    for k in sorted(_RU.get("ui", {}), key=len, reverse=True):
        html = html.replace(k, _RU["ui"][k])
    return html


def load(name):
    data = json.loads((CONTENT / name).read_text(encoding="utf-8"))
    for path, value in (_overrides().get(name) or {}).items():
        try:
            _set_path(data, path, value)
        except Exception:
            pass  # a stale/bad override must never break the build
    return _walk(data) if LANG == "ru" else data
