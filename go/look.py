"""앱 소개 페이지의 모습 — 색, 글꼴, 구간마다 놓는 법. 글은 go/app_pages.json, 틀은 go/build.py.

LOOK[앱]
  light / dark  색. dark만 있으면 늘 그 색(어두운 앱). c0 바탕, c1 둘째 면, c2 앱 색 면(흰 글자), c3 튀는 면(i3 글자, h3 강조),
                ink 글자, dim 작은 글자, acc 제목 강조, pop 앱 색 면 위의 강조, panel 화면 뒤 면
  font          제목 글꼴 이름(pages/<앱>/look/<언어>.woff2, go/look_assets.py가 만든다). 없으면 기기 글꼴
  r             모서리
  back          첫 화면 영상 뒤 그림. 파일 이름이면 아래쪽에 깔고, (파일, 자리, 어두운 글자 색)이면 휴대폰을 가운데 두고 크게 깐다
                자리: --bw 폭 · --bb 그림 아래와 첫 화면 바닥 사이 · --bx 가로로 옮기기(모두 휴대폰 폭 기준, PC는 휴대폰이 커지는 만큼 키우고, 따로 정하려면 --pw 폭 · --pb 아래)
  perch         첫 화면 영상 위 오른쪽에 올려놓는 점 그림
  when          (면, 모양, 그림 셋). 모양: tiles 그림 카드 · fan 기운 카드 · talk 말풍선 · big 큰 글씨 · mid 가운데 글씨
  f             기능마다 (면, 놓는 법, 설정). 놓는 법: card 그림 그대로 · stage 면 위에 아래가 잘린 휴대폰 · hang 위가 잘린 휴대폰
                zoom 한 부분 크게(ar 비율, y 자리, z 배율, x) · bleed 화면 끝까지 · tilt 기운 휴대폰(hide 아래로 숨는 높이 ÷ 휴대폰 폭) · phone 휴대폰
                stage와 hang은 show(보이는 높이 ÷ 휴대폰 폭)를 적으면 어느 폭에서나 그림의 같은 줄에서 끊긴다. ar만 쓰면 휴대폰과 PC가 다른 줄에서 끊겨 글자가 반 잘릴 수 있다
                card와 받기 칸의 win에 ar을 적으면 창의 위쪽만 그 비율로 보인다
  css           그 앱 페이지에만 붙는 꾸밈(폭에 따라 글자가 끝에 걸리는 곳을 옮길 때)
                'y:es'처럼 적으면 그 언어만 그 값. 설정 d = 곁들이는 그림 [(파일, 자리)], bg = 구간 바탕 그림
                곁들이는 그림은 화면 속 글을 가리지 않는 자리에만 둔다(글이 없는 가장자리나 화면 밖). 재는 프로그램은 그림 속 글을 못 본다
  get           (면, 그림, 모양) 마지막 받기 칸. 모양: foot 아래에 놓기 · pxl 아래에 작게(점 그림) · full 화면 끝까지 · shot 그림 자리에 화면 번호(그 언어 화면) · win 화면 번호, 가로 창 전체
"""
CSS = """
*{box-sizing:border-box} body{margin:0;background:var(--c0);color:var(--ink);font:17px/1.65 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Hiragino Sans",sans-serif;word-break:keep-all;overflow-wrap:anywhere;-webkit-text-size-adjust:100%}
body:lang(ja){font-family:"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic",sans-serif;word-break:normal;line-break:strict} h1:lang(ja),.when li:lang(ja),.feat h3:lang(ja){word-break:keep-all}
h1,h2,h3,p,ul{margin:0} img,video{display:block;max-width:100%;height:auto} em{font-style:normal;color:var(--hi)} .nb{white-space:nowrap} .px{image-rendering:pixelated}
.band{--bg:var(--c0);--fg:var(--ink);--sub:var(--dim);--hi:var(--acc);--in:var(--c1);position:relative;overflow:hidden;background:var(--bg);color:var(--fg);padding:60px 20px}
.b1{--bg:var(--c1);--in:var(--c0)} .b2{--bg:var(--c2);--fg:#fff;--sub:rgba(255,255,255,.88);--hi:var(--pop);--in:rgba(255,255,255,.12);--panel:rgba(255,255,255,.14)} .b3{--bg:var(--c3);--fg:var(--i3);--sub:var(--i3);--hi:var(--h3);--in:rgba(255,255,255,.4);--panel:rgba(255,255,255,.35)}
.in{position:relative;max-width:1040px;margin:0 auto} .bgi{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:var(--o,.3)}
header{--hf:#fff;--hi:var(--pop);background:var(--h);color:var(--hf);padding-bottom:44px;position:relative;overflow:hidden} nav,.hero{max-width:1080px;margin:0 auto;padding:0 20px} nav{position:relative;padding-top:14px;display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:14px}
nav a{color:var(--hf);opacity:.86;text-decoration:none;padding:6px 0} .home{white-space:nowrap;display:flex;align-items:center;gap:8px;opacity:1!important;font-weight:700} .home img{border-radius:6px}
.lng{white-space:nowrap} .lng a{margin-left:12px} .lng a[aria-current]{opacity:1;font-weight:600}
.art img{width:100%;aspect-ratio:2/1;object-fit:cover} .has-art nav{position:absolute;top:0;left:0;right:0;padding-bottom:8px;background:rgba(0,0,0,.38);padding-top:8px} .has-art nav a{opacity:1}
.back{position:absolute;left:0;bottom:0;width:100%;height:330px;object-fit:cover}
.glow{width:var(--bw);height:auto;max-width:none;left:calc(50% - var(--bw)/2 + var(--bx,0px));bottom:var(--bb,0px)}
.hero{position:relative;margin-top:18px} h1{font-size:28px;line-height:1.35;font-weight:800;text-wrap:balance} .nm{display:flex;align-items:center;gap:12px;font-size:20px;font-weight:700;margin-bottom:14px} .nm img{border-radius:14px}
h1,h2,.feat h3,.get .nm{font-family:var(--font,inherit)} h1:lang(ja),h2:lang(ja),.feat h3:lang(ja){font-family:var(--font,"Hiragino Sans"),"Hiragino Sans","Noto Sans JP",sans-serif}
.lead{margin-top:10px;opacity:.9}
.app-links{display:flex;gap:10px;margin-top:18px} .link-badge{flex:0 1 auto;min-width:0} .link-badge[href*="play.google"]{flex-basis:162px} .link-badge[href*="apps.apple"]{flex-basis:143.6px} .link-badge img{width:100%;height:auto}
.web-badge{flex:none;min-height:44px;display:inline-flex;align-items:center;justify-content:center;padding:0 16px;border-radius:10px;background:#e2aa50;color:#2b2117;font-weight:700;font-size:16px;text-decoration:none;white-space:nowrap}
.on-mac{margin-top:18px;font-weight:600} .on-mac+.app-links{margin-top:8px}
.show{position:relative;width:248px;margin:28px auto 0} .show video,.fr{border:5px solid #0b0c0f;border-radius:30px;background:#0b0c0f;box-shadow:var(--shade)} .show video{width:100%}
.perch{position:absolute;right:0;bottom:100%;width:67px;margin-bottom:-5px;pointer-events:none}
.pp{position:absolute;right:-54px;bottom:0;width:44px;height:44px;border:0;border-radius:50%;background:rgba(0,0,0,.5);cursor:pointer} .pp::before{content:"";position:absolute;inset:14px 15px;background:linear-gradient(90deg,#fff 5px,transparent 5px 9px,#fff 9px)} .pp.off::before{background:#fff;clip-path:polygon(10% 0,100% 50%,10% 100%)}
@media (max-width:359px){.perch{width:52px} nav{font-size:12px} .home{gap:6px} .lng a{margin-left:8px}.tall .pp{right:12px;bottom:12px}}
h2{font-size:28px;line-height:1.35;font-weight:800} .feat h3{font-size:28px;line-height:1.35;font-weight:800;text-wrap:balance}
.when ul{list-style:none;padding:0;margin-top:22px;display:grid;gap:12px} .when li{text-wrap:balance;background:var(--in);border-radius:var(--r);padding:18px}
.w-tiles li{display:flex;align-items:center;gap:16px;padding:16px 18px} .w-tiles li img{flex:none;width:72px;height:72px;object-fit:contain} .w-photo li img{object-fit:cover;border-radius:50%}
.w-fan li{display:flex;flex-direction:row-reverse;align-items:center;justify-content:space-between;gap:16px;background:var(--c3);color:var(--i3);padding:16px 16px 16px 22px;font-weight:600} .w-fan li:nth-child(odd){transform:rotate(-1.6deg)} .w-fan li:nth-child(even){transform:rotate(1.4deg)} .w-fan li img{flex:none;width:92px;aspect-ratio:1;object-fit:cover;object-position:50% 26%;border-radius:8px}
.w-talk li{max-width:88%;border-radius:22px 22px 22px 4px} .w-talk li:nth-child(2){justify-self:end;border-radius:22px 22px 4px 22px;background:var(--c2);color:#fff}
.w-big ul{gap:0;margin-top:14px} .w-big li{background:none;padding:14px 0;border-radius:0;font:700 22px/1.45 var(--font,inherit)} .w-big li:nth-child(2){color:var(--hi)}
.w-mid{text-align:center} .w-mid ul{gap:26px} .w-mid li{background:none;padding:0;font:700 20px/1.6 var(--font,inherit)} .w-mid li img{width:56px;margin:0 auto 10px}
.feat p{margin-top:12px;color:var(--sub)} .pic{position:relative;margin:28px auto 0;max-width:460px} .pic .s{width:100%} .d{position:absolute;pointer-events:none;z-index:1;max-width:none}
.card .s{border-radius:var(--r)} .card.sm .pic{max-width:310px}
.stage .pic,.hang .pic{background:var(--panel);border-radius:calc(var(--r) + 6px)} .stage .cut,.hang .cut{overflow:hidden;border-radius:inherit;aspect-ratio:var(--ar,.92);position:relative} .stage .s{width:70%;margin:34px auto 0;translate:0 var(--t,0)} .hang .s{width:70%;position:absolute;left:15%;bottom:34px}
.zoom .cut{overflow:hidden;border-radius:var(--r);aspect-ratio:var(--ar,1);box-shadow:var(--shade)} .zoom .s{height:100%;object-fit:cover;object-position:var(--x,50%) var(--y,0);scale:var(--z,1);transform-origin:var(--x,50%) var(--y,0)}
.bleed .pic{margin:28px -20px -60px;max-width:none} .bleed .s{aspect-ratio:var(--ar,auto);object-fit:cover;object-position:var(--x,50%) var(--y,50%)}
.phone .s{width:236px;margin:0 auto} .phone.left .s{margin-left:0} .tilt .pic{margin:44px auto -170px} .tilt .s{width:250px;margin:0 auto;transform:rotate(-7deg)} .tilt.r .s{transform:rotate(7deg)}
.price p{margin-top:12px;border-radius:var(--r);padding:20px;background:var(--in)} .price h2+p{margin-top:22px;font-size:20px;line-height:1.55;font-weight:700;background:var(--c2);color:#fff}
.price.b2 h2+p{background:var(--c3);color:var(--i3)}
.faq h3{font-size:18px;line-height:1.5;margin-top:26px} .faq h3+p{margin-top:6px;color:var(--sub)}
.get{text-align:center;padding-top:76px;padding-bottom:76px} .get .nm{flex-direction:column;gap:18px;margin:0;font-size:40px;line-height:1.25;font-weight:800} .get .nm img{width:104px;height:104px;border-radius:24px} .get .app-links{justify-content:center;margin-top:26px} .get .foot{margin:44px auto -76px;width:min(100%,460px)} .get .fr{width:240px;margin:48px auto -240px} .get .foot.pxl{width:min(76%,330px)} .get .foot.full{width:100vw;max-width:none;margin-left:calc(50% - 50vw);height:260px;object-fit:cover;object-position:50% 40%}
footer{padding:40px 20px 64px;max-width:1080px;margin:0 auto;color:var(--dim);font-size:14px} footer a{color:inherit} .meta a{display:inline-block;padding:4px 0} .separator{margin:0 6px} .more{margin-top:20px} .more a{color:var(--ink)}
.wide .show{width:100%;margin-bottom:46px} .wide .pp{right:0;bottom:-54px} .wide .show video{border-radius:16px}
@media (min-width:820px){
.perch{width:84px;right:16px}
.art img{position:absolute;inset:0;height:100%;aspect-ratio:auto} .art::after{content:"";position:absolute;inset:0;background:var(--h);opacity:.68} .has-art nav{position:relative;background:none;padding-top:14px}
.back~nav .lng{background:var(--lb,rgba(0,0,0,.5));padding:4px 14px 4px 2px;border-radius:8px} .back{left:auto;right:0;top:0;bottom:auto;width:36%;height:100%}
.glow{--k:1.17;--w:var(--pw,calc(var(--bw)*var(--k)));right:auto;top:auto;width:var(--w);height:auto;left:calc(min(50% + 375px,100% - 165px) - var(--w)/2 + var(--bx,0px)*var(--k));bottom:var(--pb,calc(72px + (var(--bb,0px) - 44px)*var(--k)))}
header{padding-bottom:72px} .hero{margin-top:40px;display:grid;grid-template-columns:1fr 300px;gap:72px;align-items:center} h1{font-size:44px;line-height:1.28} .show{width:290px;margin:0} .lead{font-size:18px;margin-top:16px;max-width:500px;text-wrap:pretty} .glow~.hero h1{max-width:610px} .app-links{margin-top:26px}
.band{padding:104px 40px} h2{font-size:38px} .feat h3{font-size:38px;line-height:1.3}
.when ul{grid-template-columns:repeat(3,1fr);gap:20px;margin-top:32px} .w-tiles li{flex-direction:column;align-items:flex-start;padding:28px 26px} .w-tiles li img{width:104px;height:104px} .w-talk li{max-width:none} .w-talk li:nth-child(2){margin-top:28px} .w-big li{font-size:26px;padding-right:20px} .w-mid ul{gap:44px} .w-fan li{padding:28px;flex-direction:column;align-items:flex-start;justify-content:flex-start} .w-fan li img{width:120px}
.feat{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,460px);gap:80px;align-items:center} .feat p{font-size:18px} .pic{margin:0;width:100%} .bands .band:nth-child(even) .feat{grid-template-columns:minmax(0,460px) minmax(0,1fr)} .bands .band:nth-child(even) .pic{order:-1}
.card.sm .pic,.phone .pic{margin:0 auto} .phone .s{width:290px} .tilt .pic{margin:-20px 0 -260px} .tilt .s{width:330px}
.bands .band .feat.bleed{grid-template-columns:minmax(0,1fr) minmax(0,1.2fr)} .bleed .pic{margin:-104px 0;max-width:none} .bleed .s{height:640px;aspect-ratio:auto} .bands .band:nth-child(even) .feat.bleed{grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)}
.price .in,.faq .in{max-width:760px} .price p{padding:26px 28px} .price h2+p{font-size:23px}
.get{padding-top:110px;padding-bottom:110px} .get .nm{font-size:60px} .get .nm img{width:132px;height:132px;border-radius:30px} .get .foot{margin:56px auto -110px} .get .foot.full{height:380px}
.hero.wide{grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:48px} .wide .show{width:100%;margin-bottom:0}
.wide .feat,.wide .bands .band:nth-child(even) .feat{grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:56px} .wide .bands .band:nth-child(even) .feat{grid-template-columns:minmax(0,7fr) minmax(0,4fr)} .wide .pic{max-width:none} .wide .bleed .pic{margin:0} .wide .bleed .s{height:auto;aspect-ratio:var(--ar,auto);border-radius:var(--r)}
}
@media (min-width:820px) and (max-width:1179px){.tall .pp{right:0;bottom:-54px}}
@media (min-width:820px) and (max-width:959px){h1{font-size:38px} .feat{gap:40px} .feat h3{font-size:28px}}
"""

