// SPDX-License-Identifier: MIT
'use strict';
window.LBDetails = {
  render(s,a,el,panel,pair) {
    const p=panel(s.page);
    if(s.page==='Mods'){
      const mods=s.boot?.mods?.mods||[];
      p.append(el('p','Managed mods · '+mods.length+' entries','muted'));
      for(const mod of mods){
        const r=el('div',null,'engine-row');r.append(el('strong',mod.name),el('span',mod.on?'Enabled':'Disabled','muted'),
          LBViews.button(mod.on?'Disable':'Enable',()=>a.modToggle(mod.id,!mod.on)));p.append(r);
      }
      if(!mods.length)p.append(el('p','No managed mods were detected. Use the detailed workspace to import a mod.','muted'));
    } else if(s.page==='Settings'){
      const cfg=s.boot?.config||{};
      p.append(pair('Game folder',cfg.game_dir||'Not selected'),LBViews.button('Select game folder',a.folder));
      for(const [key,label] of [['reduced_motion','Reduced motion'],['check_updates','Check for updates on startup'],['close_to_game','Close launcher when starting']]){
        const r=el('div',null,'engine-row');r.append(el('strong',label),el('span',cfg[key]?'On':'Off','muted'),
          LBViews.button(cfg[key]?'Turn off':'Turn on',()=>a.config(key,!cfg[key])));p.append(r);
      }
      const r=el('div',null,'engine-row');r.append(el('strong','Visual quality'),el('span',cfg.ui_quality||'auto','muted'));
      for(const value of ['auto','light','full'])r.append(LBViews.button(value,()=>a.config('ui_quality',value),false,cfg.ui_quality===value));
      p.append(r,pair('Launcher version',s.boot?.version));
    } else if(!s.detail){
      p.append(el('p',s.busy?'Loading…':'Information unavailable.','muted'),LBViews.button('Refresh',a.reload));
    } else if(s.page==='Storage'){
      for(const [name,item] of [['Saves',s.detail.saves],['Settings',s.detail.settings],['Engine settings',s.detail.settings_toml],
        ...(s.detail.caches||[]).map(item=>[item.id,item])]){
        if(item)p.append(pair(name,item.exists?(item.bytes==null?'Present':LBModel.formatBytes(item.bytes)):'Not found'));
      }
      p.append(LBViews.button('Measure storage',a.measure),LBViews.button('Back up saves and storage',a.backup));
    } else if(s.page==='Diagnostics'){
      for(const check of s.detail)p.append(pair(LBModel.checkLabel(check.code),check.level+(check.value?' · '+check.value:'')));
      p.append(LBViews.button('Run checks again',a.reload));
    } else if(s.page==='Saves & backups'){
      p.append(el('p','Read-only overview of the selected engine’s save library.','muted'));
      for(const slot of s.detail.slots||[])p.append(pair(slot.name,slot.bytes==null?'Present':LBModel.formatBytes(slot.bytes)));
      if(!s.detail.slots?.length)p.append(el('p','No save slots detected.','muted'));
      for(const copy of s.detail.copies||[])p.append(pair(copy.name,copy.kind+' · '+copy.slots+' slots'));
      p.append(LBViews.button('Back up saves and storage',a.backup));
    }
    return p;
  },
  settings(s,a,el,open=false){
    const details=el('details',null,'card');
    details.append(el('summary','Individual settings'));
    let loaded=false;
    function populate(){
      if(!details.open||loaded)return;loaded=true;
      const groups=s.page==='Performance'?new Set(['performance','memory','monitor','display']):
        new Set(['graphics','display','performance','ray_tracing','picture','memory','monitor','game']);
      for(const row of s.settings.rows||[]){
        if(!groups.has(row.group)||!['switch','choice','number'].includes(row.kind))continue;
        const box=el('div',null,'setting-row');
        box.append(el('strong',row.label),el('p',row.about,'muted'));
        const input=document.createElement(row.kind==='number'?'input':'select');
        input.dataset.control=row.id;input.setAttribute('aria-label',row.label);
        if(row.kind==='number'){
          input.type='number';if(row.min!=null)input.min=row.min;if(row.max!=null)input.max=row.max;
          input.step=row.step||1;input.value=row.value;
        }else{
          for(const value of row.kind==='switch'?['off','on']:row.choices||[]){
            const option=el('option',value);option.value=value;input.append(option);
          }
          input.value=row.value;
        }
        const apply=LBViews.button('Apply',()=>{if(input.reportValidity())a.change(row.id,input.value);},false,s.settings.running);
        apply.dataset.control='apply:'+row.id;
        box.append(input,apply);details.append(box);
      }
    }
    details.addEventListener('toggle',populate);
    details.open=open;if(open)populate();
    return details;
  }
};
