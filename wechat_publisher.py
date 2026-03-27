#!/usr/bin/env python3
"""
微信公众号草稿发布工具
将 Markdown 文章转换为微信内联HTML，上传素材，创建草稿。

用法: python3 wechat_publisher.py article.md [--no-cleanup] [--dry-run]
"""

import argparse
import json
import os
import random
import re
import sys
import time
import urllib.request
import tempfile
from pathlib import Path

import markdown
import requests

# ── 主题定义 ──────────────────────────────────────────────

THEMES = {
    # ── 莫兰迪色系 · 鲜亮标题版 ──
    "rose": {
        "name": "玫瑰暖阳",
        "desc": "温暖莫兰迪红，适合情感生活类",
        "primary": "#d4595e", "title_color": "#d4595e", "text": "#4a4545", "bg": "#faf7f5",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#f5eeec", "code_bg": "#f0ebe9",
        "h2_style": "border-bottom:2px solid #d4595e;padding-bottom:8px;text-align:left;font-weight:bold;",
    },
    "ocean": {
        "name": "海洋蓝",
        "primary": "#3a7bd5", "title_color": "#3a7bd5", "text": "#3d4f5f", "bg": "#f7fafb",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#edf2f5", "code_bg": "#e8eef2",
        "h2_style": "border-bottom:2px solid #3a7bd5;padding-bottom:8px;text-align:left;font-weight:bold;",
    },
    "mint": {
        "name": "薄荷清风",
        "desc": "灰绿莫兰迪，清新淡雅",
        "primary": "#3da87a", "title_color": "#3da87a", "text": "#3d4f43", "bg": "#f5f9f6",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#eaf2ed", "code_bg": "#e5ede8",
        "h2_style": "border-left:4px solid #3da87a;padding-left:12px;text-align:left;font-weight:bold;background:#eaf2ed;padding:8px 12px;border-radius:0 4px 4px 0;",
    },
    "sunset": {
        "name": "日暮余晖",
        "desc": "暖橘莫兰迪，温暖治愈",
        "primary": "#e08040", "title_color": "#e08040", "text": "#4a4038", "bg": "#faf6f0",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#f5ede4", "code_bg": "#f0e8df",
        "h2_style": "border-left:4px solid #e08040;padding-left:12px;text-align:left;font-weight:bold;background:#f5ede4;padding:8px 12px;border-radius:0 4px 4px 0;",
    },
    "purple": {
        "name": "薰衣草田",
        "desc": "灰紫莫兰迪，优雅文艺",
        "primary": "#7c5cbf", "title_color": "#7c5cbf", "text": "#4a4254", "bg": "#f8f6fa",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#f0ecf5", "code_bg": "#ebe6f0",
        "h2_style": "text-align:center;background:#7c5cbf;color:#fff;padding:8px 16px;border-radius:4px;font-weight:bold;",
    },
    "ink": {
        "name": "水墨丹青",
        "desc": "深灰莫兰迪，中式文艺",
        "primary": "#333333", "title_color": "#333333", "text": "#3a3a3a", "bg": "#faf8f5",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#f0ede8", "code_bg": "#ebe8e3",
        "h2_style": "border-bottom:2px solid #2c2c2c;padding-bottom:8px;text-align:left;font-weight:bold;",
    },
    "sakura": {
        "name": "樱花落雨",
        "desc": "灰粉莫兰迪，温柔浪漫",
        "primary": "#d4567a", "title_color": "#d4567a", "text": "#5a454a", "bg": "#faf5f7",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#f8eef0", "code_bg": "#f3e9eb",
        "h2_style": "border-left:4px solid #d4567a;padding-left:12px;text-align:left;font-weight:bold;background:#f8eef0;padding:8px 12px;border-radius:0 4px 4px 0;",
    },
    "forest": {
        "name": "深林雾霭",
        "desc": "深绿莫兰迪，沉稳内敛",
        "primary": "#2e8b57", "title_color": "#2e8b57", "text": "#3a4f3d", "bg": "#f5f8f5",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#eaf0eb", "code_bg": "#e5ebe6",
        "h2_style": "border-bottom:2px solid #2e8b57;padding-bottom:8px;text-align:left;font-weight:bold;",
    },
    "gold": {
        "name": "时光鎏金",
        "desc": "暗金莫兰迪，高级质感",
        "primary": "#c8960c", "title_color": "#c8960c", "text": "#4a4435", "bg": "#faf8f0",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#f3efe5", "code_bg": "#eee9df",
        "h2_style": "border-left:4px solid #c8960c;padding-left:12px;text-align:left;font-weight:bold;background:#f3efe5;padding:8px 12px;border-radius:0 4px 4px 0;",
    },
    "ocean": {
        "name": "远山黛蓝",
        "desc": "深蓝莫兰迪，沉静深邃",
        "primary": "#2a5f9e", "title_color": "#2a5f9e", "text": "#3a4550", "bg": "#f5f7fa",
        "h1": 1.6, "h2": 1.35, "h3": 1.15,
        "quote_bg": "#edf0f5", "code_bg": "#e8ebf0",
        "h2_style": "text-align:center;border-bottom:2px solid #2a5f9e;padding-bottom:8px;font-weight:bold;",
    },
}

