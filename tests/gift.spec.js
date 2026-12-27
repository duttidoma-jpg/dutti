const {test, expect} = require('@playwright/test');

test.beforeEach(async ({page}) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.errorsSeen = errors;
  // Не зависим от доступности внешних шрифтов.
  await page.route('https://fonts.googleapis.com/**', route =>
    route.fulfill({contentType:'text/css', body:''}));
});
test.afterEach(async ({page}) => {
  expect(page.errorsSeen).toEqual([]);
});

async function checkWidth(page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
}
const state = (page, value, timeout=6000) =>
  expect(page.locator('#hero')).toHaveAttribute('data-state', value, {timeout});

test('each winter day and the final star unlock at local midnight', async ({page}) => {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.clock.setFixedTime(new Date('2026-12-25T12:00:00Z'));
  await page.goto('/dutti/');
  await expect(page.locator('#months [data-i]')).toHaveCount(65);
  const titles = await page.evaluate(() => [...GIFT.windows.map(w => w.q), GIFT.finale.title]);
  expect(titles.length).toBe(65);
  for (let offset=0; offset<=64; offset++) {
    const id = offset===64 ? -1 : offset;
    const target = page.locator(`[data-i="${id}"]`);
    const midnight = await page.evaluate(n => +new Date(2026,11,26+n), offset);
    for (const before of [true,false]) {
      await page.clock.setFixedTime(midnight - Number(before));
      await page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
      if(!before)await expect(target).toHaveAttribute('aria-current','date');
      await expect(target.locator('.glow')).toHaveCount(before ? 0 : 1);
      await target.dispatchEvent('click');
      await expect(page.locator('#dlg')).toBeVisible();
      const locked = id===-1 ? 'Звезда пока не горит' : 'Ещё не горит';
      await expect(page.locator('#dt')).toHaveText(before ? locked : titles[offset]);
      await page.locator('#x').dispatchEvent('click');
    }
  }
  await checkWidth(page);
});

for (const path of ['/', '/dutti/']) {
  test('answers survive reload and previews are separate at '+path, async ({page}) => {
    await page.emulateMedia({reducedMotion:'reduce'});
    await page.clock.setFixedTime(new Date('2027-01-02T12:00:00Z'));
    await page.goto(path);
    const first = page.locator('[data-i="0"]');
    await first.tap();
    await page.locator('#answer').fill('Мой ответ');
    await page.getByText('Готово',{exact:true}).tap();
    await checkWidth(page);
    await page.reload();
    await first.tap();
    await expect(page.locator('.ans').first()).toHaveText('Мой ответ');
    await page.goto(path+'?date=2027-01-01');
    await first.tap();
    await expect(page.locator('#answer')).toBeEmpty();
    await page.locator('#box button').first().tap();
    const saved = await page.evaluate(() => ['domik','domik-preview'].map(k => JSON.parse(localStorage[k]).ans[0]));
    expect(saved[0]).toBe('Мой ответ');
    expect(saved[1]).toBeTruthy();
    expect(saved[1]).not.toBe(saved[0]);
  });
}

test('flight, fireplace, tree, signature, exit and second flight', async ({page}) => {
  await page.goto('/dutti/');
  await checkWidth(page);
  await page.locator('#next').tap();
  await state(page,'fly');
  await state(page,'in',18000);
  expect(await page.locator('#fly').evaluate(v=>v.ended)).toBe(true);
  await expect.poll(()=>page.locator('#dim').evaluate(v=>v.currentTime)).toBeGreaterThan(0);
  await expect(page.locator('#dim')).toHaveCSS('opacity','1');
  const speech = await page.evaluate(() => {GIFT.from='Тест';return GIFT.mood.text});
  for (let i=0;i<speech.length;i++) {
    await page.locator('#next').tap();
    await expect(page.locator('#line')).toHaveText(speech[i]+(i===speech.length-1?' Тест':''));
  }
  await expect(page.locator('#lit')).toHaveCSS('opacity','1');
  await expect.poll(()=>page.locator('#lit').evaluate(v=>v.currentTime)).toBeGreaterThan(0);
  await checkWidth(page);
  await expect(page.locator('#present')).toBeVisible();
  await page.locator('#leave').tap();
  await state(page,'out');
  await expect(page.locator('#present')).toBeHidden();
  expect(await page.locator('video').evaluateAll(vs=>vs.every(v=>v.paused))).toBe(true);
  await page.locator('#tap').tap();
  await state(page,'fly');
  expect(await page.locator('#fly').evaluate(v=>v.currentTime)).toBeLessThan(3);
  await state(page,'in',18000);
});

