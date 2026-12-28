#!/usr/bin/env python3
"""앱 소개 페이지 검사 — python3 go/build.py 뒤에 돌린다: python3 go/test_app_pages.py"""
import os, re, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad, n = [], 0
def text_at(f, way, show):
    """똑바로 선 휴대폰이 끊기는 줄에 글자가 걸리나. 휴대폰 폭 320·390·PC 세 가지. 기운 휴대폰과 zoom은 못 보니 눈으로 본다"""
    im = Image.open(ROOT + f).convert('L'); W, H = im.size
    for w in (196, 245, 322):
        c = (show * w - 5) / (w - 10) * W; y = round(c if way == 'stage' else H - c)
        r = list(im.crop((W // 12, y, W - W // 12, y + 1)).getdata())
        if max(abs(a - b) for a, b in zip(r, r[1:])) >= 40: return True
HEARD = re.compile(r'누군가 들었|누군가의 외침|누군가 엿듣|heard you|people answer|someone may overhear|te escuchó|a otra persona|alguien podrá escuch|誰かが聞いて|誰かの叫び')
HOLD = re.findall(r"'(\w+)'", re.search(r'^HOLD = (.*?)#', open(f'{ROOT}/go/build.py', encoding='utf-8').read(), re.M).group(1))
for u in re.findall(r'<loc>https://clpak\.dev(/[a-z]+/(?:[a-z]{2}/)?)</loc>', open(f'{ROOT}/sitemap.xml', encoding='utf-8').read()):
    n += 1; t = open(f'{ROOT}{u}index.html', encoding='utf-8').read(); i = u.split('/')[1]
    if i in HOLD:
        if '/look/' in t: bad.append(f'{u} 미루기로 한 앱인데 새 쪽이 들어 있음')
        continue
    body = t.split('<body>')[1]
    shots = re.findall(r'<img class="s[^"]*" src="(/[^"]+)"', body)
    files = shots + re.findall(r'(?:poster|src)="(/[^"]+\.(?:mp4|webp))"', body) + re.findall(r'(/pages/[^")]+\.woff2)', t)
    og = re.search(r'og:image" content="https://clpak\.dev(/[^?"]+)', t).group(1)
    def need(ok, why): ok or bad.append(f'{u} {why}')
    need(len(shots) >= 5, f'화면 {len(shots)}장'); need('.mp4"' in body, '영상 없음')
    for f in files + [og]: need(os.path.exists(ROOT + f), f'파일 없음 {f}')
    need(body.count('class="app-links"') == 2, '받기 버튼이 위아래 두 곳이 아님')
    need(len(re.findall('<em', body)) == len(shots) + 1, '앱 색을 칠한 제목 수'); need(not re.search(r'\.app-links\{[^}]*wrap', t), '받기 버튼이 두 줄로 떨어질 수 있음')
    want = ['sheafapp.dev'] if i == 'sheaf' else ['play.google.com'] if i == 'ounwan' else ['play.google.com', 'apps.apple.com']
    for w in want: need(body.count(f'href="https://{w}') >= 2, f'{w} 버튼 빠짐')
    need(('ounwan.day' in body) == (u == '/ounwan/'), '오운완 웹 버튼은 한국어에만')
    for way, show, f in re.findall(r'<div class="in feat (stage|hang)[^"]*" style="[^"]*--show:([\d.]+).*?<img class="s fr" src="([^"]+)"', body): need(not text_at(f, way, float(show)), f'화면 글자가 끝에 걸림 {f}')
    need(i != 'dandori' or 'CSV' not in t, '급여표는 엑셀로 내보낸다')
    need(i != 'bagshot' or not re.search(r'\bclub\b|garrote|never leaves|nunca sale|밖으로 나가지|端末の外', t), '백샷 무기 이름이나 사진 설명이 앱과 다름')
    need(i != 'dandori' or not re.search(r'직원 3명|three employees|tres empleados|従業員3人', t), '단도리 무료는 사장까지 3명')
    need(i != 'sogak' or not re.search(r'휴대폰에만|only on your phone|stays on your phone|solo en el teléfono|se quedan en tu teléfono|端末だけに', t), '소각은 사용 기록과 알림 주소를 보낸다')
    need(i != 'jukforest' or not HEARD.search(re.sub('<wbr>', '', t)), '대나무숲 공감에는 자동도 있어 누가 들어 줬다고 쓰지 않는다')
    need(i != 'chonchon' or not re.search(r'네이버|(?i:naver)|家族プラス', t), '촌촌 아이폰 1.0.2는 네이버 로그인이 막혀 있다(고친 아이폰 버전이 나오면 네이버를 뺀다). 일본어 구독 이름은 ファミリープラス')
    need(i != 'dustler' or not re.search(r'오늘 목록에 남아|stay on today|sigue en la lista de hoy|今日のリストに残ります|할 때가 됐다고|show as due|cuando ya toca|そろそろやる時', t), '더슬러 오늘 목록에는 어제 못 한 것만 따로 보이고, 한 번도 안 한 청소는 할 때가 됐다고 나오지 않는다')
    need(not u.endswith('/ja/') or '<wbr>' in body.split('</h1>')[0], '일본어 큰 제목에 끊을 자리가 없음')
    need('{' not in re.sub(r'<(script|style).*?</\1>', '', t, flags=re.S), '안 채워진 자리')
if HEARD.search(open(f'{ROOT}/index.html', encoding='utf-8').read()): bad.append('앱 목록의 대나무숲 글이 누가 들어 줬다고 말함')
for l in ('', '_en', '_es', '_ja'):  # 더슬러 링크 그림은 언어마다 새 화면. 옛 배너로 돌아가지 않게
    t, f = open(f'{ROOT}/dustler/{l[1:] + "/" if l else ""}index.html', encoding='utf-8').read(), f'go/dustler{l}.' + ('jpg' if l else 'png')
    if f'clpak.dev/{f}?v=2026122' not in t or Image.open(f'{ROOT}/{f}').size != (1200, 630) or 'ダスラー' in t: bad.append(f'더슬러{l} 링크 그림이나 이름이 옛것')
t = open(f'{ROOT}/dustler/invite.html', encoding='utf-8').read()  # 앱이 네 언어로 이 초대 링크를 보낸다
for l in ('ko', 'en', 'es', 'ja'):
    if len(re.findall(r'^        \w+: ', (re.search(rf'^      {l}: {{(.*?)^      }}', t, re.M | re.S) or [''])[0], re.M)) != 9: bad.append(f'더슬러 초대 페이지 {l} 글이 빠짐')
if 'apps.apple.com/app/id6779591629' not in t: bad.append('더슬러 초대 페이지에 아이폰 스토어 길이 없음')
if not re.search(r"\(isKakao \|\| isLine\) && params\.get\('ext'\) !== '1'.*?set\('ext', '1'\).*?isLine.*?set\('openExternalBrowser', '1'\)", t, re.S): bad.append('더슬러 초대 페이지가 라인에서 기본 브라우저로 한 번만 넘기지 않음')
if 'id="in-app-hint" hidden' not in t or 'hint.textContent = t.inAppHint' not in t: bad.append('더슬러 초대 페이지에 다른 앱 안에서 보일 안내가 없음')
for d, _, fs in os.walk(f'{ROOT}/chonchon'):  # 촌촌은 화살표와 꺾쇠를 글자로 쓰지 않는다(아이콘 svg)
    for f in fs:
        if f.endswith('.html') and re.search(r'[\u2190-\u21ff\u2039\u203a\u00ab\u00bb\u2794-\u27bf]|&(?:[lr]arr|[lr]s?aquo);|(?<=[가-힣]) &gt; ', open(f'{d}/{f}', encoding='utf-8').read()): bad.append(f'글자 화살표 {d}/{f}')
if n != 60: bad.append(f'쪽수 {n}')
for f, words in (('privacy-policy', 'Unity Crashlytics Supabase Unsplash iCloud clpak@clpak.dev'), ('terms-of-service', 'Unity iCloud clpak@clpak.dev')):  # 소각 안내와 약관은 세 언어가 실제 앱과 같은 말을 한다
    for t in open(f'{ROOT}/sogak/{f}.html', encoding='utf-8').read().split('<section id="')[1:]:
        bad += [f'소각 {f} {t[:2]} 빠짐: {w}' for w in words.split() if w not in t]
        if re.search(r'myrealtrip|수집하지 않아요\.</strong>|기기에만|기기 내부|exclusively on your|only on your device|does not collect any|exclusivamente en|únicamente en tu|no recopila ninguna', t): bad.append(f'소각 {f} {t[:2]} 옛 글이 남음')
for lang, a, words in (('ko', '저장하다 오류가 나면', '기대수명 성별 관계 알림'), ('en', 'If an error occurs', 'expectancy gender relationship notification'), ('es', 'Si ocurre un error', 'esperanza género relación notificaciones')):  # 알림 설정만 바꿔도 프로필 전체가 저장돼 오류 기록에 섞일 수 있다
    line = next((x for x in open(f'{ROOT}/sogak/privacy-policy.html', encoding='utf-8') if a in x), '')
    bad += [f'소각 안내 {lang} 오류 줄 빠짐: {w}' for w in words.split() if w not in line]
print('\n'.join(bad) or f'{n}쪽 모두 통과' + (f' (미룬 앱: {" ".join(HOLD)})' if HOLD else '')); sys.exit(bool(bad))
