// SPDX-License-Identifier: MIT
'use strict';
window.LBDetails = {
  render(s,a,el,card,pair) {
    const c=card(s.page);
    if (s.page==='Mods') {
      const mods=s.boot?.mods?.mods || [];
      c.append(el('p',mods.length+' installed mod entries','muted'));
      for (const mod of mods) c.append(pair(mod.name,mod.on?'Enabled':'Disabled'));
    } else if (s.page==='Settings') {
      c.append(pair('Game folder',s.boot?.config?.game_dir || 'Not selected'));
      c.append(a.button('Select game folder',a.folder));
      c.append(pair('Launcher version',s.boot?.version));
    } else if (!s.detail) {
      c.append(el('p',s.busy?'Loading…':'Information unavailable.','muted'));
    } else if (s.page==='Storage') {
      for (const [name,p] of [['Saves',s.detail.saves],['Settings',s.detail.settings],['Engine settings',s.detail.settings_toml]])
        if (p) c.append(pair(name,p.exists?'Present':'Not found'));
      for (const p of s.detail.caches || []) c.append(pair(p.id,p.exists?'Present':'Not found'));
    } else if (s.page==='Diagnostics') {
      for (const check of s.detail) c.append(pair(check.code,check.level));
    } else if (s.page==='Saves & backups') {
      c.append(pair('Save slots',String(s.detail.slots?.length || 0)),pair('Backups',String(s.detail.copies?.length || 0)));
    }
    return c;
  },
  settings(s,a,el) {
    const details=el('details',null,'card');
    details.append(el('summary','Individual graphics settings'));
    let loaded=false;
    details.addEventListener('toggle',()=>{
      if (!details.open || loaded) return;
      loaded=true;
      const groups=new Set(['graphics','display','performance','ray_tracing','picture','memory','monitor','game']);
      for (const row of s.settings.rows || []) {
        if (!groups.has(row.group) || !['switch','choice','number'].includes(row.kind)) continue;
        const box=el('div',null,'setting-row');
        box.append(el('strong',row.label),el('p',row.about,'muted'));
        const input=document.createElement(row.kind==='number'?'input':'select');
        input.setAttribute('aria-label',row.label);
        if (row.kind==='number') {
          input.type='number'; input.min=row.min; input.max=row.max; input.step=row.step || 1; input.value=row.value;
        } else {
          const choices=row.kind==='switch'?['off','on']:row.choices;
          for (const v of choices || []) { const opt=el('option',v); opt.value=v; input.append(opt); }
          input.value=row.value;
        }
        const apply=el('button','Apply'); apply.disabled=s.busy || s.settings.running;
        apply.addEventListener('click',()=>a.change(row.id,input.value));
        box.append(input,apply); details.append(box);
      }
    });
    return details;
  }
};
