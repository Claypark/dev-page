// 촌촌 짧은 초대 링크 — https://clpak.dev/c/<코드>, 가족 단톡방 링크는 https://clpak.dev/c/g<코드>
// (코드는 16진수라 앞의 g로 갈린다. 단톡방은 초대한 분 이름만 — 가족 이름·관계·가족도는 승인 전 0.)
// GitHub Pages의 초대 페이지(/chonchon/i/)를 받아, 미리보기(초대한 분 이름·관계)를 서버에서 채워 200으로 돌려준다.
// 가족 이름은 수락 전에 내보내지 않는다 — 함수가 자리(role)만 주고, 페이지가 호칭(아버지·어머니 등)으로 그린다.
// 카카오톡·문자 미리보기(og:title)에 "김민수 님이 나를 처남으로 넣었어요"가 뜨게 하려는 것.
// 무효·만료·오류면 일반 초대 문구 그대로(페이지 JS가 코드 형식이 틀리거나 기한이 끝났으면 안내 문구로 바꾼다).

const PAGE = 'https://clpak.dev/chonchon/i/';
const RPC = 'https://zdvyzauugrpjqttsicve.supabase.co/rest/v1/rpc/chonchon_invite_preview';
const GROUP_RPC = 'https://zdvyzauugrpjqttsicve.supabase.co/rest/v1/rpc/chonchon_group_invite_preview';
// 촌촌 앱과 같은 공개 anon 키 — 함수는 유효한 초대의 초대한 분 이름·관계·자리만 돌려준다.
const ANON =
  'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inpkdnl6YXV1Z3JwanF0dHNpY3ZlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ1MTQ5MjAsImV4cCI6MjA5MDA5MDkyMH0.GDLhEvb8Nsf4n0-rrB1dM-EIsdUOWPOXAmY7azko2Zc';

// 한글로 끝나면 받침 따라 '으로'(ㄹ 받침은 '로')/'로', 아니면 null — 페이지의 ro()와 같다.
// null이면 문장은 '가족도에'로 쓰고 관계는 그림의 선 라벨에만 둔다.
function ro(w) {
  const c = w.charCodeAt(w.length - 1) - 0xac00;
  if (c < 0 || c > 11171) return null;
  const j = c % 28;
  return j === 0 || j === 8 ? '로' : '으로';
}

async function preview(code, rpc = RPC) {
  try {
    const r = await fetch(rpc, {
      method: 'POST',
      headers: { apikey: ANON, Authorization: `Bearer ${ANON}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_code: code }),
    });
    const d = r.ok ? await r.json() : null;
    return d && (d.inviter_name || d.status === 'expired') ? d : null;
  } catch {
    return null;
  }
}

const setAttr = (name, value) => ({ element: (e) => e.setAttribute(name, value) });
const setText = (text) => ({ element: (e) => e.setInnerContent(text) }); // 텍스트로 넣어 HTML 이스케이프된다

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const raw = (url.pathname.split('/')[2] || '').trim().toLowerCase();
    const group = /^g[0-9a-f]{6,32}$/.test(raw);
    const code = group ? raw.slice(1) : /^[0-9a-f]{6,32}$/.test(raw) ? raw : '';

    const [page, data] = await Promise.all([
      fetch(PAGE),
      code ? preview(code, group ? GROUP_RPC : RPC) : null,
    ]);
    if (!page.ok) return new Response('잠시 뒤 다시 열어 주세요.', { status: 502 });

    // </script> 탈출 막기
    // 단톡방이면 group: true, code는 g를 뗀 값 — 페이지가 ?g=와 같이 다룬다(chonchon://group/<코드>).
    const pre = JSON.stringify(group ? { code, group: true, data } : { code: raw, data }).replace(/</g, '\\u003c');
    // code는 위 정규식을 통과한 값만 넣는다(요청 경로를 그대로 HTML에 넣지 않는다).
    const ogUrl = code ? `<meta property="og:url" content="https://clpak.dev/c/${group ? 'g' : ''}${code}">` : '';
    let rw = new HTMLRewriter().on('head', {
      element: (e) => e.append(`<script>window.CC_PRE=${pre};</script>${ogUrl}`, { html: true }),
    });

    const named = data && data.inviter_name;
    if (named && group) {
      const title = `${data.inviter_name} 님이 가족 단톡방에 촌촌 가족도를 열었어요`;
      rw = rw
        .on('title', setText(`${title} - 촌촌`))
        .on('meta[property="og:title"]', setAttr('content', title))
        .on('meta[property="og:description"]', setAttr('content', '눌러서 어떤 사이인지 고르면, 확인한 뒤 가족도가 이어져요.'))
        .on('#inviter-name', setText(data.inviter_name))
        .on('#nim', setText(' 님'))
        .on('#tree-inviter', setText(data.inviter_name));
    }
    if (group) {
      // 단톡방 문구는 고정 HTML만(이름은 위에서 텍스트로) — 페이지 JS와 같은 문장.
      rw = rw
        .on('#h-rest', { element: (e) => e.setInnerContent('이 가족 단톡방에<br><mark>촌촌 가족도</mark>를 열었어요', { html: true }) })
        .on('#what', { element: (e) => e.setInnerContent('<b>촌촌</b>은 가족이 함께 그리는 가족도예요.<br>앱에서 <b>어떤 사이인지</b> 고르면, 초대한 분이 확인한 뒤 가족도가 이어져요.', { html: true }) });
    } else if (named) {
      const name = data.inviter_name;
      const rel = data.relation_label || '';
      const p = rel ? ro(rel) : null;
      const place = p ? rel + p : '가족도에';
      const title = `${name} 님이 나를 ${place} 넣었어요`;
      rw = rw
        .on('title', setText(`${title} - 촌촌`))
        .on('meta[property="og:title"]', setAttr('content', title))
        .on('meta[property="og:description"]', setAttr('content', '눌러서 가족도를 이어 보세요.'))
        .on('#inviter-name', setText(name))
        .on('#nim', setText(' 님'))
        .on('#tree-inviter', setText(name));
      rw = rw.on('#inviter-rel', setText(place));
      if (rel) rw = rw.on('#rel', { element: (e) => { e.setInnerContent(rel); e.removeAttribute('hidden'); } });
    }

    return new Response(rw.transform(page).body, {
      status: 200,
      headers: {
        'content-type': 'text/html; charset=utf-8',
        // 초대 상태가 바뀌므로 캐시하지 않는다
        'cache-control': 'no-store',
        'x-robots-tag': 'noindex',
      },
    });
  },
};
