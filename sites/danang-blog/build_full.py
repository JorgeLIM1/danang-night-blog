#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""다낭 밤문화 블로그 전체 빌더 — 67개 글 + 카테고리 목록 + 검색"""
import os, json, shutil, re, html as H

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
BRAND = "다낭나이트"
BRAND_EN = "DANANG NIGHT"
POSTS = json.load(open("/tmp/posts/final.json"))

def cat_of(board):
    b = board.replace("nln|","")
    return {
        "danang_karaoke":"가라오케",
        "danang_vipmassage":"불건마·마사지",
        "danang_ecogirl":"에코걸",
        "danang_viptour":"풀빌라·황제투어",
        "danang_nightlife":"밤문화 잡담","danang_bar":"밤문화 잡담",
        "travel_info":"여행정보",
    }.get(b, "밤문화 잡담")

# dedupe by normalized title across sources
seen = {}
order = []
for p in POSTS:
    t = p["title"].replace('떄', '때')
    norm = re.sub(r'[\s\(\)\[\]·]','',t)
    norm = re.sub(r'(2026년?)?(최신|최신판)?','',norm)
    norm = re.sub(r'(가격|시스템|예약|위치|후기|가이드|총정리|이용방법|초이스|실물|프로필|스파|마사지|가라오케)','',norm)
    if norm in seen:
        # keep the longer/more detailed version
        if len(p["text"]) > len(seen[norm]["text"]):
            seen[norm] = p
            for i,o in enumerate(order):
                if o["key"]==norm: order[i]=norm
        continue
    seen[norm] = p
    order.append(norm)

uniq = [seen[k] for k in order]

# Merge duplicate businesses across boards: when two posts describe the same
# place (normalized title match), keep the richer one and append the other's
# unique paragraphs so no info is lost.
# Known business names that appear in multiple posts (same place, different boards)
# Only specific business names (not category words like 에코걸/가라오케/불건마)
BUSINESS_NAMES = [
    "다낭돈키호테", "다낭준코", "다낭업타운", "다낭애플스파", "다낭베안스파",
    "다낭청룡열차", "다낭뉴라이프", "다낭빨간그네", "다낭떄밀이풀스파", "다낭뉴민",
    "다낭풍투이", "다낭요정스파", "다낭수사우나", "다낭캣츠스파", "다낭화월루",
    "다낭사쿠라한인", "다낭에덴가라오케", "다낭더나인", "다낭벤츠",
]

def _norm_key(title):
    n = re.sub(r'[\s\(\)\[\]·]', '', title)
    n = n.replace('떄', '때')
    # Try to match a known business name at the start
    for biz in BUSINESS_NAMES:
        if n.replace('떄','때').startswith(biz):
            return biz
    # Fallback: strip trailing keywords
    n = re.sub(r'(2026년?)?(최신|최신판)?', '', n)
    n = re.sub(r'(가격|시스템|예약|위치|후기|가이드|총정리|이용방법|초이스|실물|프로필|스파|마사지|가라오케|코스|시설|정보|꿀팁)+.*$', '', n)
    return n

_by_key = {}
for p in uniq:
    k = _norm_key(p["title"])
    _by_key.setdefault(k, []).append(p)

merged = []
for k, group in _by_key.items():
    if len(group) == 1:
        merged.append(group[0]); continue
    # keep the longest as primary
    group.sort(key=lambda x: len(x["text"]), reverse=True)
    primary = group[0]
    seen_paras = set()
    extra = []
    for other in group[1:]:
        for para in other["text"].replace("\r\n","\n").split("\n"):
            para = para.strip()
            if para and para not in seen_paras and para not in primary["text"]:
                seen_paras.add(para)
                extra.append(para)
    if extra:
        primary = dict(primary)
        primary["text"] = primary["text"].rstrip() + "\n\n" + "\n".join(extra)
    merged.append(primary)
uniq = merged

def slug(t):
    t = re.sub(r'\s*>\s*다낭.*$','',t)
    t = re.sub(r'\[.*?\]','',t)
    t = re.sub(r'[^\w가-힣]+','-',t.lower())
    return t.strip('-')


def read_min(t):
    m = max(1, min(12, round(len(re.sub(r"<[^>]+>", "", t)) / 350)))
    return m

# group by category
CATS = ["가라오케","불건마·마사지","에코걸","풀빌라·황제투어","밤문화 잡담","여행정보"]
bycat = {c:[] for c in CATS}
for p in uniq:
    bycat[cat_of(p["board"])].append(p)
