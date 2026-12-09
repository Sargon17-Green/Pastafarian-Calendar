#!/usr/bin/env python3
"""تدقيق بنيوي محدود لمسارات مراجع جداول المرحلة 23."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
LOCK = ROOT / "source_lock"
OUT = ROOT / "evidence/stage23_transitive_lifetime_audit"
SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
BIGINT_BLOB = "1e8de1147ba46cd0eb75a47f24673bbd9783946f"
BOOTSTRAP_BLOB = "f3e51dabc3c4afc95ad75ea79c572f5024f75a38"
LEAF_SCRIPT_BLOB = "3b21e5f95d7ce835752218cbed4a25198beeb8d9"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def git_blob(data):
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def exact_line(lines, number, expected):
    actual = lines[number - 1].strip()
    require(actual == expected,
            f"اختلاف مرساة المصدر عند السطر {number}: {actual!r}")


def contains(lines, start, end, fragment, label):
    region = "\n".join(lines[start - 1:end])
    require(fragment in region, f"مرساة مفقودة: {label}: {fragment!r}")


def reachable(roots, graph):
    seen = set()
    pending = list(roots)
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        pending.extend(graph.get(node, {}).get("edges", []))
    return seen


def main():
    head = os.environ.get("GITHUB_SHA", "")
    ref = os.environ.get("GITHUB_REF", "")
    require(bool(head), "متغير GITHUB_SHA غير موجود")
    require(ref == "refs/heads/FALSE+العربية", "الفرع الحالي غير مطابق")

    observed_source = subprocess.check_output(
        ["git", "-C", str(LOCK), "rev-parse", "HEAD"], text=True
    ).strip()
    require(observed_source == SOURCE, "نسخة المصدر المقفل غير مطابقة")

    bigint_path = LOCK / "src/bigint.false"
    bootstrap_path = LOCK / "src/monster_bootstrap.false"
    leaf_path = ROOT / "tools/stage23_leaf_lifetime.py"
    bigint = bigint_path.read_bytes()
    bootstrap = bootstrap_path.read_bytes()
    leaf_bytes = leaf_path.read_bytes()

    require(git_blob(bigint) == BIGINT_BLOB, "بصمة bigint.false غير مطابقة")
    require(git_blob(bootstrap) == BOOTSTRAP_BLOB,
            "بصمة monster_bootstrap.false غير مطابقة")
    require(git_blob(leaf_bytes) == LEAF_SCRIPT_BLOB,
            "تغير نص اختبار عمر الإطار دون تحديث التدقيق")

    big_lines = bigint.decode("utf-8").splitlines()
    boot_lines = bootstrap.decode("utf-8").splitlines()

    exact_line(big_lines, 2,
        "{ التمثيل غير قابل للتغيير: إشارة، عدد خانات، ثم خانات أساسها 512 من الأقل أهمية. }")
    exact_line(big_lines, 13, "{ اتفاقية الإطار: أول خلية هي الإطار الأب، والثانية هي مقبض سجل الوسيطة. }")
    exact_line(big_lines, 14, "{ كل دالة تعيد قيمة واحدة فقط وتعيد k إلى الإطار الأب قبل الخروج. }")

    # إثبات أشكال الجداول من منشئاتها الفعلية، لا من أسماء المتغيرات وحدها.
    contains(boot_lines, 103, 140, "بناء 46 صفاً ثابتاً من خمسة أحجار لكل صف", "وصف جدول الأحجار")
    contains(boot_lines, 103, 140, "z;p:5a;!w;a;!v;a;!u;a;!t;a;!s;a;!", "صف الأحجار ذي خمسة مقابض")
    contains(boot_lines, 103, 140, "z;p:5a;!d;a;!e;a;!f;a;!i;a;!j;a;!", "تسطيح صف الأحجار")
    contains(boot_lines, 103, 140, "z;y:46a;!1p:", "جدول الأحجار ذي 46 صفاً")
    contains(boot_lines, 103, 140, "q;g;!a;!p;1+p", "تخزين مقابض الصفوف")

    contains(boot_lines, 191, 239, "قطرات خفية سبع مستقلة", "وصف القطرات الخفية")
    contains(boot_lines, 191, 239, "z;p:7a;!1v:", "جدول القطرات الخفية")
    contains(boot_lines, 191, 239, "n;g;!a;!v;1+v", "تخزين مقابض القطرات الخفية")

    contains(boot_lines, 261, 305, "ستاً وأربعين قطرة مرئية", "وصف القطرات المرئية")
    contains(boot_lines, 261, 305, "z;p:0a;!", "بداية بناء القطرات المرئية")
    contains(boot_lines, 261, 305, "u;a;!l;p:i;1+i", "تخزين القطرات المرئية")

    contains(boot_lines, 419, 455, "جدول جديد مباشر [6,B1,B2,B3,B4,B5,B6]", "وصف الكرات الابتدائية")
    contains(boot_lines, 419, 455, "z;r:6a;!f;a;!j;a;!l;a;!o;a;!q;a;!s;a;!", "جدول الكرات الابتدائية")

    contains(boot_lines, 457, 542, "-> [2,newBowls,lastOrder]", "عقد ناتج التحديث السادس والأربعين")
    contains(boot_lines, 457, 542, "z;b:t;a;!b;35h;!!o", "إنشاء ترتيب القطرة الحالية")
    contains(boot_lines, 457, 542, "z;r:2a;!y;a;!o;a;!", "سجل الناتج ذي الحقلين")

    contains(boot_lines, 384, 399, "الناتج جدول جديد [6,order...]", "عقد ترتيب ست كرات")
    contains(boot_lines, 545, 637, "النتيجة جدول جديد مباشر [6,B1,...,B6]", "وصف الكرات النهائية")
    contains(boot_lines, 545, 637,
        "z;r:6a;!y;1+g;!a;!y;2+g;!a;!y;3+g;!a;!y;4+g;!a;!y;5+g;!a;!y;6+g;!a;!",
        "جدول الكرات النهائية")

    # نقاط إنتاج الجداول واستهلاكها في العملية 40.
    op40_anchors = {
        671: "z;b:0a;!b;24h;!!w:",
        672: "z;b:y;a;!w;a;!b;29h;!!v:",
        673: "z;b:y;a;!w;a;!v;a;!b;31h;!!u:",
        674: "z;b:y;a;!b;37h;!!t:",
        675: "z;b:t;a;!u;a;!w;a;!b;38h;!!s:",
        676: 's;g;!2=~["E_OP57_VISIBLE_RESULT"0 0/]?',
        677: "s;1+g;!p:s;2+g;!o:",
        678: "z;b:1a;!p;a;!b;39h;!!n:",
        679: "z;r:2a;!n;a;!o;a;!",
    }
    for number, expected in op40_anchors.items():
        exact_line(boot_lines, number, expected)

    # مقابض BigInt أوراق؛ قد تتشارك الجداول المقابض العددية نفسها.
    graph = {
        "w": {"kind": "table", "shape": "[46,row_handle...]", "edges": ["w_rows"]},
        "w_rows": {"kind": "table_set", "shape": "46 tables, each [5,bigint_handle...]", "edges": ["bigint_leaf"]},
        "v": {"kind": "table", "shape": "[7,bigint_handle...]", "edges": ["bigint_leaf"]},
        "u": {"kind": "table", "shape": "[46,bigint_handle...]", "edges": ["bigint_leaf"]},
        "t": {"kind": "table", "shape": "[6,bigint_handle...]", "edges": ["bigint_leaf"]},
        "s": {"kind": "record", "shape": "[2,p,o]", "edges": ["p", "o"]},
        "p": {"kind": "table", "shape": "[6,bigint_handle...]", "edges": ["bigint_leaf"]},
        "o": {"kind": "table", "shape": "[6,order_id...]", "edges": ["order_scalar"]},
        "n": {"kind": "table", "shape": "[6,bigint_handle...]", "edges": ["bigint_leaf"]},
        "r": {"kind": "record", "shape": "[2,n,o]", "edges": ["n", "o"]},
        "bigint_leaf": {"kind": "immutable_value", "shape": "[sign,length,base512_digits...]", "edges": []},
        "order_scalar": {"kind": "scalar", "shape": "one bowl identifier", "edges": []},
    }

    created_at = {
        "w": 671, "w_rows": 671, "v": 672, "u": 673, "t": 674,
        "s": 675, "p": 675, "o": 675, "n": 678, "r": 679,
    }
    snapshots = [
        ("بعد السطر 671", 671, ["w"]),
        ("بعد السطر 672", 672, ["w", "v"]),
        ("بعد السطر 673", 673, ["w", "v", "u"]),
        ("بعد السطر 674", 674, ["w", "v", "u", "t"]),
        ("بعد السطر 675", 675, ["s"]),
        ("بعد السطر 677", 677, ["p", "o"]),
        ("بعد السطر 678", 678, ["n", "o"]),
        ("بعد السطر 679", 679, ["r"]),
    ]
    containers = set(created_at)
    liveness = []
    for label, line, roots in snapshots:
        created = {name for name, at in created_at.items() if at <= line}
        live = reachable(roots, graph) & created
        liveness.append({
            "checkpoint": label,
            "source_line": line,
            "roots": roots,
            "live_containers": sorted(live & containers),
            "created_but_unreachable_containers": sorted(created - live),
        })

    final_reach = reachable(["r"], graph)
    temporary_containers = {"w", "w_rows", "v", "u", "t", "s", "p"}
    require(not (final_reach & temporary_containers),
            "ظهر مسار من سجل الخرج إلى جدول مؤقت")
    require({"r", "n", "o", "bigint_leaf", "order_scalar"} <= final_reach,
            "سجل الخرج لا يصل إلى جميع عناصره المتوقعة")

    # فحص التحويل المحلي: أربع دوال ورقية فقط، مع إمكانية عكس الفروق حرفياً.
    sys.path.insert(0, str(ROOT / "tools"))
    import stage23_leaf_lifetime as leaf
    candidate, changes = leaf.transform(bigint)
    require([item["op"] for item in changes] == [1, 2, 3, 4],
            "تغير نطاق تحويل الدوال الورقية")
    reverse = candidate.decode("utf-8")
    for item in reversed(changes):
        require(reverse.count(item["new"]) == 1, "تعذر عكس أحد تغييرات المرشح")
        reverse = reverse.replace(item["new"], item["old"], 1)
    require(reverse.encode("utf-8") == bigint, "الفروق العكسية لا تعيد المصدر الأصلي")
    require(sha256(candidate) == "6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3",
            "بصمة المرشح لا تطابق النسخة التي اجتازت الاختبارات")

    graph_sha = sha256(json.dumps(graph, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    receipt = {
        "project_id": "PC-BRANCH-FALSE-ARABIC",
        "workflow_head": head,
        "source_lock": SOURCE,
        "bigint_blob": BIGINT_BLOB,
        "bootstrap_blob": BOOTSTRAP_BLOB,
        "leaf_probe_blob": LEAF_SCRIPT_BLOB,
        "candidate_sha256": sha256(candidate),
        "candidate_changed_operations": [item["op"] for item in changes],
        "candidate_reverse_diff_exact": True,
        "source_anchored_graph_sha256": graph_sha,
        "source_anchored_table_graph_verified": True,
        "temporary_table_containers_unreachable_from_return": sorted(temporary_containers),
        "liveness_checkpoints": liveness,
        "possible_shared_bigint_leaf_handles": True,
        "transitive_heap_liveness_proven": False,
        "safe_physical_table_reclamation_proven": False,
        "reason_physical_reclamation_not_proven": "المخصص تراكمي؛ لم تثبت حدود تخصيص متجاورة تستبعد كل كائن BigInt حي، لذلك لا يبرر الرسم إعادة z إلى الخلف.",
        "candidate_changes_table_producers": False,
        "stage_acceptance": False,
        "production_promotion": False,
    }

    OUT.mkdir(parents=True, exist_ok=False)
    (OUT / "receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    report = [
        "# تدقيق العمر الانتقالي للجداول — المرحلة 23",
        "",
        f"- رأس الفرع المفحوص: {head}",
        f"- قفل المصدر: {SOURCE}",
        f"- بصمة رسم المراجع: {graph_sha}",
        "- نتيجة التدقيق البنيوي: اجتازت مراسي المصدر وأشكال الجداول.",
        "- النطاق: جداول العملية 40، والسجلات التي تعيدها العمليات 24 و29 و31 و37 و38 و39.",
        "",
        "## رسم المراجع",
        "",
        "- w: جدول الأحجار [46]، وكل عنصر فيه مقبض صف؛ وكل صف [5] من مقابض BigInt.",
        "- v: جدول القطرات الخفية [7] من مقابض BigInt.",
        "- u: جدول القطرات المرئية [46] من مقابض BigInt.",
        "- t: جدول الكرات الابتدائية [6] من مقابض BigInt.",
        "- s: سجل [2,p,o]؛ حيث p كرات ما بعد القطرة السادسة والأربعين [6]، وo ترتيبها [6].",
        "- n: جدول الكرات النهائية [6] من مقابض BigInt.",
        "- r: سجل الخرج [2,n,o].",
        "- مقابض BigInt أوراق غير قابلة للتغيير، وتمثيلها إشارة وطول وخانات أساس 512؛ وقد تتشارك الجداول المقابض نفسها.",
        "",
        "## نقاط العمر",
        "",
        "| الحد | الجذور الحية | الحاويات المنشأة التي لم تعد قابلة للوصول |",
        "|---|---|---|",
    ]
    for item in liveness:
        report.append(
            f"| {item['checkpoint']} | {', '.join(item['roots'])} | "
            f"{', '.join(item['created_but_unreachable_containers']) or 'لا شيء'} |"
        )
    report += [
        "",
        "## ما يثبته التدقيق وما لا يثبته",
        "",
        "يثبت الرسم المقيّد بمراسي المصدر أن سجل الخرج r يصل إلى n وo، ولا يصل إلى حاويات الجداول المؤقتة w وv وu وt وs وp. وتنتهي الاستخدامات المحلية عند الأسطر 673 و675 و677 و678 وفقاً لكل حاوية.",
        "",
        "لا يثبت ذلك أن تلك الحاويات تشغل لاحقة متجاورة قابلة للاسترجاع من الكومة. قد تكون كائنات BigInt التي تبقى حية مشتركة بين الجداول، والمخصص تراكمي. لذلك لا يجوز استنتاج أمان إعادة z إلى الخلف أو تحرير نطاق مادي من هذا الرسم وحده.",
        "",
        "تحويل المرشح محصور في الدوال الورقية 1–4، وفروقه قابلة للعكس حرفياً؛ ولا يغير منشئات الجداول أو العملية 40. ويظل اختبار عمر الإطار المنفصل مطلوباً للتحقق الديناميكي من حفظ السجلات ومؤشر الإطار وكشف المرجع المتقادم.",
        "",
        "## الحكم",
        "",
        "- source_anchored_table_graph_verified = true",
        "- transitive_heap_liveness_proven = false",
        "- safe_physical_table_reclamation_proven = false",
        "- stage_acceptance = false",
        "- production_promotion = false",
        "",
    ]
    (OUT / "report.md").write_text("\n".join(report), encoding="utf-8")
    print(json.dumps(receipt, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
