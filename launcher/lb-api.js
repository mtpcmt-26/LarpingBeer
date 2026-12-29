// SPDX-License-Identifier: MIT
'use strict';
window.LBApi = Object.freeze({
  invoke(command, args = {}) { return window.__TAURI__.core.invoke(command, args); },
  confirmAction(message) {
    const dialog=document.getElementById('confirm');
    document.getElementById('confirm-text').textContent=message;
    dialog.returnValue='cancel';
    return new Promise(resolve=>{
      dialog.addEventListener('close',()=>resolve(dialog.returnValue==='ok'),{once:true});
      dialog.showModal();
    });
  },
  async folder() { return window.__TAURI__.dialog.open({ directory: true, multiple: false }); },
  windowAction(action) { return window.__TAURI__.window.getCurrentWindow()[action](); },
  listen(event, fn) { return window.__TAURI__.event.listen(event, e => fn(e.payload)); },
  workspace(section) {
    const allowed = new Set(['graphics','performance','versions','mods','saves','storage','diag','settings']);
    if (!allowed.has(section)) throw Error('Unknown workspace');
    location.href = 'workspace.html?section=' + encodeURIComponent(section);
  }
});