test('blocked playback does not prevent reading the greeting', async ({page}) => {
  await page.addInitScript(()=>{
    HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException('Denied','NotAllowedError'));
  });
  await page.goto('/');
  await page.locator('#next').tap();
  await state(page,'in');
  const speech = await page.evaluate(()=>GIFT.mood.text);
  for (const line of speech) {
    await page.locator('#next').tap();
    expect(await page.locator('#line').textContent()).toBe(line);
  }
  await page.locator('#leave').tap();
  await page.locator('#tap').tap();
  await state(page,'in');
});

test('slow flight offers a skip and also times out automatically', async ({page}) => {
  await page.route('**/media/fly.mp4', () => {});
  await page.goto('/',{waitUntil:'domcontentloaded'});
  await page.locator('#next').tap();
  await state(page,'loading');
  await expect(page.locator('#next')).toContainText('Войти без пролёта');
  await checkWidth(page);
  await page.locator('#next').tap();
  await state(page,'in');
  await page.locator('#leave').tap();
  await page.locator('#tap').tap();
  await state(page,'loading');
  await state(page,'in',7500);
});

test('reduced motion and rapid music toggles', async ({page}) => {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto('/');
  const music=page.locator('#music');
  await music.tap();
  await expect(music).toHaveAttribute('aria-pressed','true');
  await music.tap();
  await music.tap();
  await page.locator('#next').tap();
  await state(page,'in');
  await page.locator('#leave').tap();
  await expect(music).toHaveAttribute('aria-pressed','false');
});

test('unavailable fonts and repeated stalls cannot block the greeting', async ({page}) => {
  await page.route('https://fonts.googleapis.com/**', () => {});
  await page.addInitScript(() => {
    HTMLMediaElement.prototype.play = function() {
      if (this.id==='fly') {
        this.dispatchEvent(new Event('playing'));
        const interval = setInterval(()=>{
          if (!this.onwaiting) return clearInterval(interval);
          this.dispatchEvent(new Event('waiting'));
          this.dispatchEvent(new Event('playing'));
        },1000);
      }
      return Promise.resolve();
    };
  });
  await page.goto('/', {waitUntil:'domcontentloaded', timeout:7000});
  await page.locator('#next').tap();
  await state(page,'fly');
  await state(page,'in',18000);
});

async function openGift(page) {
  const gift=page.locator('#present');
  await expect(page.locator('.present')).toHaveCount(1);
  await expect(page.locator('#sky .present')).toHaveCount(0);
  await expect(gift).toBeHidden();
  await page.locator('#next').tap();
  await state(page,'in');
  const speech=await page.evaluate(()=>GIFT.mood.text);
  for (const line of speech) {
    await expect(gift).toBeHidden();
    await page.locator('#next').tap();
    await expect(page.locator('#line')).toContainText(line);
  }
  await expect(page.locator('#next')).toBeHidden();
  await gift.tap();
}

