#!/usr/bin/env python3
"""go/<id>.html 생성 — 블로그·SNS 링크 카드용 앱별 연결 페이지.

메인 index.html의 APPS 목록·한국어 이름·상세 부제·배너를 읽어, 앱마다
링크 미리보기(og) 정보를 담고 열리면 ../?app=<id>(+받은 쿼리)로 넘어가는 페이지를 만든다.
새 앱을 index.html에 추가하면 이 스크립트만 다시 돌린다: python3 go/build.py
"""
import html, json, os, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://clpak.dev'
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

ids = re.findall(r"\{ id: '([a-z0-9]+)'", src)
assert ids, 'APPS를 못 찾음'

def ko(key):
    m = re.search(r'data-i18n="apps\.%s\.%s">([^<]+)<' % key, src)
    return html.unescape(m.group(1).strip()) if m else ''

TPL = '''<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{name} - CLPAK</title>
<meta property="og:type" content="website">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{image}">
<meta property="og:url" content="{url}">
<link rel="icon" type="image/png" href="{icon}">
<link rel="apple-touch-icon" href="{icon}">
<script>location.replace('../?app={id}' + (location.search ? '&' + location.search.slice(1) : '') );</script>
</head><body><a href="../?app={id}">{name} 보러 가기</a></body></html>
'''

# 링크 카드 이미지: 1200x630, 내용은 가운데 1000px 안에(네이버는 5:3로 가운데를 잘라 쓴다).
FONT = '/System/Library/Fonts/AppleSDGothicNeo.ttc'  # shortcut: macOS 전용 글꼴, 다른 OS에서 돌릴 땐 경로 교체
ACCENT = dict(re.findall(r"\{ id: '([a-z0-9]+)'[^}]*?accent: '(#[0-9a-fA-F]{6})'", src))
ICON = {i: (re.search(r"\{ id: '%s'[^}]*?icon: '([^']+)'" % i, src) or [None, f'{i}-icon.png'])[1] for i in ids}

import subprocess
sys.path.insert(0, os.path.join(ROOT, 'go')); sys.dont_write_bytecode = True
from look import CSS, HIDE, LOOK, SHOW, WINDOW, vars_css
I18N = json.loads(subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(eval("(" + require("fs").readFileSync(0, "utf8") + ")")))'],
                                 input=re.search(r'const I18N = (\{.*?\n        \});', src, re.S).group(1), capture_output=True, text=True, check=True).stdout)
EXTRA = json.load(open(os.path.join(ROOT, 'go', 'app_pages.json'), encoding='utf-8'))  # 앱별 소개 글(언어별): tag 한 줄, d 검색 설명, lead, when, f 기능(화면 순서와 같다), price, faq

OGV = {'jukforest': '20261201', 'bagshot': '20261226', 'sogak': '20261226', 'amen': '20261226', 'ounwan': '20261226', 'dustler': '20261227'}  # 카드 그림을 바꾼 날(카카오·네이버가 다시 받게). 나머지는 20261116
ogv = lambda i: OGV.get(i, '20261116')

# 배너의 앱 화면이 옛것이라 지금 화면으로 카드를 그리는 앱: 화면 번호. 스토어 배너를 새 화면으로 바꾸면 여기서 빼고 --og
OG_SHOT = {'bagshot': (2, '#b3261e'), 'sogak': (1, '#1b1412'), 'amen': (6, '#5a4a3f'), 'ounwan': (1, '#2b1846')}

# 카드 그림을 밖에서 네 언어로 그려 go/에 둔 앱(더슬러: 회사 폴더 2026-12-27-일7/링크그림). 배너로 덮지 않는다
OG_MADE = {'dustler'}