for c in bycat: bycat[c].sort(key=lambda x:len(x["text"]), reverse=True)

CSS = """
:root{--gold:#e8b339;--gold2:#f5d576;--dark:#0b0d14;--card:#161a28;--card2:#1d2334;--line:#2b3149;--text:#eef0f8;--sub:#9aa4c4}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",-apple-system,sans-serif;background:var(--dark);color:var(--text);line-height:1.85;font-size:16px}
.wrap{max-width:820px;margin:0 auto;padding:0 20px 90px}
.topbar{position:sticky;top:0;z-index:30;background:rgba(11,13,20,.94);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);padding:12px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.topbar a.brand{text-decoration:none;font-weight:900;letter-spacing:-.5px;font-size:1.1rem;background:linear-gradient(135deg,var(--gold),var(--gold2));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;white-space:nowrap}
.nav{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}
.nav::-webkit-scrollbar{display:none}
.nav a{text-decoration:none;color:var(--sub);font-size:.82rem;font-weight:700;padding:5px 10px;border-radius:8px;white-space:nowrap;border:1px solid transparent}
.nav a.on,.nav a:hover{color:var(--gold);border-color:var(--line);background:var(--card)}
.hero{text-align:center;padding:46px 20px 20px}
.hero .badge{display:inline-block;background:linear-gradient(135deg,var(--gold),var(--gold2));color:#191200;font-weight:800;font-size:.78rem;padding:5px 15px;border-radius:999px;margin-bottom:12px}
.hero h1{font-size:clamp(1.4rem,5vw,2rem);letter-spacing:-.5px;line-height:1.35}
.hero p{color:var(--sub);margin-top:10px;font-size:.92rem}
.search{max-width:520px;margin:18px auto 0;padding:0 20px}
.search input{width:100%;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:13px 16px;color:var(--text);font-size:.95rem}
.posts{display:grid;gap:12px;margin-top:22px}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;text-decoration:none;transition:border-color .15s,transform .15s}
.card:hover{border-color:var(--gold);transform:translateY(-2px)}
.card h2{font-size:1.04rem;line-height:1.45;letter-spacing:-.2px}
.card .cd{color:var(--sub);font-size:.85rem;margin-top:6px;line-height:1.6;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .m{color:var(--sub);font-size:.82rem;margin-top:6px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.card .tag{border:1px solid var(--line);border-radius:7px;padding:1px 8px;font-size:.72rem;color:var(--sub)}
.crumb{padding:16px 20px 0;font-size:.85rem;color:var(--sub);max-width:820px;margin:0 auto}
.crumb a{color:var(--gold);text-decoration:none;font-weight:700}
article.post{padding:6px 0 0}
article.post .hd{padding:24px 0 4px}
article.post h1{font-size:clamp(1.35rem,4.5vw,1.9rem);line-height:1.4;letter-spacing:-.5px}
article.post .meta{color:var(--sub);font-size:.82rem;margin-top:10px}
article.post .cover{width:100%;max-height:360px;object-fit:cover;border-radius:14px;border:1px solid var(--line);margin:16px 0}
article.post .body{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px}
article.post .body h2{color:var(--gold);font-size:1.02rem;margin:16px 0 6px}
article.post .body h2:first-child{margin-top:0}
article.post .body h3{font-size:.95rem;margin:12px 0 4px}
article.post .body p{margin:7px 0;word-break:keep-all}
.relate{margin-top:16px}
.relate h2{color:var(--gold);font-size:.95rem;margin:0 4px 8px}
.reserve{position:sticky;bottom:0;background:rgba(13,16,26,.95);backdrop-filter:blur(12px);border-top:1px solid var(--line);padding:12px 16px;display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.reserve a{text-decoration:none;font-weight:800;padding:11px 30px;border-radius:12px;font-size:.95rem}
.kakao{background:#fee500;color:#191600}
.tg{background:linear-gradient(135deg,#2aabee,#229ed9);color:#fff}

.menu{background:var(--card);border:1px solid var(--gold);border-radius:12px;padding:14px 16px;margin:12px 0}
.menu h3{color:var(--gold);font-size:.95rem;margin:0 0 8px}
.menu table{width:100%;border-collapse:collapse;font-size:.92rem}
.menu td{padding:6px 4px;border-bottom:1px dashed var(--line);vertical-align:top}
.menu .ml{color:var(--text);font-weight:700;white-space:nowrap}
.menu .mp{color:var(--gold);font-weight:800;text-align:right;white-space:nowrap}
.menu .note td{color:var(--sub);font-size:.85rem;border-bottom:none}
p.lead{background:linear-gradient(160deg,#241f38,var(--card));border-left:3px solid var(--gold);border-radius:10px;padding:12px 16px;margin:0 0 14px;font-size:.95rem;color:var(--text)}
.mapbox{margin-top:18px}
.summary{background:linear-gradient(160deg,#20263e,var(--card));border:1px solid var(--gold);border-radius:14px;padding:18px 20px;margin-top:16px}
.summary h2{color:var(--gold);font-size:.98rem;margin:0 0 10px}
.summary dl{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:.9rem}
.summary dt{color:var(--sub);font-weight:700;white-space:nowrap}
.summary dd{margin:0;word-break:keep-all}
.faqbox{margin-top:16px}
.faqbox details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin-top:8px}
.faqbox summary{cursor:pointer;font-weight:700;font-size:.92rem;color:var(--gold)}
.faqbox p{margin:8px 0 0;font-size:.92rem}
footer{color:var(--sub);text-align:center;padding:34px 20px;font-size:.78rem;border-top:1px solid var(--line);margin-top:34px}
@media(max-width:600px){body{font-size:15px}.card h2{font-size:.98rem}}
"""

