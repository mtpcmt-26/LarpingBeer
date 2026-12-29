// SPDX-License-Identifier: MIT
'use strict';
window.LBViews = (() => {
  const sections=['Home','Play','Engines','Graphics','Performance','Mods','Saves & backups','Storage','Diagnostics','Settings'];
  const icons=[
    'M3 11 12 3l9 8v10h-6v-7H9v7H3z','M8 4l12 8-12 8z',
    'M12 2 22 8v8l-10 6-10-6V8z M2 8l10 6 10-6 M12 14v8',
    'M3 4h18v13H3z M8 21h8 M12 17v4','M3 17a9 9 0 1 1 18 0 M12 16l5-7 M5 20h14',
    'M12 2 22 7l-10 5L2 7z M2 12l10 5 10-5 M2 17l10 5 10-5',
    'M5 3h14l3 4v14H2V7z M7 3v6h10V3 M7 21v-8h10v8',
    'M3 6c0-5 18-5 18 0v12c0 5-18 5-18 0z M3 6c0 5 18 5 18 0 M3 12c0 5 18 5 18 0',
    'M3 12h4l3-8 4 16 3-8h4','M12 2l3 3 4-1 1 4 3 4-3 4-1 4-4-1-3 3-3-3-4 1-1-4-3-4 3-4 1-4 4 1z M12 9a3 3 0 1 0 0 6 3 3 0 1 0 0-6'
  ];
  const advanced={Graphics:'graphics',Performance:'performance',Engines:'versions',Mods:'mods','Saves & backups':'saves',Storage:'storage',Diagnostics:'diag',Settings:'settings'};
  const el=(tag,text,cls)=>{
    const n=document.createElement(tag);if(text!=null)n.textContent=String(text);if(cls)n.className=cls;return n;
  };
  function button(text,fn,primary=false,disabled=false) {
    const b=el('button',text,primary?'primary':'');b.dataset.operation='true';b.dataset.baseDisabled=String(!!disabled);
    b.disabled=!!disabled;b.addEventListener('click',fn);return b;
  }
  function pair(label,value) {
    const r=el('div',null,'pair');r.append(el('span',label,'muted'),el('strong',value==null||value===''?'Unknown':value));return r;
  }
  function panel(title,description) {
    const p=el('section',null,'panel');p.append(el('h2',title));if(description)p.append(el('p',description,'muted'));return p;
  }
  function nav() {
    const root=document.getElementById('navigation');
    if(root.children.length)return;
    sections.forEach((name,i)=>{
      const b=el('button');b.dataset.page=name;
      const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
      svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('class','glyph');svg.setAttribute('aria-hidden','true');
      const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',icons[i]);svg.append(path);
      b.append(svg,el('span',name));root.append(b);
    });
  }
  let previousChrome={};
  function chrome(s,a,force=false) {
    nav();
    const navRoot=document.getElementById('navigation');
    if(!navRoot.dataset.bound){
      for(const b of navRoot.children)b.addEventListener('click',()=>a.navigate(b.dataset.page));
      navRoot.dataset.bound='true';
    }
    if(force||previousChrome.page!==s.page||previousChrome.busy!==s.busy){
      for(const b of navRoot.children){
        if(b.dataset.page===s.page)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
        b.disabled=s.busy;
      }
      document.getElementById('title').textContent=s.page;
      document.getElementById('content').setAttribute('aria-busy',String(s.busy));
      for(const b of document.querySelectorAll('[data-operation]'))b.disabled=s.busy||b.dataset.baseDisabled==='true';
    }
    if(force||previousChrome.message!==s.message){
      const notice=document.getElementById('notice');if(notice.textContent!==s.message)notice.textContent=s.message||'';
    }
    if(force||previousChrome.boot!==s.boot){
      document.getElementById('version').textContent=s.boot?'Launcher '+s.boot.version:'Connecting';
      const connection=document.getElementById('connection');
      connection.textContent=s.boot?(s.boot.game_ok?'Game detected':'Setup required'):'Connecting';
      connection.classList.toggle('ready',!!s.boot?.game_ok);
    }
    if(force||previousChrome.progress!==s.progress){
      const transfer=document.getElementById('transfer');transfer.hidden=!s.progress;
      document.getElementById('transfer-text').textContent=s.progress||'';
    }
    previousChrome={page:s.page,busy:s.busy,message:s.message,boot:s.boot,progress:s.progress};
  }
  function render(s,a,patch={}) {
    chrome(s,a);
    const keys=Object.keys(patch);
    if(document.getElementById('content').dataset.page===s.page &&
       keys.length && keys.every(k=>['busy','message','progress','activity','release'].includes(k)) &&
       (!keys.includes('release') || !['Home','Engines'].includes(s.page))) {
      if(keys.includes('activity')) updateActivity(s);
      return;
    }
    if(keys.length===1&&keys[0]==='detail'&&s.page==='Play'&&document.getElementById('launch-checks')){
      updateChecks(s,a);return;
    }
    const root=document.getElementById('content');
    const samePage=root.dataset.page===s.page;
    const wasOpen=samePage&&!!root.querySelector('details[open]');
    if(!samePage)document.querySelector('main').scrollTop=0;
    const focusId=root.contains(document.activeElement)?document.activeElement?.dataset?.control:null;
    window.LBScene.unmount();root.replaceChildren();root.dataset.page=s.page;
    if(!s.boot){root.append(el('p',s.busy?'Loading platform information…':'Platform information unavailable.','muted'));return;}
    const b=s.boot,pc=b.pc||{},gpu=pc.card||pc.native_card;
    const active=s.engines?.active||b.config?.engine||'classic';
    const info=s.engines?.[active]||{};
    const engine=active==='classic'?'LarpingBeer Classic':'Suspect Native';
    if(s.page==='Home'||s.page==='Play') {
      const hero=el('section',null,'hero'),copy=el('div',null,'hero-copy');
      copy.append(el('div','Game library / Grand Theft Auto VI','eyebrow'),
        el('h2',s.page==='Home'?'Your game workspace':'Ready to play'),
        el('p',(b.game_ok?'Installation detected':'Select a game installation')+' · '+engine,'hero-sub'));
      const actions=el('div',null,'actions');
      actions.append(button('Launch game',a.play,true,!LBModel.launchAvailable(b,s.engines)),
        button(b.game_ok?'Change game folder':'Select game folder',a.folder));
      if(!info.installed)actions.append(button('Manage engines',()=>a.navigate('Engines')));
      copy.append(actions);
      const scene=el('div',null,'scene');scene.setAttribute('aria-hidden','true');hero.append(copy,scene);root.append(hero);
      window.LBScene.mount(scene,{...b.config,ui_quality:b.ui_light?'light':b.config?.ui_quality});
      if(s.page==='Home'){
        const heading=el('div',null,'section-heading');heading.append(el('h2','Workspace overview'),el('span','System snapshot','eyebrow'));root.append(heading);
        const facts=el('div',null,'facts'),hardware=panel('Hardware'),setup=panel('Launch configuration');
        hardware.append(pair('Processor',pc.cpu),pair('Graphics',gpu?.name),pair('Memory',pc.ram_mb?Math.round(pc.ram_mb/1024)+' GB':null),pair('Display',pc.width?pc.width+' × '+pc.height:null));
        setup.append(pair('Engine',engine),pair('Version',info.version||'Not installed'),pair('Game folder',b.game_ok?'Detected':'Not selected'),
          button('Graphics settings',()=>a.navigate('Graphics')));
        facts.append(hardware,setup);root.append(facts);
        const activity=panel('Session activity');activity.id='activity-panel';root.append(activity);updateActivity(s);
        if(s.release?.launcher_newer||s.release?.engine_newer)root.append(button('View available updates',()=>a.navigate('Engines'),true));
      } else {
        const checks=panel('Launch checks','Review the current launch requirements before starting.');
        checks.id='launch-checks';root.append(checks);updateChecks(s,a);
      }
    } else if(s.page==='Engines'){
      const p=panel('Engine library','Classic uses the pinned source-built runtime. Native is a separate upstream product.');
      for(const [key,label] of [['classic','LarpingBeer Classic'],['native','Suspect Native']]){
        const i=s.engines?.[key]||{},r=el('div',null,'engine-row');
        r.append(el('strong',label),el('span',i.installed?'Installed · '+(i.version||'Unknown version'):'Not installed','muted'));
        if(i.installed)r.append(button(active===key?'Selected':'Select',()=>a.select(key),false,active===key));
        p.append(r);
      }
      p.append(button('Check LarpingBeer releases',a.check));
      if(s.release){
        const r=s.release.manifest?.engines?.[0];
        if(r)p.append(pair('Available Classic',r.version),button('Install / update Classic',()=>a.install(r.tag),true));
        else p.append(el('p','No compatible Classic release was offered.','muted'));
        if(s.release.launcher_newer)p.append(button('Update launcher',a.launcherUpdate,true));
      }
      root.append(p);
    } else if(s.page==='Graphics'||s.page==='Performance'){
      const p=panel(s.page+' controls','Changes apply to the selected Classic configuration after confirmation.');
      if(!s.settings)p.append(el('p',s.busy?'Loading settings…':'Classic settings are unavailable.','muted'));
      else {
        p.append(pair('Current preset',s.settings.preset));
        const actions=el('div',null,'actions');
        for(const preset of s.settings.presets||[])actions.append(button(preset.name,()=>a.preset(preset.name),false,s.settings.running||preset.short_of_memory));
        p.append(actions);
        for(const f of s.settings.pipeline||[])p.append(pair(f.key,f.gives||f.state));
        if(s.settings.undo)p.append(button('Undo last settings change',a.undo,false,s.settings.running));
        p.append(button('Restore engine defaults',a.reset,false,s.settings.running));
      }
      p.append(button('Open detailed workspace',()=>a.workspace(advanced[s.page])));root.append(p);
      if(s.settings){const details=window.LBDetails.settings(s,a,el,wasOpen);root.append(details);}
    } else {
      const p=window.LBDetails.render(s,a,el,panel,pair);
      if(advanced[s.page])p.append(button('Open detailed workspace',()=>a.workspace(advanced[s.page])));
      root.append(p);
    }
    chrome(s,a,true);
    if(focusId){const match=[...root.querySelectorAll('[data-control]')].find(n=>n.dataset.control===focusId);match?.focus({preventScroll:true});}
  }
  function updateChecks(s,a){
    const p=document.getElementById('launch-checks');if(!p)return;
    p.replaceChildren(el('h2','Launch checks'),el('p','Review the current launch requirements before starting.','muted'));
    if(s.detail)for(const check of s.detail)p.append(pair(check.code,check.level+(check.value?' · '+check.value:'')));
    else p.append(el('p',s.busy?'Checking…':'Checks unavailable.','muted'));
    p.append(button('Refresh checks',a.reload));
  }
  function updateActivity(s){
    const p=document.getElementById('activity-panel');if(!p)return;
    p.replaceChildren(el('h2','Session activity'));
    if(!s.activity.length)p.append(el('p','No actions this session.','muted'));
    else for(const x of s.activity)p.append(el('p',x,'activity'));
  }
  return {render,sections,el,button,pair,panel};
})();
