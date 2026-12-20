#!/usr/bin/env python3
"""直接由 source/app.json 生成 Mihomo/Clash 使用的 app.list。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_JSON = ROOT / "source" / "app.json"
OUTPUT = ROOT / "app.list"


def main():
    if not APP_JSON.is_file():
        raise SystemExit("缺少 source/app.json，请先运行 scripts/build_rules.py")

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

    if not generated:
        raise SystemExit("app.list 为空")

    lines = [
        "# 由 source/app.json 自动生成，请勿手工编辑。",
        "# 数据源：上游 applications.json + source/process.txt。",
        *sorted(generated),
    ]
    OUTPUT.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    print(f"app.list：{len(generated)} 条规则")


if __name__ == "__main__":
    main()