COVERS = {"가라오케":"karaoke.jpg","불건마·마사지":"massage.jpg","에코걸":"ecogirl.jpg","풀빌라·황제투어":"villa.jpg","밤문화 잡담":"bar.jpg","여행정보":"hero.jpg"}

def shell(title, desc, inner, active="", root="./", url="", schema="", keywords=""):
    nav = ""
    for c in CATS:
        cls = "on" if c==active else ""
        nav += f'<a class="{cls}" href="{root}cat/{slug(c)}/">{c}</a>'
    head_meta = ""
    if url:
        img = url + "img/hero.jpg"
        head_meta = (
            f'<link rel="canonical" href="{url}">'
            f'<meta name="keywords" content="{keywords}">'
            f'<meta property="og:type" content="article">'
            f'<meta property="og:title" content="{H.escape(title)}">'
            f'<meta property="og:description" content="{H.escape(desc)}">'
            f'<meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{img}">'
            f'<meta name="twitter:card" content="summary_large_image">'
            f'<meta name="twitter:title" content="{H.escape(title)}">'
            f'<meta name="twitter:image" content="{img}">'
        )
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H.escape(title[:55])} | {BRAND}</title>
<meta name="description" content="{H.escape(desc)}">
{head_meta}
{schema}
<style>{CSS}</style></head><body>
<div class="topbar"><a class="brand" href="{root}">{BRAND}</a><nav class="nav">{nav}</nav></div>
{inner}
<footer>© 2026 {BRAND} · {BRAND_EN}<br>본 사이트는 여행 정보 제공 목적이며 가격은 상담을 통해 안내해 드립니다.</footer>
<div class="reserve"><a class="kakao" href="#">카카오톡 상담</a><a class="tg" href="#">텔레그램 상담</a></div>
</body></html>"""



def extract_facts(text):
    """본문에서 가격/주소/시간 등 핵심 정보를 추출해 요약 카드를 만든다"""
    t = re.sub(r"<[^>]+>", "\n", text)
    t = H.unescape(t)
    lines = [l.strip() for l in t.split("\n") if l.strip()]
    keys = []
    for l in lines:
        if re.search(r"(주소|위치|Address)", l) and len(l) < 120:
            keys.append(("주소", re.sub(r"^[-\s]*주소\s*[:：]?\s*", "", l)))
        elif re.search(r"(영업시간|오픈|운영시간|营业)", l) and len(l) < 100:
            keys.append(("영업시간", re.sub(r"^[-\s]*[영업오픈운영시간]+\s*[:：]?\s*", "", l)))
        elif re.search(r"(가격|금액|요금|세트|코스|불|dollar|USD|\$)", l) and re.search(r"\d", l) and len(l) < 120:
            keys.append(("가격", l))
    # dedupe & trim
    seen = set(); out = []
    for k, v in keys:
        v = re.sub(r"\s+", " ", v).strip(" -·:")
        if v and (k, v) not in seen and len(out) < 4:
            seen.add((k, v)); out.append((k, v))
    return out

def make_faq(title, text):
    """업소 글에서 Q&A를 자동 생성 (FAQPage 구조화용)"""
    plain = re.sub(r"<[^>]+>", "\n", text)
    plain = H.unescape(plain)
    qs = []
    for kw, q in [("예약", f"{title}는 어떻게 예약하나요?"), ("가격", f"{title} 가격은 어느 정도 인가요?"), ("위치", f"{title} 위치는 어디인가요?")]:
        m = None
        for l in plain.split("\n"):
            l = l.strip()
            if kw in l and len(l) > 20 and len(l) < 200 and not l.startswith(("#", "##")):
                m = l; break
        if m: qs.append((q, re.sub(r"\s+", " ", m)))
    return qs


LEADS = [
    "다낭 밤문화를 제대로 즐기려면 사전 정보가 전부예요. 이 글에서 {t}의 시설·가격·동선을 한 번에 정리해 드릴게요.",
    "처음 가는 곳이라 긴장되죠? {t}을(를) 방문 전에 알아두면 좋은 포인트만 콕 집어 정리했습니다.",
    "업소 선택은 결국 정보력 싸움이에요. {t}의 핵심 정보만 압축해 전수합니다.",
    "방문 동선부터 예산 세우기까지, {t} 이용에 필요한 걸 순서대로 정리했으니 참고하세요.",
]

def make_lead(title, cat):
    import hashlib
    h = int(hashlib.md5(title.encode()).hexdigest(), 16)
    lead = LEADS[h % len(LEADS)]
    return lead.format(t=H.escape(title))

ADDR_RE = re.compile(r"([-]?\s*주소\s*[:：]?\s*)([^\r\n]{10,90})")

def find_address(text):
    m = ADDR_RE.search(text)
    if m:
        a = re.sub(r"\s+", " ", m.group(2)).strip()
        a = re.sub(r"(구글맵|지도).*", "", a).strip()
        return a
    return None

def map_html(addr):
    from urllib.parse import quote_plus
    q = quote_plus(addr)
    return (f'<div class="mapbox"><iframe loading="lazy" '
            f'src="https://maps.google.com/maps?q={q}&output=embed" '
            f'style="width:100%;height:320px;border:0;border-radius:14px" '
            f'referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>')


# Heading keywords that are likely section titles when glued mid-text.
# Only include words that rarely appear at the end of a normal sentence.
HEAD_WORDS = r"(?:소개|특징|장점|단점|총정리|꿀팁|요약|리스트)"

def normalize_text(text):
    """Normalise line endings and recover structure from flattened blobs.

    Some source posts arrived flattened (no newlines, headings glued to the
    previous sentence, numbered lists run together). We:
      1. promote glued heading keywords (소개/특징/…) to real ## lines
      2. split numbered list items ("1. ", "2. " …) onto their own lines
      3. split remaining long paragraphs at sentence boundaries
    """
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    has_md = ("\n## " in t) or ("\n### " in t)
    if not has_md:
        # Promote glued heading keywords to ## lines
        t = re.sub(r"(?<=\S)([가-힣A-Za-z0-9 ]{1,12}" + HEAD_WORDS + r")(?=[가-힣])",
                   lambda m: "\n\n## " + m.group(1) + "\n\n", t)
        # Split numbered list items onto their own lines
        t = re.sub(r"(?<=\S)\s*(?=\d{1,2}\.\s)", "\n", t)
    # Split any remaining very long single lines into sentence-sized paragraphs
    parts = []
    for ln in t.split("\n"):
        if len(ln) > 300 and not ln.startswith("##") and not ln.startswith("###"):
            sents = re.split(r"(?<=[.!?。])\s*", ln)
            if len(sents) > 1:
                for s in sents:
                    if s.strip():
                        parts.append(s.strip())
                continue
        parts.append(ln)
    t = "\n".join(parts)
    # Collapse triple+ blank lines
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t

def body_to_html(text):
    text = normalize_text(text)
    # split on both \n and \r\n (source has mixed line endings)
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = t.split("\n")
    out = []
    buf = []
    def flush():
        if buf:
            s = " ".join(x.strip() for x in buf).strip()
            if s:
                out.append(f"<p>{H.escape(s)}</p>")
            buf.clear()
    def is_menu(ln):
        # detect menu/pricing lines like "A. 숏타임 250만동" or "누루추가"
        return re.match(r'^[A-Z][\.\)]\s*\S', ln) or re.search(r'[\d,]+만동|\d+\s*만\s*원|코스\s*설명|가격표|메뉴', ln)
    menu_buf = []
    for ln in lines:
        ln2 = ln.strip()
        if ln2.startswith("### "):
            flush()
            if menu_buf:
                out.append(render_menu(menu_buf)); menu_buf = []
            out.append(f"<h3>{H.escape(ln2[4:].strip())}</h3>")
        elif ln2.startswith("## "):
            flush()
            if menu_buf:
                out.append(render_menu(menu_buf)); menu_buf = []
            out.append(f"<h2>{H.escape(ln2[3:].strip())}</h2>")
        elif not ln2:
            flush()
        else:
            if is_menu(ln2):
                menu_buf.append(ln2)
            else:
                buf.append(ln2)
    flush()
    if menu_buf:
        out.append(render_menu(menu_buf))
    return "\n".join(out)

def render_menu(lines):
    # try to parse "label price" pairs
    rows = []
    for ln in lines:
        ln = re.sub(r'^[\s\-·]+', '', ln)
        # split label and price
        m = re.match(r'^(.+?)\s*[\(（]?\s*([\d,]+만동|[\d,]+\s*원)\s*\)?\s*(.*)$', ln)
        if m:
            label = m.group(1).strip(' ·-')
            price = m.group(2).replace(' ', '')
            note = m.group(3).strip()
            rows.append((label, price, note))
        else:
            rows.append((ln, '', ''))
    html = '<div class="menu"><h3>📋 코스 · 가격</h3><table>'
    for label, price, note in rows:
        html += f'<tr><td class="ml">{H.escape(label)}</td>'
        if price:
            html += f'<td class="mp">{H.escape(price)}</td>'
        else:
            html += '<td class="mp"></td>'
        html += '</tr>'
        if note:
            html += f'<tr class="note"><td colspan="2">{H.escape(note)}</td></tr>'
    html += '</table></div>'
    return html


def fix_text(t):
    reps = [
        ('업소 選び','업소 선택'),('選べ','선택'),('伝授합니다','전수합니다'),('伝授','전수'),
        ('재대로','제대로'),('선새해','선사해'),('때문에는','때문에'),
    ]
    for k,v in reps: t = t.replace(k,v)
    return t

for p in POSTS:
    p["text"] = fix_text(p["text"])
    p["slug"] = slug(p["title"])
    p["body"] = body_to_html(p["text"])

def build():
    # Recompute derived fields (slug/body) for all uniq posts
    for p in uniq:
        p["slug"] = slug(p["title"])
        p["body"] = body_to_html(p["text"])
    if os.path.exists(DIST): shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT,"img"), os.path.join(DIST,"img"))
    os.makedirs(os.path.join(DIST,"cat"), exist_ok=True)

    # index: all posts grouped, first card per category as feature + full list
    cards=""
    for p in uniq:
        c = cat_of(p["board"])
        desc = H.escape(re.sub(r'<[^>]+>','',p['body'])[:120].strip())
        cards += f"""<a class="card" href="{p['slug']}/"><h2>{H.escape(p['title'])}</h2><p class="cd">{desc}…</p><div class="m"><span class="tag">{c}</span><span>{read_min(p['text'])}분 분량</span></div></a>"""
    hero = f"""<div class="hero"><span class="badge">{BRAND_EN}</span><h1>다낭 밤문화 · 유흥 종합 가이드</h1><p>다낭 가라오케 추천 · 가격 비교 · 에코걸 · 불건마 마사지 · 풀빌라까지 — 한인 여행자를 위해 {len(uniq)}개 글을 한 곳에서 정리했습니다.</p></div>
