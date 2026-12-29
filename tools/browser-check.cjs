// SPDX-License-Identifier: MIT
// Run in CI with LB_PLAYWRIGHT pointing to the installed playwright module.
'use strict';
const {chromium}=require(process.env.LB_PLAYWRIGHT||'playwright');
const {execFileSync}=require('node:child_process');
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const baseline='cb940f4dedf67687f6ab0f6b6b15c4d6967614d1';
const artifacts=process.env.LB_BROWSER_ARTIFACTS;
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml'};
async function main(){
  if(artifacts)fs.mkdirSync(artifacts,{recursive:true});
  const server=http.createServer((req,res)=>{
    const url=new URL(req.url,'http://localhost');
    const match=new RegExp('^/(baseline/)?([a-zA-Z0-9_.-]*)$').exec(url.pathname);
    if(!match){res.writeHead(404).end();return;}
    const file=match[2]||'index.html';
    try{
      const body=match[1]?execFileSync('git',['show',baseline+':launcher/'+file],{cwd:root}):
        fs.readFileSync(path.join(root,'launcher',file));
      res.setHeader('Content-Type',mime[path.extname(file)]||'application/octet-stream');res.end(body);
    }catch{res.writeHead(404).end();}
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const url='http://127.0.0.1:'+server.address().port;
  let browser;
  try{
    browser=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader']});
    const errors=[];
    async function open(route){
      const page=await browser.newPage({viewport:{width:1024,height:700}});
      await page.addInitScript({path:path.join(root,'tests','launcher-fixture.js')});
      page.on('pageerror',e=>errors.push(String(e)));
      await page.goto(url+route);
      await page.waitForFunction(()=>window.LBState?.get().boot&&!LBState.get().busy);
      return page;
    }
    const page=await open('/');
    for(const [width,height] of [[2560,1440],[1920,1080],[1024,700],[760,650]]){
      await page.setViewportSize({width,height});
      await page.waitForTimeout(200);
      const layout=await page.evaluate(()=>({
        viewport:innerWidth,document:document.documentElement.scrollWidth,
        main:document.querySelector('main').scrollWidth,client:document.querySelector('main').clientWidth,
        hero:!!document.querySelector('.launch-console'),nav:document.querySelectorAll('#navigation button').length
      }));
      assert.ok(layout.hero&&layout.nav===10&&layout.document<=layout.viewport&&layout.main<=layout.client+1,JSON.stringify(layout));
      if(artifacts)await page.screenshot({path:path.join(artifacts,'home-'+width+'.png')});
    }
    async function navigate(name){
      await page.locator('#navigation [data-page]').filter({hasText:new RegExp('^'+name+'$')}).click();
      await page.waitForFunction(n=>LBState.get().page===n&&!LBState.get().busy,name);
      assert.ok((await page.locator('#content').innerText()).trim());
      const bounds=await page.locator('main').evaluate(n=>({scroll:n.scrollWidth,client:n.clientWidth}));
      assert.ok(bounds.scroll<=bounds.client+1,'Horizontal overflow on '+name);
      if(artifacts)await page.screenshot({path:path.join(artifacts,'screen-'+name.replace(/[^a-zA-Z]+/g,'-')+'.png')});
    }
    for(const name of ['Play','Engines','Graphics','Performance','Mods','Saves & backups','Storage','Diagnostics','Settings','Home'])await navigate(name);
    await navigate('Graphics');
    await page.locator('summary').click();
    const input=page.locator('[data-control="graphics.option0"]');
    await input.selectOption('on');
    await page.locator('.setting-row').first().getByRole('button',{name:'Apply'}).click();
    await page.locator('#confirm').getByRole('button',{name:'Confirm'}).click();
    await page.waitForFunction(()=>!LBState.get().busy&&LBState.get().settings.rows[0].value==='on');
    assert.equal(await page.locator('details').evaluate(n=>n.open),true);
    assert.equal(await page.locator('[data-control="graphics.option0"]').inputValue(),'on');
    await navigate('Mods');
    await page.getByRole('button',{name:'Disable',exact:true}).click();
    await page.locator('#confirm').getByRole('button',{name:'Confirm'}).click();
    await page.waitForFunction(()=>!LBState.get().busy&&!LBState.get().boot.mods.mods[0].on);
    await navigate('Settings');
    await page.getByRole('button',{name:'Turn on',exact:true}).first().click();
    await page.waitForFunction(()=>!LBState.get().busy&&LBState.get().boot.config.reduced_motion);
    await page.evaluate(()=>{LBFixture.picked='C:\\Games\\Example';LBFixture.inspectionWarnings=['Manifest warning'];});
    await page.getByRole('button',{name:'Select game folder'}).click();
    await page.getByRole('button',{name:'Confirm and set up'}).click();
    await page.locator('#confirm').getByRole('button',{name:'Cancel'}).click();
    await page.waitForFunction(()=>!LBState.get().busy);
    assert.equal(await page.evaluate(()=>LBFixture.calls.filter(c=>c.command==='set_game').length),0);
    await page.getByRole('button',{name:'Choose another folder'}).click();
    await page.getByRole('button',{name:'Browse folders'}).click();
    await page.getByRole('button',{name:'Confirm and set up'}).click();
    await page.locator('#confirm').getByRole('button',{name:'Confirm'}).click();
    await page.waitForFunction(()=>!LBState.get().busy);
    assert.ok(await page.evaluate(()=>LBFixture.calls.some(c=>c.command==='set_game')));
    await navigate('Storage');
    await page.getByRole('button',{name:'Measure storage'}).click();
    await page.waitForFunction(()=>!LBState.get().busy);
    assert.ok(await page.evaluate(()=>LBFixture.calls.some(c=>c.command==='storage_state'&&c.args.measure)));
    await navigate('Home');
    await page.evaluate(()=>{
      LBFixture.boot.game_ok=false;LBFixture.engines.classic.installed=false;
      LBFixture.found=[{path:'C:\\Games\\Example',version:'1.0.2.1',warnings:[]}];
      LBState.set({boot:structuredClone(LBFixture.boot),engines:structuredClone(LBFixture.engines),setupStep:'welcome'});
    });
    await page.getByRole('button',{name:'Start setup'}).click();
    await page.getByRole('button',{name:'Use folder'}).click();
    await page.getByRole('button',{name:'Confirm and set up'}).click();
    await page.locator('#confirm').getByRole('button',{name:'Confirm'}).click();
    await page.waitForFunction(()=>!LBState.get().busy&&LBState.get().engines.classic.installed);
    assert.ok(await page.evaluate(()=>LBFixture.calls.some(c=>c.command==='bundled_install')));
    assert.ok(await page.getByRole('button',{name:'Launch game'}).isEnabled());
    const old=await open('/baseline/');
    async function sample(p){
      return p.evaluate(()=>{
        const samples=[],counts=[];
        for(let batch=0;batch<7;batch++){
          let count=0;const create=document.createElement;
          document.createElement=function(...args){count++;return create.apply(this,args);};
          const start=performance.now();
          try{for(let i=0;i<120;i++)LBState.set({message:'Status '+i});}
          finally{document.createElement=create;}
          samples.push(performance.now()-start);counts.push(count);
        }
        return {samplesMs:samples,medianMs:[...samples].sort((a,b)=>a-b)[3],elementsCreated:counts};
      });
    }
    const before=await sample(old),after=await sample(page);
    assert.ok(before.elementsCreated.every(n=>n>0));
    assert.ok(after.elementsCreated.every(n=>n===0),'Status updates must not rebuild the view');
    const report={workload:'120 launcher status updates, headless Chromium, fixture',baseline, before,after,
      note:'DOM update benchmark only. No game FPS or GPU performance is measured.'};
    console.log(JSON.stringify(report,null,2));
    if(artifacts)fs.writeFileSync(path.join(artifacts,'launcher-performance.json'),JSON.stringify(report,null,2));
    assert.deepEqual(errors,[]);
  }finally{await browser?.close();await new Promise(resolve=>server.close(resolve));}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
