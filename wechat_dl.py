#!/usr/bin/env python3
"""微信公众号文章下载器 - 批量抓取文章并导出为 Markdown"""

import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def fetch_article(url: str) -> dict:
    """抓取单篇微信公众号文章，返回标题、正文、发布时间"""
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.encoding = "utf-8"
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # 标题
    title_tag = soup.find("h1", id="activity-name") or soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else "无标题"

    # 发布时间 — 优先从 #publish_time 提取，其次 meta 标签
    publish_time = ""
    time_el = soup.find(id="publish_time")
    if time_el:
        publish_time = time_el.get_text(strip=True)
    else:
        meta_time = soup.find("meta", attrs={"name": "create_time"}) or soup.find(
            "meta", attrs={"property": "article:published_time"}
        )
        if meta_time and meta_time.get("content"):
            publish_time = meta_time["content"]

    # 正文
    content_div = soup.find(id="js_content") or soup.find("div", class_="rich_media_content")
    if content_div:
        # 移除 script / style
        for tag in content_div.find_all(["script", "style"]):
            tag.decompose()
        paragraphs = []
        for child in content_div.children:
            text = child.get_text(separator="\n", strip=True)
            if text:
                paragraphs.append(text)
        body = "\n\n".join(paragraphs)
    else:
        body = ""

    return {"title": title, "body": body, "publish_time": publish_time, "url": url}


def to_markdown(article: dict) -> str:
    """将文章字典转为 Markdown 字符串"""
    lines = [
        f"# {article['title']}",
        "",
    ]
    if article["publish_time"]:
        lines.append(f"> 发布时间：{article['publish_time']}")
        lines.append("")
    lines.append(f"> 原文链接：{article['url']}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(article["body"])
    lines.append("")
    return "\n".join(lines)


def sanitize_filename(name: str) -> str:
    """去除文件名中的非法字符"""
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    return name.strip()[:120]


def load_urls(source: str) -> list[str]:
    """从文件或逗号分隔字符串加载 URL 列表"""
    if os.path.isfile(source):
        with open(source, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return [u.strip() for u in source.split(",") if u.strip()]


def main():
    parser = argparse.ArgumentParser(description="微信公众号文章下载器")
    parser.add_argument(
        "urls",
        nargs="?",
        help="文章 URL（逗号分隔）或包含 URL 的文件路径",
    )
    parser.add_argument("-f", "--file", help="从文件读取 URL 列表（每行一个）")
    parser.add_argument("-o", "--output", default="output", help="输出目录（默认 output）")
    parser.add_argument("--no-progress", action="store_true", help="不显示进度条")
    args = parser.parse_args()

    # 确定 URL 来源
    if args.file:
        urls = load_urls(args.file)
    elif args.urls:
        urls = load_urls(args.urls)
    else:
        # 从 stdin 读取
        urls = [line.strip() for line in sys.stdin if line.strip() and not line.startswith("#")]

    if not urls:
        print("错误：未提供任何 URL", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    iterator = tqdm(urls, desc="下载中", unit="篇", disable=args.no_progress)
    success, fail = 0, 0

    for url in iterator:
        try:
            article = fetch_article(url)
            md = to_markdown(article)
            filename = sanitize_filename(article["title"]) + ".md"
            filepath = out_dir / filename
            filepath.write_text(md, encoding="utf-8")
            success += 1
        except Exception as e:
            print(f"\n✗ 下载失败: {url} → {e}", file=sys.stderr)
            fail += 1

    print(f"\n完成！成功 {success} 篇，失败 {fail} 篇。文件保存在: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