<div class="search"><input id="q" placeholder="제목 검색…" oninput="flt(this.value)"></div>
<div class="wrap"><div class="posts" id="list">{cards}</div></div>
<script>function flt(v){{v=v.toLowerCase();document.querySelectorAll('#list .card').forEach(c=>{{c.style.display=c.textContent.toLowerCase().includes(v)?'':'none'}})}}</script>"""
    open(os.path.join(DIST,"index.html"),"w",encoding="utf-8").write(shell(f"{BRAND} — 다낭 밤문화 블로그", "다낭 가라오케·에코걸·마사지·풀빌라 총정리", hero))

    # category pages
    for c in CATS:
        lst = bycat.get(c,[])
        if not lst: continue
        cards=""
        for p in lst:
            desc = H.escape(re.sub(r'<[^>]+>','',p['body'])[:120].strip())
            cards += f"""<a class="card" href="../{p['slug']}/"><h2>{H.escape(p['title'])}</h2><p class="cd">{desc}…</p><div class="m"><span>{read_min(p['text'])}분 분량</span></div></a>"""
        cover = COVERS.get(c,"hero.jpg")
        hero = f"""<div class="hero"><span class="badge">{c}</span><h1>{c} 글 모음</h1><p>총 {len(lst)}개의 글을 확인하세요.</p></div>
