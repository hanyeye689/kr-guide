import os
import re
import math
import html
import shutil
import random
import hashlib
from datetime import datetime, timezone

# ================= 사이트 및 외부 링크 설정 =================
DEFAULT_SITE_URL = "https://hanyeye689.github.io/kr-guide"

def _resolve_site_url() -> str:
    env_url = os.environ.get("SITE_URL", "").strip()
    if env_url:
        return env_url.rstrip("/")
    cf_url = os.environ.get("CF_PAGES_URL", "").strip()
    if cf_url:
        m = re.match(r"^https://[0-9a-f]{8}\.([^/]+\.pages\.dev)$", cf_url.rstrip("/"))
        if m:
            return f"https://{m.group(1)}"
        return cf_url.rstrip("/")
    v_prod = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL", "").strip()
    if v_prod:
        return f"https://{v_prod.rstrip('/')}"
    v_url = os.environ.get("VERCEL_URL", "").strip()
    if v_url:
        return f"https://{v_url.rstrip('/')}"
    return DEFAULT_SITE_URL.rstrip("/")

SITE_URL = _resolve_site_url()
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
    {"id": "probability", "slug": "category-probability.html", "name": "확률·배당 분석", "desc": "뱅커·플레이어 승률, 하우스 엣지 및 배당 구조 심층 분석", "keywords": ["확률", "배당", "하우스", "승률", "타이", "뱅커", "플레이어", "커미션"]},
    {"id": "strategy", "slug": "category-strategy.html", "name": "베팅 전략", "desc": "시스템 베팅 조건, 변동성 제어 및 실전 테이블 운영 전략", "keywords": ["전략", "시스템", "마틴", "파로리", "패턴", "운영", "플랫"]},
    {"id": "bankroll", "slug": "category-bankroll.html", "name": "자금 관리", "desc": "시드 배분, 손절 기준 설정 및 리스크 통제 원칙", "keywords": ["자금", "손절", "시드", "리스크", "관리", "예산", "한도", "환율"]}
]
DEFAULT_CATEGORY = {"id": "guide", "slug": "category-guide.html", "name": "실전 가이드", "desc": "테이블 규칙, 진행 흐름 및 현장 이용 체크리스트"}

FAQ_ITEMS = [
    ("뱅커(Banker) 베팅이 플레이어보다 통계적으로 유리한 이유는 무엇인가요?", "8덱 기준 뱅커의 기본 승률은 약 45.86%, 플레이어는 약 44.62%입니다. 5% 커미션을 반영하더라도 뱅커의 하우스 엣지는 약 1.06%로 플레이어(약 1.24%)보다 낮아 장기 기대값 측면에서 미세하게 유리합니다."),
    ("타이(Tie) 베팅은 배당이 높은데 왜 주의해야 하나요?", "타이 베팅은 보통 8:1 또는 9:1의 높은 배당을 제시하지만, 실제 출현 확률이 약 9.5% 수준에 불과해 하우스 엣지가 14% 이상으로 매우 높습니다. 단기 이벤트성 접근 외에는 자금 소진 속도가 빨라질 수 있습니다."),
    ("세션 시작 전 손절선과 목표선은 어떻게 설정하는 것이 현실적인가요?", "일반적으로 총 가용 시드의 10~20%를 1회 세션 예산으로 분리하고, 해당 세션 예산의 50% 손실 시 즉시 종료하는 방식이 권장됩니다. 감정에 의한 추격 베팅을 차단하는 것이 핵심입니다."),
    ("노커미션 바카라(No Commission)는 일반 바카라보다 무조건 유리한가요?", "일반적인 뱅커 5% 커미션이 없는 대신, 뱅커가 6으로 승리할 경우 배당의 50%만 지급되는 규칙이 적용됩니다. 이 조건으로 인해 실제 하우스 엣지는 약 1.46%로 일반 바카라보다 다소 높아집니다.")
]

ARTICLES_DIR = "articles"
IMAGES_DIR = "images"
DIST_DIR = "dist"
TOTAL_IMAGES = 274
IMAGE_PROBABILITY = 0.95
PER_PAGE = 9
# ==========================================================

def slugify(filename):
    base = os.path.splitext(filename)[0]
    clean = re.sub(r'[^a-zA-Z0-9\-]+', '-', base).strip('-').lower()
    if len(clean) < 2:
        clean = "post-" + hashlib.md5(base.encode("utf-8")).hexdigest()[:8]
    return clean + ".html"

