// 초대 페이지가 스토어 주소에 초대 코드를 싣는지 — node --test workers/chonchon-invite/invite-page.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const html = readFileSync(new URL('../../chonchon/i/index.html', import.meta.url), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ANDROID = 'Mozilla/5.0 (Linux; Android 15) Chrome/143.0 Mobile Safari/537.36';
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Safari/604.1';

function open(link, { pre, ua = ANDROID, fetch = () => new Promise(() => {}) } = {}) {
  const els = {};
  const el = (id) =>
    (els[id] ??= {
      style: {},
      setAttribute() {},
      addEventListener(_, f) { this.click = () => f({ stopPropagation() {}, preventDefault() {} }); },
    });
  const window = { CC_PRE: pre };
  const { pathname, search } = new URL(link, 'https://clpak.dev');
  vm.runInNewContext(script, {
    window,
    location: { pathname, search },
    navigator: { userAgent: ua },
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
  assert.equal(els.page.className, 'off');
  assert.equal(els.store, undefined);
});

test('아이폰은 그대로다', () => {
  const els = open(`/c/${one}`, { pre: { code: one, data: null }, ua: IPHONE });
  assert.equal(els.store.style.display, 'none');
  assert.equal(els.open.href, `chonchon://invite/${one}`);
});

test('기한이 끝난 초대 — 설치 버튼 대신 안내, 따로 센다', async () => {
  const data = { status: 'expired' };
  const viaWorker = open(`/c/${one}`, { pre: { code: one, data } });
  const viaFetch = open(`/chonchon/i/?g=${grp}`, { fetch: async () => ({ ok: true, json: async () => data }) });
  await new Promise(setImmediate);
  for (const [els, kind] of [[viaWorker, 'one'], [viaFetch, 'group']]) {
    assert.equal(els.page.className, 'off expired');
    assert.match(els.title.innerHTML, /초대 기간이 지났어요/);
    assert.deepEqual(els.counted(), [['invite_page_open', { kind, kakao: 0, expired: 1 }]]);
  }
});

test('미리보기를 못 받으면 기한 안내 없이 그대로 열린다', async () => {
  const els = open(`/chonchon/i/?c=${one}`, { fetch: async () => { throw new Error('offline'); } });
  await new Promise(setImmediate);
  assert.equal(els.page, undefined);
  assert.deepEqual(els.counted(), [['invite_page_open', { kind: 'one', kakao: 0 }]]);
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
    ['invite_page_open', from],
    ['invite_install_tap', { ...from, btn: 'install' }],
    ['invite_install_tap', { ...from, btn: 'open' }],
  ]);
  assert.ok(!els.sent().includes(one) && !els.sent().includes('김민수'));
});

test('앱의 색·크기 값만 쓴다 — 새 숫자·그라데이션·캡슐·넓은 자간·회색 설명 줄이 없다', () => {
  const css = html.match(/<style>([\s\S]*?)<\/style>/)[1].replace(/\/\*[\s\S]*?\*\//g, '');
  const only = (re, ok) => { for (const [, v] of css.matchAll(re)) for (const n of v.match(/[\d.]+(?=px)/g) ?? []) assert.ok(ok.includes(+n), v); };
  only(/font-size:([^;]+)/g, [13, 14, 15, 16, 17, 18, 22, 27, 34]);
  only(/(?:padding|margin|gap)[a-z-]*:([^;]+)/g, [2, 4, 8, 12, 16, 20, 24, 32, 40, 48]);
  only(/border-radius:([^;]+)/g, [4, 8, 14, 18, 20]);
  const app = ['#2B2B2B', '#FFFFFF', '#F4F9FC', '#E8F2F8', '#8DB6CF', '#2E6F95', '#22587A', '#E2B13C'];
  for (const [c] of css.matchAll(/#[0-9a-f]{3,8}\b/gi)) assert.ok(app.includes(c), c);
  assert.doesNotMatch(css, /gradient|999px|letter-spacing|border:/);
  assert.doesNotMatch(html, /class="(what|again)"/);
});