# ── API 基础 ──────────────────────────────────────────────

API_BASE = "https://api.weixin.qq.com/cgi-bin"


def _generate_cover(logo_path):
    """随机背景+logo合成封面（900×383px），返回临时文件路径。"""
    import subprocess
    tmp_bg = tempfile.mktemp(suffix=".png")
    tmp_logo = tempfile.mktemp(suffix=".png")
    tmp_cover = tempfile.mktemp(suffix=".png")
    try:
        subprocess.run(["curl", "-s", "-L", "-o", tmp_bg, "https://picsum.photos/900/383"],
                       check=True, timeout=15)
        subprocess.run(["convert", logo_path, "-resize", "400x192", tmp_logo],
                       check=True, timeout=10)
        day = int(__import__("datetime").datetime.now().strftime("%d"))
        pos = "NorthEast" if day % 2 == 0 else "SouthEast"
        subprocess.run(["composite", "-gravity", pos, "-geometry", "+20+20", tmp_logo, tmp_bg, tmp_cover],
                       check=True, timeout=10)
        return tmp_cover
    except Exception as e:
        print(f"  ⚠ 封面生成失败: {e}")
        return ""
    finally:
        for f in [tmp_bg, tmp_logo]:
            if os.path.exists(f):
                os.unlink(f)


def _post(url, payload=None, files=None):
    """通用POST，JSON payload 用 ensure_ascii=False 编码。"""
    if files:
        resp = requests.post(url, files=files, timeout=30)
    else:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers = {"Content-Type": "application/json; charset=utf-8"}
        resp = requests.post(url, data=data, headers=headers, timeout=30)
    return resp.json()


def get_token(appid, secret):
    r = requests.get(f"{API_BASE}/token?grant_type=client_credential&appid={appid}&secret={secret}", timeout=10)
    d = r.json()
    if "access_token" not in d:
        raise RuntimeError(f"获取token失败: {d}")
    return d["access_token"]


def _sleep():
    time.sleep(1)


# ── 素材上传 ──────────────────────────────────────────────

def upload_image(token, filepath):
    """上传图片素材(type=image)，返回 media_id 或抛异常。"""
    url = f"{API_BASE}/material/add_material?access_token={token}&type=image"
    size_mb = os.path.getsize(filepath) / (1024 * 1024)
    if size_mb > 1:
        print(f"  ⚠ 图片 {filepath} 较大 ({size_mb:.1f}MB)，尝试上传...")
    with open(filepath, "rb") as f:
        resp = requests.post(url, files={"media": (Path(filepath).name, f)}, timeout=60)
    d = resp.json()
    if "media_id" not in d:
        raise RuntimeError(f"上传图片失败: {d}")
    _sleep()
    return d["media_id"], d.get("url", "")


