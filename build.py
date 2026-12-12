import os
import re
import html
import shutil
import random
import hashlib
from datetime import datetime, timezone

SITE_URL = "https://hanyeye689.github.io/kr-guide"
SITE_NAME = "실전 바카라 데이터 & 전략 아카이브"
SITE_TAGLINE = "확률·배당률 분석 및 실전 베팅 전략 리포트"
SITE_DESC = "확률과 배당률 분석, 자금 관리 및 실전 베팅 전략을 다루는 객관적 데이터 기반 정보 가이드."

TARGET_URL = "https://xrdpmj.com/"
ANCHOR_TEMPLATES = [
    '보다 체계적인 확률 분석과 검증된 데이터는 <a href="{url}">온라인 바카라</a> 종합 가이드를 참고하시기 바랍니다.',
    '실전 적용 전 최신 배당률 흐름과 상세한 <a href="{url}">바카라 정보</a>를 확인해 두는 것이 유리합니다.',
    '데이터 기반의 객관적인 전략과 심층 분석 자료는 <a href="{url}">실전 바카라 노하우 및 종합 정보 가이드</a>에서 자세히 다룹니다.',
    '초보자부터 숙련자까지 참고할 수 있는 검증된 <a href="{url}">안전 카지노 및 바카라 정보</a> 플랫폼을 함께 활용해 보세요.',
    '추가적인 실전 통계와 업데이트된 분석 리포트는 공식 아카이브(<a href="{url}">xrdpmj.com</a>)에서 확인할 수 있습니다.'
]
LINK_PROBABILITY = 0.75

CATEGORIES = [
    {"slug": "category-probability.html", "name": "확률·배당 분석", "keywords": ["확률", "배당", "하우스", "승률", "타이", "뱅커", "플레이어"]},
    {"slug": "category-strategy.html", "name": "베팅 전략", "keywords": ["전략", "시스템", "마틴", "파로리", "패턴", "운영"]},
    {"slug": "category-bankroll.html", "name": "자금 관리", "keywords": ["자금", "손절", "시드", "리스크", "관리", "예산"]}
]
DEFAULT_CATEGORY = {"slug": "category-guide.html", "name": "실전 가이드"}

ARTICLES_DIR = "articles"
IMAGES_DIR = "images"
DIST_DIR = "dist"
TOTAL_IMAGES = 274
IMAGE_PROBABILITY = 0.90

def slugify(filename):
    base = os.path.splitext(filename)[0]
    clean = re.sub(r'[^a-zA-Z0-9\-_]+', '-', base).strip('-').lower()
    if not clean:
        clean = "post-" + hashlib.md5(base.encode("utf-8")).hexdigest()[:8]
    return clean + ".html"

def get_available_images():
    found = []
    for i in range(1, TOTAL_IMAGES + 1):
        rel = f"images/{i}.webp"
        if os.path.exists(rel):
            found.append(rel)
    return found if found else [f"images/{i}.webp" for i in range(1, TOTAL_IMAGES + 1)]

def detect_category(title, body_text):
    haystack = (title + " " + body_text).lower()
    best_cat = None
    best_score = 0
    for cat in CATEGORIES:
        score = sum(1 for kw in cat["keywords"] if kw.lower() in haystack)
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat if best_cat and best_score > 0 else DEFAULT_CATEGORY

def parse_article(filepath):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        lines = [line.strip() for line in f.readlines() if line.strip()]
    if not lines:
        return None
    title = lines[0].lstrip("#").strip()
    paragraphs = lines[1:] if len(lines) > 1 else [title]
    text_only = [p for p in paragraphs if not re.match(r'^\[IMG:.+\]$', p, re.IGNORECASE)]
    joined_text = " ".join(text_only)
    raw_desc = joined_text[:155].strip()
    desc = (raw_desc + "...") if len(joined_text) > 155 else raw_desc
    mtime = os.path.getmtime(filepath)
    pub_date = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%d")
    pub_iso = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cat = detect_category(title, joined_text)
    return {
        "filename": os.path.basename(filepath),
        "slug": slugify(os.path.basename(filepath)),
        "title": title,
        "desc": desc,
        "paragraphs": paragraphs,
        "pub_date": pub_date,
        "pub_iso": pub_iso,
        "category": cat
    }

