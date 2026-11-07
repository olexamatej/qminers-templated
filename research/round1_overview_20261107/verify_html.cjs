// Offline consumer check; requires the devbox's existing Playwright package.
const { chromium } = require(process.env.OVERVIEW_PLAYWRIGHT);
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const root=__dirname,expected=JSON.parse(fs.readFileSync(path.join(root,'results-v2/summary.json'),'utf8'));
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const results=[];
 try{
  for(const [width,theme] of [[360,'light'],[360,'dark'],[728,'light'],[1200,'dark']]){
   const page=await browser.newPage({viewport:{width,height:1000},colorScheme:theme});
   const errors=[],external=[];
   page.on('pageerror',e=>errors.push(e.message));
   await page.route(/^https?:/,route=>{external.push(route.request().url());return route.abort();});
   await page.goto(pathToFileURL(path.join(root,'overview.html')).href);
   assert.deepEqual(await page.locator('#results').evaluate(e=>JSON.parse(e.textContent)),expected);
   assert.equal(await page.locator('#blocks tbody tr').count(),3);
   for(const block of ['0','1','2','3']){
    await page.locator(`[data-block="${block}"]`).click();
    assert.equal(await page.locator(`[data-block="${block}"]`).getAttribute('aria-pressed'),'true');
    for(const metric of ['mid','spread','depth5']){
     await page.locator('#metric').selectOption(metric);
     const points=await page.locator('#marketChart polyline').getAttribute('points');
     assert.ok(points.split(' ').length>=239);
     assert.ok(!/NaN|Infinity/.test(points));
    }
   }
   for(const h of ['0.1','1','5']){
    await page.locator('#horizon').selectOption(h);
    const rows=expected.signals.filter(r=>r.horizon_seconds===+h);
    const actual=await page.locator('#signals tbody tr td:nth-child(2)').allTextContents();
    assert.deepEqual(actual,rows.map(r=>'+'+r.signed_move_ticks.toLocaleString('cs-CZ',{minimumFractionDigits:3,maximumFractionDigits:3})));
    assert.equal(await page.locator('#signalChart rect').count(),6);
   }
   await page.locator('details').first().locator('summary').click();
   assert.equal(await page.locator('#micro tbody tr').count(),10);
   await page.locator('details').last().locator('summary').click();
   const dimensions=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,
    cards:[...document.querySelectorAll('.card .value')].map(e=>({width:e.clientWidth,scroll:e.scrollWidth})),
    chart:document.getElementById('marketChart').getBoundingClientRect().height}));
   assert.ok(dimensions.scroll<=dimensions.width+1,JSON.stringify(dimensions));
   assert.ok(dimensions.cards.every(c=>c.scroll<=c.width+1),JSON.stringify(dimensions.cards));
   assert.equal(dimensions.chart,250);
   assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
   results.push({width,theme,errors,external,dimensions,market_selections:12,horizons:3,embedded_results:'identical'});
   await page.close();
  }
 }finally{await browser.close();}
 console.log(JSON.stringify({status:'pass',results},null,2));
})().catch(e=>{console.error(e);process.exit(1);});
