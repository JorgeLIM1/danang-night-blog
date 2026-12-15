#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""다낭 밤문화 블로그 빌더 — 두 소스 사이트(danang-nightlifes.com / danang24.net) 글을 각색해 정적 블로그 생성"""
import os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
BRAND = "다낭나이트"          #暂定 브랜드명 — 여기서 한 번만 바꾸면 전체 반영
BRAND_EN = "DANANG NIGHT"

CSS = """
:root{--gold:#e8b339;--gold2:#f5d576;--dark:#0b0d14;--card:#161a28;--card2:#1d2334;--line:#2b3149;--text:#eef0f8;--sub:#9aa4c4}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",-apple-system,sans-serif;background:var(--dark);color:var(--text);line-height:1.85;font-size:16px;-webkit-font-smoothing:antialiased}
.wrap{max-width:820px;margin:0 auto;padding:0 20px 90px}
a{color:inherit}
.topbar{position:sticky;top:0;z-index:30;background:rgba(11,13,20,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);padding:14px 20px;display:flex;align-items:center;justify-content:center;gap:12px}
.topbar a.brand{text-decoration:none;font-weight:900;letter-spacing:-.5px;font-size:1.15rem;background:linear-gradient(135deg,var(--gold),var(--gold2));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.hero{text-align:center;padding:54px 20px 30px}
.hero .badge{display:inline-block;background:linear-gradient(135deg,var(--gold),var(--gold2));color:#191200;font-weight:800;font-size:.8rem;padding:5px 16px;border-radius:999px;margin-bottom:14px}
.hero h1{font-size:clamp(1.5rem,5vw,2.2rem);letter-spacing:-.5px;line-height:1.35}
.hero p{color:var(--sub);margin-top:12px;font-size:.95rem;word-break:keep-all}
.posts{display:grid;gap:14px;margin-top:26px}
.card{display:grid;grid-template-columns:150px 1fr;background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;transition:transform .15s,border-color .15s}
.card:hover{border-color:var(--gold);transform:translateY(-2px)}
.card img{width:100%;height:100%;min-height:118px;object-fit:cover}
.card .b{padding:14px 16px}
.card h2{font-size:1.08rem;letter-spacing:-.3px;line-height:1.45}
.card .d{color:var(--sub);font-size:.86rem;margin-top:6px}
.card .tag{display:inline-block;border:1px solid var(--line);border-radius:7px;padding:1px 9px;font-size:.74rem;color:var(--sub);margin-top:8px}
.crumb{padding:16px 20px 0;font-size:.86rem;color:var(--sub);max-width:820px;margin:0 auto}
.crumb a{color:var(--gold);text-decoration:none;font-weight:700}
article.post{padding:8px 0 0}
article.post .title{padding:26px 0 6px}
article.post h1{font-size:clamp(1.4rem,4.5vw,2rem);letter-spacing:-.5px;line-height:1.4}
article.post .meta{color:var(--sub);font-size:.85rem;margin-top:10px}
article.post .cover{width:100%;max-height:420px;object-fit:cover;border-radius:16px;border:1px solid var(--line);margin:18px 0}
article.post section{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px 20px;margin-top:14px}
article.post section h2{color:var(--gold);font-size:1.05rem;margin-bottom:10px}
article.post section p{margin:8px 0;word-break:keep-all}
article.post section ul{padding-left:20px}
article.post section li{margin:6px 0}
.reserve{position:sticky;bottom:0;background:rgba(13,16,26,.94);backdrop-filter:blur(12px);border-top:1px solid var(--line);padding:12px 16px;display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.reserve a{text-decoration:none;font-weight:800;padding:11px 30px;border-radius:12px;font-size:.95rem}
.kakao{background:#fee500;color:#191600}
.tg{background:linear-gradient(135deg,#2aabee,#229ed9);color:#fff}
footer{color:var(--sub);text-align:center;padding:36px 20px;font-size:.8rem;border-top:1px solid var(--line);margin-top:36px}
@media(max-width:600px){.card{grid-template-columns:110px 1fr}.card img{min-height:100px}.card h2{font-size:.98rem}body{font-size:15px}}
"""

def esc(s): return s

def page(title, desc, body, cover=""):
    head = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | {BRAND}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{cover}">
