// SPDX-License-Identifier: MIT
'use strict';
(() => {
  const api=window.LBApi, store=window.LBState, invoke=api.invoke.bind(api);
  const allowed=window.LBViews.sections;
  async function refresh() {
    const [boot,engines]=await Promise.all([invoke('boot',{again:false}),invoke('get_engines')]);
    store.set({boot,engines,settings:null});
  }
  async function run(fn) {
    if (store.get().busy) return;
    store.set({busy:true,message:''});
    try { await fn(); } catch(e) { store.set({message:'Operation failed: '+String(e)}); }
    finally { store.set({busy:false}); }
  }
  const actions={
    navigate(page) {
      if (!allowed.includes(page)) return;
      store.set({page,message:'',settings:null});
      if (page==='Graphics'||page==='Performance') run(async()=>{
        const settings=await invoke('settings_view'); store.set({settings});
      });
    },
    folder:()=>run(async()=>{
      const path=await api.folder(); if (!path) return;
      await invoke('set_game',{path}); await refresh(); store.record('Game folder updated.');
    }),
    play:()=>run(async()=>{
      const checks=await invoke('get_checks');
      if (checks.some(c=>c.level==='block')) throw Error('Launch checks failed. Open Diagnostics for details.');
      if (!await api.confirm('Launch the game with the current settings?')) return;
      await invoke('play',{safe:false,clean:false}); store.record('Launch requested.');
    }),
    select:key=>run(async()=>{
      if (!['classic','native'].includes(key)) return;
      const engines=await invoke('set_engine',{engine:key}); store.set({engines}); store.record('Engine selection updated.');
    }),
    check:()=>run(async()=>{
      store.set({release:null});
      const release=await invoke('update_check'); store.set({release,message:'Signed release metadata verified.'});
    }),
    launcherUpdate:()=>run(async()=>{
      if (!store.get().release?.launcher_newer) throw Error('No verified launcher update');
      if (!await api.confirm('Install the verified launcher update and restart?')) return;
      await invoke('launcher_update');
    }),
    install:tag=>run(async()=>{
      const release=store.get().release;
      if (!release?.manifest?.engines?.some(r=>r.tag===tag)) throw Error('Check releases first.');
      if (!await api.confirm('Download and install '+tag+'?')) return;
      await invoke('engine_install',{tag}); await refresh(); store.record('Engine installed.');
    }),
    preset:name=>run(async()=>{
      if (!store.get().settings?.presets?.some(p=>p.name===name)) throw Error('Unknown preset');
      if (!await api.confirm('Apply '+name+' to the current engine configuration?')) return;
      store.set({settings:await invoke('preset_apply',{name})}); store.record('Preset applied: '+name);
    }),
    reset:()=>run(async()=>{
      if (!await api.confirm('Restore all engine settings to defaults?')) return;
      store.set({settings:await invoke('settings_reset',{ids:[],every:true})}); store.record('Engine defaults restored.');
    }),
    workspace:api.workspace
  };
  store.subscribe(s=>window.LBViews.render(s,actions));
  for (const [id,method] of [['minimize','minimize'],['maximize','toggleMaximize'],['close','close']])
    document.getElementById(id).addEventListener('click',()=>api.windowAction(method).catch(e=>store.set({message:String(e)})));
  store.set({busy:true});
  (async()=>{
    try {
      await refresh();
      await api.listen('download',p=>store.set({progress:p?.total?Math.round(100*p.done/p.total)+'% downloaded':'Download in progress'}));
      await invoke('ready',{failed:false});
      if (store.get().boot.updates_configured) {
        invoke('update_check').then(release=>store.set({release})).catch(()=>{});
      }
    } catch(e) {
      store.set({message:'Startup failed: '+String(e)});
      await invoke('ready',{failed:true}).catch(()=>{});
    } finally { store.set({busy:false}); }
  })();
})();
