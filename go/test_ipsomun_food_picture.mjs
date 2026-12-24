// 사진 없는 글의 공유 페이지 그림이 앱과 같은지 본다: node go/test_ipsomun_food_picture.mjs
import assert from 'node:assert';
import { existsSync, readFileSync } from 'node:fs';

const dir = new URL('../ipsomun/', import.meta.url);
const { foodPicture, all } = new Function(
  readFileSync(new URL('food_picture.js', dir), 'utf8') +
  '; return { foodPicture, all: [...Object.values(BY_CATEGORY), ...BY_NAME.map((e) => e[1])].flat() };')();

for (const n of all) assert(existsSync(new URL(`food_art/${n}.webp`, dir)), n);

// 기대값은 앱의 foodPictureAsset이 고른 것
for (const [category, name, want] of [
  ['trending', '부여 쌀밥애찌개담다', 'stew'],
  ['new_menu', '스타벅스 모찌 쏙바스크 치즈케이크', 'cake_slice'],
  ['trending', '울산 달동 월평소풍', 'hot_alley'],
  ['cvs_new', '카페라떼 파르페 아이스크림', 'ice_cream'],
  ['recipe', '무설탕 라떼 만들기', 'latte'],
]) assert.equal(foodPicture(category, name), `food_art/${want}.webp`, name);
assert(foodPicture('처음 보는 갈래', null).startsWith('food_art/'));

// (?<!…)를 모르는 옛 아이폰에서도 오류 없이 그림이 나온다
const oldPicture = new Function('RegExp', readFileSync(new URL('food_picture.js', dir), 'utf8') + '; return foodPicture;')(
  function (pattern) { if (pattern.includes('(?<')) throw new SyntaxError('invalid group specifier name'); return new RegExp(pattern); });
assert(oldPicture('trending', '부여 쌀밥애찌개담다').startsWith('food_art/'));
assert.equal(oldPicture('new_menu', '초코 케이크'), foodPicture('new_menu', '초코 케이크'));

// 페이지가 사진 없는 글에 이 그림을 쓴다
assert.match(readFileSync(new URL('share.html', dir), 'utf8'), /item\.image_url \|\| foodPicture\(/);
console.log('통과');
