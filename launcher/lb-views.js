// SPDX-License-Identifier: MIT
'use strict';
window.LBViews = (() => {
  const sections = ['Home','Play','Graphics','Performance','Engines','Mods','Saves & backups','Storage','Diagnostics','Settings'];
  const glyphs = ['⌂','▷','▧','⌁','◇','▦','▣','▤','◎','⚙'];
  const advanced = {Graphics:'graphics',Performance:'performance',Engines:'versions',Mods:'mods','Saves & backups':'saves',Storage:'storage',Diagnostics:'diag',Settings:'settings'};
  function el(tag, text, cls) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = String(text);
    if (cls) node.className = cls;
    return node;
  }
  function button(text, action, primary = false, disabled = false) {
    const b = el('button',text,primary ? 'primary' : ''); b.disabled = disabled;
    b.addEventListener('click',action); return b;
  }
  function card(title, detail) {
    const c=el('section',null,'card'); c.append(el('h2',title));
    if (detail) c.append(el('p',detail,'muted')); return c;
  }
  function pair(label,value) {
    const r=el('div',null,'pair'); r.append(el('span',label,'muted'),el('strong',value || 'Unknown')); return r;
  }
  function nav(state, actions) {
    const n=document.getElementById('navigation');
    if (!n.children.length) sections.forEach((name,i) => {
      const b=button(name,()=>actions.navigate(name)); b.dataset.page=name;
      const icon=el('span',glyphs[i],'glyph'); icon.setAttribute('aria-hidden','true'); b.prepend(icon); n.append(b);
    });
    for (const b of n.children) {
      if (b.dataset.page===state.page) b.setAttribute('aria-current','page'); else b.removeAttribute('aria-current');
    }
  }
  function render(s,a,patch={}) {
    const transfer=document.getElementById('transfer');
    transfer.hidden=!s.progress;
    document.getElementById('transfer-text').textContent=s.progress || '';
    if (Object.keys(patch).every(k=>k==='progress')) return;
    if (Object.keys(patch).every(k=>k==='release') && !['Home','Engines'].includes(s.page)) return;
    nav(s,a);
    document.getElementById('title').textContent=s.page;
    document.getElementById('notice').textContent=s.message || '';
    document.getElementById('version').textContent=s.boot ? 'Launcher '+s.boot.version : 'Connecting to Windows…';
    const root=document.getElementById('content'); root.replaceChildren(); root.setAttribute('aria-busy',String(s.busy));
    if (!s.boot) { root.append(el('p',s.busy?'Loading platform information…':'Platform information unavailable.','muted')); return; }
    a.button=button;
    const b=s.boot, pc=b.pc || {}, gpu=pc.card || pc.native_card;
    const game=b.game_ok ? 'Installation detected' : 'Setup required';
    const active=s.engines?.active || b.config?.engine || 'classic';
    const info=s.engines?.[active] || {};
    if (s.page==='Home' || s.page==='Play') {
      const hero=el('section',null,'hero');
      hero.append(el('div','GAME LIBRARY  /  GRAND THEFT AUTO VI','eyebrow'),el('h2','Your game workspace'),el('p',game+' · '+(active==='classic'?'LarpingBeer Classic':'Suspect Native'),'hero-sub'));
      const bar=el('div',null,'actions');
      bar.append(button('Launch game',a.play,true,s.busy || !b.game_ok || !info.installed),button(b.game_ok?'Change game folder':'Select game folder',a.folder,false,s.busy));
      if (!info.installed) bar.append(button('Set up engine',()=>a.navigate('Engines'),false,s.busy));
      hero.append(bar); root.append(hero);
      const grid=el('div',null,'grid');
      const hardware=card('Hardware'); hardware.append(pair('Processor',pc.cpu),pair('Graphics',gpu?.name),pair('Memory',pc.ram_mb?Math.round(pc.ram_mb/1024)+' GB':null),pair('Display',pc.width?pc.width+' × '+pc.height:null));
      const setup=card('Launch readiness'); setup.append(pair('Game',game),pair('Engine',active==='classic'?'LarpingBeer Classic':'Suspect Native'),pair('Version',info.version || 'Not installed'),button('Manage engines',()=>a.navigate('Engines')));
      const activity=card('Recent activity','Activity in this launcher session.');
      if (!s.activity.length) activity.append(el('p','No actions this session.','muted'));
      s.activity.forEach(x=>activity.append(el('p',x,'activity')));
      const configuration=card('Configuration','Current launch configuration.');
      configuration.append(pair('Engine',active==='classic'?'LarpingBeer Classic':'Suspect Native'),pair('Version',info.version || 'Not installed'),button('Graphics settings',()=>a.navigate('Graphics')));
      grid.append(hardware,setup,configuration,activity); root.append(grid);
      if (s.release?.launcher_newer || s.release?.engine_newer)
        root.append(button('Updates available · View engines',()=>a.navigate('Engines'),true));
      if (!b.game_ok) root.append(el('p','Select the folder containing your supported game installation to continue.','hint'));
    } else if (s.page==='Engines') {
      const c=card('Engine library','Classic is the source-built LarpingBeer engine. Native is a separate upstream product.');
      for (const [key,label] of [['classic','LarpingBeer Classic'],['native','Suspect Native']]) {
        const i=s.engines?.[key] || {};
        const row=el('div',null,'engine-row'); row.append(el('strong',label),el('span',i.installed?'Installed · '+i.version:'Not installed','muted'));
        if (i.installed) row.append(button(active===key?'Selected':'Select',()=>a.select(key),false,active===key||s.busy));
        c.append(row);
      }
      c.append(button('Check LarpingBeer releases',a.check,false,s.busy));
      if (s.release) {
        const r=s.release.manifest?.engines?.[0];
        if (r) c.append(pair('Available Classic',r.version),button('Install / update Classic',()=>a.install(r.tag),true,s.busy));
        else c.append(el('p','No compatible Classic release was offered.','muted'));
        if (s.release.launcher_newer) c.append(button('Update launcher',a.launcherUpdate,true,s.busy));
      }
      root.append(c);
    } else if (s.page==='Graphics' || s.page==='Performance') {
      const c=card(s.page+' controls','Preset changes are applied only after confirmation. Hardware support varies.');
      if (!s.settings) c.append(el('p','Select an installed Classic engine to view its settings.','muted'));
      else {
        c.append(pair('Current preset',s.settings.preset));
        const actions=el('div',null,'actions');
        for (const p of s.settings.presets || []) actions.append(button(p.name,()=>a.preset(p.name),false,s.busy||s.settings.running));
        c.append(actions);
        for (const f of s.settings.pipeline || []) c.append(pair(f.key,f.gives || f.state));
        c.append(button('Restore engine defaults',a.reset,false,s.busy||s.settings.running));
      }
      c.append(button('Open detailed controls',()=>a.workspace(advanced[s.page]))); root.append(c);
      if (s.settings) root.append(window.LBDetails.settings(s,a,el));
    } else {
      const c=window.LBDetails.render(s,a,el,card,pair);
      c.append(button('Open '+s.page,()=>a.workspace(advanced[s.page]),true)); root.append(c);
    }
  }
  return {render,sections};
})();
