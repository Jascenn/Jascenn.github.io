#!/usr/bin/env python3
"""扫描文章里的强断言，供发布前人工核实。

背景：2026-12-02 那篇写「等了一个月没等到」，实际 cron 7 天后就建好了，
发布后才发现，至今未改。2026-12-10 那篇写「cron 执行 A–H 段」，
实际只覆盖 A 段，靠人工扫才在发布前抓到。

这个脚本不判断真假（它没法知道事实），只把需要核实的东西列出来。

用法：
    python3 scripts/check_claims.py                  # 扫最新一篇文章
    python3 scripts/check_claims.py posts/xxx.html   # 扫指定文章
"""
import glob
import os
import re
import sys

PATTERNS = [
    ("日期", r"\d{4}-\d{2}-\d{2}"),
    ("版本号", r"\b(?:GPT|Claude|Gemini|Qwen|GLM|MiniMax)[-\s]?[\d.]+"),
    ("scope/权限", r"\b[a-z]+:[a-z]+:[a-z]+\b"),
    ("百分比", r"\d+(?:\.\d+)?%"),
    ("数量", r"\d+\s*(?:条|个|次|天|小时|分钟|秒|篇|家|亿|万)"),
    ("时间点", r"\d{1,2}:\d{2}"),
    ("金额", r"[$¥]\s?\d+(?:\.\d+)?"),
]


def strip_tags(html):
    """去掉标签，同时剔除 <style>/<script> 内容（CSS 里的 100% 不是断言）。"""
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.S | re.I)
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", "", html)


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        posts = sorted(glob.glob("posts/*.html"))
        if not posts:
            print("no posts found", file=sys.stderr)
            return 1
        # 按 YYYY-MM-DD 前缀取最新；无日期前缀的旧文不参与
        dated = [p for p in posts if re.match(r"\d{4}-\d{2}-\d{2}", os.path.basename(p))]
        path = max(dated, key=os.path.basename) if dated else posts[-1]

    body = strip_tags(open(path, encoding="utf-8").read())

    print(f"扫描: {path}")
    print()

    total = 0
    for label, pat in PATTERNS:
        found = sorted(set(re.findall(pat, body)))
        if not found:
            continue
        total += len(found)
        print(f"[{label}] {len(found)} 处")
        for f in found[:12]:
            # 找上下文
            idx = body.find(f)
            ctx = body[max(0, idx - 40):idx + len(f) + 40].replace("\n", " ").strip()
            print(f"  · {f:<24} …{ctx}…")
        if len(found) > 12:
            print(f"  … 还有 {len(found) - 12} 处")
        print()

    print(f"合计 {total} 个待核实断言。")
    print()
    print("注意：本脚本只做提取，不判断真假。")
    print("逐条确认后，再提交发布。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