def upload_thumb(token, filepath):
    """上传封面图(type=thumb)。"""
    url = f"{API_BASE}/material/add_material?access_token={token}&type=thumb"
    with open(filepath, "rb") as f:
        resp = requests.post(url, files={"media": (Path(filepath).name, f)}, timeout=60)
    d = resp.json()
    if "media_id" not in d:
        raise RuntimeError(f"上传封面图失败: {d}")
    _sleep()
    return d["media_id"]


def download_url(url, dest):
    """下载URL到本地文件。"""
    urllib.request.urlretrieve(url, dest)
    return dest


# ── 草稿管理 ──────────────────────────────────────────────

def list_drafts(token):
    url = f"{API_BASE}/draft/batchget?access_token={token}"
    d = _post(url, {"count": 20, "offset": 0})
    return d.get("items", [])


def delete_draft(token, media_id):
    url = f"{API_BASE}/draft/delete?access_token={token}&media_id={media_id}"
    _post(url)
    _sleep()


def create_draft(token, title, content, thumb_media_id, digest="", author=""):
    url = f"{API_BASE}/draft/add?access_token={token}"
    payload = {
        "articles": [{
            "title": title,
            "content": content,
            "thumb_media_id": thumb_media_id,
            "digest": digest,
            "author": author,
            "content_source_url": "",
            "need_open_comment": 0,
            "only_fans_can_comment": 0,
        }]
    }
    d = _post(url, payload)
    if "media_id" not in d:
        raise RuntimeError(f"创建草稿失败: {d}")
    return d["media_id"]


# ── Frontmatter 解析 ─────────────────────────────────────

def parse_frontmatter(md_text):
    """解析 YAML frontmatter，返回 (meta_dict, body_markdown)。"""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", md_text, re.DOTALL)
    if not m:
        return {}, md_text
    raw = m.group(1)
    body = md_text[m.end():]
    meta = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip()
    return meta, body


# ── Markdown → 微信内联HTML ──────────────────────────────