def og_shot(i, l, out):
    """왼쪽에 아이콘·이름·한 줄, 오른쪽에 지금 앱 화면. 글은 app_pages.json의 tag."""
    face = lambda px: ImageFont.truetype(FONT, px, index=6) if l == 'ko' else ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', px, index=1)  # 한글 글꼴에는 é, ó가 없다
    n, bg = OG_SHOT[i]; c = Image.new('RGB', (1200, 630), bg); d = ImageDraw.Draw(c)
    sl = l if os.path.isdir(os.path.join(ROOT, 'pages', i, l)) else 'ko'  # 그 언어 화면이 없으면 페이지처럼 한국어 화면
    s = Image.open(os.path.join(ROOT, f'pages/{i}/{sl}/{n}.webp')).convert('RGB'); s = s.resize((330, round(s.height * 330 / s.width)), Image.LANCZOS)
    h = 630 - 70; m = Image.new('L', (330, h + 60), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 329, h + 59), 38, fill=255)
    d.rounded_rectangle((732, 62, 732 + 345, 760), 46, fill='#0b0c0f'); c.paste(s.crop((0, 0, 330, h)), (740, 70), m.crop((0, 0, 330, h)))
    k = Image.open(os.path.join(ROOT, ICON[i])).convert('RGBA').resize((92, 92), Image.LANCZOS); r = Image.new('L', k.size, 0); ImageDraw.Draw(r).rounded_rectangle((0, 0, 91, 91), 21, fill=255)
    c.paste(k.convert('RGB'), (110, 150), r); d.text((222, 196), I18N[l]['apps'][i]['name'], font=face(40), fill='white', anchor='lm')
    f = face(50); y = 280; line = ''
    for w in EXTRA[i][l]['tag'].split() + [None]:
        if w and d.textlength(f'{line} {w}'.strip(), font=f) <= 580: line = f'{line} {w}'.strip(); continue
        d.text((110, y), line, font=f, fill='white'); y += 68; line = w or ''
    c.save(out, quality=88)