def assign_covers(articles, pool):
    covers = {}
    if not pool:
        return covers
    used_prev = None
    for idx, art in enumerate(articles):
        seed = int(hashlib.md5(art["slug"].encode("utf-8")).hexdigest()[:8], 16)
        rng = random.Random(seed)
        if rng.random() > IMAGE_PROBABILITY and len(articles) > 2:
            covers[art["slug"]] = None
            continue
        pick_idx = (idx * 41 + (seed % len(pool))) % len(pool)
        chosen = pool[pick_idx]
        if chosen == used_prev and len(pool) > 1:
            chosen = pool[(pick_idx + 1) % len(pool)]
        covers[art["slug"]] = chosen
        used_prev = chosen
    return covers

def render_nav_html(active_slug="index.html"):
    items = ['<a href="./index.html"' + (' class="active"' if active_slug == "index.html" else "") + '>홈</a>']
    for cat in CATEGORIES:
        cls = ' class="active"' if active_slug == cat["slug"] else ""
        items.append(f'<a href="./{cat["slug"]}"{cls}>{html.escape(cat["name"])}</a>')
    items.append(f'<a href="{TARGET_URL}" target="_blank" rel="noopener">메인 가이드</a>')
    return (
        '<header class="site-header"><div class="header-inner">'
        '<a href="./index.html" class="brand">'
        '<span class="brand-badge">KR</span>'
        f'<span class="brand-text"><strong>{html.escape(SITE_NAME)}</strong><small>{html.escape(SITE_TAGLINE)}</small></span>'
        f'</a><nav class="main-nav">{"".join(items)}</nav>'
        '</div></header>'
    )

