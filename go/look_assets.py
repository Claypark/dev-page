#!/usr/bin/env python3
"""소개 페이지 꾸밈 그림과 제목 글꼴 만들기 — 앱 저장소의 원본을 화면에 보이는 크기의 두 배로 줄여 pages/<앱>/look/에 둔다.
그림이나 제목 글을 바꿨을 때만 돌린다: python3 go/look_assets.py [앱 …]   (결과는 저장소에 들어 있어 build.py만 돌릴 땐 필요 없다)
"""
import json, os, subprocess, sys, tempfile
from PIL import Image
from fontTools.ttLib import TTFont
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.expanduser('~/workspace/mi-app/apps'); IG = f'{A}/../instagram-posts/instagram/assets'; SH = os.path.expanduser('~/workspace/sheaf/Resources')
H = f'{A}/hoegwan/_incoming_assets/illustrations'; D = f'{A}/dandori/app/assets/images/menu_icons_lg/3.0x'; N = f'{A}/naru/app'
M = f'{A}/ilseom/app/assets/images'; C = f'{A}/cannon/app/assets/images'; B = f'{A}/doughlab/app/store/instagram/assets/bread'; K = os.path.expanduser('~/workspace/sword-tower/art/keep')
# (원본, 만들 이름, 폭) — 폭이 'x3'이면 점 그림이라 정수배로 키우고, 자를 곳은 네 번째에 (왼, 위, 오, 아래) 비율
ART = {
 'hoegwan': [(f'{A}/hoegwan/web/site/assets/landing/hero-tennis.webp', 'court.webp', 1000, None, 'photo')] + [(f'{H}/pc_{a}.png' if a != 'rain' else f'{A}/hoegwan/web/site/assets/landing/ill-rain.webp', f'{b}.webp', w) for a, b, w in
    (('calendar', 'calendar', 220), ('renew', 'renew', 220), ('bell', 'bell', 220), ('ball', 'ball', 200), ('rain', 'rain', 270), ('coaches_together', 'coaches', 310), ('clubhouse', 'clubhouse', 800))],
 'dandori': [(f'{D}/{a}.png', f'{a}.webp', 192) for a in ('tasks', 'past_entry', 'history', 'staff')]
    + [(f'{IG}/dandori-characters/알바생.png', 'alba.webp', 380, None, 'white'), (f'{IG}/dandori-characters/사장님.png', 'owner.webp', 920, None, 'white')],
 'naru': [(f'{N}/store/marketing/src/lake_fishing_sq.png', 'lake.webp', 1080), (f'{N}/store/marketing/src/aitutaki_fishing_sq.png', 'aitutaki.webp', 1080), (f'{N}/assets/sprites/amazon/macaw.png', 'macaw.webp', 'x6')]
    + [(f'{N}/assets/sprites/ui/{a}.png', f'{a}.webp', 'x2') for a in ('moon', 'rain')] + [(f'{N}/assets/catalog/sprites/fish_{n}.png', f'fish{k}.webp', 'x4') for k, n in ((1, 7), (2, 12))],
 'muhanpalace': [(f'{M}/titles/title_{a}.webp', f'{b}.webp', 'x2') for a, b in (('DuelWin1', 'fist'), ('RoomFull', 'room'), ('Kill100k', 'knuckle'))] + [(f'{M}/cf/cf_5.webp', 'palace.webp', 1400)],
 'cannon': [(f'{C}/parts/{a}.png', f'{b}.webp', 'x4') for a, b in (('conv_speed', 'speed'), ('w03_flame', 'flame'), ('s01_battery', 'battery'), ('w12_teslacoil', 'tesla'))]
    + [(f'{C}/cannon/bomb_drone.png', 'drone.webp', 'x8'), (f'{C}/cannon/cannon_3.png', 'cannon.webp', 'x5'), (f'{C}/bg/arena_ruins.png', 'ruins.webp', 720)],
 'bagshot': [(f'{A}/bagshot/app/assets/presets/{a}', f'{b}.webp', 200, (.05, .05, .95, .95)) for a, b in (('fox.jpg', 'fox'), ('duo_cats.webp', 'cats'), ('badger.webp', 'badger'))] + [(f'{A}/bagshot/app/assets/bagshot_icon_1024.png', 'bag.webp', 1024, None, 'edge'), (f'{A}/bagshot/app/assets/presets/red_panda.webp', 'panda.webp', 920, (.05, .06, .95, .95))],
 'doughlab': [(f'{B}/{a}.jpg', f'{b}.webp', w, c) for a, b, w, c in (('campagne', 'campagne', 900, None), ('brioche', 'brioche', 208, (.17, 0, .83, 1)), ('crumb1', 'crumb', 208, None), ('baguette', 'baguette', 208, (.17, 0, .83, 1)), ('ciabatta', 'loaves', 1200, None))],
 'ounwan': [(f'svg:{x}', f'{x}.webp', 200) for x in ('sun', 'rain', 'sea')] + [('fan', 'fan.webp', 900)],
 'jukforest': [(f'{A}/juk-forest/app/assets/splash/splash_logo.png', 'bamboo.webp', 1000, (.03, .56, .97, .93)), (f'{A}/juk-forest/app/assets/app_icon.png', 'forest.webp', 1024, None, 'edge')],
 'sheaf': [('dock', 'dock.webp', 'x2'), (f'{SH}/sprites/outfit01/cast.png', 'angler.webp', 'x1')],
 'dustler': [(f'{A}/dustler/app/assets/images/dustler_butler.png', 'butler.webp', 660)],
 'chonchon': [(f'{A}/chonchon/app/assets/demo/{a}.webp', f'{a}.webp', 160) for a in ('bro', 'mom', 'sis')] + [(f'{A}/chonchon/app/assets/demo/scene-{a}.webp', f'{a}.webp', 1000) for a in ('bike', 'birthday')],
 'sogak': [(f'{A}/sogak/app/assets/app_icon_fg.png', 'flame.webp', 1000, (.2, .04, .8, .62), 'light')],
 'amen': [(f'{A}/amen/app/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png', 'hands.webp', 1024, None, 'edge')], 'ipsomun': [],
}
FR = f'{A}/doughlab/app/assets/fonts/Fraunces-VF.ttf'
FONT = {  # 제목 글꼴 원본(언어마다 그 언어 글자가 든 것). 없는 글자는 기기 글꼴로 나온다
 'hoegwan': f'{A}/hoegwan/app/assets/fonts/Pretendard-Bold.otf', 'dandori': f'{A}/dandori/app/assets/fonts/WantedSans-Bold.ttf', 'naru': {'ko': f'{K}/Galmuri11-Bold.ttf', 'ja': f'{N}/assets/fonts/Galmuri11.ttf'},
 'muhanpalace': {'ko': f'{K}/BlackHanSans-Regular.ttf', 'ja': f'{K}/NotoSansJP-Bold-full.ttf'}, 'cannon': f'{A}/cannon/app/assets/fonts/NotoSansCJKkrBlack.otf',
 'doughlab': {'ko': f'{A}/doughlab/app/assets/fonts/IBMPlexSansKR-Bold.ttf', 'en': FR, 'es': FR}, 'sogak': f'{A}/sogak/app/assets/fonts/GowunDodum-Regular.ttf',
 'amen': f'{A}/amen/app/assets/fonts/NanumMyeongjo-ExtraBold.ttf', 'ounwan': f'{A}/ounwan/app/assets/fonts/NanumMyeongjo-ExtraBold.ttf', 'dustler': f'{A}/dustler/app/assets/fonts/SUIT-Bold.ttf', 'chonchon': f'{A}/chonchon/app/assets/fonts/Pretendard-ExtraBold.otf', 'jukforest': f'{A}/juk-forest/app/assets/fonts/GowunBatang-Regular.ttf',
}

