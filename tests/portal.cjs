// Run with Node 20+ and Playwright. No AWS access, real keys, or external requests.
const {chromium} = require('playwright');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {once} = require('node:events');
const {setTimeout: pause} = require('node:timers/promises');

const root=path.join(__dirname,'..','frontend');
const files={'/':['index.html','text/html'],'/app.js':['app.js','text/javascript'],'/style.css':['style.css','text/css']};
const site=http.createServer((req,res)=>{
  const file=files[req.url];
  if (!file) return res.writeHead(404).end();
  res.setHeader('Content-Security-Policy',"connect-src http://127.0.0.1:*; style-src 'self'");
  res.setHeader('Content-Type',file[1]+'; charset=utf-8');
  res.end(fs.readFileSync(path.join(root,file[0])));
});
const fixtures=[], errors=[], methods=new Set();
let maxActive=0, active=0, submissions=0, checks=0, limited=false, unavailable=false;
const sample='Phiên âm tiếng Việt. [abc] <script>bad()</script>';
const subs='1\n00:00:00,000 --> 00:00:02,000\nXin chào!\n\n';
const mock=http.createServer(async(req,res)=>{
  const base='https://storage.invalid/';
  const send=data=>res.end(JSON.stringify(data));
  res.setHeader('Access-Control-Allow-Origin','*');
  res.setHeader('Access-Control-Allow-Headers','Content-Type,X-Api-Key');
  res.setHeader('Access-Control-Allow-Methods','GET,POST,PUT,OPTIONS');
  if (req.method==='OPTIONS') {
    methods.add(req.headers['access-control-request-method']);
    return res.writeHead(204).end();
  }
  active++;
  maxActive=Math.max(maxActive,active);
  try {
    const chunks=[];
    for await (const chunk of req) chunks.push(chunk);
    await pause(50);
    const bytes=Buffer.concat(chunks);
    if (req.url.startsWith('/s3/')) {
      assert.equal(req.headers['x-api-key'],undefined);
      if (req.method==='PUT') {
        const row=fixtures[Number(req.url.split('/').pop())];
        assert.equal(req.headers['content-type'],row.contentType);
        assert.equal(bytes.length,row.fileSize);
        if (!unavailable) { unavailable=true;return res.writeHead(503).end(); }
        row.saved=true;
        return res.end();
      }
      return res.end(req.url.endsWith('txt')?sample:subs);
    }
    assert.equal(req.headers['x-api-key'],'test-only');
    const body=bytes.length ? JSON.parse(bytes) : {};
    if (req.url==='/jobs/presign') {
      if (!limited) { limited=true;return res.writeHead(429).end(); }
      const i=fixtures.length;
      const row={...body,jobId:'job-'+i,s3Key:'raw-audio/'+i};
      fixtures.push(row);
      return send({...row,uploadUrl:base+i,requiredHeaders:{'Content-Type':row.contentType}});
    }
    if (req.url==='/jobs/batch') {
      submissions++;
      assert.equal(body.jobs.length,6);
      assert.equal(body.modelSize,'tiny');
      assert.ok(fixtures.every(r=>r.saved && r.batchId===body.batchId));
      assert.deepEqual(body.jobs.map(j=>j.jobId).sort(),fixtures.map(j=>j.jobId).sort());
      return send({workerState:'running',queuedCount:body.jobs.length,batchId:body.batchId});
    }
    assert.equal(req.url,'/jobs?batchId='+fixtures[0].batchId);
    checks++;
    const jobs=fixtures.map((r,i)=>({...r,modelSize:'tiny',status:checks===1?'PROCESSING':i===5?'FAILED':'COMPLETED',
      txtUrl:base+i+'.txt',srtUrl:base+i+'.srt',durationSec:12,processingTimeMs:3200,rtf:0.267}));
    send({jobs:jobs.reverse(),batchId:fixtures[0].batchId});
  } catch(e) {errors.push(e);res.writeHead(400).end();} finally {active--;}
});