def md_to_html(md_text, theme, font_size=17):
    """将 Markdown 转换为带内联样式的微信兼容HTML。"""
    t = THEMES[theme]
    fs = font_size

    # 基础转换
    html = markdown.markdown(md_text, extensions=["tables", "fenced_code"])

    # ── 通用包装函数 ──
    def wrap(tag, style_attr, content):
        return f'<{tag} style="{style_attr}">{content}</{tag}>'

    # 标题h1：居中、加粗、主题色，固定20px
    for i, level in enumerate(["h1"], 1):
        size = 20
        pattern = rf"<{level}>(.*?)</{level}>"
        def _repl_h(m, s=size, c=t["primary"], l=level):
            return wrap(l, f"font-size:{s}px;font-weight:bold;color:{t.get('title_color', t['primary'])};text-align:center;margin:24px 0 12px;", m.group(1))
        html = re.sub(pattern, _repl_h, html, flags=re.DOTALL)

    # 标题h2：每套主题独特的样式，固定20px
    h2_size = 20
    h2_extra = t.get("h2_style", "")
    pattern_h2 = r"<h2>(.*?)</h2>"
    def _repl_h2(m, s=h2_size, c=t.get("title_color", t["primary"]), extra=h2_extra):
        return wrap("h2", f"font-size:{s}px;color:{c};margin:20px 0 10px;{extra}", m.group(1))
    html = re.sub(pattern_h2, _repl_h2, html, flags=re.DOTALL)

    # 标题h3：主题色、左对齐
    h3_size = int(fs * t["h3"])
    pattern_h3 = r"<h3>(.*?)</h3>"
    def _repl_h3(m, s=h3_size, c=t.get("title_color", t["primary"])):
        return wrap("h3", f"font-size:{s}px;color:{c};margin:16px 0 8px;font-weight:bold;text-align:left;", m.group(1))
    html = re.sub(pattern_h3, _repl_h3, html, flags=re.DOTALL)

    # 段落
    def _repl_p(m):
        return wrap("p", f"font-size:{fs}px;color:{t['text']};line-height:1.8;margin:0 0 24px 0;padding:0;", m.group(1))
    html = re.sub(r"<p>(.*?)</p>", _repl_p, html, flags=re.DOTALL)

    # 加粗
    html = re.sub(
        r"<strong>(.*?)</strong>",
        lambda m: wrap("strong", f"color:{t['primary']};font-weight:bold;", m.group(1)),
        html, flags=re.DOTALL,
    )

    # 行内 code
    html = re.sub(
        r"<code>(.*?)</code>",
        lambda m: wrap("code", f"background:{t['code_bg']};padding:2px 4px;border-radius:3px;font-size:{fs-1}px;color:{t['primary']};", m.group(1)),
        html, flags=re.DOTALL,
    )

    # 代码块 pre
    def _repl_pre(m):
        inner = re.sub(r"<code>(.*?)</code>", r"\1", m.group(1))
        # 微信编辑器可能忽略\n换行，显式替换为<br>
        inner = inner.replace("\n", "<br/>")
        return wrap("pre", f"background:{t['code_bg']};padding:12px;border-radius:6px;overflow-x:auto;font-size:{fs-2}px;line-height:1.6;font-family:Menlo,Monaco,Consolas,'Courier New',monospace;word-wrap:break-word;margin:4px 0;", inner)
    html = re.sub(r"<pre>(.*?)</pre>", _repl_pre, html, flags=re.DOTALL)

    # 引用
    def _repl_bq(m):
        inner = m.group(1)
        # 去掉内部段落的默认样式，段后距改为0避免引用内间距过大
        inner = re.sub(r'<p style="[^"]*">', '<p style="margin:0 0 0 0;padding:0;">', inner)
        return wrap("blockquote", f"border-left:4px solid {t['primary']};background:{t['quote_bg']};padding:12px 16px;margin:12px 0;color:{t['text']};font-size:{fs}px;line-height:1.8;", inner)
    html = re.sub(r"<blockquote>(.*?)</blockquote>", _repl_bq, html, flags=re.DOTALL)

    # 无序列表
    def _repl_ul(m):
        inner = re.sub(r'<li style="[^"]*">', '<li>', m.group(1))
        return wrap("ul", f"padding-left:24px;margin:10px 0;font-size:{fs}px;color:{t['text']};line-height:1.8;", inner)
    html = re.sub(r"<ul>(.*?)</ul>", _repl_ul, html, flags=re.DOTALL)

    # 有序列表
    def _repl_ol(m):
        inner = re.sub(r'<li style="[^"]*">', '<li>', m.group(1))
        return wrap("ol", f"padding-left:24px;margin:10px 0;font-size:{fs}px;color:{t['text']};line-height:1.8;", inner)
    html = re.sub(r"<ol>(.*?)</ol>", _repl_ol, html, flags=re.DOTALL)

    # 列表项
    html = re.sub(
        r"<li>(.*?)</li>",
        lambda m: wrap("li", f"margin:6px 0;line-height:1.8;", m.group(1)),
        html, flags=re.DOTALL,
    )

    # 分割线
    html = re.sub(
        r"<hr\s*/?>",
        f'<hr style="border:none;border-top:1px solid {t['primary']};opacity:0.3;margin:20px auto;width:60%;" />',
        html,
    )

    # 链接 → 保留文本（微信不支持外链跳转）
    html = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', r"\2", html)

    # 表格
    def _repl_table(m):
        return wrap("table", f"width:100%;border-collapse:collapse;margin:12px 0;font-size:{fs}px;color:{t['text']};", m.group(1))
    html = re.sub(r"<table>(.*?)</table>", _repl_table, html, flags=re.DOTALL)

    # 表头
    html = re.sub(
        r"<th>(.*?)</th>",
        lambda m: wrap("th", f"background:{t['primary']};color:#ffffff;padding:8px 12px;border:1px solid #ddd;font-weight:bold;text-align:left;", m.group(1)),
        html, flags=re.DOTALL,
    )
    # 表格单元格
    html = re.sub(
        r"<td>(.*?)</td>",
        lambda m: wrap("td", f"padding:8px 12px;border:1px solid #ddd;", m.group(1)),
        html, flags=re.DOTALL,
    )

    # 图片：居中 + 圆角
    html = re.sub(
        r'<img src="([^"]*)"([^>]*)/?>',
        lambda m: f'<img src="{m.group(1)}"{m.group(2)} style="max-width:100%;border-radius:6px;display:block;margin:16px auto;" />',
        html,
    )
    # 清理标签间的多余空白（避免微信渲染出空行）
    html = re.sub(r'>\s+<', '><', html)

    return html