def cutout(m):
    """흰 바탕을 바깥에서부터 지운다(안쪽 흰색은 남긴다)."""
    from PIL import ImageDraw, ImageFilter
    m = m.convert('RGB'); g = Image.new('RGB', (m.width + 2, m.height + 2), 'white'); g.paste(m, (1, 1))
    ImageDraw.floodfill(g, (0, 0), (255, 0, 255), thresh=40)
    a = Image.new('L', g.size, 255); a.putdata([0 if p == (255, 0, 255) else 255 for p in g.getdata()])
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)).crop((1, 1, m.width + 1, m.height + 1)); m.putalpha(a); return m.crop(a.getbbox())

def fade(m, how):
    """첫 화면 바탕에 이어지게 — edge 네 가장자리를 서서히 지움 · photo 사진. 위와 왼쪽을 길게, 오른쪽 끝만 짧게 · light 어두운 바탕을 지우고 빛만 남김"""
    from PIL import ImageChops
    m = m.convert('RGB')
    if how == 'light':
        m = m.point(lambda v: max(0, round((v - 40) * 255 / 215))); r, g, b = m.split(); a = ImageChops.lighter(ImageChops.lighter(r, g), b)
        m = Image.merge('RGB', [Image.frombytes('L', m.size, bytes(min(255, x * 255 // max(1, y)) for x, y in zip(c.tobytes(), a.tobytes()))) for c in (r, g, b)]); m.putalpha(a); return m
    w, h = m.size; up = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))
    y = [up((k / h - .06) / .32) if how == 'photo' else up(k / h / .3) * up((h - k) / h / .12) for k in range(h)]; x = [up(min(k / w / .16, (w - k) / w / (.04 if how == 'photo' else .16))) for k in range(w)]
    m.putalpha(Image.frombytes('L', (w, h), bytes(round(255 * p * q) for p in y for q in x))); return m

def compose(what):
    """여러 그림을 합친 것 — svg:<카드> 운세 카드 한 장 · fan 카드 부채 · dock 시프 마스코트가 부두에 앉은 모습"""
    if what.startswith('svg:'):
        out = f'{tempfile.mkdtemp()}/c.png'
        subprocess.run(['rsvg-convert', '-h', '1000', '-o', out, f'{A}/ounwan/app/assets/cards/{what[4:]}.svg'], check=True); return Image.open(out).convert('RGBA')
    if what == 'fan':
        c = Image.new('RGBA', (1620, 1100))
        for n, a, x, y in (('candle', 14, 20, 90), ('sea', -14, 790, 90), ('back', 0, 522, 40)):
            m = compose(f'svg:{n}').rotate(a, expand=True, resample=Image.BICUBIC); c.alpha_composite(m, (x, y))
        return c.crop((0, 0, 1620, 900))
    c = Image.new('RGBA', (260, 310)); c.alpha_composite(Image.open(f'{SH}/sprites/dock.png').convert('RGBA'), (0, 145)); p = Image.open(f'{SH}/sprites/outfit01/cast.png').convert('RGBA')
    c.alpha_composite(p.resize((p.width * 4 // 5, p.height * 4 // 5), Image.NEAREST), (60, 0)); return c

def art(i):
    out = f'{ROOT}/pages/{i}/look'; os.makedirs(out, exist_ok=True)
    for src, name, w, *more in ART.get(i, []):
        m = compose(src) if '/' not in src else Image.open(src); box = more[0] if more else None
        if box: m = m.crop((int(box[0] * m.width), int(box[1] * m.height), int(box[2] * m.width), int(box[3] * m.height)))
        if len(more) > 1: m = cutout(m) if more[1] == 'white' else fade(m, more[1])
        if isinstance(w, str):
            k = int(w[1:]); m = m.convert('RGBA'); m = m.crop(m.getbbox()); m.resize((m.width * k, m.height * k), Image.NEAREST).save(f'{out}/{name}', lossless=True, method=6); continue
        if m.width > w: m = m.resize((w, round(m.height * w / m.width)), Image.LANCZOS)
        m.save(f'{out}/{name}', quality=82, method=6)

def fonts(i):
    if i not in FONT: return
    X = json.load(open(f'{ROOT}/go/app_pages.json', encoding='utf-8'))[i]
    sys.path.insert(0, f'{ROOT}/go'); from look import HEADS
    for l, x in X.items():
        t = ''.join(sorted(set(x['tag'] + ''.join(h for h, _ in x['f']) + ''.join(x['when']) + HEADS[l] + NAMES[i][l])))
        src = FONT[i][l] if isinstance(FONT[i], dict) and l in FONT[i] else FONT[i]['ko'] if isinstance(FONT[i], dict) else FONT[i]
        out = f'{ROOT}/pages/{i}/look/{l}.woff2'
        if set(t) - {' '} - {chr(c) for c in TTFont(src).getBestCmap()}:  # 한 글자라도 없으면 제목 안에서 글꼴이 섞인다. 그 언어는 기기 글꼴로
            if os.path.exists(out): os.remove(out)
            continue
        if src == FR:  # 굵기를 고를 수 있는 글꼴은 하나로 굳힌 뒤 줄인다
            src = f'{tempfile.mkdtemp()}/f.ttf'; subprocess.run([sys.executable, '-m', 'fontTools.varLib.instancer', FR, 'wght=700', 'opsz=72', 'SOFT=0', 'WONK=0', '-o', src], check=True)
        subprocess.run([sys.executable, '-m', 'fontTools.subset', src, f'--text={t}', '--flavor=woff2', f'--output-file={out}', '--layout-features=kern,liga,palt', '--no-hinting'], check=True)

NAMES = json.loads(subprocess.run(['node', '-e', 'const s=require("fs").readFileSync(0,"utf8").match(/const I18N = (\\{[\\s\\S]*?\\n        \\});/)[1];const I=eval("("+s+")"),o={};for(const l in I)for(const a in I[l].apps)(o[a]=o[a]||{})[l]=I[l].apps[a].name||"";console.log(JSON.stringify(o))'],
    input=open(f'{ROOT}/index.html', encoding='utf-8').read(), capture_output=True, text=True, check=True).stdout)
if __name__ == '__main__':
    for i in sys.argv[1:] or ART: art(i); fonts(i); print(i, ' '.join(f'{f}:{os.path.getsize(f"{ROOT}/pages/{i}/look/{f}") // 1024}KB' for f in sorted(os.listdir(f'{ROOT}/pages/{i}/look'))))
