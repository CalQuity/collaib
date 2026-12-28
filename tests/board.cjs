// Run with Node 20+ and Playwright available. Launches an isolated temporary session.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const child = require('node:child_process');
const path = require('node:path');
const {createInterface} = require('node:readline');
const {once} = require('node:events');
const os = require('node:os');
const {promisify} = require('node:util');
const cli = path.resolve(__dirname,'../collaib/scripts/collaib.py');
const example = id=>path.resolve(__dirname,'../examples/boards/'+id+'.json');
const run = (...args)=>JSON.parse(child.execFileSync('python3',[cli,...args],{encoding:'utf8'}));

async function test(){
  const testDir=fs.mkdtempSync(path.join(os.tmpdir(),'collaib-ui-test-'));
  const session=path.join(testDir,'session');
  let server,browser;
  try{
    server=child.spawn('python3',[cli,'serve','--session',session,example('homepage'),example('exports')],{stdio:['ignore','pipe','inherit']});
    const rl=createInterface({input:server.stdout});
    const [line]=await once(rl,'line',{signal:AbortSignal.timeout(4000)});
    const {url}=JSON.parse(line);
    const badPost=await fetch(url+'feedback',{method:'POST',headers:{'Content-Type':'application/json',Origin:'https://invalid.example'},body:'{}'});
    assert.equal(badPost.status,403);
    assert.equal((await fetch(new URL('/boards',url))).status,404);
    browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||undefined});
    const page=await browser.newPage({viewport:{width:1350,height:910}});
    const errors=[];
    page.setDefaultTimeout(5500);
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text())});
    const button=name=>page.getByRole('button',{name,exact:true});
    const click=name=>button(name).click();
    const dialog=page.getByRole('dialog');
    const modalButton=name=>dialog.getByRole('button',{name,exact:true});
    const capture=async label=>{if(process.env.SCREEN_DIR)await page.screenshot({path:path.join(process.env.SCREEN_DIR,label+'.png')})};
    await page.goto(url);
    await click('Enlarge Editorial');await modalButton('Close preview').click();
    await click('Use all of Editorial');
    await click('Artwork from Playful');await click('Action from Technical');
    await click('Comment on Playful · Artwork');
    await dialog.locator('textarea').fill('Cooler colours please');await click('Save note');
    await page.reload();await click('Review choices');
    const iframe=dialog.frameLocator('iframe');
    assert.match(await iframe.locator('h1').innerText(),/AI builds/);
    assert.match(await iframe.locator('strong').innerText(),/Try in Codex/);
    assert.equal(await iframe.locator('radialGradient').count(),3);
    await dialog.locator('textarea').fill('Keep A’s headline');
    await capture('mix');
    const reader=promisify(child.execFile)('python3',[cli,'read',session,'--board','homepage','--wait','6']);
    await click('Another round');
    await modalButton('Done').waitFor();
    const reply=JSON.parse((await reader).stdout);
    assert.deepEqual(reply.selections.map(s=>s.option),['Editorial','Playful','Technical']);
    assert.equal(reply.comments[0].text,'Cooler colours please');
    assert.equal(reply.note,'Keep A’s headline');assert.equal(reply.action,'iterate');
    console.log('Feedback from waiting CLI:',JSON.stringify(reply));
    await click('Done');
    const follow=JSON.parse(fs.readFileSync(example('homepage')));
    follow.title='Which artwork fits the selected headline?';
    for (const item of follow.options){
      item.slots[0]=follow.options[0].slots[0];item.values[0]=follow.options[0].values[0];
      item.slots[2]=follow.options[1].slots[2];item.values[2]=follow.options[1].values[2];
    }
    const revised=path.join(testDir,'round2.json');
    fs.writeFileSync(revised,JSON.stringify(follow));
    assert.equal(run('next',session,revised,'--after','1').published,2);
    await page.getByRole('heading',{name:follow.title}).waitFor();
    await page.getByRole('combobox').selectOption('1');await click('View response');
    assert.match(await dialog.innerText(),/Cooler colours/);await click('Done');await click('Latest round');
    await click('Use all of Technical');await click('Review choices');
    await click('Confirm direction');await modalButton('Done').click();
    const final=run('read',session,'--board','homepage');
    assert.equal(final.action,'choose');assert.deepEqual(final.prior,[reply]);
    await page.setViewportSize({width:390,height:844});
    await click('Backend');await click('Inspect Stop on idle');
    await click('Progress from Stop on idle');await click('Review choices');
    assert.equal(await button('Confirm direction').isDisabled(),true);
    await modalButton('Close').click();
    await click('Inspect Continue');await click('Use all of Continue');
    await click('Review choices');await click('Confirm direction');await modalButton('Done').click();
    assert.equal(run('read',session,'--board','exports').base,'Continue');
    for(const w of [320,390,610,750,1024,1440]){
      await page.setViewportSize({width:w,height:820});
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),w);
    }
    assert.deepEqual(errors,[]);
    console.log('PASS: two decisions, mixed rendering, review, CLI feedback, next round, history, mobile, origins, layouts');
  }finally{
    server?.kill();await browser?.close();
    fs.rmSync(testDir,{recursive:true,force:true});
  }
}
test().catch(e=>{console.error(e);process.exitCode=1});

