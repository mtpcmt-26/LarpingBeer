// SPDX-License-Identifier: MIT
// Browser-only fixture for testing the launcher without accessing user data.
(() => {
  const rows=Array.from({length:180},(_,i)=>({
    id:'graphics.option'+i,label:'Graphics option '+i,about:'Fixture setting '+i,
    group:'graphics',kind:'choice',choices:['off','on'],value:'off'
  }));
  const settings={rows,presets:[{name:'Balanced'},{name:'Quality'}],preset:'Balanced',
    running:false,pipeline:[{key:'Upscaling',gives:'Balanced',state:'on'}]};
  const boot={version:'test',game_ok:true,updates_configured:false,ui_light:false,
    config:{game_dir:'C:\\Games\\Example',engine:'classic',ui_quality:'auto'},
    pc:{cpu:'Example 8-core CPU',card:{name:'Example GPU'},ram_mb:32768,width:2560,height:1440},
    mods:{mods:[{id:'example',name:'Example mod',on:true}]}};
  const engines={active:'classic',classic:{installed:true,version:'test'},native:{installed:false}};
  const calls=[];
  window.LBFixture={calls,settings,boot,engines,picked:null,inspectionWarnings:[],found:[]};
  window.__TAURI__={
    core:{async invoke(command,args={}){
      calls.push({command,args});
      switch(command){
        case 'boot':return structuredClone(boot);
        case 'get_engines':return structuredClone(engines);
        case 'set_engine':engines.active=args.engine;return structuredClone(engines);
        case 'settings_view':return structuredClone(settings);
        case 'settings_change':
          for(const change of args.changes){
            const row=rows.find(r=>r.id===change.id);if(row)row.value=change.value;
          }
          return structuredClone(settings);
        case 'preset_apply':settings.preset=args.name;return structuredClone(settings);
        case 'settings_reset':case 'settings_undo':return structuredClone(settings);
        case 'bundled_status':return {available:true,cpu_ok:true,writable:true,free_gib:20,graphics:'ok'};
        case 'find_game':return structuredClone(LBFixture.found);
        case 'bundled_install':engines.classic={installed:true,version:'3.0.0'};engines.active='classic';return structuredClone(engines);
        case 'inspect_game':return {path:args.path,version:'1.0.2.1',expected_version:'1.0.2.1',warnings:[...LBFixture.inspectionWarnings]};
        case 'set_game':boot.config.game_dir=args.path;boot.game_ok=true;return args.path;
        case 'save_config':boot.config=structuredClone(args.config);return structuredClone(boot.config);
        case 'mods_set':boot.mods.mods[0].on=args.on;return [];
        case 'get_checks':return [{code:'gpu',level:'ok',value:'Example GPU'}];
        case 'saves_list':return {slots:[],copies:[],other:[]};
        case 'storage_state':return {caches:[],saves:{exists:false},settings:{exists:false},settings_toml:{exists:false}};
        case 'storage_do':return 'C:\\Backups\\example.zip';
        default:return null;
      }
    }},
    dialog:{async open(){return LBFixture.picked;}},
    event:{async listen(){return ()=>{};}},
    window:{getCurrentWindow(){return {async minimize(){},async toggleMaximize(){},async close(){},async startDragging(){}};}}
  };
})();
