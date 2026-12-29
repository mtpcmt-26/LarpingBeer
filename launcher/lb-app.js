// SPDX-License-Identifier: MIT
'use strict';
(() => {
  const api=window.LBApi,store=window.LBState,invoke=api.invoke.bind(api);
  async function refresh(){
    const [boot,engines]=await Promise.all([invoke('boot',{again:false}),invoke('get_engines')]);
    store.set({boot,engines,settings:null});
  }
  async function run(fn){
    if(store.get().busy)return;
    store.set({busy:true,message:''});
    try{await fn();}catch(e){store.set({message:'Operation failed: '+String(e)});}
    finally{store.set({busy:false,progress:null});}
  }
  async function loadPage(page){
    if(['Play','Diagnostics','Storage','Saves & backups'].includes(page)){
      const native=store.get().engines?.active==='native';
      const detail=page==='Storage'?await invoke('storage_state',{measure:false}):
        page==='Saves & backups'?await invoke('saves_list',{native}):await invoke('get_checks');
      store.set({detail});
    }else if(page==='Graphics'||page==='Performance'){
      if(store.get().engines?.active!=='classic'||!store.get().engines?.classic?.installed)return;
      store.set({settings:await invoke('settings_view')});
    }
  }
  const actions={
    navigate(page){
      if(!LBViews.sections.includes(page)||store.get().busy||store.get().page===page)return;
      store.set({page,message:'',settings:null,detail:null});
      run(()=>loadPage(page));
    },
    reload:()=>run(()=>loadPage(store.get().page)),
    folder:()=>run(async()=>{
      const path=await api.folder();if(!path)return;
      const inspection=await invoke('inspect_game',{path});
      const version=inspection.version||'Unverified';
      const warnings=inspection.warnings.length?'\n\n'+inspection.warnings.join('\n'):'';
      if(!await api.confirmAction('Use this game folder?\n'+inspection.path+'\nVersion: '+version+warnings))return;
      await invoke('set_game',{path:inspection.path});await refresh();store.record('Game folder updated.');
    }),
    play:()=>run(async()=>{
      const checks=await invoke('get_checks');
      if(LBModel.blocked(checks)){
        store.set({message:'Launch blocked. Review Diagnostics for the current checks.'});return;
      }
      if(!await api.confirmAction('Launch the game with the current settings?'))return;
      await invoke('play',{safe:false,clean:false});store.record('Launch requested.');
    }),
    select:key=>run(async()=>{
      if(!['classic','native'].includes(key))throw Error('Unknown engine');
      store.set({engines:await invoke('set_engine',{engine:key})});store.record('Engine selection updated.');
    }),
    check:()=>run(async()=>{
      store.set({release:null});const release=await invoke('update_check');
      store.set({release,message:'Signed release metadata verified.'});
    }),
    launcherUpdate:()=>run(async()=>{
      if(!store.get().release?.launcher_newer)throw Error('No verified launcher update');
      if(await api.confirmAction('Install the verified launcher update and restart?'))await invoke('launcher_update');
    }),
    install:tag=>run(async()=>{
      if(!store.get().release?.manifest?.engines?.some(r=>r.tag===tag))throw Error('Check releases first');
      if(!await api.confirmAction('Download and install '+tag+'?'))return;
      await invoke('engine_install',{tag});await refresh();store.record('Engine installed.');
    }),
    change:(id,value)=>run(async()=>{
      if(!store.get().settings?.rows?.some(r=>r.id===id))throw Error('Unknown setting');
      if(!await api.confirmAction('Apply this setting change?'))return;
      store.set({settings:await invoke('settings_change',{changes:[{id,value}]})});store.record('Setting updated.');
    }),
    preset:name=>run(async()=>{
      if(!store.get().settings?.presets?.some(p=>p.name===name))throw Error('Unknown preset');
      if(!await api.confirmAction('Apply '+name+' to the current engine configuration?'))return;
      store.set({settings:await invoke('preset_apply',{name})});store.record('Preset applied: '+name);
    }),
    reset:()=>run(async()=>{
      if(!await api.confirmAction('Restore all engine settings to defaults?'))return;
      store.set({settings:await invoke('settings_reset',{ids:[],every:true})});store.record('Engine defaults restored.');
    }),
    undo:()=>run(async()=>{
      if(!await api.confirmAction('Undo the last launcher settings change?'))return;
      store.set({settings:await invoke('settings_undo')});store.record('Last settings change undone.');
    }),
    modToggle:(id,on)=>run(async()=>{
      if(!store.get().boot?.mods?.mods?.some(m=>m.id===id))throw Error('Unknown mod');
      if(!await api.confirmAction((on?'Enable':'Disable')+' this managed mod?'))return;
      await invoke('mods_set',{id,on});await refresh();store.record('Mod state updated.');
    }),
    config:(key,value)=>run(async()=>{
      if(!['reduced_motion','check_updates','close_to_game','ui_quality'].includes(key))throw Error('Unknown preference');
      const boot=store.get().boot;
      const config=await invoke('save_config',{config:{...boot.config,[key]:value}});
      store.set({boot:{...boot,config}});store.record('Preference updated.');
    }),
    measure:()=>run(async()=>{store.set({detail:await invoke('storage_state',{measure:true})});}),
    backup:()=>run(async()=>{
      if(!await api.confirmAction('Create a backup of the selected Classic storage and saves? Existing files are left in place.'))return;
      const path=await invoke('storage_do',{what:'backup',path:''});
      store.record(path?'Backup created: '+path:'No data was available to back up.');
    }),
    workspace:api.workspace
  };
  store.subscribe((s,patch)=>LBViews.render(s,actions,patch));
  document.getElementById('cancel-transfer').addEventListener('click',()=>invoke('cancel_download').catch(e=>store.set({message:String(e)})));
  for(const [id,method] of [['minimize','minimize'],['maximize','toggleMaximize'],['close','close']])
    document.getElementById(id).addEventListener('click',()=>api.windowAction(method).catch(e=>store.set({message:String(e)})));
  document.querySelector('.masthead').addEventListener('mousedown',e=>{
    if(e.button===0&&!e.target.closest('button'))api.windowAction('startDragging').catch(()=>{});
  });
  LBViews.render(store.get(),actions);
  store.set({busy:true});
  (async()=>{
    try{
      await refresh();
      await api.listen('download',p=>store.set({progress:p?.total?Math.round(100*p.done/p.total)+'% downloaded':'Download in progress'}));
      await invoke('ready',{failed:false});
      if(store.get().boot.updates_configured && store.get().boot.config?.check_updates)
        invoke('update_check').then(release=>store.set({release})).catch(()=>{});
    }catch(e){
      store.set({message:'Startup failed: '+String(e)});
      await invoke('ready',{failed:true}).catch(()=>{});
    }finally{store.set({busy:false});}
  })();
})();