<div class="wrap"><img class="cover" style="max-height:220px;border-radius:14px" src="../../img/{cover}" alt="{c}"><div class="posts">{cards}</div></div>"""
        os.makedirs(os.path.join(DIST,"cat",slug(c)), exist_ok=True)
        open(os.path.join(DIST,"cat",slug(c),"index.html"),"w",encoding="utf-8").write(shell(f"{c} | {BRAND}", f"다낭 {c} 총정리", hero, active=c, root="../../"))

    # post pages
    VENUE_COVERS = [
        ("준코", "venues/opt_junko_1.jpg"),
        ("에덴", "venues/opt_eden_1.jpg"),
        ("업타운", "venues/opt_uptown_1.jpg"),
        ("벤츠", "venues/opt_benz_1.jpg"),
        ("더나인", "venues/opt_the9_1.jpg"),
        ("원오페라", "venues/opt_wonopera_1.jpg"),
        ("BMW", "venues/opt_bmw_1.jpg"),
    ]
    def pick_cover(p):
        t = p["title"]
        for key, img in VENUE_COVERS:
            if key in t:
                return img
        return COVERS.get(cat_of(p["board"]), "hero.jpg")
    for p in uniq:
        cover = pick_cover(p)
        body = p["body"]
        base = f"https://www.danang-nightlifes.com/{p['slug']}/"
        firstp = re.sub(r"<[^>]+>", "", p["body"])[:150].strip()
        desc_raw = p.get('desc') or firstp[:140]
        desc = H.escape(desc_raw)
        keywords = H.escape(p.get('tags', ''))
        alt_txt = f"{p['title']} — {cat_of(p['board'])}"
        ld_graph = [{
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": p["title"],
            "description": firstp[:150],
            "inLanguage": "ko",
            "keywords": p.get('tags', ''),
            "datePublished": "2026-12-15",
            "author": {"@type": "Organization", "name": BRAND},
            "image": f"https://www.danang-nightlifes.com/img/{cover}",
        }, {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": BRAND, "item": "https://www.danang-nightlifes.com/"},
                {"@type": "ListItem", "position": 2, "name": cat_of(p["board"]), "item": f"https://www.danang-nightlifes.com/cat/{slug(cat_of(p['board']))}/"},
                {"@type": "ListItem", "position": 3, "name": p["title"]},
            ],
        }]
        faqs = make_faq(p["title"], p["body"])
        if faqs:
            ld_graph.append({
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
            })
        schema = '<script type="application/ld+json">' + json.dumps(ld_graph, ensure_ascii=False) + '</script>'
        facts = extract_facts(p["body"])
        summary_html = ""
        if facts:
            summary_html = '<div class="summary"><h2>⚡ 핵심 요약</h2><dl>' + "".join(
                f"<dt>{k}</dt><dd>{H.escape(v)}</dd>" for k, v in facts) + "</dl></div>"
        faq_html = ""
        if faqs:
            faq_html = '<div class="faqbox">' + "".join(
                f"<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>" for q, a in faqs) + "</div>"
        # related: same category
        rel=""
        same=[q for q in uniq if cat_of(q["board"])==cat_of(p["board"]) and q is not p][:4]
        if same:
            rel='<div class="relate"><h2>관련 글</h2>'
            for q in same:
                rel+=f'<a class="card" href="{q["slug"]}/" style="display:block;margin-top:8px"><h2>{H.escape(q["title"])}</h2></a>'
            rel+='</div>'
        addr = find_address(p["body"])
        maph = map_html(addr) if addr else ""
        leadp = f'<p class="lead">{make_lead(p["title"], cat_of(p["board"]))}</p>'
        inner=f"""<nav class="crumb"><a href="./">← 목록</a> · <span style="color:var(--gold)">{cat_of(p['board'])}</span></nav>