async function launch(server) {
  server.listen(0,'127.0.0.1');
  await once(server,'listening');
  return 'http://127.0.0.1:'+server.address().port;
}
async function main() {
  const origin=await launch(site), target=await launch(mock);
  const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL || undefined});
  try {
    const page=await browser.newPage();
    page.setDefaultTimeout(15000);
    page.on('pageerror',e=>errors.push(e));
    await page.addInitScript(host=>{
      const real=window.fetch;
      window.fetch=(url,opts)=>real(String(url)
        .replace('https://test.execute-api.us-east-1.amazonaws.com/dev',host)
        .replace('https://storage.invalid',host+'/s3'),opts);
    },target);
    await page.goto(origin);
    const click=s=>page.locator(s).first().click();
    await click('#sample');await click('#rows button');
    assert.match(await page.innerText('#transcript'),/trong nước/);
    assert.equal(await page.isVisible('#srtTab'),false);
    await page.keyboard.press('Escape');await click('#reset');
    await page.evaluate(()=>{
      const drop=new DataTransfer();
      drop.items.add(new File([new ArrayBuffer(50*1024*1024+1)],'big.wav'));
      drop.items.add(new File(['bad'],'bad.exe'));
      drop.items.add(new File([],'empty.wav'));
      document.querySelector('#drop').dispatchEvent(new DragEvent('drop',{dataTransfer:drop}));
    });
    assert.match(await page.innerText('#message'),/50 MB.*định dạng.*trống/);
    assert.equal(await page.locator('#start').isDisabled(),true);
    const input=Array.from({length:6},(_,i)=>({name:`tệp ${i}.wav`,mimeType:'audio/wav',buffer:Buffer.from('test')}));
    await page.setInputFiles('#files',input);
    await click('[value=tiny]');
    await click('#start');
    await page.fill('#endpoint','https://test.execute-api.us-east-1.amazonaws.com/dev');
    await page.fill('#apiKey','test-only');
    await click('#configForm .primary');
    assert.equal(await page.evaluate(()=>localStorage.getItem('whisper.key')),'""');
    await click('#start');
    await page.waitForSelector('#rows .PROCESSING');
    await page.waitForSelector('#rows .COMPLETED');
    assert.equal(await page.locator('.FAILED').count(),1);
    assert.equal(await page.locator('.COMPLETED').count(),5);
    assert.equal(submissions,1);
    assert.ok(limited && unavailable && maxActive===4);
    assert.deepEqual([...methods].sort(),['GET','POST','PUT']);
    await click('#rows .COMPLETED >> xpath=../.. >> button');
    await page.waitForFunction(()=>!document.querySelector('#find').disabled);
    await page.fill('#find','[abc]');
    assert.equal(await page.innerText('#hits'),'1 kết quả');
    assert.equal(await page.locator('#transcript script').count(),0);
    for (const [kind,expected] of [['txt',sample],['srt',subs]]) {
      await click('#'+kind+'Tab');
      const [dl]=await Promise.all([page.waitForEvent('download'),click('#download')]);
      assert.ok(dl.suggestedFilename().endsWith('.'+kind));
      assert.equal(fs.readFileSync(await dl.path(),'utf8'),expected);
    }
    await page.keyboard.press('Escape');
    await pause(4200);
    assert.equal(checks,2,'polling must stop at terminal states');
    await click('#reset');await click('#historyTab');await click('.pastRow .link');
    await page.waitForSelector('#rows .COMPLETED');
    assert.equal(checks,3);
    await page.setViewportSize({width:370,height:800});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    assert.deepEqual(errors,[]);
    console.log('PASS: sample, validation, 6 files, concurrency=4, 429/503 retries, cross-origin OPTIONS, one submit, poll, failure, search, TXT/SRT, history, mobile.');
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e,errors);process.exitCode=1;}).finally(()=>{site.close();mock.close();});
