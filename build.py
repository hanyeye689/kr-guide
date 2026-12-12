import os
import re
import html
import random
import hashlib
from datetime import datetime, timezone

# ================= 사이트 및 외부 링크 설정 =================
SITE_URL = "https://hanyeye689.github.io/kr-guide"
SITE_NAME = "실전 바카라 데이터 & 전략 아카이브"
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

ARTICLES_DIR = "articles"
DIST_DIR = "dist"
# ==========================================================

def slugify(filename):
    base = os.path.splitext(filename)[0]
    clean = re.sub(r'[^a-zA-Z0-9\-_]+', '-', base).strip('-').lower()
    if not clean:
        clean = "post-" + hashlib.md5(base.encode("utf-8")).hexdigest()[:8]
    return clean + ".html"

def parse_article(filepath):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        lines = [line.strip() for line in f.readlines() if line.strip()]
    if not lines:
        return None
    title = lines[0].lstrip("#").strip()
    paragraphs = lines[1:] if len(lines) > 1 else [title]
    raw_desc = " ".join(paragraphs)[:155].strip()
    desc = (raw_desc + "...") if len(" ".join(paragraphs)) > 155 else raw_desc
    mtime = os.path.getmtime(filepath)
    pub_date = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%d")
    pub_iso = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "filename": os.path.basename(filepath),
        "slug": slugify(os.path.basename(filepath)),
        "title": title,
        "desc": desc,
        "paragraphs": paragraphs,
        "pub_date": pub_date,
        "pub_iso": pub_iso
    }

