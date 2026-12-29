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
    for(const [label,names] of [
      ['Workspace',['Home','Play','Engines']],['Tune',['Graphics','Performance']],
      ['Library',['Mods','Saves & backups','Storage']],['System',['Diagnostics','Settings']]
    ]){
      const group=el('div',null,'nav-group');
      group.append(el('div',label,'nav-label'));
      for(const name of names){
        const i=sections.indexOf(name),b=el('button');b.dataset.page=name;
        const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
        svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('class','glyph');svg.setAttribute('aria-hidden','true');
        const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',icons[i]);svg.append(path);
        b.append(svg,el('span',name));group.append(b);
      }
      root.append(group);
    }
  }

  let previousChrome={};
  function chrome(s,a,force=false) {
    nav();
    const navRoot=document.getElementById('navigation');
    if(!navRoot.dataset.bound){
      for(const b of navRoot.querySelectorAll('button'))b.addEventListener('click',()=>a.navigate(b.dataset.page));
      navRoot.dataset.bound='true';
    }
    if(force||previousChrome.page!==s.page||previousChrome.busy!==s.busy){
      for(const b of navRoot.querySelectorAll('button')){
        if(b.dataset.page===s.page)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
        b.disabled=s.busy;
      }
      document.getElementById('title').textContent=s.page;
      document.getElementById('section-label').textContent=({Home:'Workspace',Play:'Workspace',Engines:'Workspace',Graphics:'Tune',Performance:'Tune',Mods:'Library','Saves & backups':'Library',Storage:'Library',Diagnostics:'System',Settings:'System'})[s.page];
      document.getElementById('content').setAttribute('aria-busy',String(s.busy));
      for(const b of document.querySelectorAll('[data-operation]'))b.disabled=s.busy||b.dataset.baseDisabled==='true';
    }
    if(force||previousChrome.message!==s.message){
      const notice=document.getElementById('notice');
      if(!s.errorDetail)notice.textContent=s.message||'';
      else {
        notice.replaceChildren(el('span',s.message));
        const d=el('details');d.append(el('summary','Technical details'),el('p',s.errorDetail));notice.append(d,button('Dismiss',a.dismissError));
      }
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
    root.replaceChildren();root.dataset.page=s.page;
    if(!s.boot){root.append(el('p',s.busy?'Loading platform information…':'Platform information unavailable.','muted'));return;}
    const b=s.boot,pc=b.pc||{},gpu=pc.card||pc.native_card;
    const active=s.engines?.active||b.config?.engine||'classic';
    const info=s.engines?.[active]||{};
    const engine=active==='classic'?'LarpingBeer Classic':'Suspect Native';
    if(s.page==='Home'||s.page==='Play') {
      if(!LBModel.launchAvailable(b,s.engines)||['find','validate'].includes(s.setupStep)){
        const setup=el('section',null,'setup-workspace');
        const steps=['Welcome','Find game','Validate','Set up','Ready'];
        const position={welcome:0,find:1,validate:2,setup:3,ready:4}[s.setupStep]??0;
        const rail=el('ol',null,'setup-steps');
        steps.forEach((name,i)=>{
          const step=el('li',null,i===position?'current':i<position?'complete':'');
          if(i===position)step.setAttribute('aria-current','step');
          step.append(el('span',String(i+1).padStart(2,'0'),'step-number'),el('span',name));rail.append(step);
        });
        setup.append(rail);
        const body=el('div',null,'setup-body');
        if(position===0){
          body.append(el('h2','Set up LarpingBeer'),el('p','Connect your game folder. LarpingBeer will prepare the included Classic engine for you.','muted'),
            button('Start setup',a.startSetup,true));
        }else if(position===1){
          body.append(el('h2','Find your game'),el('p','Select the folder containing your game installation. Folder checks are read-only.','muted'));
          if(s.found?.length){
            const found=el('div',null,'result-list');
            for(const item of s.found){
              const row=el('div',null,'engine-row');row.append(el('span',item.path),button('Use folder',()=>a.found(item.path)));found.append(row);
            }
            body.append(found);
          }else body.append(el('p','No supported installation was found in the known launcher locations.','muted'));
          const controls=el('div',null,'actions');controls.append(button('Browse folders',a.folder,true),button('Search again',a.detect));
          if(b.game_ok)controls.append(button('Review current folder',a.currentFolder));body.append(controls);
        }else if(position===2&&s.pending){
          body.append(el('h2','Review game folder'),pair('Folder',s.pending.path),pair('Version',s.pending.version||'Unverified'));
          for(const warning of s.pending.warnings||[])body.append(el('p',warning,'warning'));
          const req=s.requirements;
          if(req){
            body.append(pair('Processor',req.cpu_ok?'Supported':'Classic requires x86-64-v3'),
              pair('Data folder access',req.writable?'Writable':'Check permissions'),
              pair('Free data storage',req.free_gib==null?'Unknown':req.free_gib+' GiB'),
              pair('Classic graphics',LBModel.verdict(req.graphics)));
          }
          const needsClassic=!LBModel.launchAvailable({game_ok:true},s.engines);
          if(needsClassic&&!LBModel.setupAllowed(req))body.append(el('p','Check the processor, data folder permissions and free storage before installing Classic.','warning'));
          const controls=el('div',null,'actions');controls.append(button('Confirm and set up',a.acceptFolder,true,needsClassic&&!LBModel.setupAllowed(req)),button('Choose another folder',a.backSetup));body.append(controls);
        }else{
          body.append(el('h2',s.busy?'Preparing Classic':'Finish setup'),
            el('p',s.busy?'Keep LarpingBeer open while the engine is installed.':'Install the Classic engine included with this download.','muted'));
          if(!s.busy)body.append(button('Install included engine',a.setupEngine,true,!s.bundle||!LBModel.setupAllowed(s.requirements)));
          if(!s.bundle)body.append(el('p','The complete package must be extracted beside the launcher.','warning'));
        }
        setup.append(body);root.append(setup);
      }else{
        const launch=el('section',null,'launch-console hero');
        const head=el('div',null,'console-head');
        head.append(el('div','Grand Theft Auto VI','eyebrow'),el('h2','Launch control'),el('p','Your selected installation is ready for launch checks.','muted'));
        const controls=el('div',null,'actions');controls.append(button('Launch game',a.play,true),button('Change game folder',a.folder));head.append(controls);
        const status=el('div',null,'launch-status');
        status.append(el('h3','Current configuration'),pair('Game folder',b.config?.game_dir||'Detected'),pair('Engine',engine),pair('Version',info.version));
        launch.append(head,status);root.append(launch);
        if(s.page==='Home'){
          const heading=el('div',null,'section-heading');heading.append(el('h2','System information'));root.append(heading);
          const facts=el('div',null,'facts'),hardware=panel('Hardware'),setup=panel('Workspace');
          hardware.append(pair('Processor',pc.cpu),pair('Graphics',gpu?.name),pair('Memory',pc.ram_mb?Math.round(pc.ram_mb/1024)+' GB':null),pair('Display',pc.width?pc.width+' × '+pc.height:null));
          setup.append(pair('Engine',engine),pair('Version',info.version),pair('Game folder','Detected'),
            button('Graphics settings',()=>a.navigate('Graphics')));
          facts.append(hardware,setup);root.append(facts);
          const activity=panel('Session activity');activity.id='activity-panel';root.append(activity);updateActivity(s);
          if(s.release?.launcher_newer||s.release?.engine_newer)root.append(button('View available updates',()=>a.navigate('Engines'),true));
        }else{
          const checks=panel('Launch checks','Review the current launch requirements before starting.');
          checks.id='launch-checks';root.append(checks);updateChecks(s,a);
        }
      }
    } else if(s.page==='Engines'){
      const p=panel('Engine library','Classic is included in the complete Windows download. Native is a separate upstream product.');
      for(const [key,label] of [['classic','LarpingBeer Classic'],['native','Suspect Native']]){
        const i=s.engines?.[key]||{},r=el('div',null,'engine-row');
        r.append(el('strong',label),el('span',i.installed?'Installed · '+(i.version||'Unknown version'):'Not installed','muted'));
        if(i.installed)r.append(button(active===key?'Selected':'Select',()=>a.select(key),false,active===key));
        p.append(r);
        if(i.gpu||i.verdict)p.append(pair('Graphics compatibility',LBModel.verdict(i.verdict||i.gpu)));
        if(i.old)p.append(el('p','This engine is too old to launch. Check for a compatible update.','warning'));
      }
      if(!s.engines?.classic?.installed&&s.bundle)p.append(button('Install included Classic',a.setupEngine,true,!LBModel.setupAllowed(s.requirements)));
      if(s.boot?.updates_configured)p.append(button('Check signed releases',a.check));
      else p.append(el('p','Signed online updates are not configured for this build.','muted'));
      if(s.release){
        const r=s.release.manifest?.engines?.[0];
        if(r)p.append(pair('Available Classic',r.version),button('Install / update Classic',()=>a.install(r.tag),true));
        else p.append(el('p','No compatible Classic release was offered.','muted'));
        if(s.release.launcher_newer)p.append(button('Update launcher',a.launcherUpdate,true));
      }
      const versions=panel('Installed Classic versions');
      for(const item of b.engines||[])versions.append(pair(item.version||item.tag,item.source||'Installed'));
      if(!b.engines?.length)versions.append(el('p','No Classic versions are installed.','muted'));
      root.append(versions);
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
    if(s.detail)for(const check of s.detail)p.append(pair(LBModel.checkLabel(check.code),check.level+(check.value?' · '+check.value:'')));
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