# hide를 적은 앱에만 붙는다(구간 아래 여백 + 휴대폰 폭 x hide 만큼 숨긴다)
HIDE = """.tilt .pic{margin-bottom:calc(-60px - var(--hide)*250px)}
@media (min-width:820px){.tilt .pic{margin-bottom:calc(-104px - var(--hide)*330px)}}
"""

# show를 적은 앱에만 붙는다(높이 = 위나 아래 여백 34px + 휴대폰 폭 70% x show)
SHOW = '''[style*="--show"] .cut{aspect-ratio:auto;height:0;padding-bottom:calc(34px + var(--show)*70%)}
'''
# 가로 창을 글 없는 줄에서 끊는 앱에만 붙는다
WINDOW = '''.card[style*="--ar"] .s{aspect-ratio:var(--ar);object-fit:cover;object-position:0 0}
'''

LOOK = {
 'hoegwan': dict(font='Pretendard', r=24, back=('court.webp', '--bw:clamp(560px,118vw,700px);--bx:-70px;--bb:-70px;--pw:760px;--pb:-330px'),
  light=dict(c0='#f2f4f8', c1='#ffffff', c2='#2450d6', c3='#d8f34a', i3='#14213d', h3='#2450d6', ink='#14213d', dim='#5d6680', acc='#2e5bff', pop='#d8f34a', panel='#dde5fb'),
  dark=dict(c0='#0b1222', c1='#151f36', c2='#2450d6', c3='#d8f34a', i3='#14213d', h3='#2450d6', ink='#eef1f8', dim='#a3acc0', acc='#7f9cff', pop='#d8f34a', panel='#22305a'),
  when=('b0', 'tiles', ['calendar.webp', 'renew.webp', 'bell.webp']),
  f=[('b1', 'card', {}),
     ('b2', 'card', dict(d=[('ball.webp', 'width:96px;right:-14px;bottom:-26px')])),
     ('b0', 'zoom', dict(ar='.935', y='100%')),
     ('b3', 'card', dict(d=[('rain.webp', 'width:92px;right:-8px;bottom:-60px')])),
     ('b1', 'zoom', dict(ar='1.02', y='0%')),
     ('b0', 'card', dict(d=[('coaches.webp', 'width:124px;left:-10px;bottom:-58px')]))],
  price='b1', faq='b0', get=('b2', 'clubhouse.webp', 'foot')),
 'dandori': dict(font='Wanted Sans', r=20, back=None,
  light=dict(c0='#fcfcfd', c1='#eef4f0', c2='#0e6b45', c3='#ffd54a', i3='#16181b', h3='#0b5a39', ink='#16181b', dim='#5c636b', acc='#12874a', pop='#ffd54a', panel='#d5eadd'),
  dark=dict(c0='#101312', c1='#18211d', c2='#0e6b45', c3='#ffd54a', i3='#16181b', h3='#0b5a39', ink='#f2f4f3', dim='#a7b0ab', acc='#3fd08a', pop='#ffd54a', panel='#1f4633'),
  when=('b1', 'tiles', ['tasks.webp', 'past_entry.webp', 'history.webp']),
  f=[('b0', 'stage', dict(show='1.397')),
     ('b2', 'zoom', dict(ar='1.16', y='28.1%')),
     ('b0', 'zoom', dict(ar='1.18', y='7%', d=[('staff.webp', 'width:76px;right:4px;bottom:-62px')])),
     ('b1', 'tilt', dict(hide='.44')),
     ('b3', 'hang', dict(show='1.289')),
     ('b0', 'phone', dict(left=1, d=[('alba.webp', 'width:min(130px,100% - 222px);right:-14px;bottom:-60px')]))],
  price='b1', faq='b0', get=('b3', 'owner.webp', 'foot')),
 'naru': dict(font='Galmuri11', r=10, back=None,
  dark=dict(c0='#0f1c33', c1='#15284a', c2='#1b5a73', c3='#4b2f1f', i3='#fff3dc', h3='#ffd54a', ink='#f4f0e2', dim='#b4c0d4', acc='#ffd54a', pop='#ffd54a', panel='#22406b'),
  when=('b2', 'big', [], dict(bg='lake.webp', o='.3')),
  f=[('b0', 'bleed', {}),
     ('b1', 'card', dict(sm=1, d=[('moon.webp', 'width:80px;left:-22px;top:-34px', 'px'), ('rain.webp', 'width:88px;right:-24px;bottom:-26px', 'px')])),
     ('b3', 'bleed', dict(ar='.72', y='100%', d=[('macaw.webp', 'width:60px;right:22px;top:26px', 'px')])),
     ('b0', 'tilt', dict(d=[('fish1.webp', 'width:88px;left:-8px;top:-40px', 'px'), ('fish2.webp', 'width:88px;right:-20px;top:-16px', 'px')])),
     ('b2', 'card', dict(sm=1)),
     ('b1', 'stage', {'show': '1.399', 'show:ko': '1.331', 'show:ja': '1.352'})],
  price='b0', faq='b1', get=('b2', 'aitutaki.webp', 'full'), css='@media (min-width:820px) and (max-width:1023px){.bleed .s{object-position:50% 100%}}\n'),
 'muhanpalace': dict(font='Black Han Sans', r=8, back=None,
  dark=dict(c0='#17110f', c1='#251914', c2='#8a2318', c3='#f0a52c', i3='#23140a', h3='#7d1c10', ink='#f6ece0', dim='#c5b3a4', acc='#ffb02e', pop='#ffcf5c', panel='#3a261c'),
  when=('b1', 'tiles', ['fist.webp', 'room.webp', 'knuckle.webp'], dict(cls='px')),
  f=[('b0', 'bleed', {'ar': '1.4', 'x': '46%', 'x:es': '44%'}), ('b1', 'card', {}), ('b2', 'zoom', dict(ar='1.45', x='58%', y='100%', z='1.2')), ('b0', 'bleed', dict(ar='1.7', x='48%')), ('b3', 'card', {}), ('b1', 'card', {})],
  price='b0', faq='b1', get=('b2', 'palace.webp', 'full')),
 'cannon': dict(font='Noto Sans CJK Black', r=6, back=None,
  dark=dict(c0='#15191b', c1='#20282b', c2='#8f3f1b', c3='#3a4a26', i3='#f1f4e4', h3='#c5f04e', ink='#eef2f2', dim='#aab6b9', acc='#55d6e4', pop='#ffd05a', panel='#2e393d'),
  when=('b2', 'tiles', ['speed.webp', 'flame.webp', 'battery.webp'], dict(cls='px', bg='ruins.webp', o='.35')),
  f=[('b0', 'zoom', dict(ar='1.15', y='35.5%')), ('b1', 'card', dict(d=[('tesla.webp', 'width:88px;right:-14px;top:-24px', 'px')])), ('b3', 'bleed', {}), ('b0', 'card', dict(sm=1, d=[('drone.webp', 'width:96px;left:-34px;bottom:-26px', 'px')])), ('b2', 'tilt', dict(r=1)), ('b1', 'zoom', dict(ar='1', y='100%'))],
  price='b0', faq='b1', get=('b2', 'cannon.webp', 'pxl')),
 'bagshot': dict(r=14, back=('bag.webp', '--bw:620px;--bb:-20px'),
  dark=dict(c0='#16162a', c1='#21213d', c2='#b3261e', c3='#f4eee2', i3='#20182a', h3='#b3261e', ink='#f4f1f7', dim='#b1adc4', acc='#ff6a5c', pop='#ffd75e', panel='#34345c'),
  when=('b0', 'fan', ['fox.webp', 'cats.webp', 'badger.webp']),
  f=[('b1', 'stage', dict(show='1.498')), ('b2', 'zoom', dict(ar='.95', y='34%')), ('b0', 'hang', {}), ('b1', 'tilt', dict(r=1, hide='.4')), ('b3', 'zoom', dict(ar='.98', y='11%'))],
  price='b0', faq='b1', get=('b2', 'panda.webp', 'full')),
 'doughlab': dict(font='DoughLab Head', r=22, back='campagne.webp',
  light=dict(c0='#f6f1e6', c1='#fffaf0', c2='#96502f', c3='#efc99c', i3='#33211a', h3='#8a3f1f', ink='#2e211b', dim='#6f5d52', acc='#a4512f', pop='#ffd9a0', panel='#ecd9bf'),
  dark=dict(c0='#1b1512', c1='#28201b', c2='#96502f', c3='#efc99c', i3='#33211a', h3='#8a3f1f', ink='#f6eee3', dim='#c0ae9f', acc='#eba57d', pop='#ffd9a0', panel='#4a3527'),
  when=('b1', 'tiles', ['brioche.webp', 'crumb.webp', 'baguette.webp'], dict(photo=1)),
  f=[('b0', 'stage', {'show': '1.424', 'show:ko': '1.388'}), ('b1', 'zoom', {'ar': '.76', 'ar:ko': '.8', 'y': '0%'}), ('b2', 'tilt', {}), ('b0', 'zoom', dict(ar='1.02', y='0%')), ('b3', 'stage', dict(ar='.86')), ('b1', 'zoom', dict(ar='1', y='0%')), ('b0', 'phone', {})],
  price='b1', faq='b0', get=('b2', 'loaves.webp', 'full')),
 'sogak': dict(font='Gowun Dodum', r=16, back=('flame.webp', '--bw:990px;--bb:-198px'),
  dark=dict(c0='#0b0908', c1='#1a1310', c2='#b03b0c', c3='#efe4d6', i3='#2a1a12', h3='#b23c0c', ink='#f5ece4', dim='#b5a69b', acc='#ff7a3d', pop='#ffd9a8', panel='#33221a'),
  when=('b0', 'big', []),
  f=[('b2', 'zoom', dict(ar='1.08', y='9%')), ('b0', 'zoom', dict(ar='.878', y='13.7%')), ('b3', 'tilt', dict(hide='.276')), ('b1', 'stage', dict(ar='.8')), ('b0', 'hang', {'show': '1.585', 'show:ko': '1.599'})],
  price='b1', faq='b0', get=('b2', 2, 'shot'), css='.get .fr{margin-bottom:-206px}\n@media (min-width:820px){.get .fr{margin-bottom:-240px}}\n'),
 'amen': dict(font='Nanum Myeongjo', r=20, back=('hands.webp', '--bw:580px;--bb:54px', '#3a2e26', '#85530f'),
  light=dict(c0='#faf6ee', c1='#f0e8da', c2='#5a4a3f', c3='#d3dcc8', i3='#2f3527', h3='#5b4a1d', ink='#3a2e26', dim='#6d5f54', acc='#94692a', pop='#f0cf8a', panel='#dfd2bd'),
  dark=dict(c0='#1b1613', c1='#28211c', c2='#5a4a3f', c3='#d3dcc8', i3='#2f3527', h3='#5b4a1d', ink='#f4ecdf', dim='#bfb0a2', acc='#e6c07a', pop='#f0cf8a', panel='#4a3d33'),
  when=('b1', 'mid', []),
  f=[('b0', 'stage', {}), ('b3', 'zoom', {'ar': '.98', 'y': '34%', 'y:es': '30.9%', 'y:ko': '32%'}), ('b0', 'zoom', dict(ar='1.1', y='0%')), ('b1', 'stage', {'ar': '.86', 'ar:ko': '.947', 'ar:es': '.898'}), ('b2', 'zoom', dict(ar='1.05', y='52%')), ('b0', 'zoom', dict(ar='1.02', y='6%'))],
  price='b1', faq='b0', get=('b2', 1, 'shot')),
 'ounwan': dict(font='Nanum Myeongjo', r=18, back=('fan.webp', '--bw:594px;--pw:clamp(540px,62vw,640px);--pb:0px'),
  dark=dict(c0='#1d1033', c1='#2a1848', c2='#53307f', c3='#f3e8d6', i3='#34204f', h3='#7a4d13', ink='#f6eefb', dim='#c5b5d8', acc='#e8c681', pop='#f2d594', panel='#40266a'),
  when=('b2', 'fan', ['sun.webp', 'rain.webp', 'sea.webp']),
  f=[('b0', 'phone', {}), ('b3', 'zoom', dict(ar='.84', y='30%')), ('b0', 'tilt', dict(r=1, hide='.355')), ('b2', 'zoom', dict(ar='.885', y='9.8%')), ('b1', 'stage', dict(ar='.8')), ('b0', 'zoom', dict(ar='1.05', y='94%'))],
  price='b1', faq='b0', get=('b2', 'fan.webp', 'foot')),
 'jukforest': dict(font='Gowun Batang', r=16, back=('forest.webp', '--bw:640px;--bb:0px'),
  dark=dict(c0='#08130e', c1='#0f231a', c2='#1d6a42', c3='#33210f', i3='#f3e7d3', h3='#f0c884', ink='#eef3ec', dim='#a5b5aa', acc='#7fd694', pop='#d3f5a4', panel='#1c4230'),
  when=('b1', 'talk', []),
  f=[('b2', 'tilt', {}), ('b0', 'zoom', dict(ar='.93', y='44%')), ('b3', 'zoom', dict(ar='.95', y='10%')), ('b1', 'zoom', dict(ar='.98', y='54%')), ('b0', 'stage', {})],
  price='b1', faq='b0', get=('b2', 'bamboo.webp', 'full')),
 'sheaf': dict(r=12,
  light=dict(c0='#f7f3e9', c1='#fffdf6', c2='#4a3a22', c3='#e9bd6c', i3='#2b2117', h3='#6e3d08', ink='#2b2117', dim='#6e604f', acc='#9a5f10', pop='#f0c473', panel='#e8dcc4'),
  dark=dict(c0='#17130e', c1='#241d15', c2='#4a3a22', c3='#e9bd6c', i3='#2b2117', h3='#6e3d08', ink='#f5eddf', dim='#bcae9b', acc='#eab65c', pop='#f0c473', panel='#453623'),
  when=('b1', 'big', []),
  f=[('b0', 'zoom', dict(ar='1.524', x='18.4%', y='74.1%', z='1.66')), ('b2', 'card', {}), ('b1', 'zoom', {'ar': '1.552', 'ar:ko': '1.715', 'ar:ja': '1.541', 'x': '100%', 'y': '0%', 'z': '1.071'}), ('b3', 'card', {'ar': '1.830', 'ar:ko': '1.669'}), ('b0', 'bleed', {'ar': '1.573', 'ar:ko': '1.649', 'ar:ja': '1.649', 'y': '0%'})],
  price='b1', faq='b0', get=('b2', 3, 'win'), win_ar={'ar': '1.662', 'ar:ko': '1.836', 'ar:ja': '1.649'}),
 'dustler': dict(font='SUIT', r=20, back=None,
  light=dict(c0='#f3f6fb', c1='#ffffff', c2='#2a5cb0', c3='#c4ead3', i3='#152033', h3='#17633a', ink='#152033', dim='#5a667a', acc='#2a62c4', pop='#bdeccd', panel='#d5e2f8'),
  dark=dict(c0='#0d131d', c1='#182131', c2='#2a5cb0', c3='#c4ead3', i3='#152033', h3='#17633a', ink='#eef2f9', dim='#a5b0c2', acc='#82acf5', pop='#bdeccd', panel='#273a5c'),
  when=('b1', 'talk', []),
  f=[('b0', 'stage', {}), ('b3', 'zoom', dict(ar='.92', y='36%')), ('b1', 'zoom', dict(ar='1', y='8%')), ('b2', 'hang', {}), ('b0', 'tilt', {})],
  price='b1', faq='b0', get=('b2', 'butler.webp', 'pxl'), css='@media (max-width:819px){.show{width:204px}}\n'),  # 390x844 첫 화면에 앱 화면이 아래 메뉴까지 다 보이게
 'chonchon': dict(font='Pretendard', r=24, back='bike.webp',
  light=dict(c0='#f4f9fc', c1='#ffffff', c2='#2a668a', c3='#fde3bd', i3='#23313b', h3='#a04a12', ink='#1e2b34', dim='#5b6b77', acc='#2a7099', pop='#ffd98f', panel='#d3e8f3'),
  dark=dict(c0='#0e161b', c1='#18242c', c2='#2a668a', c3='#fde3bd', i3='#23313b', h3='#a04a12', ink='#eef5f9', dim='#a5b6c1', acc='#74bde4', pop='#ffd98f', panel='#23465a'),
  when=('b1', 'tiles', ['bro.webp', 'mom.webp', 'sis.webp'], dict(photo=1)),
  f=[('b0', 'zoom', dict(ar='.98', y='34%')), ('b2', 'hang', dict(ar='.8')), ('b1', 'stage', dict(ar='.8')), ('b0', 'tilt', {}), ('b3', 'zoom', dict(ar='1', y='11%')), ('b1', 'phone', {})],
  price='b0', faq='b1', get=('b2', 'birthday.webp', 'full')),
 'ipsomun': dict(r=14, back=None,
  light=dict(c0='#fbf7f0', c1='#f3eadd', c2='#9c4420', c3='#5e6b45', i3='#fbf7ea', h3='#ffd9a0', ink='#2c211a', dim='#6f6156', acc='#a9471d', pop='#ffd9a0', panel='#ecd8c2'),
  dark=dict(c0='#1a1411', c1='#28201a', c2='#9c4420', c3='#5e6b45', i3='#fbf7ea', h3='#ffd9a0', ink='#f6ede2', dim='#c0afa0', acc='#f08a58', pop='#ffd9a0', panel='#4a3223'),
  when=('b1', 'big', []),
  f=[('b0', 'stage', {}), ('b1', 'zoom', dict(ar='.95', y='40%')), ('b2', 'zoom', dict(ar='.8', y='0%')), ('b3', 'hang', {}), ('b0', 'tilt', {})],
  price='b1', faq='b0', get=('b2', 3, 'shot')),
}