def og_image(i, name, desc, lang=''):
    out = os.path.join(ROOT, 'go', f'{i}{lang}.png' if not lang else f'{i}{lang}.jpg')
    if os.path.exists(out) and '--og' not in sys.argv: return  # 배너를 바꿨을 때만 --og로 다시 만든다
    if i in OG_MADE: assert os.path.exists(out), out; return
    if i in OG_SHOT: og_shot(i, lang[1:] or 'ko', out); return
    banner = os.path.join(ROOT, 'banners', f'{i}{lang}.jpg')
    if os.path.exists(banner):
        # 스토어 배너를 가운데 1100px에 두고, 가장자리는 배너 색을 흐리게 이어 붙인다(네이버 5:3 잘림 안쪽)
        b = Image.open(banner).convert('RGB')
        c = b.resize((8, 4), Image.BOX).resize((1200, 630), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
        w = 1100; h = round(b.height * w / b.width)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rectangle((24, 24, w - 25, h - 25), fill=255)
        c.paste(b.resize((w, h), Image.LANCZOS), ((1200 - w) // 2, (630 - h) // 2), m.filter(ImageFilter.GaussianBlur(14)))
        c.save(out, quality=88); return
    bg = ACCENT.get(i, '#1c1c1e')
    c = Image.new('RGB', (1200, 630), bg)
    icon = Image.open(os.path.join(ROOT, ICON[i])).convert('RGBA').resize((220, 220), Image.LANCZOS)
    m = Image.new('L', icon.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 219, 219), 48, fill=255)
    c.paste(icon, (170, 205), m)
    d = ImageDraw.Draw(c)
    d.text((440, 250), name, font=ImageFont.truetype(FONT, 92, index=6), fill='white')
    f = ImageFont.truetype(FONT, 38, index=4)
    while d.textlength(desc, font=f) > 600 and len(desc) > 4: desc = desc[:-2] + '…'
    d.text((444, 375), desc, font=f, fill=(255, 255, 255, 200))
    c.save(out)

made = []
for i in ids:
    name, desc = ko((i, 'name')), ko((i, 'detail_tagline'))
    if not name:
        print(f'건너뜀 {i}: 이름 없음', file=sys.stderr); continue
    og_image(i, name, desc)
    img = f'{BASE}/go/{i}.png?v={ogv(i)}'
    out = TPL.format(id=i, name=html.escape(name), desc=html.escape(desc), image=img,
                     url=f'{BASE}/go/{i}.html', icon=f'{BASE}/{ICON[i]}')
    open(os.path.join(ROOT, 'go', f'{i}.html'), 'w', encoding='utf-8').write(out)
    made.append(i)
print(f'{len(made)}개: ' + ' '.join(made))

# ── 앱 소개 페이지 /<id>/(ko)·/<id>/<lang>/ — 검색용(색인 허용, hreflang로 서로 묶음). go/는 공유 링크용이라 메인 시트로 넘긴다 ──
# 글은 go/app_pages.json, 이름·스토어 버튼·약관 링크는 메인 index.html의 상세 시트(detail-<id>)에서 가져온다. 화면 그림과 영상 표지는 pages/<id>/<언어>/, 영상은 거기 app.mp4가 없으면 media/<id>/<언어>/promo.mp4
LANGS = ['ko', 'en', 'es', 'ja']
BANNER_LANGS = json.loads(re.sub(r'(\w+):', r'"\1":', re.search(r'const BANNER_LANGS = (\{.*?\});', src).group(1).replace("'", '"')))
EM = {tuple(r[0].split()): r[1:] for r in (n.split('|') for n in open(os.path.join(ROOT, 'go', 'look_em.txt'), encoding='utf-8').read().splitlines() if n and n[0] != '#')}  # 제목에서 앱 색으로 칠할 부분
LABEL = {'ko': '한국어', 'en': 'English', 'es': 'Español', 'ja': '日本語'}
path = lambda i, l: f'/{i}/' + ('' if l == 'ko' else f'{l}/')

PAGE = """<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} — {tagline} | CLPAK</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="CLPAK">
<meta property="og:title" content="{name} — {tagline}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{image}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{icon}">
<link rel="apple-touch-icon" href="{icon}">
<link rel="preload" as="image" href="{poster}" fetchpriority="high">{font}
<script type="application/ld+json">{ld}</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QS77BLL0BN"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-QS77BLL0BN');</script>
<style>{css}</style>
</head><body>
<header{art_cls} style="--h:{hue}{head_ink}">{art}{back}
<nav><a class="home" href="{home}"><img src="{logo}" alt="" width="24" height="24">CLPAK</a><span class="lng">{lnav}</span></nav>
<section class="hero {kind}">
<div class="say"><h1><span class="nm"><img src="{ic}" alt="" width="56" height="56">{name}</span>{title}</h1>
<p class="lead">{lead}</p>
{links}</div>
<div class="show">{perch}<video muted loop playsinline preload="none" width="{vw}" height="{vh}" poster="{poster}" src="{video}" aria-label="{name}"></video><button type="button" class="pp" aria-label="{pause}"></button></div>
</section>
</header>
<main class="{kind}">
<section class="band when {w_cls}">{w_bg}<div class="in"><h2>{h_when}</h2><ul>{when}</ul></div></section>
<div class="bands">{feats}</div>
<section class="band price {b_price}"><div class="in"><h2>{h_price}</h2>{price}</div></section>
<section class="band faq {b_faq}"><div class="in"><h2>{h_faq}</h2>{faq}</div></section>
<section class="band get {b_get}"><div class="in"><p class="nm"><img src="{ic}" alt="" width="104" height="104" loading="lazy">{name}</p>
{links}{g_art}</div></section>
<footer>{langs}
{meta}
<p class="more"><a href="{home}">{more}</a></p></footer>
</main>
<script>{js}</script>
</body></html>
"""

# 버튼 세기 이름은 메인과 같다: 구글 플레이 play_store_click · 앱스토어 app_store_click · 그 밖의 사이트 site_click. 시프 링크 보내기는 link_send
JS = """
(function(){var id='%(id)s',lang='%(lang)s';
document.addEventListener('click',function(e){var a=e.target.closest('.app-links a');if(!a)return;var h=a.hostname,s=a.dataset.send?'':h==='apps.apple.com'?'app_store':h==='play.google.com'?'google_play':'site';
gtag('event',{app_store:'app_store_click',google_play:'play_store_click',site:'site_click'}[s]||'link_send',{app_id:id,language:lang,store:s||'link_send',source:'app-page',transport_type:'beacon'})},true);
var v=document.querySelector('.show video'),b=document.querySelector('.pp'),held=matchMedia('(prefers-reduced-motion:reduce)').matches;
function paint(){b.classList.toggle('off',v.paused)}
v.addEventListener('play',paint);v.addEventListener('pause',paint);paint();
b.addEventListener('click',function(){held=!v.paused;held?v.pause():v.play()});
addEventListener('load',function(){new IntersectionObserver(function(x){if(x[0].isIntersecting){if(!held)v.play().catch(function(){})}else v.pause()},{threshold:.25}).observe(v)});
%(more)s})();
"""
# 시프: 휴대폰에서는 받을 수 없으니 맥으로 링크를 보내게 한다(sheafapp.dev 내려받기 화면과 같은 방식)
SHEAF_JS = """if(matchMedia('(hover:none) and (pointer:coarse)').matches){var T=%s,u=%s;document.querySelectorAll('.app-links').forEach(function(d){var p=document.createElement('p');p.className='on-mac';p.textContent=T[0];d.before(p);
var a=d.querySelector('a');a.textContent=T[1];a.dataset.send=1;a.removeAttribute('target');a.href='mailto:?subject=Sheaf&body='+encodeURIComponent(T[2]+'\\n'+u);a.addEventListener('click',function(e){if(navigator.share){e.preventDefault();navigator.share({title:'Sheaf',text:T[2],url:u}).catch(function(){})}})})}
"""
SHEAF = {  # 언어별 받는 곳(스페인어는 sheafapp.dev에 없어 영어로)과 휴대폰 안내
    'ko': ('https://sheafapp.dev/ko/', ['Sheaf는 맥에서 받아요.', '맥으로 링크 보내기', 'Sheaf: Claude Code와 Codex 세션을 한 화면에서 챙기는 맥 상황판']),
    'en': ('https://sheafapp.dev/', ['Sheaf is a Mac app.', 'Send the link to your Mac', 'Sheaf: a Mac dashboard for your Claude Code and Codex sessions']),
    'es': ('https://sheafapp.dev/', ['Sheaf es una app para Mac.', 'Enviar el enlace a mi Mac', 'Sheaf: un panel para Mac con tus sesiones de Claude Code y Codex']),
    'ja': ('https://sheafapp.dev/ja/', ['SheafはMacでダウンロードします。', 'Macにリンクを送る', 'Sheaf: Claude CodeとCodexのセッションを1画面で見るMacアプリ']),
}
HEAD = {'ko': ('이럴 때 써요', '이럴 때 해요', '요금', '자주 묻는 것', '영상 멈추기·재생'), 'en': ('When to use it', 'When to play', 'Price', 'Questions', 'Pause or play video'),
        'es': ('Cuándo usarla', 'Cuándo jugar', 'Precio', 'Preguntas', 'Pausar o reproducir el video'), 'ja': ('こんなときに', 'こんなときに', '料金', 'よくある質問', '動画を停止・再生')}
# 첫 화면 바탕 — 앱에서 쓰는 색(흰 글자가 읽히는 짙기)
HUE = {'chonchon': '#2a668a', 'hoegwan': '#2450d6', 'dandori': '#0e6b45', 'naru': '#17395c', 'muhanpalace': '#3a1a1c', 'cannon': '#2a3033', 'bagshot': '#0a0e22', 'doughlab': '#96502f',
       'sogak': '#1b1412', 'dustler': '#2a5cb0', 'amen': '#f6d9b5', 'ounwan': '#2b1846', 'ipsomun': '#7a2f14', 'jukforest': '#0d2a1d', 'sheaf': '#4a3a22'}
WIDE = {'muhanpalace', 'sheaf'}  # 가로 화면 앱
ART = {'naru', 'cannon', 'muhanpalace'}  # 첫 화면에 큰 그림을 까는 게임(pages/<id>/art.webp, 휴대폰은 art-m.webp)

# 사파리는 일본어를 낱말 가운데서 끊는다(auto-phrase 없음). 제목과 이럴 때 써요는 조사 뒤와 긴 가타카나 앞에서 끊게 한다
JA_BREAK = re.compile(r'(?<=[ぁ-ん、])(?<!わが)(?<!打ち)(?<!釣り)(?<!取り)(?<!残り)(?<!食べ)(?<!振り)(?=[一-龥ァ-ヴ0-9A-Za-z])|(?<=[一-龥])(?=[ァ-ヴー]{6})')

# 촌촌은 화살표를 글자 대신 앱 아이콘으로, 마지막 낱말과 줄이 갈리지 않게(2026-12-27-일37). shortcut: 다른 앱은 아직 글자, 그 팀이 바꿀 때 조건을 뺀다
ARROW = '<svg class="i" viewBox="3 0 18 24" aria-hidden="true" style="width:0.75em;margin-left:.3em"><path d="M19.9 11.3l-6-6c-.4-.4-.9-.5-1.2-.1-.4.3-.4.8 0 1.2l4.8 4.8h-12.8c-.6 0-1 .3-1 .8s.4.8 1 .8h12.8l-4.8 4.8c-.4.4-.4.9 0 1.2.3.4.8.3 1.2-.1l6-6c.4-.4.4-1 0-1.4Z"/></svg>'
ICON_CSS = '.i{height:1em;vertical-align:-.13em;fill:currentColor;stroke:currentColor;stroke-width:.6}\n'
def more_link(i, l, t):
    if i != 'chonchon': return t + ' →'
    n = len(t) - 3 if l == 'ja' else t.rindex(' ') + 1
    return f'{t[:n]}<span class="nb">{t[n:]}{ARROW}</span>'

HOLD = {'ipsomun', 'dustler'}  # 글과 화면은 준비했지만 앱 새 버전이 두 스토어에 나온 것을 본 뒤 쓰는 앱. 앱마다 따로 여기서 빼고 다시 돌린다

def media(i, l):
    """그 언어의 화면 그림들과 영상(표지). 없으면 영어, 영어도 없으면 한국어 것."""
    root = {'sheaf': 'media/sheaf'}.get(i, f'pages/{i}')
    d = next(f'{root}/{x}' for x in (l, 'en', 'ko') if os.path.isdir(os.path.join(ROOT, root, x)))
    v = next(f'{r}/{x}/{n}' for r, n in ((f'pages/{i}', 'app'), (f'media/{i}', 'promo')) for x in (l, 'en', 'ko') if os.path.exists(os.path.join(ROOT, r, x, n + '.mp4')))
    shots = sorted(f for f in os.listdir(os.path.join(ROOT, d)) if f.split('.')[0].isdigit())
    return [f'{d}/{f}' for f in shots], v

def small_icon(src_png, out, px):
    """아이콘 PNG(400px 안팎)를 화면에 보이는 크기의 두 배로 줄여 둔다."""
    os.makedirs(os.path.dirname(os.path.join(ROOT, out)), exist_ok=True)
    if not os.path.exists(os.path.join(ROOT, out)) or '--og' in sys.argv:
        Image.open(os.path.join(ROOT, src_png)).convert('RGBA').resize((px, px), Image.LANCZOS).save(os.path.join(ROOT, out), quality=85, method=6)
    return '/' + out

def size(f):
    return Image.open(os.path.join(ROOT, f)).size

def page_og(i, l):
    """링크 카드 그림 — 그 언어 배너가 있으면 그것으로, 없으면 한국어 카드."""
    if i in OG_MADE and l != 'ko': og_image(i, '', '', f'_{l}'); return f'{BASE}/go/{i}_{l}.jpg?v={ogv(i)}'
    bl = 'en' if l == 'ja' else l
    if l == 'ko' or bl not in BANNER_LANGS.get(i, []): return f'{BASE}/go/{i}.png?v={ogv(i)}'
    og_image(i, '', '', f'_{bl}')
    return f'{BASE}/go/{i}_{bl}.jpg?v={ogv(i) if i in OG_SHOT else 20261225}'

def mark(t, em, ja=False):
    """제목의 한 부분(em)만 앱 색으로. 글자는 그대로 두고, 일본어는 끊을 자리도 넣는다."""
    a = t.index(em) if em else -1
    cuts = {m.start() for m in JA_BREAK.finditer(t)} if ja else set()
    return ''.join(('</em>' if em and k == a + len(em) else '') + ('<wbr>' if k in cuts else '') + ((f'<em class="nb">' if len(em) < 13 else '<em>') if k == a else '') + html.escape(c) for k, c in enumerate(t)) + ('</em>' if em and a + len(em) == len(t) else '')

def pic(i, f, style='', cls='', eager=False):
    """pages/<앱>/look/의 꾸밈 그림. 뜻이 없는 그림이라 alt는 비운다."""
    f = f'pages/{i}/look/{f}'; w, h = size(f)
    return f'<img src="/{f}" alt="" width="{w}" height="{h}"' + (f' class="{cls}"' if cls else '') + (f' style="{style}"' if style else '') + ('>' if eager else ' loading="lazy" decoding="async">')

def feat(i, l, look, title, text, shot, em, ja):
    band, way, o = look; st = ';'.join(f'--{a}:{o.get(f"{a}:{l}", o[a])}' for a in ('ar', 'y', 'z', 'x', 't', 'hide', 'show') if a in o); w, h = size(shot)
    s = f'<img class="s{" fr" if way in ("stage", "hang", "tilt", "phone") else ""}" src="/{shot}" alt="{html.escape(title)}" width="{w}" height="{h}" loading="lazy" decoding="async">'
    if way in ('stage', 'hang', 'zoom'): s = f'<div class="cut">{s}</div>'
    d = ''.join(pic(i, x[0], x[1], 'd ' + (x[2] if len(x) > 2 else '')) for x in o.get('d', []))
    bg = pic(i, o['bg'], f'--o:{o.get("o", .3)}', 'bgi') if 'bg' in o else ''
    return f'<section class="band {band}">{bg}<div class="in feat {way}{" sm" if o.get("sm") else ""}{" r" if o.get("r") else ""}{" left" if o.get("left") else ""}"' + (f' style="{st}"' if st else '') + f'><div><h3>{mark(title, em, ja)}</h3><p>{html.escape(text)}</p></div><div class="pic">{s}{d}</div></div></section>\n'

def block(i):
    m = re.search(r'<div class="app-detail" id="detail-%s"(.*?)(?=<div class="app-detail" id="detail-|</body>)' % i, src, re.S)
    return m.group(1) if m else ''

def localize(h, d):  # 시트 조각의 data-i18n 문구를 그 언어로
    return re.sub(r'data-i18n="([\w.]+)">[^<]*<', lambda m: f'data-i18n="{m.group(1)}">{html.escape(str(get(d, m.group(1)) or ""))}<', h)
get = lambda d, k: __import__('functools').reduce(lambda a, x: a.get(x) if isinstance(a, dict) else None, k.split('.'), d)

pages, urls = [], []
for i in made:
    b = block(i)
    if not (b and get(I18N['ko'], f'apps.{i}.detail_desc')):
        print(f'소개 페이지 건너뜀 {i}', file=sys.stderr); continue
    grab = lambda cls: (re.search(r'(<div class="%s">.*?</div>)' % cls, b, re.S) or [None, ''])[1]
    links = grab('app-links').replace('src="', f'src="{BASE}/')
    stores = re.findall(r'href="(https://(?:apps\.apple\.com|play\.google\.com|sheafapp\.dev)[^"]+)"', links)
    langs_here = [l for l in LANGS if get(I18N[l], f'apps.{i}.detail_desc')]
    alts = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{path(i, l)}">' for l in langs_here) + f'\n<link rel="alternate" hreflang="x-default" href="{BASE}{path(i, "ko")}">'
    game = 'games' in re.search(r"\{ id: '%s'[^}]*" % i, src).group()
    for l in langs_here:
        d = I18N[l]; A = d['apps'][i]
        links_l = links if l == 'ko' else re.sub(r'\s*<a [^>]*ko-only[^>]*>.*?</a>', '', links)  # 한국어로만 된 페이지로 가는 버튼
        x = EXTRA[i][l]  # 이 페이지만의 글(시트 글과 따로)
        name, tag, desc = A['name'], x['tag'], x['d']
        esc = html.escape
        url = BASE + path(i, l)
        shots, video = media(i, l)
        assert len(shots) >= len(x['f']) >= 5, f'{i}/{l}: 화면 {len(shots)}장, 기능 {len(x["f"])}개'
        poster = f'{video}.webp'.replace('media/', 'pages/').replace('promo.', 'app.'); vw, vh = size(poster)
        if i == 'sheaf':
            links_l = links_l.replace('https://sheafapp.dev/', SHEAF[l][0] + '?utm_source=clpak.dev&amp;utm_medium=app-page')
        ld = json.dumps({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': name, 'description': desc, 'inLanguage': l,
                         'operatingSystem': ', '.join(o for o, k in (('iOS', 'apple'), ('Android', 'google'), ('macOS', 'sheafapp')) if any(k in u for u in stores)),
                         'applicationCategory': 'GameApplication' if game else 'DeveloperApplication' if i == 'sheaf' else 'MobileApplication',
                         'offers': {'@type': 'Offer', 'price': '29' if i == 'sheaf' else '0', 'priceCurrency': 'USD'},
                         'url': url, 'image': f'{BASE}/{ICON[i]}', 'screenshot': [f'{BASE}/{f}' for f in shots[:len(x['f'])]], 'sameAs': stores,
                         'author': {'@type': 'Person', 'name': 'CLPAK', 'url': BASE + '/'}}, ensure_ascii=False)
        home = BASE + '/' + ('' if l == 'ko' else f'?lang={l}')
        lnav = ''.join(f'<a href="{path(i, y)}" hreflang="{y}"' + (' aria-current="page"' if y == l else '') + f'>{LABEL[y]}</a>' for y in langs_here)
        h = HEAD[l]
        k = LOOK[i]; em = EM[i, l]; assert len(em) == len(x['f']) + 1, f'{i}/{l}: look_em.txt 칸 수'
        feats = ''.join(feat(i, l, lk, t, p, f, e, l == 'ja') for lk, (t, p), f, e in zip(k['f'], x['f'], shots, em[1:]))
        wb, wk, wi, *wo = k['when']; wo = wo[0] if wo else {}; gb, gi, gk = k['get']
        font = f'pages/{i}/look/{l}.woff2'; has_font = os.path.exists(os.path.join(ROOT, font))
        meta = localize(grab('app-meta-links'), d).replace('app-meta-links', 'meta')
        if i == 'muhanpalace':  # 이용약관은 시트에 없고 이 페이지에만 있다
            meta = meta.replace('</div>', f'<span class="separator">·</span> <a href="{BASE}/muhanpalace/terms-of-service.html?lang={l}">{esc(d["terms"])}</a></div>')
        art = f'\n<picture class="art"><source media="(max-width:819px)" srcset="/pages/{i}/art-m.webp"><img src="/pages/{i}/art.webp" alt="" fetchpriority="high"></picture>' if i in ART else ''
        more = SHEAF_JS % (json.dumps(SHEAF[l][1], ensure_ascii=False), json.dumps(SHEAF[l][0])) if i == 'sheaf' else ''
        out = PAGE.format(lang=l, name=esc(name), tagline=esc(tag), title=mark(tag, em[0], l == 'ja'), desc=esc(desc), url=url, alts=alts, css=vars_css(i) + CSS + (ICON_CSS if i == 'chonchon' else '') + (HIDE if any('hide' in o for *_, o in k['f']) else '') + (SHOW if any('show' in o for *_, o in k['f']) else '') + (WINDOW if 'win_ar' in k else '') + k.get('css', '') + (f"@font-face{{font-family:'{k['font']}';src:url(/{font}) format('woff2');font-display:swap;font-weight:400 900}}" if has_font else ''),
                          font=f'\n<link rel="preload" as="font" type="font/woff2" href="/{font}" crossorigin>' if has_font else '', back='' if not k.get('back') else pic(i, k['back'], '', 'back', True) if isinstance(k['back'], str) else pic(i, k['back'][0], k['back'][1], 'back glow', True), perch=pic(i, k['perch'], '', 'perch', True) if k.get('perch') else '', logo=small_icon('clpak-icon.png', 'pages/clpak.webp', 48), ic=small_icon(ICON[i], f'pages/{i}/look/icon.webp', 264), js=JS % {'id': i, 'lang': l, 'more': more},
                          image=page_og(i, l), icon=f'{BASE}/{ICON[i]}', ld=ld.replace('</', '<\\/'), home=home, lnav=lnav, more=more_link(i, l, esc(d['more_apps'])),
                          hue=HUE[i], head_ink=f';--hf:{k["back"][2]};--hi:{k["back"][3]};--lb:none' if isinstance(k.get('back'), tuple) and len(k['back']) > 2 else '', art=art, art_cls=' class="has-art"' if art else '', kind='wide' if i in WIDE else 'tall', lead=esc(x['lead']), poster='/' + poster, video=f'/{video}.mp4', vw=vw, vh=vh, pause=h[4],
                          h_when=h[1] if game else h[0], h_price=h[2], h_faq=h[3], when=''.join(f'<li>{pic(i, wi[n], "", wo.get("cls", "")) if wi else ""}{"<span>" if wi else ""}{mark(w, "", l == "ja")}{"</span>" if wi else ""}</li>' for n, w in enumerate(x['when'])), feats=feats,
                          w_cls=f'{wb} w-{wk}' + (' w-photo' if wo.get('photo') else ''), w_bg=pic(i, wo['bg'], f'--o:{wo["o"]}', 'bgi') if 'bg' in wo else '',
                          b_price=k['price'], b_faq=k['faq'], b_get=gb, g_art=f'<img class="fr" src="/{shots[gi - 1]}" alt="" width="{size(shots[gi - 1])[0]}" height="{size(shots[gi - 1])[1]}" loading="lazy" decoding="async">' if gk == 'shot' else f'<img src="/{shots[gi - 1]}" alt="" width="{size(shots[gi - 1])[0]}" height="{size(shots[gi - 1])[1]}" style="width:min(100%,820px);aspect-ratio:{k["win_ar"].get(f"ar:{l}", k["win_ar"]["ar"])};object-fit:cover;object-position:0 0;margin:48px auto 0;border-radius:12px;box-shadow:var(--shade)" loading="lazy" decoding="async">' if gk == 'win' else pic(i, gi, '', {'foot': 'foot', 'pxl': 'foot pxl px', 'full': 'foot full'}[gk]),
                          price=''.join(f'<p>{esc(p)}</p>' for p in x['price']), faq=''.join(f'<h3>{esc(q)}</h3><p>{"<br>".join(map(esc, p.splitlines()))}</p>' for q, p in x['faq']),
                          links=localize(links_l, d), langs=localize(grab('app-langs'), d).replace('app-langs', 'langs'), meta=meta)
        urls.append(url)
        if i in HOLD: continue
        os.makedirs(os.path.join(ROOT, path(i, l).strip('/')), exist_ok=True)
        open(os.path.join(ROOT, path(i, l).strip('/'), 'index.html'), 'w', encoding='utf-8').write(out)
    pages.append(i)

sm = '\n'.join(f'  <url><loc>{u}</loc></url>' for u in [BASE + '/'] + urls)
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
print(f'소개 페이지 {len(pages)}개 앱 · {len(urls)}쪽: ' + ' '.join(pages))
