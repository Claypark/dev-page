// 초대 페이지가 스토어 주소에 초대 코드를 싣는지 — node --test workers/chonchon-invite/invite-page.test.mjs
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const html = readFileSync(new URL('../../chonchon/i/index.html', import.meta.url), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ANDROID = 'Mozilla/5.0 (Linux; Android 15) Chrome/143.0 Mobile Safari/537.36';
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Safari/604.1';

function open(link, { pre, ua = ANDROID, nav, fetch = () => new Promise(() => {}) } = {}) {
  const els = {};
  const el = (id) =>
    (els[id] ??= {
      style: {},
      setAttribute() {},
      scrollIntoView() { this.shown = true; },
      addEventListener(_, f) { this.click = () => f({ stopPropagation() {}, preventDefault() {} }); },
    });
  const window = { CC_PRE: pre };
  const { pathname, search } = new URL(link, 'https://clpak.dev');
  vm.runInNewContext(script, {
    window,
    location: { pathname, search },
    navigator: { userAgent: ua, ...nav },
    document: { getElementById: el },
    fetch,
    URLSearchParams,
  });
  // 센 것 — [이름, 값]
  els.counted = () => Array.from(window.dataLayer ?? []).map((a) => [...a]).filter((a) => a[0] === 'event')
    .map(([, name, { transport_type, ...v }]) => [name, { ...v }]);
  els.sent = () => JSON.stringify((window.dataLayer ?? []).map((a) => [...a]));
  return els;
}

// Play가 앱에 넘겨주는 referrer 값
function referrer(playUrl) {
  const u = new URL(playUrl);
  assert.equal(u.origin + u.pathname, 'https://play.google.com/store/apps/details');
  assert.equal(u.searchParams.get('id'), 'com.clpak.chonchon');
  assert.deepEqual([...u.searchParams.keys()], ['id', 'referrer']);
  return u.searchParams.get('referrer');
}
const fallback = (intent) => decodeURIComponent(intent.match(/;S\.browser_fallback_url=([^;]*);end$/)[1]);

const one = 'ab12cd34ef56';
const grp = 'ab12cd34ef56ab78';
const cases = [
  ['한 사람 짧은 주소(Worker)', `/c/${one}`, { code: one, data: null }, one, 'invite', ''],
  ['단톡방 짧은 주소(Worker)', `/c/g${grp}`, { code: grp, group: true, data: null }, grp, 'group', ''],
  ['시험용 짧은 주소(Worker)', `/c/g${grp}?test=1`, { code: grp, group: true, data: null }, grp, 'group', '&test=1'],
  ['한 사람 옛 주소', `/chonchon/i/?c=${one}`, undefined, one, 'invite', ''],
  ['단톡방 긴 주소, 시험용', `/chonchon/i/?g=${grp}&test=1`, undefined, grp, 'group', '&test=1'],
  ['test=1이 아니면 시험용이 아니다', `/c/${one}?test=0`, { code: one, data: null }, one, 'invite', ''],
];
for (const [name, link, pre, code, kind, mark] of cases) {
  test(name, () => {
    const { store, open: main } = open(link, { pre });
    assert.equal(referrer(store.href), `invite_code=${code}&kind=${kind}&btn=install${mark}`);
    assert.ok(main.href.startsWith(`intent://${kind}/${code}${mark && '?test=1'}#Intent;scheme=chonchon;package=com.clpak.chonchon;`));
    assert.equal(referrer(fallback(main.href)), `invite_code=${code}&kind=${kind}&btn=open${mark}`);
  });
}

test('모양이 틀린 코드는 주소에 싣지 않는다', () => {
  const els = open('/chonchon/i/?c=ab12%26btn%3Dx');
  assert.equal(els.bad.style.display, 'block');
  assert.equal(els.store, undefined);
});

test('아이폰은 설치 버튼이 App Store로 가고, 코드는 싣지 않는다', () => {
  const els = open(`/c/${one}`, { pre: { code: one, data: null }, ua: IPHONE });
  assert.equal(els.store.style.display, undefined);
  assert.equal(els.store.href, 'https://apps.apple.com/app/id6848908238');
  assert.equal(els.open.href, `chonchon://invite/${one}`);
  assert.equal(els.hint.textContent, undefined);
  els.store.click();
  assert.match(els.hint.textContent, /한 번 더 눌러/);
  assert.ok(els.hint.shown);
  assert.deepEqual(els.counted().at(-1), ['invite_install_tap', { kind: 'one', kakao: 0, btn: 'install', action: 'install.ios.outside.real.unexpired' }]);
  assert.ok(!els.sent().includes(one));
});

test('카카오톡 안의 아이폰 — 설치를 눌러도 다른 브라우저 안내가 남고 그 아래에 새 안내가 붙는다', () => {
  const els = open(`/c/${one}`, { pre: { code: one, data: null }, ua: `${IPHONE} KAKAOTALK 25.1` });
  const before = els.hint.textContent;
  assert.match(before, /다른 브라우저로 열어 주세요\.$/);
  els.store.click();
  assert.equal(els.hint.textContent, before + '\n\n앱을 받은 뒤 이 초대 링크를 한 번 더 눌러 주세요.');
});

test('안드로이드는 설치를 눌러도 새 안내가 없다', () => {
  const els = open(`/c/${one}`, { pre: { code: one, data: null } });
  els.store.click();
  assert.equal(els.hint.textContent, undefined);
});

test('기한이 끝난 초대 — 설치 버튼 대신 안내, 따로 센다', async () => {
  const data = { status: 'expired' };
  const viaWorker = open(`/c/${one}`, { pre: { code: one, data } });
  const viaFetch = open(`/chonchon/i/?g=${grp}`, { fetch: async () => ({ ok: true, json: async () => data }) });
  await new Promise(setImmediate);
  for (const [els, kind] of [[viaWorker, 'one'], [viaFetch, 'group']]) {
    assert.equal(els.ok.style.display, 'none');
    assert.equal(els.bad.style.display, 'block');
    assert.deepEqual(els.counted(), [['invite_page_open', { kind, kakao: 0, expired: 1, action: 'view.android.outside.real.expired' }]]);
  }
});

test('미리보기를 못 받으면 기한 안내 없이 그대로 열린다', async () => {
  const els = open(`/chonchon/i/?c=${one}`, { fetch: async () => { throw new Error('offline'); } });
  await new Promise(setImmediate);
  assert.equal(els.bad, undefined);
  assert.deepEqual(els.counted(), [['invite_page_open', { kind: 'one', kakao: 0, action: 'view.android.outside.real.unexpired' }]]);
});

test('설치 누름 — 버튼별·카카오톡 안과 밖, 코드와 이름은 보내지 않는다', () => {
  const els = open(`/c/${one}?test=1`, {
    pre: { code: one, data: { inviter_name: '김민수', relation_label: '처남' } },
    ua: `${ANDROID} KAKAOTALK/25.1`,
  });
  els.store.click();
  els.open.click();
  const from = { kind: 'one', kakao: 1, test: 1 };
  assert.deepEqual(els.counted(), [
    ['invite_page_open', { ...from, action: 'view.android.kakao.test.unexpired' }],
    ['invite_install_tap', { ...from, btn: 'install', action: 'install.android.kakao.test.unexpired' }],
    ['invite_install_tap', { ...from, btn: 'open', action: 'open.android.kakao.test.unexpired' }],
  ]);
  assert.ok(!els.sent().includes(one) && !els.sent().includes('김민수'));
});

test('action 한 값 — 긴 주소와 짧은 주소, 한 사람과 단톡방, 기기, 카카오톡, 시험이 모두 갈린다', async () => {
  const IPAD = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15'; // 아이패드는 맥이라고 말한다
  const devices = [['android', ANDROID, {}], ['ios', IPHONE, {}], ['ios', IPAD, { platform: 'MacIntel', maxTouchPoints: 5 }], ['other', IPAD, { platform: 'MacIntel', maxTouchPoints: 0 }]];
  const links = [[`/c/${one}?`, { code: one, data: null }, 'one'], [`/c/g${grp}?`, { code: grp, group: true, data: null }, 'group'], [`/chonchon/i/?c=${one}&`, undefined, 'one'], [`/chonchon/i/?g=${grp}&`, undefined, 'group']];
  for (const [device, ua, nav] of devices)
    for (const [link, pre, kind] of links)
      for (const kakao of ['outside', 'kakao'])
        for (const mark of ['real', 'test']) {
          const els = open(link + (mark === 'test' ? 'test=1' : ''), { pre, nav, ua: ua + (kakao === 'kakao' ? ' KAKAOTALK 25.1' : ''), fetch: async () => ({ ok: true, json: async () => null }) });
          await new Promise(setImmediate);
          els.store.click();
          const rest = `${device}.${kakao}.${mark}.unexpired`;
          assert.deepEqual(els.counted().map(([n, v]) => [n, v.kind, v.action]), [['invite_page_open', kind, `view.${rest}`], ['invite_install_tap', kind, `install.${rest}`]]);
        }
});

test('보이는 것은 12월 20일에 고른 화면 그대로다 — 모양이나 글을 바꾸려면 사용자에게 먼저 묻는다', () => {
  const seen = html.slice(html.indexOf('<style>'), html.lastIndexOf('<script>'));
  assert.equal(createHash('sha256').update(seen).digest('hex'), '4a0d1386fe9b9235fae09fda4f062e2cceb1a110340a27856ab5e264b2fe4297');
});

test('처리방침이 Play 주소에 싣는 것과 맞다 — 싣는 값을 바꾸면 처리방침도 함께 고친다', () => {
  const policy = readFileSync(new URL('../../chonchon/privacy-policy.html', import.meta.url), 'utf8');
  const said = { invite_code: '초대 코드가 실립니다', kind: '한 사람 초대인지 단톡방 초대인지', btn: '누른 버튼', test: '시험용 초대인지도' };
  const line = policy.split('\n').find((l) => l.includes('Google Play 주소에'));
  const { store } = open(`/c/${one}?test=1`, { pre: { code: one, data: null } });
  for (const key of new URLSearchParams(referrer(store.href)).keys()) assert.ok(said[key] && line?.includes(said[key]), key);
  assert.ok(!/초대 코드[는를] Google에 보내지/.test(policy));
});