SERIF = {'amen', 'ounwan', 'jukforest'}  # 제목이 바탕체인 앱. 글꼴 파일이 없는 언어도 바탕체로

def vars_css(i):
    """앱 하나의 색 변수. 밝은 것과 어두운 것이 다 있으면 기기 설정을 따른다."""
    k = LOOK[i]; v = lambda d: ';'.join(f'--{a}:{b}' for a, b in d.items())
    base = f"--r:{k['r']}px;--shade:0 14px 34px rgba(10,14,24,.22)" + (f";--font:'{k['font']}'" + (',Georgia,"Hiragino Mincho ProN","Noto Serif JP",serif' if i in SERIF else '') if k.get('font') else '')
    if 'light' not in k: return f":root{{color-scheme:dark;{base};{v(k['dark'])}}}"
    return f":root{{color-scheme:light dark;{base};{v(k['light'])}}}\n@media (prefers-color-scheme:dark){{:root{{{v(k['dark'])}}}}}"

HEADS = {'ko': '이럴 때 써요해요요금자주 묻는 것', 'en': 'When to use it play Price Questions', 'es': 'Cuándo usarla jugar Precio Preguntas', 'ja': 'こんなときに料金よくある質問'}  # 제목 글꼴에 넣을 글(build.py의 HEAD)
