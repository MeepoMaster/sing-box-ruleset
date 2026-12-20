#!/usr/bin/env python3
"""由兼容条目和 source/app.json 生成 Mihomo/Clash 使用的 app.list。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "source" / "app-legacy.txt"
APP_JSON = ROOT / "source" / "app.json"
OUTPUT = ROOT / "app.list"


def main():
    if not LEGACY.is_file():
        raise SystemExit("缺少 source/app-legacy.txt")
    if not APP_JSON.is_file():
        raise SystemExit("缺少 source/app.json，请先运行 scripts/build_rules.py")

    lines = []
    seen = set()
    for raw in LEGACY.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        lines.append(line)
        if not line.startswith("#"):
            seen.add(line)

    doc = json.loads(APP_JSON.read_text(encoding="utf-8"))
    generated = set()
    mappings = (
        ("package_name", "PROCESS-NAME"),
        ("process_name", "PROCESS-NAME"),
        ("process_path", "PROCESS-PATH"),
        ("process_path_regex", "PROCESS-PATH-REGEX"),
        ("domain", "DOMAIN"),
        ("domain_suffix", "DOMAIN-SUFFIX"),
        ("domain_keyword", "DOMAIN-KEYWORD"),
        ("ip_cidr", "IP-CIDR"),
    )
    for rule in doc.get("rules") or []:
        for field, prefix in mappings:
            values = rule.get(field) or []
            if isinstance(values, str):
                values = [values]
            for value in values:
                value = str(value).strip()
                if value:
                    generated.add(f"{prefix},{value}")

    added = 0
    for line in sorted(generated):
        if line not in seen:
            lines.append(line)
            seen.add(line)
            added += 1

    if not seen:
        raise SystemExit("app.list 为空")
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"app.list：兼容/现有 {len(lines) - added} 行，自动新增 {added} 行，合计 {len(lines)} 行")


if __name__ == "__main__":
    main()