def render_shared_css():
    return """
    * { box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; line-height: 1.72; color: #1f2937; background: #f3f4f6; margin: 0; padding: 0; }
    a { color: #1d4ed8; text-decoration: none; }
    a:hover { text-decoration: underline; }
    .site-header { background: #0f172a; color: #ffffff; border-bottom: 3px solid #2563eb; position: sticky; top: 0; z-index: 50; }
    .header-inner { max-width: 1040px; margin: 0 auto; padding: 14px 20px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; }
    .brand { display: flex; align-items: center; gap: 12px; color: #ffffff; }
    .brand:hover { text-decoration: none; }
    .brand-badge { display: inline-flex; align-items: center; justify-content: center; width: 40px; height: 40px; border-radius: 8px; background: linear-gradient(135deg, #2563eb, #0ea5e9); font-weight: 800; font-size: 16px; color: #fff; }
    .brand-text strong { display: block; font-size: 17px; line-height: 1.25; color: #ffffff; }
    .brand-text small { display: block; font-size: 12px; color: #94a3b8; }
    .main-nav { display: flex; flex-wrap: wrap; gap: 8px; }
    .main-nav a { color: #cbd5e1; font-size: 14px; padding: 6px 12px; border-radius: 6px; }
    .main-nav a:hover, .main-nav a.active { background: #1e293b; color: #ffffff; text-decoration: none; }
    .wrap { max-width: 1040px; margin: 24px auto; padding: 0 20px; }
    .hero-box { background: #ffffff; border-radius: 12px; padding: 24px; box-shadow: 0 2px 8px rgba(15,23,42,0.06); margin-bottom: 24px; }
    .hero-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid #e5e7eb; }
    .hero-top h1 { margin: 0; font-size: 22px; color: #0f172a; }
    .hero-badge { font-size: 12px; background: #eff6ff; color: #1d4ed8; padding: 4px 10px; border-radius: 999px; font-weight: 600; }
    .slider-wrap { position: relative; border-radius: 10px; overflow: hidden; background: #0f172a; }
    .slide { display: none; position: relative; }
    .slide.active { display: block; }
    .slide img { width: 100%; height: 340px; object-fit: cover; display: block; opacity: 0.78; }
    .slide-caption { position: absolute; left: 0; right: 0; bottom: 0; padding: 24px; background: linear-gradient(transparent, rgba(15,23,42,0.92)); color: #ffffff; }
    .slide-cat { display: inline-block; font-size: 12px; background: #2563eb; color: #fff; padding: 2px 8px; border-radius: 4px; margin-bottom: 8px; }
    .slide-caption h2 { margin: 0 0 6px; font-size: 21px; line-height: 1.35; }
    .slide-caption h2 a { color: #ffffff; }
    .slide-caption p { margin: 0; font-size: 14px; color: #e2e8f0; }
    .slider-controls { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; gap: 10px; }
    .dots { display: flex; gap: 8px; }
    .dot-btn { border: none; background: #cbd5e1; color: #0f172a; padding: 5px 11px; border-radius: 6px; font-size: 12px; cursor: pointer; font-weight: 600; }
    .dot-btn.active { background: #2563eb; color: #ffffff; }
    .ref-banner { margin-top: 16px; background: #eff6ff; border-left: 4px solid #2563eb; padding: 12px 16px; border-radius: 6px; font-size: 14px; color: #1e3a8a; }
    .section-title { font-size: 18px; color: #0f172a; margin: 26px 0 14px; padding-left: 10px; border-left: 4px solid #2563eb; }
    .grid-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 18px; }
    .post-card { background: #ffffff; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(15,23,42,0.06); display: flex; flex-direction: column; }
    .thumb-link { display: block; height: 175px; background: #e2e8f0; overflow: hidden; }
    .thumb-link img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .card-body { padding: 18px; flex: 1; display: flex; flex-direction: column; }
    .card-meta { font-size: 12px; color: #64748b; margin-bottom: 8px; display: flex; justify-content: space-between; gap: 8px; }
    .cat-tag { color: #2563eb; font-weight: 600; }
    .card-body h3 { margin: 0 0 8px; font-size: 17px; line-height: 1.4; }
    .card-body h3 a { color: #0f172a; }
    .card-body p { margin: 0; font-size: 14px; color: #475569; }
    .article-wrap { max-width: 840px; margin: 24px auto; padding: 0 20px; }
    .article-box { background: #ffffff; padding: 32px 36px; border-radius: 12px; box-shadow: 0 2px 8px rgba(15,23,42,0.06); }
    .breadcrumb { font-size: 13px; color: #64748b; margin-bottom: 16px; }
    .article-box h1 { font-size: 26px; line-height: 1.36; color: #0f172a; margin: 0 0 12px; }
    .article-meta { font-size: 13px; color: #64748b; margin-bottom: 22px; padding-bottom: 14px; border-bottom: 1px solid #e5e7eb; }
    .cover-banner { margin: 0 0 24px; border-radius: 10px; overflow: hidden; }
    .cover-banner img { width: 100%; max-height: 380px; object-fit: cover; display: block; }
    .article-box h2 { font-size: 20px; color: #0f172a; margin-top: 28px; padding-left: 10px; border-left: 4px solid #2563eb; }
    .article-box p { margin: 0 0 16px; font-size: 16px; }
    .post-figure { margin: 22px 0; text-align: center; }
    .post-figure img { max-width: 100%; height: auto; border-radius: 8px; }
    .ref-note { background: #eff6ff; border-left: 4px solid #2563eb; padding: 14px 16px; margin: 22px 0; border-radius: 6px; font-size: 15px; }
    .related-box { margin-top: 32px; padding-top: 20px; border-top: 1px solid #e5e7eb; }
    .related-box h3 { font-size: 17px; margin: 0 0 12px; color: #0f172a; }
    .related-box ul { padding-left: 18px; margin: 0; }
    .related-box li { margin-bottom: 8px; font-size: 15px; }
    .site-footer { background: #0f172a; color: #94a3b8; margin-top: 40px; padding: 28px 20px; font-size: 13px; text-align: center; }
    .site-footer a { color: #cbd5e1; }
    @media (max-width: 640px) {
      .slide img { height: 220px; }
      .article-box { padding: 22px 18px; }
      .article-box h1 { font-size: 22px; }
    }
    """

