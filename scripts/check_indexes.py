#!/usr/bin/env python3
"""检查 index.html / calendar.html / feed.xml 是否收录了 posts/ 下的文章。

用途：CI 和本地提交前的闸门，防止「写了文章但忘了同步某个索引文件」。
背景：2026-12-04/05/06 连续三天漏掉 calendar.html，CI 全部放行。

退出码：0 全部通过；1 有问题。
"""
import glob
import os
import re
import sys

POSTS_DIR = "posts"


def slugs_in(path, pattern):
    with open(path, encoding="utf-8") as fh:
        return set(re.findall(pattern, fh.read()))


def main():
    posts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(POSTS_DIR, "*.html")))
    if not posts:
        print("no posts found", file=sys.stderr)
        return 1

    index_slugs = slugs_in("index.html", r'href="posts/([^"]+\.html)"')
    cal_slugs = slugs_in("calendar.html", r'"slug"\s*:\s*"([^"]+)"')
    feed_slugs = slugs_in("feed.xml", r"<link>https://jascenn\.github\.io/posts/([^<]+)</link>")

    errors = []
    for p in posts:
        if p not in index_slugs:
            errors.append(f"index.html 缺: {p}")
        if p not in cal_slugs:
            errors.append(f"calendar.html 缺: {p}")

    # feed 只要求含最新一篇（历史旧文本来就不全）
    dated = [p for p in posts if re.match(r"\d{4}-\d{2}-\d{2}", p)]
    newest = max(dated) if dated else None
    if newest and newest not in feed_slugs:
        errors.append(f"feed.xml 缺最新一篇: {newest}")

    if errors:
        print(f"❌ 发现 {len(errors)} 个问题:")
        for e in errors[:20]:
            print("  ", e)
        return 1

    print(f"✅ 全部通过: {len(posts)} 篇；index/calendar 完整；feed 含最新一篇 ({newest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
