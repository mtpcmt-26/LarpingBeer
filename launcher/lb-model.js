// SPDX-License-Identifier: MIT
// Pure presentation rules shared by the launcher and its regression tests.
'use strict';
(function(root){
  const model={
    launchAvailable(boot,engines){
      const selected=engines?.[engines.active];
      return !!(boot?.game_ok && selected?.installed && !selected.old);
    },
    blocked(checks){return (checks||[]).some(check=>check.level==='block');},
    setupAllowed(r){return !!(r?.cpu_ok&&r?.writable&&Number.isFinite(r.free_gib)&&r.free_gib>=1);},
    verdict(value){
      if(!value)return 'Unknown';
      const labels={ok:'Supported',no_engine:'Engine unavailable',no_nvidia:'NVIDIA GPU required',gpu_old:'GPU too old'};
      return labels[value]||'Unverified';
    },
    checkLabel(code){
      const labels={running:'Game already running',other_running:'Another launcher is running',gpu:'Graphics support',
        no_nvidia:'NVIDIA graphics required',gpu_old:'Graphics hardware',game_files:'Required game files',
        game_build:'Game build',game_exe_format:'Executable format',game_manifest:'Game version',
        game_manifest_unknown:'Game version',folder:'Game folder',no_engine:'Engine installation',
        engine_files:'Engine dependencies',prepared:'Shader preparation',will_prepare:'Shader preparation',
        nvidia_files:'NVIDIA runtime',driver_profile:'Driver profile',disk:'Available storage',ram:'System memory',
        vram_taken:'Graphics memory',no_rebar:'Resizable BAR'};
      return labels[code]||code.replaceAll('_',' ');
    },
    formatBytes(bytes){
      if(!Number.isFinite(bytes)||bytes<0)return 'Unknown';
      if(bytes<1024)return Math.round(bytes)+' B';
      const units=['KiB','MiB','GiB','TiB','PiB'];let n=bytes/1024,i=0;
      while(n>=1024&&i<units.length-1){n/=1024;i++;}
      return n.toFixed(1)+' '+units[i];
    }
  };
  if(typeof module==='object'&&module.exports)module.exports=model;
  else root.LBModel=model;
})(typeof window==='undefined'?globalThis:window);