<article class="post"><div class="wrap">
<div class="hd"><h1>{H.escape(p['title'])}</h1><div class="meta">{cat_of(p['board'])} · 약 {read_min(p['text'])}분 분량</div></div>
<img class="cover" src="../img/{cover}" alt="{alt_txt}">
{summary_html}
<div class="body">{leadp}{body}{maph}</div>
{faq_html}
{rel}
</div></article>"""
        os.makedirs(os.path.join(DIST,p["slug"]), exist_ok=True)
        open(os.path.join(DIST,p["slug"],"index.html"),"w",encoding="utf-8").write(shell(p["title"], desc, inner, root="../", url=base, schema=schema, keywords=keywords))

    # sitemap.xml
    BASE = "https://www.danang-nightlifes.com"
    urls = [f"{BASE}/"]
    for c in CATS:
        if bycat.get(c): urls.append(f"{BASE}/cat/{slug(c)}/")
    for p in uniq: urls.append(f"{BASE}/{p['slug']}/")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        sm += f"<url><loc>{u}</loc><changefreq>weekly</changefreq><priority>{'1.0' if u==BASE+'/' else '0.7'}</priority></url>\n"
    sm += "</urlset>"
    open(os.path.join(DIST,"sitemap.xml"),"w",encoding="utf-8").write(sm)
    open(os.path.join(DIST,"robots.txt"),"w").write("User-agent: *\nAllow:\nSitemap: " + BASE + "/sitemap.xml\n")
    print("built", len(uniq), "unique posts across", len([c for c in CATS if bycat.get(c)]), "categories + sitemap/robots")


def extract_facts(text):
    """본문에서 가격/주소/시간 등 핵심 정보를 추출해 요약 카드를 만든다"""
    t = re.sub(r"<[^>]+>", "\n", text)
    t = H.unescape(t)
    lines = [l.strip() for l in t.split("\n") if l.strip()]
    keys = []
    for l in lines:
        if re.search(r"(주소|위치|Address)", l) and len(l) < 120:
            keys.append(("주소", re.sub(r"^[-\s]*주소\s*[:：]?\s*", "", l)))
        elif re.search(r"(영업시간|오픈|운영시간|营业)", l) and len(l) < 100:
            keys.append(("영업시간", re.sub(r"^[-\s]*[영업오픈운영시간]+\s*[:：]?\s*", "", l)))
        elif re.search(r"(가격|금액|요금|세트|코스|불|dollar|USD|\$)", l) and re.search(r"\d", l) and len(l) < 120:
            keys.append(("가격", l))
    # dedupe & trim
    seen = set(); out = []
    for k, v in keys:
        v = re.sub(r"\s+", " ", v).strip(" -·:")
        if v and (k, v) not in seen and len(out) < 4:
            seen.add((k, v)); out.append((k, v))
    return out

def make_faq(title, text):
    """업소 글에서 Q&A를 자동 생성 (FAQPage 구조화용)"""
    plain = re.sub(r"<[^>]+>", "\n", text)
    plain = H.unescape(plain)
    qs = []
    for kw, q in [("예약", f"{title}는 어떻게 예약하나요?"), ("가격", f"{title} 가격은 어느 정도 인가요?"), ("위치", f"{title} 위치는 어디인가요?")]:
        m = None
        for l in plain.split("\n"):
            l = l.strip()
            if kw in l and len(l) > 20 and len(l) < 200 and not l.startswith(("#", "##")):
                m = l; break
        if m: qs.append((q, re.sub(r"\s+", " ", m)))
    return qs


LEADS = [
    "다낭 밤문화를 제대로 즐기려면 사전 정보가 전부예요. 이 글에서 {t}의 시설·가격·동선을 한 번에 정리해 드릴게요.",
    "처음 가는 곳이라 긴장되죠? {t}을(를) 방문 전에 알아두면 좋은 포인트만 콕 집어 정리했습니다.",
    "업소 선택은 결국 정보력 싸움이에요. {t}의 핵심 정보만 압축해 전수합니다.",
    "방문 동선부터 예산 세우기까지, {t} 이용에 필요한 걸 순서대로 정리했으니 참고하세요.",
]

def make_lead(title, cat):
    import hashlib
    h = int(hashlib.md5(title.encode()).hexdigest(), 16)
    lead = LEADS[h % len(LEADS)]
    return lead.format(t=H.escape(title))

ADDR_RE = re.compile(r"([-]?\s*주소\s*[:：]?\s*)([^\r\n]{10,90})")

def find_address(text):
    m = ADDR_RE.search(text)
    if m:
        a = re.sub(r"\s+", " ", m.group(2)).strip()
        a = re.sub(r"(구글맵|지도).*", "", a).strip()
        return a
    return None

def map_html(addr):
    from urllib.parse import quote_plus
    q = quote_plus(addr)
    return (f'<div class="mapbox"><iframe loading="lazy" '
            f'src="https://maps.google.com/maps?q={q}&output=embed" '
            f'style="width:100%;height:320px;border:0;border-radius:14px" '
            f'referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>')


# Heading keywords that are likely section titles when glued mid-text.
# Only include words that rarely appear at the end of a normal sentence.
HEAD_WORDS = r"(?:소개|특징|장점|단점|총정리|꿀팁|요약|리스트)"

def normalize_text(text):
    """Normalise line endings and recover structure from flattened blobs.

    Some source posts arrived flattened (no newlines, headings glued to the
    previous sentence, numbered lists run together). We:
      1. promote glued heading keywords (소개/특징/…) to real ## lines
      2. split numbered list items ("1. ", "2. " …) onto their own lines
      3. split remaining long paragraphs at sentence boundaries
    """
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    has_md = ("\n## " in t) or ("\n### " in t)
    if not has_md:
        # Promote glued heading keywords to ## lines
        t = re.sub(r"(?<=\S)([가-힣A-Za-z0-9 ]{1,12}" + HEAD_WORDS + r")(?=[가-힣])",
                   lambda m: "\n\n## " + m.group(1) + "\n\n", t)
        # Split numbered list items onto their own lines
        t = re.sub(r"(?<=\S)\s*(?=\d{1,2}\.\s)", "\n", t)
    # Split any remaining very long single lines into sentence-sized paragraphs
    parts = []
    for ln in t.split("\n"):
        if len(ln) > 300 and not ln.startswith("##") and not ln.startswith("###"):
            sents = re.split(r"(?<=[.!?。])\s*", ln)
            if len(sents) > 1:
                for s in sents:
                    if s.strip():
                        parts.append(s.strip())
                continue
        parts.append(ln)
    t = "\n".join(parts)
    # Collapse triple+ blank lines
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t

def body_to_html(text):
    text = normalize_text(text)
    # split on both \n and \r\n (source has mixed line endings)
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = t.split("\n")
    out = []
    buf = []
    def flush():
        if buf:
            s = " ".join(x.strip() for x in buf).strip()
            if s:
                out.append(f"<p>{H.escape(s)}</p>")
            buf.clear()
    def is_menu(ln):
        # detect menu/pricing lines like "A. 숏타임 250만동" or "누루추가"
        return re.match(r'^[A-Z][\.\)]\s*\S', ln) or re.search(r'[\d,]+만동|\d+\s*만\s*원|코스\s*설명|가격표|메뉴', ln)
    menu_buf = []
    for ln in lines:
        ln2 = ln.strip()
        if ln2.startswith("### "):
            flush()
            if menu_buf:
                out.append(render_menu(menu_buf)); menu_buf = []
            out.append(f"<h3>{H.escape(ln2[4:].strip())}</h3>")
        elif ln2.startswith("## "):
            flush()
            if menu_buf:
                out.append(render_menu(menu_buf)); menu_buf = []
            out.append(f"<h2>{H.escape(ln2[3:].strip())}</h2>")
        elif not ln2:
            flush()
        else:
            if is_menu(ln2):
                menu_buf.append(ln2)
            else:
                buf.append(ln2)
    flush()
    if menu_buf:
        out.append(render_menu(menu_buf))
    return "\n".join(out)

def render_menu(lines):
    # try to parse "label price" pairs
    rows = []
    for ln in lines:
        ln = re.sub(r'^[\s\-·]+', '', ln)
        # split label and price
        m = re.match(r'^(.+?)\s*[\(（]?\s*([\d,]+만동|[\d,]+\s*원)\s*\)?\s*(.*)$', ln)
        if m:
            label = m.group(1).strip(' ·-')
            price = m.group(2).replace(' ', '')
            note = m.group(3).strip()
            rows.append((label, price, note))
        else:
            rows.append((ln, '', ''))
    html = '<div class="menu"><h3>📋 코스 · 가격</h3><table>'
    for label, price, note in rows:
        html += f'<tr><td class="ml">{H.escape(label)}</td>'
        if price:
            html += f'<td class="mp">{H.escape(price)}</td>'
        else:
            html += '<td class="mp"></td>'
        html += '</tr>'
        if note:
            html += f'<tr class="note"><td colspan="2">{H.escape(note)}</td></tr>'
    html += '</table></div>'
    return html


if __name__=="__main__":
    build()