def get_available_images():
    found = []
    seen = set()
    if os.path.isdir(IMAGES_DIR):
        for root, _, files in os.walk(IMAGES_DIR):
            for fn in sorted(files):
                if fn.lower().endswith((".webp", ".jpg", ".jpeg", ".png")):
                    rel = os.path.join(root, fn).replace("\\", "/")
                    if rel.startswith("./"):
                        rel = rel[2:]
                    if rel not in seen:
                        seen.add(rel)
                        found.append(rel)
    if not found:
        for i in range(1, TOTAL_IMAGES + 1):
            rel = f"images/{i}.webp"
            if os.path.exists(rel) and rel not in seen:
                seen.add(rel)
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

def split_sentences_to_paragraphs(text, sentences_per_para=3):
    text = text.strip()
    if not text:
        return []
    parts = re.split(r'(?<=[.?!])\s+|(?<=다\.)(?=[가-힣A-Z0-9])', text)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) <= sentences_per_para:
        return [" ".join(parts)]
    out = []
    for i in range(0, len(parts), sentences_per_para):
        out.append(" ".join(parts[i:i + sentences_per_para]))
    return out

def _split_glued_title_and_body(raw_line):
    line = raw_line.lstrip("#").strip()
    m_glue = re.search(r'(가이드|업데이트|총정리|체크리스트|노하우|기준|분석|비교|정리)([가-힣A-Z0-9][^.?!다\n]{12,})', line)
    if m_glue:
        cut_pos = m_glue.start(2)
        title_part = line[:cut_pos].strip(" -|·:")
        rest_part = line[cut_pos:].strip()
        if len(title_part) >= 8 and len(rest_part) >= 12:
            return title_part, rest_part
    return line, ""

def normalize_raw_content(raw_text, fallback_filename):
    raw_text = re.sub(r'</?(?:html|body|article|div|span|strong|b|em|i|ul|ol|li)[^>]*>', ' ', raw_text, flags=re.IGNORECASE)
    raw_text = re.sub(r'<h[1-6][^>]*>(.*?)</h[1-6]>', r'\n## \1\n', raw_text, flags=re.IGNORECASE | re.DOTALL)
    raw_text = re.sub(r'</?p[^>]*>', '\n', raw_text, flags=re.IGNORECASE)
    raw_text = re.sub(r'<img[^>]*>', '', raw_text, flags=re.IGNORECASE)

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    if not lines:
        return None, []

    if len(lines) == 1 or len(lines[0]) > 95:
        full_blob = " ".join(lines)
        chunks = re.split(r'\s*##\s*', full_blob)
        first_chunk = chunks[0].strip()
        m_title = re.match(r'^(.{8,68}?(?:분석|비교|계산법|기준|이해|영향|해석|의미|대안|활용법|이유|포인트|조건|고려법|운영법|실수|원인|요약|정리|변화|리스트|차이점|절차|숙지법|한도|방법|법|점검하기|효과|모음))(?=[가-힣A-Z0-9\s])', first_chunk)
        if m_title:
            title = m_title.group(1).strip()
            rest_first = first_chunk[len(title):].strip()
        else:
            s_split = re.split(r'(?<=[.?!])\s+|(?<=다\.)(?=[가-힣])', first_chunk, maxsplit=1)
            if len(s_split[0]) <= 75:
                title = s_split[0].strip()
                rest_first = s_split[1].strip() if len(s_split) > 1 else ""
            else:
                title = os.path.splitext(fallback_filename)[0]
                rest_first = first_chunk

        structured = []
        if rest_first:
            structured.extend(split_sentences_to_paragraphs(rest_first, 3))

        for sub in chunks[1:]:
            sub = sub.strip()
            if not sub:
                continue
            m_sub = re.match(r'^(.{4,55}?(?:이유|방법|기준|원칙|구조|차이|한계|포인트|조건|절차|전략|분석|요령|사례|점검|특징|배경|영향|구분|단계))(?=[가-힣A-Z0-9])', sub)
            if m_sub:
                structured.append("## " + m_sub.group(1).strip())
                sub_body = sub[len(m_sub.group(1)):].strip()
                if sub_body:
                    structured.extend(split_sentences_to_paragraphs(sub_body, 3))
            else:
                s_sub = re.split(r'(?<=[.?!])\s+|(?<=다\.)(?=[가-힣])', sub, maxsplit=1)
                if len(s_sub[0]) <= 65:
                    structured.append("## " + s_sub[0].strip())
                    if len(s_sub) > 1 and s_sub[1].strip():
                        structured.extend(split_sentences_to_paragraphs(s_sub[1], 3))
                else:
                    structured.extend(split_sentences_to_paragraphs(sub, 3))
        return title, structured

    title, extra_para = _split_glued_title_and_body(lines[0])
    structured = []
    if extra_para:
        structured.extend(split_sentences_to_paragraphs(extra_para, 3))
    for line in lines[1:]:
        if line.startswith("## "):
            structured.append(line)
        elif len(line) > 320:
            structured.extend(split_sentences_to_paragraphs(line, 3))
        else:
            structured.append(line)
    return title, structured

