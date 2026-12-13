#!/usr/bin/env python3
"""Перевірка точного мовного набору без зміни обчислень."""
import hashlib
import json
import re
import subprocess
import sys

BASE = "765503bcdc4d4d4194c410be8424ef55a45d362f"
DELTA = "docs/STAGE55_UKRAINIAN_TEXT_DELTA.json"
DELTA_SHA = "e81e1af22bd47097de11bb25857d05b112a4e1657b16e97af429949fb33d6315"
TESTS = {
    "test/audit_stage55_ukrainian_delta.py",
    "test/run_stage55_language_native.sh",
    "test/run_stage55_language_year5001.sh",
    "test/run_stage55_language_stage28.sh",
}
STRING = re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"')
COMMENT = re.compile(r"^\s*//")

def need(condition, description):
    if not condition:
        raise SystemExit("Мовна перевірка: " + description)

def git(*args):
    return subprocess.check_output(["git", *args])

def blob(ref, path):
    return git("cat-file", "blob", ref + ":" + path)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def changed(*pathspec):
    return set(git("diff", "--name-only", BASE, "HEAD", "--", *pathspec)
               .decode("utf-8").splitlines())

def main():
    need(git("rev-parse", "HEAD^").decode().strip() == "573b6e3a7cc59adab4645d5fdda702edbf640b33" and
         git("rev-parse", "HEAD^^").decode().strip() == BASE,
         "Неочікуваний батьківський коміт.")
    need(git("rev-parse", "HEAD").decode().strip() == __import__("os").environ["GITHUB_SHA"],
         "Виконується не закріплений коміт.")
    need(git("rev-parse", BASE + ":src").decode().strip() ==
         "716a5bddc8154fea2a550a26b7f67cdddade9dde",
         "Неочікуване початкове дерево джерел.")
    need(not git("status", "--porcelain", "--untracked-files=all"),
         "Робоче дерево не є чистим.")
    original = blob(BASE, DELTA)
    need(digest(original) == DELTA_SHA and blob("HEAD", DELTA) == original,
         "Пошкоджено затверджений для перевірки набір замін.")
    data = json.loads(original)
    replacements = data["changes"]
    need(data["schema"] == 1 and len(replacements) == 19,
         "Неочікуваний обсяг набору.")
    need(changed("src") == set(replacements), "Інший перелік змінених джерел.")
    need(changed("test") == TESTS, "Змінено історичні тести або додано сторонні.")
    need(not changed("CANONICAL_NAMES_LOCK.sha256", "docs/STAGE55_YEAR_WALK.txt",
                     "docs/STAGE55_EVIDENCE_20261212.json", DELTA),
         "Змінено історичні докази або замок назв.")
    comments = diagnostics = 0
    allowed = {}
    for path, spec in replacements.items():
        before, after = blob(BASE, path), blob("HEAD", path)
        need(digest(before) == spec["source_sha256"], path + ": початковий SHA256")
        lines = before.decode("utf-8").split("\n")
        result = lines.copy()
        for number, new in spec["lines"].items():
            idx = int(number) - 1
            old = lines[idx]
            need(old != new, path + ":" + number + ": порожня заміна")
            oc, nc = COMMENT.match(old), COMMENT.match(new)
            if oc and nc and oc.group() == nc.group():
                comments += 1
            else:
                olds, news = STRING.findall(old), STRING.findall(new)
                need(len(olds) == len(news) == 1 and
                     STRING.sub('""', old) == STRING.sub('""', new),
                     path + ":" + number + ": змінено інструкцію")
                need("halt(" in old or re.search(r"\.lastError\s*=", old) or
                     (re.fullmatch(r'\s*".*";', old) and idx > 0 and
                      re.search(r"\.lastError\s*=\s*$", lines[idx-1])),
                     path + ":" + number + ": рядок не є діагностикою")
                allowed.setdefault(olds[0][1:-1], set()).add((path, int(number)))
                diagnostics += 1
            result[idx] = new
        need(digest("\n".join(result).encode("utf-8")) == spec["candidate_sha256"],
             path + ": SHA256 початкової мовної пропозиції")
        # Цей історичний маркер читають два машинні сценарії Stage28.
        if path in ("src/Discovery13BiasedSelector.chpl", "src/Patch13UnbiasedSelector.chpl"):
            idx = 25 if path.endswith("Discovery13BiasedSelector.chpl") else 12
            old_text = 'halt("Некоректні вхідні дані короткого вибору.");'
            need(result[idx].count(old_text) == 1, path + ": маркер відсутній")
            result[idx] = result[idx].replace(old_text, 'halt("Некоректні вхідні дані короткого вибору. [Invalid small selector input]");')
        need("\n".join(result).encode("utf-8") == after,
             path + ": існують непередбачені зміни")
        print("MODULE|" + path + "|" + digest(before) + "|" + digest(after))
    need((comments, diagnostics) == (63, 53), "Неправильна кількість замін.")
    # Жодне старе діагностичне значення не повинно бути очікуваним
    # машинним токеном або літералом у тесті чи незміненій інструкції.
    conflicts = []
    for literal, locations in allowed.items():
        result = subprocess.run(["git", "grep", "-n", "-F", "-e", literal,
                                 BASE, "--", "src", "test"],
                                stdout=subprocess.PIPE, check=True)
        found = set()
        for line in result.stdout.decode("utf-8").splitlines():
            _, path, number, _ = line.split(":", 3)
            found.add((path, int(number)))
        expected = set(locations)
        if literal == "Invalid small selector input":
            expected.update({("test/stage28_discovery14_audit.py", 115),
                             ("test/run_stage28_tests.sh", 119)})
            print("RETAINED_MACHINE_TOKEN|Invalid small selector input|stage28")
        if found != expected:
            conflicts.append((literal, sorted(found - expected), sorted(expected - found)))
            print("LITERAL_CONFLICT|" + repr(conflicts[-1]))
    need(not conflicts, "Виявлено неперевірені використання: " + str(len(conflicts)))
    print("STAGE55_LANGUAGE_STATIC=PASS|modules=19|comments=63|diagnostics=53")

if __name__ == "__main__":
    main()