def render_article_html(art, all_articles):
    seed = int(hashlib.md5(art["slug"].encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(seed)

    body_blocks = []
    paras = list(art["paragraphs"])
    insert_pos = min(len(paras), rng.randint(1, 2))
    should_link = (rng.random() < LINK_PROBABILITY) or (len(all_articles) <= 3)

    for idx, p in enumerate(paras):
        if p.startswith("## "):
            body_blocks.append(f"<h2>{html.escape(p[3:].strip())}</h2>")
        else:
            body_blocks.append(f"<p>{html.escape(p)}</p>")
        if should_link and idx + 1 == insert_pos:
            tpl = rng.choice(ANCHOR_TEMPLATES)
            callout = tpl.format(url=TARGET_URL)
            body_blocks.append(f'<div class="ref-note">{callout}</div>')

    others = [a for a in all_articles if a["slug"] != art["slug"]]
    related = rng.sample(others, min(5, len(others))) if others else []
    related_html = ""
    if related:
        items = "\n".join(
            f'<li><a href="./{r["slug"]}">{html.escape(r["title"])}</a> <span>({r["pub_date"]})</span></li>'
            for r in related
        )
        related_html = f"""
        <section class="related-box">
            <h3>함께 읽으면 좋은 실전 가이드</h3>
            <ul>{items}</ul>
        </section>
        """

    canonical = f'{SITE_URL}/{art["slug"]}'
    json_ld = f"""{{
      "@context": "https://schema.org",
      "@type": "Article",
      "headline": {json_dumps(art["title"])},
      "description": {json_dumps(art["desc"])},
      "datePublished": "{art["pub_iso"]}",
      "dateModified": "{art["pub_iso"]}",
      "inLanguage": "ko",
      "mainEntityOfPage": {{
        "@type": "WebPage",
        "@id": "{canonical}"
      }},
      "publisher": {{
        "@type": "Organization",
        "name": {json_dumps(SITE_NAME)}
      }}
    }}"""

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(art["title"])} | {html.escape(SITE_NAME)}</title>
<meta name="description" content="{html.escape(art["desc"])}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow">
<script type="application/ld+json">{json_ld}</script>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; line-height: 1.75; color: #1f2937; background: #f9fafb; margin: 0; padding: 0; }}
  .wrap {{ max-width: 820px; margin: 28px auto; background: #ffffff; padding: 32px 36px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }}
  .nav {{ font-size: 14px; color: #6b7280; margin-bottom: 18px; padding-bottom: 12px; border-bottom: 1px solid #e5e7eb; }}
  .nav a {{ color: #2563eb; text-decoration: none; }}
  h1 {{ font-size: 26px; line-height: 1.38; color: #111827; margin: 0 0 12px; }}
  .meta {{ font-size: 13px; color: #6b7280; margin-bottom: 24px; }}
  h2 {{ font-size: 20px; color: #1f2937; margin-top: 28px; border-left: 4px solid #2563eb; padding-left: 10px; }}
  p {{ margin: 0 0 16px; font-size: 16px; }}
  .ref-note {{ background: #f0f7ff; border-left: 4px solid #2563eb; padding: 14px 16px; margin: 22px 0; border-radius: 4px; font-size: 15px; }}
  .ref-note a {{ color: #1d4ed8; font-weight: 600; text-decoration: underline; }}
  .related-box {{ margin-top: 36px; padding-top: 20px; border-top: 1px solid #e5e7eb; }}
  .related-box h3 {{ font-size: 17px; margin: 0 0 12px; color: #111827; }}
  .related-box ul {{ padding-left: 18px; margin: 0; }}
  .related-box li {{ margin-bottom: 8px; font-size: 15px; }}
  .related-box a {{ color: #2563eb; text-decoration: none; }}
  .related-box span {{ color: #9ca3af; font-size: 13px; }}
  footer {{ margin-top: 36px; padding-top: 16px; border-top: 1px solid #f3f4f6; font-size: 13px; color: #9ca3af; text-align: center; }}
</style>
</head>
<body>
<div class="wrap">
  <nav class="nav"><a href="./index.html">홈</a> > 가이드 아카이브</nav>
  <article>
    <h1>{html.escape(art["title"])}</h1>
    <div class="meta">게시일: {art["pub_date"]} · 카테고리: 데이터 분석 및 실전 전략</div>
    {"".join(body_blocks)}
  </article>
  {related_html}
  <footer>© 2026 {html.escape(SITE_NAME)}. 객관적 확률과 데이터에 기반한 정보 제공을 목적으로 합니다.</footer>
</div>
</body>
</html>"""

def render_index_html(all_articles):
    cards = []
    for art in all_articles:
        cards.append(f"""
        <article class="card">
          <h2><a href="./{art["slug"]}">{html.escape(art["title"])}</a></h2>
          <div class="meta">업데이트: {art["pub_date"]}</div>
          <p>{html.escape(art["desc"])}</p>
        </article>""")

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(SITE_NAME)} | 온라인 바카라 확률 및 전략 리포트</title>
<meta name="description" content="{html.escape(SITE_DESC)}">
<link rel="canonical" href="{SITE_URL}/">
<meta name="robots" content="index, follow">
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; line-height: 1.7; color: #1f2937; background: #f9fafb; margin: 0; padding: 0; }}
  .wrap {{ max-width: 860px; margin: 28px auto; padding: 0 18px; }}
  header {{ background: #ffffff; padding: 30px 34px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); margin-bottom: 24px; }}
  header h1 {{ font-size: 26px; margin: 0 0 10px; color: #111827; }}
  header p {{ margin: 0 0 14px; color: #4b5563; font-size: 15px; }}
  .top-ref {{ font-size: 14px; background: #eff6ff; padding: 10px 14px; border-radius: 6px; color: #1e40af; }}
  .top-ref a {{ color: #1d4ed8; font-weight: 600; }}
  .card {{ background: #ffffff; padding: 22px 28px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 16px; }}
  .card h2 {{ font-size: 19px; margin: 0 0 6px; }}
  .card h2 a {{ color: #111827; text-decoration: none; }}
  .card h2 a:hover {{ color: #2563eb; }}
  .meta {{ font-size: 12px; color: #9ca3af; margin-bottom: 8px; }}
  .card p {{ margin: 0; font-size: 15px; color: #4b5563; }}
  footer {{ text-align: center; font-size: 13px; color: #9ca3af; margin: 30px 0; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{html.escape(SITE_NAME)}</h1>
    <p>{html.escape(SITE_DESC)}</p>
    <div class="top-ref">추천 메인 아카이브: <a href="{TARGET_URL}">온라인 바카라 실전 노하우 및 종합 정보 가이드 (xrdpmj.com)</a></div>
  </header>
  <main>
    {"".join(cards)}
  </main>
  <footer>© 2026 {html.escape(SITE_NAME)} · <a href="./sitemap.xml" style="color:#9ca3af;">Sitemap</a></footer>
</div>
</body>
</html>"""

def json_dumps(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ') + '"'

def main():
    os.makedirs(ARTICLES_DIR, exist_ok=True)
    os.makedirs(DIST_DIR, exist_ok=True)

    for old in os.listdir(DIST_DIR):
        os.remove(os.path.join(DIST_DIR, old))

    files = sorted(
        [f for f in os.listdir(ARTICLES_DIR) if f.endswith(".txt") or f.endswith(".md")],
        reverse=True
    )
    articles = []
    for f in files:
        parsed = parse_article(os.path.join(ARTICLES_DIR, f))
        if parsed:
            articles.append(parsed)

    for art in articles:
        out_path = os.path.join(DIST_DIR, art["slug"])
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(render_article_html(art, articles))

    with open(os.path.join(DIST_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_index_html(articles))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [f"  <url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>"]
    for art in articles:
        urls.append(f'  <url><loc>{SITE_URL}/{art["slug"]}</loc><lastmod>{art["pub_date"]}</lastmod><priority>0.8</priority></url>')
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>"
    with open(os.path.join(DIST_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)

    robots = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    with open(os.path.join(DIST_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)

    print(f"[OK] {len(articles)}개 문서 및 Sitemap 생성 완료 -> {DIST_DIR}/")

if __name__ == "__main__":
    main()