def parse_article(filepath):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        raw_text = f.read()
    fname = os.path.basename(filepath)
    title, paragraphs = normalize_raw_content(raw_text, fname)
    if not title:
        return None
    if not paragraphs:
        paragraphs = [title]

    text_only = [p for p in paragraphs if not p.startswith("## ") and not re.match(r'^\[IMG:.+\]$', p, re.IGNORECASE)]
    joined_text = " ".join(text_only) if text_only else title
    raw_desc = joined_text[:125].strip()
    desc = (raw_desc + "...") if len(joined_text) > 125 else raw_desc

    mtime = os.path.getmtime(filepath)
    pub_date = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%d")
    pub_iso = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cat = detect_category(title, joined_text)
    read_mins = max(2, round(len(joined_text) / 450))
    return {
        "filename": fname,
        "slug": slugify(fname),
        "title": title,
        "desc": desc,
        "paragraphs": paragraphs,
        "pub_date": pub_date,
        "pub_iso": pub_iso,
        "category": cat,
        "read_mins": read_mins
    }

def assign_covers(articles, pool):
    covers = {}
    if not pool:
        return covers
    shuffled = list(pool)
    random.Random("kr-guide-cover-order-v2").shuffle(shuffled)
    recent = []
    window = min(6, max(1, len(shuffled) - 1))
    for idx, art in enumerate(articles):
        seed = int(hashlib.md5(art["slug"].encode("utf-8")).hexdigest()[:8], 16)
        start_pos = (idx + seed) % len(shuffled)
        chosen = None
        for offset in range(len(shuffled)):
            cand = shuffled[(start_pos + offset) % len(shuffled)]
            if cand not in recent:
                chosen = cand
                break
        if chosen is None:
            chosen = shuffled[start_pos]
        covers[art["slug"]] = chosen
        recent.append(chosen)
        if len(recent) > window:
            recent.pop(0)
    return covers