def render_footer_html():
    return (
        '<footer class="site-footer">'
        f'<div>© 2026 {html.escape(SITE_NAME)} · <a href="./index.html">홈</a> · <a href="./sitemap.xml">Sitemap</a> · <a href="{TARGET_URL}" target="_blank" rel="noopener">xrdpmj.com</a></div>'
        '<div style="margin-top:6px;">객관적 확률과 데이터에 기반한 정보 제공을 목적으로 합니다.</div>'
        '</footer>'
    )

def json_dumps(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ') + '"'

def render_article_html(art, all_articles, covers):
    seed = int(hashlib.md5(art["slug"].encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(seed)
    cover_img = covers.get(art["slug"])
    alt_text = f'{art["title"]} - {art["category"]["name"]} 가이드'

    body_blocks = []
    paras = list(art["paragraphs"])
    link_insert_pos = min(len(paras), rng.randint(1, 2))
    should_link = (rng.random() < LINK_PROBABILITY) or (len(all_articles) <= 3)

    for idx, p in enumerate(paras):
        m_img = re.match(r'^\[IMG:(.+)\]$', p.strip(), re.IGNORECASE)
        if m_img:
            raw_name = m_img.group(1).strip()
            if not raw_name.lower().endswith(".webp"):
                raw_name += ".webp"
            img_rel = raw_name if raw_name.startswith("images/") else f"images/{raw_name}"
            body_blocks.append(f'<figure class="post-figure"><img src="./{html.escape(img_rel)}" alt="{html.escape(alt_text)}" loading="lazy" decoding="async"></figure>')
        elif p.startswith("## "):
            body_blocks.append(f"<h2>{html.escape(p[3:].strip())}</h2>")
        else:
            body_blocks.append(f"<p>{html.escape(p)}</p>")

        if should_link and (idx + 1 == link_insert_pos):
            tpl = rng.choice(ANCHOR_TEMPLATES)
            callout = tpl.format(url=TARGET_URL)
            body_blocks.append(f'<div class="ref-note">{callout}</div>')

    others = [a for a in all_articles if a["slug"] != art["slug"]]
    related = rng.sample(others, min(5, len(others))) if others else []
    related_html = ""
    if related:
        items = "\n".join(f'<li><a href="./{r["slug"]}">{html.escape(r["title"])}</a> <span>({r["pub_date"]})</span></li>' for r in related)
        related_html = f'<section class="related-box"><h3>함께 읽으면 좋은 실전 가이드</h3><ul>{items}</ul></section>'

    cover_html = f'<div class="cover-banner"><img src="./{html.escape(cover_img)}" alt="{html.escape(alt_text)}" decoding="async"></div>' if cover_img else ""
    image_json_field = f',\n      "image": "{SITE_URL}/{cover_img}"' if cover_img else ""
    canonical = f'{SITE_URL}/{art["slug"]}'

    json_ld = (
        '{"@context":"https://schema.org","@type":"Article",'
        f'"headline":{json_dumps(art["title"])},"description":{json_dumps(art["desc"])}'
        f'{",\"image\":\"" + SITE_URL + "/" + cover_img + "\"" if cover_img else ""},'
        f'"datePublished":"{art["pub_iso"]}","dateModified":"{art["pub_iso"]}","inLanguage":"ko",'
        f'"mainEntityOfPage":{{"@type":"WebPage","@id":"{canonical}"}},'
        f'"publisher":{{"@type":"Organization","name":{json_dumps(SITE_NAME)}}}}}'
    )

    return (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{html.escape(art["title"])} | {html.escape(SITE_NAME)}</title>'
        f'<meta name="description" content="{html.escape(art["desc"])}">'
        f'<link rel="canonical" href="{canonical}"><meta name="robots" content="index, follow">'
        f'<script type="application/ld+json">{json_ld}</script><style>{render_shared_css()}</style></head><body>'
        f'{render_nav_html(art["category"]["slug"])}'
        '<div class="article-wrap"><article class="article-box">'
        f'<div class="breadcrumb"><a href="./index.html">홈</a> > <a href="./{art["category"]["slug"]}">{html.escape(art["category"]["name"])}</a></div>'
        f'<h1>{html.escape(art["title"])}</h1>'
        f'<div class="article-meta">게시일: {art["pub_date"]} · 분류: {html.escape(art["category"]["name"])}</div>'
        f'{cover_html}{"".join(body_blocks)}{related_html}'
        f'</article></div>{render_footer_html()}</body></html>'
    )

def render_card_html(art, covers, pool, idx=0):
    img_src = covers.get(art["slug"]) or (pool[idx % len(pool)] if pool else "images/1.webp")
    alt_text = f'{art["title"]} - {art["category"]["name"]}'
    return (
        '<article class="post-card">'
        f'<a href="./{art["slug"]}" class="thumb-link"><img src="./{html.escape(img_src)}" alt="{html.escape(alt_text)}" loading="lazy" decoding="async"></a>'
        '<div class="card-body">'
        f'<div class="card-meta"><span class="cat-tag">{html.escape(art["category"]["name"])}</span><span>{art["pub_date"]}</span></div>'
        f'<h3><a href="./{art["slug"]}">{html.escape(art["title"])}</a></h3>'
        f'<p>{html.escape(art["desc"])}</p></div></article>'
    )

def render_index_html(all_articles, covers, pool):
    featured = all_articles[:min(3, len(all_articles))]
    slides_html = []
    dots_html = []
    for i, art in enumerate(featured):
        img_src = covers.get(art["slug"]) or (pool[i % len(pool)] if pool else "images/1.webp")
        active_cls = " active" if i == 0 else ""
        slides_html.append(
            f'<div class="slide{active_cls}" data-slide="{i}">'
            f'<img src="./{html.escape(img_src)}" alt="{html.escape(art["title"])}" decoding="async">'
            '<div class="slide-caption">'
            f'<span class="slide-cat">{html.escape(art["category"]["name"])}</span>'
            f'<h2><a href="./{art["slug"]}">{html.escape(art["title"])}</a></h2>'
            f'<p>{html.escape(art["desc"])}</p></div></div>'
        )
        dots_html.append(f'<button type="button" class="dot-btn{active_cls}" onclick="goSlide({i})">이슈 {i+1}</button>')

    cards_html = "".join(render_card_html(art, covers, pool, idx) for idx, art in enumerate(all_articles))
    slider_script = (
        '<script>(function(){var s=document.querySelectorAll(".slide"),d=document.querySelectorAll(".dot-btn");'
        'if(!s.length)return;var c=0;window.goSlide=function(n){c=(n+s.length)%s.length;'
        's.forEach(function(x,i){x.classList.toggle("active",i===c);});'
        'd.forEach(function(x,i){x.classList.toggle("active",i===c);});};'
        'setInterval(function(){window.goSlide(c+1);},5000);})();</script>'
    )

    return (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{html.escape(SITE_NAME)} | 온라인 바카라 확률 및 전략 리포트</title>'
        f'<meta name="description" content="{html.escape(SITE_DESC)}">'
        f'<link rel="canonical" href="{SITE_URL}/"><meta name="robots" content="index, follow">'
        f'<style>{render_shared_css()}</style></head><body>{render_nav_html("index.html")}'
        '<div class="wrap"><section class="hero-box"><div class="hero-top">'
        '<h1>온라인 바카라 데이터 & 실전 전략 포털</h1>'
        f'<span class="hero-badge">총 {len(all_articles)}편 업데이트</span></div>'
        f'<div class="slider-wrap">{"".join(slides_html)}</div>'
        f'<div class="slider-controls"><div class="dots">{"".join(dots_html)}</div><div style="font-size:12px;color:#64748b;">추천 가이드 · 자동 순환</div></div>'
        f'<div class="ref-banner">종합 분석 허브: <a href="{TARGET_URL}" target="_blank" rel="noopener"><strong>온라인 바카라 실전 노하우 및 종합 정보 가이드 (xrdpmj.com)</strong></a>에서 최신 통계와 전략 자료를 확인하세요.</div>'
        '</section><h2 class="section-title">최신 분석 리포트 및 가이드</h2>'
        f'<div class="grid-cards">{cards_html}</div></div>{render_footer_html()}{slider_script}</body></html>'
    )

def render_category_html(cat, cat_articles, covers, pool):
    cards_html = "".join(render_card_html(art, covers, pool, idx) for idx, art in enumerate(cat_articles))
    body_content = f'<div class="grid-cards">{cards_html}</div>' if cat_articles else '<p style="background:#fff;padding:24px;border-radius:10px;">해당 분류의 새 가이드가 준비 중입니다.</p>'
    return (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{html.escape(cat["name"])} | {html.escape(SITE_NAME)}</title>'
        f'<meta name="description" content="{html.escape(cat["name"])} 관련 온라인 바카라 데이터 분석 및 실전 가이드 모음입니다.">'
        f'<link rel="canonical" href="{SITE_URL}/{cat["slug"]}"><meta name="robots" content="index, follow">'
        f'<style>{render_shared_css()}</style></head><body>{render_nav_html(cat["slug"])}'
        f'<div class="wrap"><h1 class="section-title" style="font-size:22px;">{html.escape(cat["name"])} ({len(cat_articles)}편)</h1>{body_content}</div>'
        f'{render_footer_html()}</body></html>'
    )

def main():
    os.makedirs(ARTICLES_DIR, exist_ok=True)
    os.makedirs(DIST_DIR, exist_ok=True)

    for root, dirs, files in os.walk(DIST_DIR, topdown=False):
        for name in files:
            os.remove(os.path.join(root, name))
        for name in dirs:
            os.rmdir(os.path.join(root, name))

    if os.path.isdir(IMAGES_DIR):
        shutil.copytree(IMAGES_DIR, os.path.join(DIST_DIR, IMAGES_DIR), dirs_exist_ok=True)

    pool = get_available_images()
    txt_files = sorted([f for f in os.listdir(ARTICLES_DIR) if f.endswith(".txt") or f.endswith(".md")], reverse=True)
    articles = [p for p in (parse_article(os.path.join(ARTICLES_DIR, f)) for f in txt_files) if p]
    covers = assign_covers(articles, pool)

    for art in articles:
        with open(os.path.join(DIST_DIR, art["slug"]), "w", encoding="utf-8") as f:
            f.write(render_article_html(art, articles, covers))

    for cat in CATEGORIES + [DEFAULT_CATEGORY]:
        sub_list = [a for a in articles if a["category"]["slug"] == cat["slug"]]
        with open(os.path.join(DIST_DIR, cat["slug"]), "w", encoding="utf-8") as f:
            f.write(render_category_html(cat, sub_list, covers, pool))

    with open(os.path.join(DIST_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_index_html(articles, covers, pool))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [f'  <url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>']
    for cat in CATEGORIES + [DEFAULT_CATEGORY]:
        urls.append(f'  <url><loc>{SITE_URL}/{cat["slug"]}</loc><lastmod>{today}</lastmod><priority>0.85</priority></url>')
    for art in articles:
        urls.append(f'  <url><loc>{SITE_URL}/{art["slug"]}</loc><lastmod>{art["pub_date"]}</lastmod><priority>0.8</priority></url>')
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>"
    with open(os.path.join(DIST_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)

    with open(os.path.join(DIST_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"[OK] {len(articles)}개 문서, 분류 페이지 및 Sitemap 생성 완료 -> {DIST_DIR}/")

if __name__ == "__main__":
    main()