test('all invitations are available before January and export as PNG', async ({page}) => {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto('/dutti/?date=2026-12-26');
  await expect(page.locator('#months .glow')).toHaveCount(1);
  await openGift(page);
  for (const id of ['rink','walk','cinema']) {
    await page.locator('#box .main').tap();
    const file=page.locator('a[download]');
    await expect(file).toHaveAttribute('download','winter-'+id+'.png');
    await expect(file).toHaveAttribute('href',/^data:image\/png;base64,/);
    const dimensions=await file.evaluate(async a=>{
      const image=new Image();
      image.src=a.href;
      await image.decode();
      return [image.width,image.height];
    });
    expect(dimensions).toEqual([1280,1376]);
    await checkWidth(page);
    await page.locator('.change').tap();
    await page.getByLabel('Следующий вариант').tap();
  }
  await expect(page.locator('.ticket')).toHaveAttribute('alt',/Каток и какао/);
  await page.locator('#x').tap();
  await page.reload();
  await openGift(page);
  await expect(page.locator('.ticket')).toHaveAttribute('alt',/Поход в кино/);
  await page.locator('#x').tap();
  await page.locator('[data-i="1"]').tap();
  await expect(page.locator('#dt')).toHaveText('Ещё не горит');
  await expect(page.locator('#dlg')).not.toHaveClass(/gifting/);
});

test('gift selection keeps existing answers and never sends on its own', async ({page}) => {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto('/');
  await page.evaluate(()=>{
    localStorage.setItem('domik', JSON.stringify({open:{0:1},ans:{0:'Мой ответ'}}));
  });
  await page.addInitScript(()=>{
    window.shared=[];
    Object.defineProperty(navigator,'share',{value:async data=>window.shared.push(data.text)});
  });
  await page.reload();
  await openGift(page);
  await page.getByRole('button',{name:'Хочу на каток'}).tap();
  expect(await page.evaluate(()=>JSON.parse(localStorage.domik))).toMatchObject({
    open:{0:1},ans:{0:'Мой ответ'},evening:'rink'
  });
  expect(await page.evaluate(()=>window.shared)).toEqual([]);
  await expect(page.getByText('Отправить в Telegram',{exact:true})).toHaveAttribute('href',
    'https://t.me/duttidoma?text='+encodeURIComponent('Выбираю каток и какао! Когда пойдём?'));
  // Без ника остаётся обычная кнопка «Поделиться».
  await page.evaluate(()=>{GIFT.telegram='';myEvening(GIFT.evenings[0])});
  await page.getByText('Поделиться выбором',{exact:true}).tap();
  expect(await page.evaluate(()=>window.shared)).toEqual(['Выбираю каток и какао! Когда пойдём?']);
});

test('day shortcut, missed lights, riddles and end of winter',async({page})=>{
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto('/dutti/?date=2027-02-16#year');
  await expect(page.locator('#months h3')).toHaveText(['декабрь','январь','февраль']);
  await expect(page.locator('#months .glow')).toHaveCount(53);
  await expect(page.locator('#today')).toContainText('16 февраля');
  await page.locator('#today').tap();
  await page.getByText('Узнать ответ').tap();
  await expect(page.locator('.ans')).toContainText('Сосулька');
  await page.locator('#x').tap();
  await expect(page.locator('#status')).toContainText('завтра');
  await page.locator('[data-i="0"]').tap();
  await expect(page.locator('#answer')).toBeVisible();
  await page.goto('/?date=2027-02-28#year');
  await expect(page.locator('#today')).toContainText('звезду');
  await page.locator('#today').tap();
  await expect(page.locator('#dt')).toContainText('прощание с зимой');
  await page.goto('/?date=2027-03-01#year');
  await expect(page.locator('#today')).toBeHidden();
  await expect(page.locator('#months .glow')).toHaveCount(65);
  await checkWidth(page);
});

test('open garland updates at midnight without a reload',async({page})=>{
  const before=await page.evaluate(()=>+new Date(2026,11,31,23,59,58));
  await page.clock.install({time:before-60000});
  await page.clock.pauseAt(before);
  await page.goto('/?winter#year');
  await expect(page.locator('#today')).toContainText('31 декабря');
  await page.clock.fastForward(3000);
  await expect(page.locator('#today')).toContainText('1 января');
  await expect(page.locator('#months .glow')).toHaveCount(7);
  await expect(page.locator('#hi')).toContainText('С Новым годом');
});
