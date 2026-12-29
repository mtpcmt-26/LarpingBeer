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
