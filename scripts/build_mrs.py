#!/usr/bin/env python3
"""把 build_rules.py 的产物转成 mihomo mrs 的中间文本（与 sing-box 同源）。

域名映射：
  domain_suffix  ->  +.x     (自身 + 子域)
  domain         ->  x       (mrs 只有后缀语义，会被放宽为后缀，报告中计数)
  domain_keyword ->  跳过    (mrs 不支持)

产出：$RUNNER_TEMP/mrs/{emby,adg-awa,adg-dns,cn,steam-download}.txt、report.json
"""
import json, os, time
from pathlib import Path

TMP   = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
BUILD = TMP / "build"
OUT   = TMP / "mrs"
DOMAIN_PRODUCTS = os.environ.get("PRODUCTS_DOMAIN", "emby adg-awa adg-dns cn steam-download").split()

OUT.mkdir(parents=True, exist_ok=True)
_T0 = time.time()
def log(m): print("[%6.1fs] %s" % (time.time() - _T0, m), flush=True)

def main():
    report = {"domain": {}, "version": None}

    for name in DOMAIN_PRODUCTS:
        p = BUILD / ("%s.json" % name)
        if not p.is_file():
            raise SystemExit("缺少 %s（请先运行 scripts/build_rules.py）" % p)
        doc = json.loads(p.read_text(encoding="utf-8"))
        report["version"] = doc.get("version")
        rule = (doc.get("rules") or [{}])[0]
        arr = []
        arr += list(rule.get("domain") or [])
        arr += ["+." + s for s in (rule.get("domain_suffix") or [])]
        uniq = sorted(set(arr))
        (OUT / ("%s.txt" % name)).write_text("\n".join(uniq) + "\n", encoding="utf-8")
        kw = len(rule.get("domain_keyword") or [])
        report["domain"][name] = {
            "lines":  len(uniq),
            "exact":  len(rule.get("domain") or []),
            "suffix": len(rule.get("domain_suffix") or []),
            "keyword_skipped": kw,
        }
        log("domain/%s.txt：%d 行（精确 %d 放宽为后缀 / 后缀 %d / 跳过关键词 %d）"
            % (name, len(uniq), len(rule.get("domain") or []),
               len(rule.get("domain_suffix") or []), kw))

    (OUT / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    log("完成")

if __name__ == "__main__":
    main()
