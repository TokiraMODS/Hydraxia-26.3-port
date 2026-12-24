#!/usr/bin/env python3
"""Validate a Terra config pack: YAML integrity + reference resolution."""
import os, re, sys, yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."

defined = set()
struct_names = set()
errors = []
warnings = []
ref_files = []

def walk_yml():
    for root, _, files in os.walk(ROOT):
        if ".git" in root: continue
        for f in files:
            if f.endswith(".yml"):
                yield os.path.join(root, f)

for p in walk_yml():
    try:
        data = yaml.safe_load(open(p))
    except Exception as e:
        errors.append(f"YAML PARSE ERROR {p}: {e}")
        continue
    if not isinstance(data, dict): continue
    if "id" in data and isinstance(data["id"], str):
        defined.add(data["id"])

for root, _, files in os.walk(os.path.join(ROOT, "structures")):
    for f in files:
        if f.endswith(".tesf"):
            struct_names.add(os.path.splitext(f)[0])

dist_tags = set()
for p in walk_yml():
    if "biome_distribution" not in p and "biome-distribution" not in p: continue
    try:
        data = yaml.safe_load(open(p))
    except Exception:
        continue
    def scan(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("to", "default-to", "from", "default-from") and isinstance(v, (str, list)):
                    if isinstance(v, str):
                        dist_tags.add(v)
                    else:
                        for item in v:
                            if isinstance(item, str) and re.fullmatch(r"[A-Za-z0-9_-]+", item):
                                dist_tags.add(item)
                scan(v)
        elif isinstance(obj, list):
            for i in obj: scan(i)
    scan(data)

ID_RE = re.compile(r"^[A-Za-z0-9_]+$")

def check_id(ctx, item):
    if not isinstance(item, str): return
    if not ID_RE.match(item): return
    if item in defined or item in struct_names or item in dist_tags:
        return
    if item == "flat" or item.endswith(("-small", "-large", "-humid", "-moderate", "-dry")):
        return
    warnings.append(f"unresolved id '{item}' referenced in {ctx}")

def scan_refs(obj, ctx):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "extends" and isinstance(v, list):
                for it in v: check_id(ctx + " [extends]", it)
            elif k == "features" and isinstance(v, dict):
                for cat, items in v.items():
                    if isinstance(items, list):
                        for it in items:
                            if isinstance(it, str):
                                check_id(ctx + f" [features.{cat}]", it)
                            elif isinstance(it, dict):
                                for kk in it: check_id(ctx + f" [features.{cat}.{kk}]", kk)
            elif k == "palette" and isinstance(v, str):
                if not (v.startswith("BLOCK:") or v.startswith("BIOME:")):
                    check_id(ctx + " [palette]", v)
            elif k == "palettes" and isinstance(v, list):
                for it in v:
                    if isinstance(it, dict):
                        for kk in it: check_id(ctx + " [palettes]", kk)
            elif k == "structures":
                vals = v if isinstance(v, list) else [v]
                for it in vals:
                    if isinstance(it, str):
                        check_id(ctx + " [structures]", it.split(":")[-1])
            elif k == "biomes" and isinstance(v, (list, dict)):
                vals = v if isinstance(v, list) else list(v.keys())
                for it in vals:
                    if isinstance(it, str):
                        check_id(ctx + " [biomes]", it)
            if isinstance(v, str) and ("$" in v or v.startswith("<<")):
                ref_files.append((ctx, v))
            scan_refs(v, ctx)
    elif isinstance(obj, list):
        for it in obj: scan_refs(it, ctx)

for p in walk_yml():
    try:
        data = yaml.safe_load(open(p))
    except Exception:
        continue
    if not isinstance(data, dict): continue
    scan_refs(data, p)

REF_PATTERNS = [
    re.compile(r"\$\{([^}]+)\}"),
    re.compile(r"(?<![\w$.])\$([^:\s{}]+\.yml):([^}\s]+)"),
    re.compile(r"<<\s*([^:\s{}]+\.yml):([^}\s]+)"),
]

def resolve_key(d, key):
    cur = d
    for part in key.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False
    return True

for ctx, ref in ref_files:
    matched = False
    for pat in REF_PATTERNS:
        m = pat.search(ref)
        if not m:
            continue
        matched = True
        if pat is REF_PATTERNS[0]:
            inner = m.group(1)
            if ":" not in inner:
                warnings.append(f"unparsed ref '{ref}' in {ctx}")
                break
            path, key = inner.split(":", 1)
        else:
            path, key = m.group(1), m.group(2)
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            errors.append(f"missing ref file {path} (from {ctx})")
            continue
        try:
            d = yaml.safe_load(open(full))
        except Exception as e:
            errors.append(f"cannot parse ref file {path}: {e}")
            continue
        if not resolve_key(d, key):
            errors.append(f"key '{key}' not found in {path} (from {ctx})")
    if not matched:
        warnings.append(f"unparsed ref '{ref}' in {ctx}")

print(f"checked pack at {ROOT}")
print(f"defined ids: {len(defined)}, structures: {len(struct_names)}")
print(f"ERRORS ({len(errors)}):")
for e in errors: print("  ", e)
print(f"WARNINGS ({len(warnings)}):")
for w in warnings[:60]: print("  ", w)
if len(warnings) > 60: print(f"  ... and {len(warnings)-60} more")
sys.exit(1 if errors else 0)