<style>{CSS}</style></head><body>
<div class="topbar"><a class="brand" href="./">{BRAND} <small style="font-weight:400;color:var(--sub)">{BRAND_EN}</small></a></div>
{body}
<footer>© 2026 {BRAND}. 본 사이트는 여행 정보 제공 목적이며, 정확한 최신 가격은 상담을 통해 안내해 드립니다.</footer>
<div class="reserve"><a class="kakao" href="#">카카오톡 상담</a><a class="tg" href="#">텔레그램 상담</a></div>
</body></html>"""
    return head

def post_page(slug, title, summary, tags, sections, cover_img):
    cover = f"../img/{cover_img}" if not cover_img.startswith("img/") else cover_img
    secs = ""
    for h, paras in sections:
        inner = ""
        for p in paras:
            if isinstance(p, list):
                inner += "<ul>" + "".join(f"<li>{x}</li>" for x in p) + "</ul>"
            else:
                inner += f"<p>{p}</p>"
        secs += f"<section><h2>{h}</h2>{inner}</section>"
    body = f"""<nav class="crumb"><a href="./">← 목록</a></nav>
<article class="post"><div class="wrap">
<div class="title"><h1>{title}</h1><div class="meta">{summary}</div></div>
<img class="cover" src="{cover}" alt="{title}" loading="lazy">
{secs}
</div></article>"""
    return page(title, summary, body, cover)

POSTS = []  # (slug, folder, title, summary, tags, cover, sections)

POSTS.append(("다낭-가라오케-추천", "다낭 가라오케 2026 추천 BEST3 총정리",
 "준코·벤츠·업타운, 방문객 후기와 재방문 기반의 인기 순위",
 "가라오케,한인KTV,로컬", "karaoke.jpg", [
 ("다낭 가라오케, 크게 두 가지 시스템", [
  "다낭 가라오케는 한국과 비슷하면서도 다른 방식으로 운영된다. 한 사람이 운영하는 한인 KTV 가라오케와, 다낭 현지인들이 즐기는 로컬 가라오케로 나눌 수 있다.",
  "한인 가라오케는 숏타임·롱타임 시스템을 운영하기 때문에 한국인이 방문하는 이유가 되며, 방문 전 가격 안내를 받고 이용하면 추가 비용 없이 초이스만으로 밤을 즐길 수 있다.",
  "로컬 가라오케는 매뉴판 가격이 저렴해 보이지만 룸 시간추가, 팁 등이 가격에 포함되지 않아 예상보다 비용이 커질 수 있다. 현지인 우선 운영이라 대화가 원활하지 않을 때 기분을 망치는 경우가 있다."]),
 ("BEST 1 — 준코 가라오케", [
  "다낭에서 가장 오래 운영된 한인 KTV로, 10년 전 방문한 고객도 \"준코 있어요?\"라고 물을 만큼 압도적인 인지도를 자랑한다.",
  "4층 통 건물에 룸이 24개가 넘고, 20~36인 대형 룸도 다수 보유해 단체 방문객에게 적합하다. 한국 관리자가 상주해 불편함 없이 케어하며, 인기 때문에 풀예약이 잦으니 미리 예약하는 것이 좋다."]),
 ("BEST 2 — 벤츠 가라오케", [
  "팜반동 한인타운의 4성 호텔 건물 5층에서 운영되는 이색적인 가라오케다. 베트남 로컬 스타일의 화려한 LED·영상 인테리어로 색다른 경험을 원한다면 제격이다.",
  "룸은 7개로 적지만 규모에 쫓기지 않고, 룸 마감 시 에코걸 시스템으로도 유명하다. 직원 연령대가 젊은 편이라 룸 예약은 성수기가 아니어도 점심 무렵 마감되는 일이 많다."]),
 ("BEST 3 — 업타운 가라오케", [
  "기존 가라오케를 인수해 리모델링하면서 1년 전부터 인기가 급상승한 곳이다. 건물 전체를 대형 가라오케로 운영해 룸 수가 많고, 최근 리모델링 덕분에 쾌적함과 음향 시설이 훌륭하다.",
  "미케비치 한인타운 도보 3분 거리(주소: 54 Võ Nghĩa, An Hải, Sơn Trà)에 위치하며, 직원 수질·수량이 모두 높게 평가받는다. 성수기에는 이틀 전 예약이 일반적이고 당일 예약은 마감될 수 있다."]),
 ("이용 팁", [
  "인기 업소는 예약제로 운영되므로 그냥 방문하면 대기 시간이 길어질 수 있다. 방문 날짜·시간·인원을 미리 알려주고 예약 후 방문하는 것이 좋다.",
  "담당 실장에게 초이스 순서를 앞당겨 줄 수 있도록 요청해 보자. 현지 거주 실장은 재방문을 위해 더 세심하게 케어한다.",
  "룸 주대를 추가하면 비용이 올라가므로, 가성비를 원하면 프라이빗한 저렴한 장소를 실장에게 문의해 보자.",
 ]),
]))

POSTS.append(("다낭-에코걸-가이드", "다낭 에코걸 프로필 vs 실물 초이스 완전 가이드",
 "여행 그룹 성향별 에코걸 선택 방법과 가격, 예약까지",
 "에코걸,에스코트,프로필", "ecogirl.jpg", [
 ("에코걸,两种方式", [
  "다낭 에코걸은 크게 프로필 초이스와 실물 초이스 두 가지로 운영된다. 프로필 초이스는 방문 전 미리 사진으로 선택해 날짜와 시작 시간을 정하는 방식이고, 실물 초이스는 가라오케에서 직접 많은 직원들을 보고 고르는 방식이다.",
  "두 방식 모두 '에스코트'라는 서비스 개념은 같지만 선호가 명확히 갈린다. 중요한 일정이 동반된 모임은 프로필, 친구 모임이나 가성비를 중시한다면 실물 이용이 많다."]),
 ("실물 초이스 특징", [
  "실물 초이스는 12시간·24시간 두 메뉴로 나뉘며, 이용 횟수가 비슷해 가성비 좋은 12시간을 선호하는 고객이 많다.",
  "가라오케를 방문해 진행하기 때문에 오픈 시간(17:40~18시 무렵) 직원 수량이 압도적으로 많다. 인기 업소는 100명 이상의 출근 물량을 보유하기도 해, 방문 시간 adherence에 따라 선택지가 크게 달라진다.",
  "예약금은 들지 않고 상담 후 방문 예약만으로 진행이 가능하며, 정해진 시간(오픈 6시부터 저녁 11시까지)에만 방문해야 진행할 수 있다."]),
 ("가격", [
  "12시간 기준 220~240불, 24시간 기준 320~340불 사이로 업소마다 조금씩 상이하다. 인원수가 많을수록 할혜를 받을 수 있다.",
  "윗돈을 내고 순서를 살 수 있다고 믿는 사람이 있지만, 결국 담당 실장의 능력과 노력이므로 상담 후 좋은 업체를 선정하는 것이 중요하다."]),
 ("추천 대상", [
  "이색적인 경험을 원하거나 수질 위주의 밤문화를 선호하는 분께 적합하다.",
  "프로필 사진만 보고 이용했다 실망했던 분, 오전 일정后有저녁만 이용하고 싶은 분께도 유용하다.",
  "초이스 수를 많이 보는 것을 선호한다면 실물 초이스가 정답이다."]),
]))

POSTS.append(("다낭-불건마-마사지", "다낭 불건마(VIP 마사지) BEST 업소와 시스템 안내",
 "남성 전용 마사지, 가성비 좋은 업소들을 비교해 정리했다",
 "불건마,마사지,스파", "massage.jpg", [
 ("다낭 불건마란?", [
  "불건마는 남성 여행객의 밤문호 중 빠지지 않는 대표 코스다. 다낭은 한국인이 유독 많이 찾는 도시인 만큼, 업소마다 운영 방식이 달라 선택의 폭이 넓고 코스 구성도 다양하다.",
  "가성비가 좋은 동시에 경험할 수 있는 코스가 많으며, 여행 오inerary에 맞춰 한국에서 즐기기 힘든 색다른 코스를 제공하는 곳도 있다."]),
 ("뉴라이프 스파", [
  "팜반동과 미케비치 중심에 위치한 불건마로, 최근 운영是一直 유지하면서 직원들을 대거 교체해 연령대가 대폭 낮아졌다.",
  "기본 마사지 코스가 있어 여행 피로를 한방에 날려줄 수 있는 가성비 업소다. 최근 마사지 교육까지 진행해 불건마 마무리와 피로 해소 두 가지 모두 가져갈 수 있다."]),
 ("선택 팁", [
  "화려한 인테리어보다 정석적인 스타일을 원한다면 뉴라이프처럼 기본에 충실한 곳이 만족도가 높다.",
  "미러룸·코스튬 운영 등 이색 경험을 원하는 업소도 있어, 목적에 따라 선택지가 다르다. 정확한 최신 코스는 상담을 통해 안내받자."]),
]))

POSTS.append(("다낭-풀빌라-황제투어", "다낭 풀빌라 & 황제투어 패키지 — 숙소부터 밤문화까지 한 번에",
 "1인 1실 독채 풀빌라, 차량, 골프, 밤문화까지 올인원 패키지",
 "풀빌라,황제투어,패키지", "villa.jpg", [
 ("황제투어 패키지 구성", [
  "황제투어는 숙소·차량·다낭 밤문화·골프 레저까지 한번에 즐기는 패키지다. 풀빌라는 1인 1객실(욕실·화장실·수영장이 딸린 독채 건물)만 운영해 프라이빗하게 즐길 수 있다.",
  "골프 코스는 몽고메리, 바나힐, 호이아나, 빈펄 등에서 1인 1캐디로 진행된다. 입국 시각부터 출국일까지 예약 실장이 모든 일정을 케어한다."]),
 ("왜 패키지인가", [
  "에코걸만 이용ending하는 고객은 드물고, 2박 이상 여행을 계획한다면 숙소와 차량, 레저까지 묶은 패키지가 효율적이다.",
  "에코걸들이 가이드 역할도 수행하고, 현지 식권과 여행지 정보도 사전에 제공되기 때문에 자유도 높은 여행 스케줄을 짠다."]),
 ("이용 방법", [
  "상담 시 이용희망 일정과 인원을 전달하면 당일도 가능하며, 미리 진행할수록 선택지가 넓어진다.",
  "원하는 숙소·차량·일정 조합을 상담을 통해 조율할 수 있다. 인원수가 많을수록 혜택이 있다."]),
]))

POSTS.append(("다낭-밤문화-종합가이드", "다낭 밤문화 완전 정복: 가라오케·에코걸·클럽·바 한눈에",
 "다낭의 밤을 구성하는 요소들을 총정리한 글",
 "밤문화,종합,여행팁", "bar.jpg", [
 ("다낭 밤문화의 구성", [
  "다낭의 밤문화는 크게 가라오케, 에코걸, 불건마(마사지), 클럽 & 바, 풀빌라 투어로 나눌 수 있다. 각기 다른 매력이 있어 여행 컨디션과 목적에 따라 조합해서 즐기는 것이 좋다.",
  "다낭은 20~30대 베트남 인구 비중이 높아 관련 서비스 경쟁이 치열하고, 그만큼 수질 관리도 잘 되는 편이다."]),
 ("추천 동선", [
  "하루는 한인 가라오케에서 노래와 술로, 다른 하루는 에코걸과 함께 여행지·맛집을 즐기는 코스를 추천한다.",
  "풀빌라 프라이빗 파티와 밤문화를 결합한 황제투어 패키지도 만족도가 높은 코스다."]),
 ("일반 팁", [
  "인기 업소는 예약제로 운영되는 곳이 많아 여행 계획이 확정되면 미리 연락하는 것이 좋다.",
  "가격은 정찰제가 아닌 곳이 대부분이라 상담을 통해 확정 금액을 확인하는 것이 내상을 막는 첫걸음이다."]),
]))

# ---------- build ----------
def build():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT, "img"), os.path.join(DIST, "img"))
    # index
    cards = ""
    for slug, title, summary, tags, cover, _ in POSTS:
        tagspans = "".join(f'<span class="tag">{t}</span>' for t in tags.split(","))
        cards += f"""<a class="card" href="./{slug}/"><img src="img/{cover}" alt="{title}" loading="lazy"><div class="b"><h2>{title}</h2><div class="d">{summary}</div><div>{tagspans}</div></div></a>"""
    idx = page(f"{BRAND} — 다낭 밤문화 블로그", "다낭 가라오케·에코걸·마사지·풀빌라까지, 여행객을 위한 밤문화 가이드",
        f"""<div class="hero"><span class="badge">{BRAND_EN}</span><h1>다낭 밤문화 정보,<br>한곳에서 빠르게 확인하세요</h1>
<p>가라오케부터 에코걸, 마사지, 풀빌라까지 — 여행 전 확인하면 좋은 글들을 모았습니다.</p></div>
<div class="wrap"><div class="posts">{cards}</div></div>""", "img/hero.jpg")
    open(os.path.join(DIST, "index.html"), "w", encoding="utf-8").write(idx)
    for slug, title, summary, tags, cover, sections in POSTS:
        os.makedirs(os.path.join(DIST, slug), exist_ok=True)
        html = post_page(slug, title, summary, tags, sections, f"img/{cover}")
        open(os.path.join(DIST, slug, "index.html"), "w", encoding="utf-8").write(html)
    print("built", len(POSTS), "posts ->", DIST)

if __name__ == "__main__":
    build()
