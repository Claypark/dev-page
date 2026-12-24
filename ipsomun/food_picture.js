// 사진이 없는 글에 쓸 그림을 고른다. 앱의 lib/utils/food_picture.dart와 같은 규칙이라 한쪽을 고치면 다른 쪽도 고친다.
// 확인: node go/test_ipsomun_food_picture.mjs
const PLACES = ['bar_kitchen', 'hot_front', 'hot_alley'];
const FLOUR = ['news_flour', ...PLACES];

const BY_CATEGORY = {
  'trending': PLACES,
  'new_menu': ['new_cloche', 'bar_kitchen', 'hot_front'],
  'cvs_new': PLACES,
  'seasonal': ['news_market', 'news_crates'],
  'retro': ['retro_noodle', 'retro_tearoom', 'retro_bakery', 'retro_lunchbox'],
  'hotplace': PLACES,
  'recipe': ['cook_board', 'cook_bowl'],
  'food_news': ['news_paper', 'news_market', 'news_crates', 'news_flour'],
};

const BY_NAME_CATEGORIES = ['trending', 'new_menu', 'cvs_new', 'seasonal', 'hotplace', 'recipe'];
const BY_NAME = [
  ['다이어리|파우치|리유저블|키친아트|사탕|소스( |$)|스프( |$)|팝콘|초콜릿$|젤리$|인절미맛', []],
  ['초코칩', ['cookies']],
  ['콘칲|감자칩|포테토칩|꼬북칩|크루아상칩|(?<!구움|호두)과자(?!점|조합)', ['cvs_bag']],
  ['너구리|컵라면', ['cvs_window']],
  ['도시락', ['retro_lunchbox']],
  ['삼각김밥|주먹밥|오니기리', ['cvs_shelf', 'cvs_window']],
  ['아이스크림|젤라또|젤라토|소프트콘', ['ice_cream']],
  ['맛탕', ['season_sweetpotato']],
  ['(귤|황금향|한라봉)(?!.*버거)', ['season_tangerine']],
  ['떡볶이|라볶이', ['tteokbokki']],
  ['김밥|마키', ['gimbap']],
  ['만두|딤섬', ['dimsum']],
  ['비빔밥', ['rice_bowl']],
  ['덮밥|볶음밥|솥밥|리조또|(?<!베이)커리|카레|텐동|규동', []],
  ['초밥|스시|(?<!오)니기리', ['sushi']],
  ['카츠산도', ['sandwich']],
  ['돈까스|돈가스|돈카츠|카츠', ['cutlet']],
  ['버거(?!킹)|와퍼|해피밀', ['burger']],
  ['떡갈비|닭갈비|스테이크|타코|엔칠라다', []],
  ['(?<!먼)치킨(?!.*(샌드위치|브리또))|통닭|핫윙|KFC|닭강정|파떡치', ['chicken']],
  ['라멘|돈코츠|츠케멘', ['ramen']],
  ['파스타|스파게티|투움바|뇨끼', ['pasta']],
  ['마라탕|훠궈|홍탕|샤브|나베|전골', ['hotpot']],
  ['비빔면|비빔국수|쫄면|마라비빔|막국수', ['noodle_red']],
  ['냉면|(?<!야끼)소바', ['noodle_brass']],
  ['라면', ['retro_noodle']],
  ['국수|수제비|칼제비|우동|도삭면|짬뽕|짜장|자장면|짜파|분짜|야끼|대게|꽃게|킹크랩|크래버', []],
  ['설기', ['rice_cake']],
  ['크림빵|소보로', ['retro_bakery']],
  ['프렌치토스트|파리파리샌드|후르츠 ?산도', []],
  ['크라운산도', ['cookies']],
  ['브런치', ['new_tray']],
  ['샌드위치|샌드|토스트|(?<!오모테)산도|잠봉', ['sandwich']],
  // 겨울 간식과 반죽 음식. 빵, 떡, 케이크 줄보다 먼저 거른다.
  ['붕어빵|잉어빵|호빵|국화빵|팥빵|계란빵|고구마빵|호떡|호두과자|도넛|도너츠|먼치킨|베이글|와플|크로플|스콘|피자|크레페|(?<!스)파이|에그타르트|슈톨렌', FLOUR],
  ['어묵|오뎅', ['fishcake']],
  ['차우더', []],
  ['조개|꼬막|홍합|바지락|해물찜', ['clams']],
  ['[생숨]굴|바위굴|체굴|석화|굴찜|굴 ?구이|(^| )굴( |$)', ['oyster']],
  ['갈치조림|장어|과메기|조림|(?<!산)물회|육회(?!바른)|곱창|막창', []],
  ['갈치|고등어|생선구이', ['grilled_fish']],
  ['방어|광어|참돔|연어|횟집|모둠회|모듬회|수산물회|회포장|숙성회|사시미|참치|(^| )회( |$)|어회( |$)', ['sashimi']],
  ['수육|보쌈|족발', ['pork_boiled']],
  ['곰탕|삼계탕|갈비탕|맑은탕|설렁탕|굴국밥|백숙|계란찜|코다리찜|아구찜|아귀찜|갈비찜', []],
  ['(김|미역|된장|콩나물)국|된장찌개', ['cook_pot']],
  ['찌개|짜글이|국밥|해장국|순두부|(?<![사설])탕( |$)|육개장|육칼', ['stew']],
  ['갈비|삼겹|오겹|한우|고깃집|고기|돼지|바베큐|바비큐', ['bbq']],
  ['성심당.*시루', ['cake_slice']],
  ['성심당.*롤$', ['roll_cake']],
  ['티라미수', ['tiramisu']],
  ['딸기.*(라떼|라테|주스|빙수|설빙)|설빙.*딸기', ['season_strawberry']],
  ['아인슈페너', ['latte']],
  ['스무디|쉐이크|파르페|프라페|밀크티|버블티|맥주|막걸리|와인|뱅쇼|캐모마일|브라우니|마카롱', []],
  ['롤케이크|롤케익|머랭롤|부쉬', ['roll_cake']],
  ['타르트', ['tart']],
  ['케이크|케익|케잌', ['cake_slice', 'new_cake_dome']],
  ['크루아상|크롸상|크로와상|소금빵|페이스트리|뺑', ['croissant']],
  ['쿠키|마들렌|휘낭시에|사브레', ['cookies']],
  ['바게트|식빵|식전빵|치아바타', ['bread']],
  ['빵|베이커리|성심당', ['bread', 'retro_bakery']],
  ['떡|모찌|찹쌀|인절미|경단|다이후쿠', ['rice_cake']],
  ['에이드|주스|하이볼|칵테일|아이스티', ['cold_drink']],
  ['딸기|스트로베리', ['season_strawberry']],
  ['고구마|(^| )밤( |$)|군밤', ['season_sweetpotato']],
  ['푸딩', ['cvs_bag']],
  ['우유$', ['cvs_fridge']],
  ['빙수|크림브륄레|말차|녹차', []],
  ['디저트', ['dessert_table', 'new_cake_dome']],
  ['라떼|라테|모카|카푸치노|아메리카노|에스프레소|콜드 ?브루|카노( |$)', ['latte']],
  ['커피|카페|찻집', ['latte', 'retro_tearoom']],
  ['배추|(^| )무( |$)|시금치|대파|김장|봄동', ['season_radish']],
  ['계란|달걀|오믈렛', ['cook_pan']],
  ['샐러드', ['new_board']],
  ['분식|포장마차', ['street_stall']],
  ['뷔페|한정식|밥상|반상|한상|세끼', ['table_shared', 'table_two']],
];

const COFFEE_SHOPS = /(메가(MGC)?|백억|매머드|컴포즈|이디야|하삼동)커피/g;

// iOS 16.3 이하는 (?<!…)를 몰라 오류를 낸다. 그 줄만 건너뛰어 화면은 열리게 한다.
function matches(pattern, food) {
  try { return new RegExp(pattern).test(food); } catch (e) { return false; }
}

function foodPicture(category, foodName) {
  const name = foodName || '';
  let pool = BY_CATEGORY[category] || PLACES;
  if (BY_NAME_CATEGORIES.includes(category)) {
    const food = name.replace(COFFEE_SHOPS, '').trim();
    const hit = BY_NAME.find(([pattern]) => matches(pattern, food));
    if (hit && hit[1].length) pool = hit[1];
  }
  let seed = 0;
  for (let i = 0; i < name.length; i++) seed = (seed * 31 + name.charCodeAt(i)) & 0x3fffffff;
  return `food_art/${pool[seed % pool.length]}.webp`;
}