# ── 自动生成摘要 ──────────────────────────────────────────

def auto_digest(html, max_bytes=200):
    """从HTML正文提取纯文本，截取前若干字作为摘要（不超过max_bytes UTF-8字节）。"""
    text = re.sub(r"<[^>]+>", "", html).strip()
    text = re.sub(r"\s+", " ", text)
    result = ""
    for ch in text:
        if len(result.encode("utf-8")) + len(ch.encode("utf-8")) > max_bytes:
            break
        result += ch
    return result.strip()


# ── 主流程 ────────────────────────────────────────────────

def process_article(md_path, no_cleanup=False, dry_run=False):
    """处理单篇 Markdown 文章，上传素材并创建草稿。"""
    # 1. 读取Markdown
    with open(md_path, "r", encoding="utf-8") as f:
        md_raw = f.read()
    meta, body = parse_frontmatter(md_raw)

    # 2. 解析配置
    title = meta.get("title", Path(md_path).stem)
    author = meta.get("author", "")
    font_size = int(meta.get("font-size", "17").replace("px", ""))
    theme_name = meta.get("theme", "random")
    cover = meta.get("cover", "")
    header_gif = meta.get("header-gif", "")
    digest = meta.get("digest", "")

    # 主题处理
    if theme_name == "random" or not theme_name:
        theme_name = random.choice(list(THEMES.keys()))
        print(f"  🎲 随机选择主题: {theme_name}")
    if theme_name not in THEMES:
        print(f"  ⚠ 未知主题 '{theme_name}'，使用默认 rose")
        theme_name = "rose"
    theme = THEMES[theme_name]

    # 字段截断检查（微信实测标题136字节、摘要104字节均可正常发布）
    # 仅做极端安全保护，正常文章不需要截断
    if len(title.encode("utf-8")) > 200:
        title = title.encode("utf-8")[:200].decode("utf-8", errors="ignore")
        print(f"  ⚠ 标题过长，截断至200字节")
    if author and len(author) > 8:
        print(f"  ⚠ 作者 '{author}' 超过8字节，将留空")
        author = ""
    if digest and len(digest.encode("utf-8")) > 200:
        digest = digest.encode("utf-8")[:200].decode("utf-8", errors="ignore")
        print(f"  ⚠ 摘要过长，截断至200字节")

    print(f"  标题: {title}")
    print(f"  主题: {theme_name} ({theme.get('name', '')} · 主色: {theme['primary']})")
    print(f"  字号: {font_size}px")
    print(f"  作者: {author or '(无)'}")
    print(f"  封面: {cover or '(无)'}")
    print(f"  动图: {header_gif or '(无)'}")

    if dry_run:
        print("\n  [DRY RUN] 以下为预览，不会实际调用API")
        html = md_to_html(body, theme_name, font_size)
        if not digest:
            digest = auto_digest(html)
        print(f"  摘要: {digest}")
        print(f"  HTML长度: {len(html.encode('utf-8'))} 字节")
        return

    # 3. 获取token
    appid = os.environ.get("WECHAT_APP_ID", "")
    secret = os.environ.get("WECHAT_APP_SECRET", "")
    if not appid or not secret:
        raise RuntimeError("请设置环境变量 WECHAT_APP_ID 和 WECHAT_APP_SECRET")
    
    # 自动生成封面
    if not cover:
        logo_path = os.environ.get("WECHAT_LOGO", "")
        if logo_path and os.path.exists(logo_path):
            print(f"\n  📸 自动生成封面...")
            cover = _generate_cover(logo_path)
            print(f"  ✅ 封面生成成功: {cover}")
    
    print(f"\n  获取 access_token...")
    token = get_token(appid, secret)
    print(f"  ✅ token 获取成功")

    # 4. 上传封面图
    print(f"\n  上传封面图...")
    if cover.startswith("http://") or cover.startswith("https://"):
        tmp = tempfile.mktemp(suffix=Path(cover.split("?")[0]).suffix or ".jpg")
        download_url(cover, tmp)
        cover_path = tmp
    else:
        cover_path = cover
    thumb_id = upload_thumb(token, cover_path)
    print(f"  ✅ 封面图 media_id: {thumb_id}")

    # 5. 处理正文中的图片
    html = md_to_html(body, theme_name, font_size)

    # 上传文首动图
    if header_gif:
        print(f"\n  上传文首动图: {header_gif}")
        try:
            gif_media_id, gif_url = upload_image(token, header_gif)
            header_html = f'<p><img src="{gif_url}" style="max-width:100%;display:block;margin:0 auto 16px;" /></p>'
            html = header_html + html
            print(f"  ✅ 动图已插入文首")
        except Exception as e:
            print(f"  ⚠ 动图上传失败，跳过: {e}")

    # 上传正文中的图片（本地路径）
    def _upload_local_img(m):
        src = m.group(1)
        if not src or src.startswith("http"):
            return m.group(0)
        if not os.path.exists(src):
            print(f"  ⚠ 图片不存在: {src}")
            return m.group(0)
        try:
            _, url = upload_image(token, src)
            return m.group(0).replace(f'src="{src}"', f'src="{url}"')
        except Exception as e:
            print(f"  ⚠ 图片上传失败: {src} - {e}")
            return m.group(0)

    html = re.sub(r'<img[^>]+src="([^"]*)"', _upload_local_img, html)

    # 上传正文中的远程图片
    def _upload_remote_img(m):
        src = m.group(1)
        if not src.startswith("http"):
            return m.group(0)
        try:
            suffix = ".jpg"
            for ext in [".png", ".gif", ".jpeg", ".webp"]:
                if ext in src.lower().split("?")[0]:
                    suffix = ext
                    break
            tmp = tempfile.mktemp(suffix=suffix)
            download_url(src, tmp)
            _, url = upload_image(token, tmp)
            try:
                os.unlink(tmp)
            except OSError:
                pass
            return m.group(0).replace(f'src="{src}"', f'src="{url}"')
        except Exception as e:
            print(f"  ⚠ 远程图片上传失败: {src} - {e}")
            return m.group(0)

    html = re.sub(r'<img src="(https?://[^"]*)"', _upload_remote_img, html)

    # 检查正文大小
    content_bytes = len(html.encode("utf-8"))
    if content_bytes > 20480:
        print(f"  ⚠ 正文 {content_bytes} 字节，超过20480限制！")
    else:
        print(f"  正文大小: {content_bytes} 字节")

    # 6. 自动摘要
    if not digest:
        digest = auto_digest(html)
        print(f"  自动摘要: {digest}")

    # 7. 清理旧草稿
    if not no_cleanup:
        print(f"\n  清理旧草稿...")
        drafts = list_drafts(token)
        for item in drafts:
            delete_draft(token, item["media_id"])
        print(f"  ✅ 已清理 {len(drafts)} 个旧草稿")

    # 8. 创建草稿
    print(f"\n  创建草稿...")
    media_id = create_draft(token, title, html, thumb_id, digest, author)
    print(f"  ✅ 草稿已创建! media_id: {media_id}")
    print(f"\n  🎉 发布完成！请在公众号后台确认后发布。")


def main():
    parser = argparse.ArgumentParser(description="微信公众号草稿发布工具")
    parser.add_argument("article", help="Markdown文件路径")
    parser.add_argument("--no-cleanup", action="store_true", help="不清理旧草稿")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不调用API")
    args = parser.parse_args()

    if not os.path.exists(args.article):
        print(f"❌ 文件不存在: {args.article}")
        sys.exit(1)

    print(f"📤 微信公众号草稿发布")
    print(f"   文件: {args.article}")

    try:
        process_article(args.article, args.no_cleanup, args.dry_run)
    except Exception as e:
        print(f"\n❌ 发布失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
