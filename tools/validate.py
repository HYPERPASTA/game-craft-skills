#!/usr/bin/env python3
"""Check every skill against this repository's rules and print its token cost.

usage: python tools/validate.py [--quiet]
Exit code 1 when a rule is broken. Token numbers are estimates (characters / 4).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_DESC = 220      # characters; the description is in context in every session
MIN_DESC = 60
MAX_BODY_WORDS = 750
MAX_REF_WORDS = 700
LINK = re.compile(r"\]\(([^)#\s]+)\)")
SCRIPT = re.compile(r"\$\{CLAUDE_SKILL_DIR\}/([\w./-]+)")


def tokens(text):
    return round(len(text) / 4)


def front(text, where, errors):
    if not text.startswith("---\n"):
        errors.append(f"{where}: must start with ---")
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        errors.append(f"{where}: frontmatter is not closed")
        return {}, text
    meta = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[end + 5:]


def main():
    errors, rows, names = [], [], {}
    mk = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
    for entry in mk["plugins"]:
        pdir = os.path.normpath(os.path.join(ROOT, entry["source"]))
        man = os.path.join(pdir, ".claude-plugin", "plugin.json")
        if not os.path.isfile(man):
            errors.append(f"{entry['name']}: no plugin.json at {entry['source']}")
            continue
        pj = json.load(open(man, encoding="utf-8"))
        if pj.get("name") != entry["name"]:
            errors.append(f"{entry['name']}: plugin.json name is {pj.get('name')}")
        sdir = os.path.join(pdir, "skills")
        for skill in sorted(os.listdir(sdir)):
            d = os.path.join(sdir, skill)
            where = f"{entry['name']}/{skill}"
            path = os.path.join(d, "SKILL.md")
            if not os.path.isfile(path):
                errors.append(f"{where}: no SKILL.md")
                continue
            text = open(path, encoding="utf-8").read()
            if "\r" in text:
                errors.append(f"{where}: CRLF line endings")
            meta, body = front(text, where, errors)
            name, desc = meta.get("name", ""), meta.get("description", "")
            if name != skill:
                errors.append(f"{where}: name '{name}' differs from the folder")
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
                errors.append(f"{where}: name must be lower case letters, digits and hyphens")
            if "claude" in name or "anthropic" in name:
                errors.append(f"{where}: reserved word in name")
            if name in names:
                errors.append(f"{where}: name also used in {names[name]}")
            names[name] = where
            if not MIN_DESC <= len(desc) <= MAX_DESC:
                errors.append(f"{where}: description is {len(desc)} characters (allowed {MIN_DESC} to {MAX_DESC})")
            if "<" in desc or ">" in desc:
                errors.append(f"{where}: no angle brackets in the description")
            if "Use " not in desc:
                errors.append(f"{where}: description must say when to use the skill ('Use when ...')")
            if re.search(r"\b(I|you|your)\b", desc):
                errors.append(f"{where}: write the description in the third person")
            extra = set(meta) - {"name", "description"}
            if extra:
                errors.append(f"{where}: unexpected frontmatter keys {sorted(extra)} (keep skills portable)")
            words = len(body.split())
            if words > MAX_BODY_WORDS:
                errors.append(f"{where}: body has {words} words (limit {MAX_BODY_WORDS}); move detail to references/")
            ref_tok, linked = 0, set()
            for target in LINK.findall(body):
                if re.match(r"[a-z]+://", target):
                    continue
                p = os.path.join(d, target)
                if not os.path.isfile(p):
                    errors.append(f"{where}: link to missing file {target}")
                linked.add(os.path.normpath(p))
            for s in SCRIPT.findall(body):
                if not os.path.isfile(os.path.join(d, s)):
                    errors.append(f"{where}: script {s} does not exist")
                linked.add(os.path.normpath(os.path.join(d, s)))
            for base, _, files in os.walk(d):
                for f in files:
                    p = os.path.normpath(os.path.join(base, f))
                    if f == "SKILL.md" or "__pycache__" in p:
                        continue
                    if p not in linked:
                        errors.append(f"{where}: {os.path.relpath(p, d)} is never mentioned in SKILL.md")
                    if f.endswith(".md"):
                        rt = open(p, encoding="utf-8").read()
                        ref_tok += tokens(rt)
                        if len(rt.split()) > MAX_REF_WORDS:
                            errors.append(f"{where}: {f} has {len(rt.split())} words (limit {MAX_REF_WORDS})")
                        if LINK.search(rt):
                            for t2 in LINK.findall(rt):
                                if not re.match(r"[a-z]+://", t2):
                                    errors.append(f"{where}: {f} links to {t2}; references must not chain")
            rows.append((entry["name"], name, tokens(name + ": " + desc), tokens(body), ref_tok))
    if "--quiet" not in sys.argv:
        print(f"{'plugin':11} {'skill':18} {'always':>7} {'on use':>7} {'on demand':>10}")
        for r in rows:
            print(f"{r[0]:11} {r[1]:18} {r[2]:>7} {r[3]:>7} {r[4]:>10}")
        print(f"{'total':11} {len(rows):<18} {sum(r[2] for r in rows):>7} {sum(r[3] for r in rows):>7} {sum(r[4] for r in rows):>10}")
        print("always = name and description, in context every session; on use = SKILL.md body; "
              "on demand = reference files. Estimated tokens.")
    for e in errors:
        print("ERROR " + e)
    print(f"{len(rows)} skills, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