def render_nav_html(active_slug="index.html"):
    items = ['<a href="./index.html"' + (' class="active"' if active_slug == "index.html" else "") + '>홈</a>']
    for cat in CATEGORIES:
        cls = ' class="active"' if active_slug == cat["slug"] else ""
        items.append(f'<a href="./{cat["slug"]}"{cls}>{html.escape(cat["name"])}</a>')
    cls_g = ' class="active"' if active_slug == DEFAULT_CATEGORY["slug"] else ""
    items.append(f'<a href="./{DEFAULT_CATEGORY["slug"]}"{cls_g}>{html.escape(DEFAULT_CATEGORY["name"])}</a>')
    items.append(f'<a href="{TARGET_URL}" target="_blank" rel="noopener" class="nav-cta">종합 허브 ↗</a>')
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
    body { font-family: -apple-system, BlinkMacSystemFont, "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; line-height: 1.72; color: #1e293b; background: #f1f5f9; margin: 0; padding: 0; }
    a { color: #1d4ed8; text-decoration: none; }
    a:hover { text-decoration: underline; }
    .site-header { background: #0f172a; color: #ffffff; border-bottom: 3px solid #2563eb; position: sticky; top: 0; z-index: 50; box-shadow: 0 2px 10px rgba(15,23,42,0.18); }
    .header-inner { max-width: 1120px; margin: 0 auto; padding: 14px 20px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; }
    .brand { display: flex; align-items: center; gap: 12px; color: #ffffff; }
    .brand:hover { text-decoration: none; }
    .brand-badge { display: inline-flex; align-items: center; justify-content: center; width: 42px; height: 42px; border-radius: 10px; background: linear-gradient(135deg, #2563eb, #0284c7); font-weight: 800; font-size: 16px; color: #fff; flex-shrink: 0; }
    .brand-text strong { display: block; font-size: 17px; line-height: 1.25; color: #ffffff; }
    .brand-text small { display: block; font-size: 12px; color: #94a3b8; }
    .main-nav { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
    .main-nav a { color: #cbd5e1; font-size: 14px; padding: 7px 12px; border-radius: 6px; font-weight: 500; }
    .main-nav a:hover, .main-nav a.active { background: #1e293b; color: #ffffff; text-decoration: none; }
    .main-nav a.nav-cta { background: #2563eb; color: #ffffff; font-weight: 600; }
    .main-nav a.nav-cta:hover { background: #1d4ed8; }
    .wrap { max-width: 1120px; margin: 24px auto; padding: 0 20px; }

    /* Hero Slider */
    .hero-box { background: #ffffff; border-radius: 14px; padding: 22px; box-shadow: 0 2px 10px rgba(15,23,42,0.06); margin-bottom: 24px; }
    .hero-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid #e2e8f0; }
    .hero-top h1 { margin: 0; font-size: 21px; color: #0f172a; }
    .hero-badge { font-size: 12px; background: #eff6ff; color: #1d4ed8; padding: 4px 12px; border-radius: 999px; font-weight: 700; }
    .slider-wrap { position: relative; border-radius: 12px; overflow: hidden; background: #0f172a; height: 360px; }
    .slide { display: none; position: relative; width: 100%; height: 100%; }
    .slide.active { display: block; }
    .slide img { width: 100%; height: 100%; object-fit: cover; object-position: center; display: block; opacity: 0.85; }
    .slide-caption { position: absolute; left: 0; right: 0; bottom: 0; padding: 24px 26px; background: linear-gradient(to top, rgba(15,23,42,0.96) 0%, rgba(15,23,42,0.75) 65%, transparent 100%); color: #ffffff; }
    .slide-cat { display: inline-block; font-size: 12px; background: #2563eb; color: #fff; padding: 3px 10px; border-radius: 4px; margin-bottom: 8px; font-weight: 600; }
    .slide-caption h2 { margin: 0 0 8px; font-size: 21px; line-height: 1.35; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .slide-caption h2 a { color: #ffffff; }
    .slide-caption p { margin: 0; font-size: 14px; color: #cbd5e1; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .slider-controls { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; gap: 10px; }
    .dots { display: flex; gap: 8px; }
    .dot-btn { border: none; background: #e2e8f0; color: #334155; padding: 6px 13px; border-radius: 6px; font-size: 12px; cursor: pointer; font-weight: 600; }
    .dot-btn.active { background: #2563eb; color: #ffffff; }
    .ref-banner { margin-top: 16px; background: #eff6ff; border-left: 4px solid #2563eb; padding: 12px 16px; border-radius: 6px; font-size: 14px; color: #1e3a8a; }

    /* Category Quick Boxes */
    .cat-overview { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-bottom: 28px; }
    .cat-box { background: #ffffff; border-radius: 10px; padding: 16px 18px; border: 1px solid #e2e8f0; display: flex; flex-direction: column; justify-content: space-between; transition: border-color 0.15s, box-shadow 0.15s; }
    .cat-box:hover { border-color: #2563eb; box-shadow: 0 4px 12px rgba(37,99,235,0.08); text-decoration: none; }
    .cat-box-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
    .cat-box-head strong { font-size: 16px; color: #0f172a; }
    .cat-count { font-size: 12px; background: #f1f5f9; color: #2563eb; padding: 2px 8px; border-radius: 999px; font-weight: 700; }
    .cat-box p { margin: 0; font-size: 13px; color: #64748b; line-height: 1.5; }

    /* Section Header */
    .section-head { display: flex; justify-content: space-between; align-items: center; margin: 28px 0 14px; }
    .section-title { font-size: 19px; color: #0f172a; margin: 0; padding-left: 11px; border-left: 4px solid #2563eb; }
    .more-link { font-size: 13px; font-weight: 600; color: #2563eb; }

    /* Uniform Card Grid */
    .grid-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
    .post-card { background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 1px 5px rgba(15,23,42,0.06); border: 1px solid #e2e8f0; display: flex; flex-direction: column; height: 100%; }
    .thumb-link { display: block; width: 100%; aspect-ratio: 16 / 10; background: #cbd5e1; overflow: hidden; position: relative; }
    .thumb-link img { width: 100%; height: 100%; object-fit: cover; object-position: center; display: block; transition: transform 0.25s ease; }
    .post-card:hover .thumb-link img { transform: scale(1.03); }
    .card-body { padding: 16px 18px 18px; flex: 1; display: flex; flex-direction: column; }
    .card-meta { font-size: 12px; color: #64748b; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .cat-tag { color: #2563eb; background: #eff6ff; padding: 2px 8px; border-radius: 4px; font-weight: 600; }
    .card-body h3 { margin: 0 0 8px; font-size: 16px; line-height: 1.42; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; min-height: 45px; }
    .card-body h3 a { color: #0f172a; }
    .card-body h3 a:hover { color: #2563eb; }
    .card-body p { margin: 0 0 12px; font-size: 13.5px; color: #475569; line-height: 1.58; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; flex: 1; }
    .card-foot { padding-top: 10px; border-top: 1px solid #f1f5f9; display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #94a3b8; }
    .read-more { color: #2563eb; font-weight: 600; }

    /* Pagination */
    .pagination { display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 6px; margin: 32px 0 12px; }
    .page-btn { display: inline-flex; align-items: center; justify-content: center; min-width: 38px; height: 38px; padding: 0 12px; background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; font-weight: 600; color: #334155; }
    .page-btn:hover { border-color: #2563eb; color: #2563eb; text-decoration: none; }
    .page-btn.active { background: #2563eb; border-color: #2563eb; color: #ffffff; }
    .page-btn.disabled { opacity: 0.45; pointer-events: none; }

    /* FAQ Accordion */
    .faq-section { background: #ffffff; border-radius: 12px; padding: 24px; margin-top: 32px; border: 1px solid #e2e8f0; }
    .faq-item { border-bottom: 1px solid #e2e8f0; padding: 14px 0; }
    .faq-item:last-child { border-bottom: none; padding-bottom: 0; }
    .faq-q { width: 100%; text-align: left; background: none; border: none; padding: 0; font-size: 15.5px; font-weight: 700; color: #0f172a; cursor: pointer; display: flex; justify-content: space-between; align-items: center; gap: 12px; }
    .faq-q span.toggle-label { font-size: 12px; color: #2563eb; background: #eff6ff; padding: 3px 9px; border-radius: 999px; flex-shrink: 0; }
    .faq-a { display: none; margin: 10px 0 0; font-size: 14.5px; color: #475569; line-height: 1.68; padding-right: 12px; }
    .faq-item.open .faq-a { display: block; }

    /* Article Detail Page */
    .article-wrap { max-width: 860px; margin: 24px auto; padding: 0 20px; }
    .article-box { background: #ffffff; padding: 34px 38px; border-radius: 14px; box-shadow: 0 2px 10px rgba(15,23,42,0.06); }
    .breadcrumb { font-size: 13px; color: #64748b; margin-bottom: 14px; }
    .article-box h1 { font-size: 26px; line-height: 1.38; color: #0f172a; margin: 0 0 12px; font-weight: 800; }
    .article-meta { font-size: 13px; color: #64748b; margin-bottom: 22px; padding-bottom: 14px; border-bottom: 1px solid #e2e8f0; display: flex; flex-wrap: wrap; gap: 12px; }
    .cover-banner { margin: 0 0 26px; border-radius: 10px; overflow: hidden; aspect-ratio: 16 / 9; background: #e2e8f0; }
    .cover-banner img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .article-box h2 { font-size: 20px; color: #0f172a; margin: 30px 0 14px; padding-left: 12px; border-left: 4px solid #2563eb; line-height: 1.4; }
    .article-box p { margin: 0 0 17px; font-size: 16px; line-height: 1.8; color: #1e293b; }
    .post-figure { margin: 24px 0; text-align: center; }
    .post-figure img { max-width: 100%; height: auto; border-radius: 8px; }
    .ref-note { background: #eff6ff; border-left: 4px solid #2563eb; padding: 15px 18px; margin: 24px 0; border-radius: 6px; font-size: 15px; }
    .related-box { margin-top: 34px; padding-top: 22px; border-top: 1px solid #e2e8f0; }
    .related-box h3 { font-size: 18px; margin: 0 0 14px; color: #0f172a; }
    .related-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 14px; }
    .rel-item { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 14px; }
    .rel-item a { font-size: 14px; font-weight: 600; color: #0f172a; display: block; margin-bottom: 4px; }
    .rel-item span { font-size: 12px; color: #64748b; }

    .site-footer { background: #0f172a; color: #94a3b8; margin-top: 44px; padding: 30px 20px; font-size: 13px; text-align: center; }
    .site-footer a { color: #cbd5e1; }

    @media (max-width: 900px) {
      .grid-cards { grid-template-columns: repeat(2, 1fr); }
    }
    @media (max-width: 640px) {
      .grid-cards { grid-template-columns: 1fr; }
      .slider-wrap { height: 250px; }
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

def render_pagination_html(base_prefix, current_page, total_pages):
    if total_pages <= 1:
        return ""
    def page_href(p):
        if p == 1:
            return f"./{base_prefix}.html"
        return f"./{base_prefix}-page-{p}.html"

    parts = ['<nav class="pagination" aria-label="페이지 탐색">']
    if current_page > 1:
        parts.append(f'<a class="page-btn" href="{page_href(current_page - 1)}">« 이전</a>')
    else:
        parts.append('<span class="page-btn disabled">« 이전</span>')

    for p in range(1, total_pages + 1):
        cls = "page-btn active" if p == current_page else "page-btn"
        parts.append(f'<a class="{cls}" href="{page_href(p)}">{p}</a>')

    if current_page < total_pages:
        parts.append(f'<a class="page-btn" href="{page_href(current_page + 1)}">다음 »</a>')
    else:
        parts.append('<span class="page-btn disabled">다음 »</span>')

    parts.append(f'<span style="font-size:13px;color:#64748b;margin-left:8px;">({current_page} / {total_pages} 페이지)</span>')
    parts.append('</nav>')
    return "".join(parts)

def render_card_html(art, covers, pool, idx=0):
    img_src = covers.get(art["slug"]) or (pool[idx % len(pool)] if pool else "images/1.webp")
    alt_text = f'{art["title"]} - {art["category"]["name"]}'
    return (
        '<article class="post-card">'
        f'<a href="./{art["slug"]}" class="thumb-link"><img src="./{html.escape(img_src)}" alt="{html.escape(alt_text)}" loading="lazy" decoding="async"></a>'
        '<div class="card-body">'
        f'<div class="card-meta"><span class="cat-tag">{html.escape(art["category"]["name"])}</span><span>{art["pub_date"]}</span></div>'
        f'<h3><a href="./{art["slug"]}">{html.escape(art["title"])}</a></h3>'
        f'<p>{html.escape(art["desc"])}</p>'
        f'<div class="card-foot"><span>읽기 약 {art["read_mins"]}분</span><a href="./{art["slug"]}" class="read-more">자세히 보기 →</a></div>'
        '</div></article>'
    )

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
            if not re.search(r'\.(webp|jpg|jpeg|png)$', raw_name, re.IGNORECASE):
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
    related = rng.sample(others, min(6, len(others))) if others else []
    related_html = ""
    if related:
        items = "".join(
            f'<div class="rel-item"><a href="./{r["slug"]}">{html.escape(r["title"])}</a><span>{html.escape(r["category"]["name"])} · {r["pub_date"]}</span></div>'
            for r in related
        )
        related_html = f'<section class="related-box"><h3>함께 읽으면 좋은 실전 가이드</h3><div class="related-grid">{items}</div></section>'

    cover_html = f'<div class="cover-banner"><img src="./{html.escape(cover_img)}" alt="{html.escape(alt_text)}" decoding="async"></div>' if cover_img else ""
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
        f'<div class="article-meta"><span>게시일: {art["pub_date"]}</span><span>분류: {html.escape(art["category"]["name"])}</span><span>읽기 시간: 약 {art["read_mins"]}분</span></div>'
        f'{cover_html}{"".join(body_blocks)}{related_html}'
        f'</article></div>{render_footer_html()}</body></html>'
    )

def render_faq_html():
    rows = []
    for idx, (q, a) in enumerate(FAQ_ITEMS):
        open_cls = " open" if idx == 0 else ""
        lbl = "접기" if idx == 0 else "내용 보기"
        rows.append(
            f'<div class="faq-item{open_cls}">'
            f'<button type="button" class="faq-q" onclick="toggleFaq(this)"><span>{html.escape(q)}</span><span class="toggle-label">{lbl}</span></button>'
            f'<p class="faq-a">{html.escape(a)}</p>'
            '</div>'
        )
    return (
        '<section class="faq-section">'
        '<div class="section-head" style="margin-top:0;"><h2 class="section-title">자주 묻는 확률·운영 핵심 질문 (FAQ)</h2></div>'
        f'{"".join(rows)}'
        '</section>'
    )

def render_index_page(all_articles, covers, pool, page_num, total_pages):
    start = (page_num - 1) * PER_PAGE
    page_articles = all_articles[start:start + PER_PAGE]
    cards_html = "".join(render_card_html(art, covers, pool, start + idx) for idx, art in enumerate(page_articles))
    pagination_html = render_pagination_html("index", page_num, total_pages)

    top_hero_html = ""
    cat_boxes_html = ""
    faq_html = ""

    if page_num == 1:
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
            dots_html.append(f'<button type="button" class="dot-btn{active_cls}" onclick="goSlide({i})">추천 {i+1}</button>')

        top_hero_html = (
            '<section class="hero-box"><div class="hero-top">'
            '<h1>온라인 바카라 데이터 & 실전 전략 포털</h1>'
            f'<span class="hero-badge">총 {len(all_articles)}편 아카이브 · {total_pages}페이지</span></div>'
            f'<div class="slider-wrap">{"".join(slides_html)}</div>'
            f'<div class="slider-controls"><div class="dots">{"".join(dots_html)}</div><div style="font-size:12px;color:#64748b;">핵심 리포트 · 자동 순환</div></div>'
            f'<div class="ref-banner">종합 분석 허브: <a href="{TARGET_URL}" target="_blank" rel="noopener"><strong>온라인 바카라 실전 노하우 및 종합 정보 가이드 (xrdpmj.com)</strong></a>에서 최신 통계와 전략 자료를 확인하세요.</div>'
            '</section>'
        )

        boxes = []
        for cat in CATEGORIES + [DEFAULT_CATEGORY]:
            cnt = sum(1 for a in all_articles if a["category"]["slug"] == cat["slug"])
            boxes.append(
                f'<a href="./{cat["slug"]}" class="cat-box">'
                f'<div class="cat-box-head"><strong>{html.escape(cat["name"])}</strong><span class="cat-count">{cnt}편</span></div>'
                f'<p>{html.escape(cat["desc"])}</p>'
                '</a>'
            )
        cat_boxes_html = f'<section class="cat-overview">{"".join(boxes)}</section>'
        faq_html = render_faq_html()

    interactive_script = (
        '<script>(function(){var s=document.querySelectorAll(".slide"),d=document.querySelectorAll(".dot-btn");'
        'if(s.length){var c=0;window.goSlide=function(n){c=(n+s.length)%s.length;'
        's.forEach(function(x,i){x.classList.toggle("active",i===c);});'
        'd.forEach(function(x,i){x.classList.toggle("active",i===c);});};'
        'setInterval(function(){window.goSlide(c+1);},5000);}'
        'window.toggleFaq=function(btn){var item=btn.parentElement;var isOpen=item.classList.toggle("open");'
        'var lbl=btn.querySelector(".toggle-label");if(lbl)lbl.textContent=isOpen?"접기":"내용 보기";};})();</script>'
    )

    canonical = f"{SITE_URL}/" if page_num == 1 else f"{SITE_URL}/index-page-{page_num}.html"
    page_title = f"{SITE_NAME} | 온라인 바카라 확률 및 전략 리포트" if page_num == 1 else f"{SITE_NAME} - {page_num}페이지"
    sec_heading = "최신 분석 리포트 및 가이드" if page_num == 1 else f"전체 분석 리포트 목록 ({page_num}페이지)"

    return (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{html.escape(page_title)}</title>'
        f'<meta name="description" content="{html.escape(SITE_DESC)}">'
        f'<link rel="canonical" href="{canonical}"><meta name="robots" content="index, follow">'
        f'<style>{render_shared_css()}</style></head><body>{render_nav_html("index.html")}'
        f'<div class="wrap">{top_hero_html}{cat_boxes_html}'
        f'<div class="section-head"><h2 class="section-title">{sec_heading}</h2><span style="font-size:13px;color:#64748b;">페이지당 {PER_PAGE}편 표시</span></div>'
        f'<div class="grid-cards">{cards_html}</div>{pagination_html}{faq_html}</div>'
        f'{render_footer_html()}{interactive_script}</body></html>'
    )

def render_category_page(cat, cat_articles, covers, pool, page_num, total_pages):
    start = (page_num - 1) * PER_PAGE
    page_articles = cat_articles[start:start + PER_PAGE]
    cards_html = "".join(render_card_html(art, covers, pool, start + idx) for idx, art in enumerate(page_articles))
    base_prefix = os.path.splitext(cat["slug"])[0]
    pagination_html = render_pagination_html(base_prefix, page_num, total_pages)
    body_content = f'<div class="grid-cards">{cards_html}</div>{pagination_html}' if cat_articles else '<p style="background:#fff;padding:24px;border-radius:10px;">해당 분류의 새 가이드가 준비 중입니다.</p>'
    canonical = f'{SITE_URL}/{cat["slug"]}' if page_num == 1 else f'{SITE_URL}/{base_prefix}-page-{page_num}.html'
    title_str = f'{cat["name"]} | {SITE_NAME}' if page_num == 1 else f'{cat["name"]} ({page_num}페이지) | {SITE_NAME}'
    return (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{html.escape(title_str)}</title>'
        f'<meta name="description" content="{html.escape(cat["desc"])}">'
        f'<link rel="canonical" href="{canonical}"><meta name="robots" content="index, follow">'
        f'<style>{render_shared_css()}</style></head><body>{render_nav_html(cat["slug"])}'
        '<div class="wrap">'
        f'<div class="hero-box" style="padding:18px 22px;"><h1 style="margin:0 0 6px;font-size:22px;color:#0f172a;">{html.escape(cat["name"])} ({len(cat_articles)}편)</h1>'
        f'<p style="margin:0;font-size:14px;color:#64748b;">{html.escape(cat["desc"])}</p></div>'
        f'{body_content}</div>'
        f'{render_footer_html()}</body></html>'
    )

def main():
    os.makedirs(ARTICLES_DIR, exist_ok=True)
    if os.path.exists(DIST_DIR):
        shutil.rmtree(DIST_DIR, ignore_errors=True)
    os.makedirs(DIST_DIR, exist_ok=True)

    for vf in os.listdir('.'):
        if ((vf.startswith('google') and vf.endswith('.html')) or vf in ('BingSiteAuth.xml', 'c0f681a1eec24e1d85dafdbb7932a584.txt')) and os.path.isfile(vf):
            shutil.copy2(vf, os.path.join(DIST_DIR, vf))
    if os.path.isdir(IMAGES_DIR):
        shutil.copytree(IMAGES_DIR, os.path.join(DIST_DIR, IMAGES_DIR), dirs_exist_ok=True)

    pool = get_available_images()
    txt_files = sorted(
        [f for f in os.listdir(ARTICLES_DIR) if f.endswith(".txt") or f.endswith(".md")],
        key=lambda f: (os.path.getmtime(os.path.join(ARTICLES_DIR, f)), f),
        reverse=True
    )
    articles = [p for p in (parse_article(os.path.join(ARTICLES_DIR, f)) for f in txt_files) if p]
    covers = assign_covers(articles, pool)

    for art in articles:
        with open(os.path.join(DIST_DIR, art["slug"]), "w", encoding="utf-8") as f:
            f.write(render_article_html(art, articles, covers))

    total_index_pages = max(1, math.ceil(len(articles) / PER_PAGE))
    for p in range(1, total_index_pages + 1):
        out_name = "index.html" if p == 1 else f"index-page-{p}.html"
        with open(os.path.join(DIST_DIR, out_name), "w", encoding="utf-8") as f:
            f.write(render_index_page(articles, covers, pool, p, total_index_pages))

    extra_sitemap_urls = []
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for p in range(2, total_index_pages + 1):
        extra_sitemap_urls.append(f'  <url><loc>{SITE_URL}/index-page-{p}.html</loc><lastmod>{today}</lastmod><priority>0.7</priority></url>')

    for cat in CATEGORIES + [DEFAULT_CATEGORY]:
        sub_list = [a for a in articles if a["category"]["slug"] == cat["slug"]]
        total_cat_pages = max(1, math.ceil(len(sub_list) / PER_PAGE))
        base_prefix = os.path.splitext(cat["slug"])[0]
        for p in range(1, total_cat_pages + 1):
            out_name = cat["slug"] if p == 1 else f"{base_prefix}-page-{p}.html"
            with open(os.path.join(DIST_DIR, out_name), "w", encoding="utf-8") as f:
                f.write(render_category_page(cat, sub_list, covers, pool, p, total_cat_pages))
            if p >= 2:
                extra_sitemap_urls.append(f'  <url><loc>{SITE_URL}/{out_name}</loc><lastmod>{today}</lastmod><priority>0.65</priority></url>')

    urls = [f'  <url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>']
    for cat in CATEGORIES + [DEFAULT_CATEGORY]:
        urls.append(f'  <url><loc>{SITE_URL}/{cat["slug"]}</loc><lastmod>{today}</lastmod><priority>0.85</priority></url>')
    urls.extend(extra_sitemap_urls)
    for art in articles:
        urls.append(f'  <url><loc>{SITE_URL}/{art["slug"]}</loc><lastmod>{art["pub_date"]}</lastmod><priority>0.8</priority></url>')

    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>"
    with open(os.path.join(DIST_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)

    with open(os.path.join(DIST_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"[OK] {len(articles)}개 문서 ({total_index_pages}페이지), 이미지 {len(pool)}장 반영 및 Sitemap 생성 완료 -> {DIST_DIR}/")

if __name__ == "__main__":
    main()