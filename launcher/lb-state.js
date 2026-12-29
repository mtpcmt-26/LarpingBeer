// SPDX-License-Identifier: MIT
'use strict';
window.LBState = (() => {
  const state = { page:'Home', boot:null, engines:null, settings:null, release:null, busy:false, message:'', activity:[], progress:null, detail:null, setupStep:'welcome', pending:null, found:[], bundle:false, requirements:null, errorDetail:'' };
  const subscribers = new Set();
  const emit = patch => subscribers.forEach(fn => fn(state, patch));
  return {
    get: () => state,
    set(patch) { Object.assign(state, patch); emit(patch); },
    subscribe(fn) { subscribers.add(fn); return () => subscribers.delete(fn); },
    record(message) { state.activity = [message, ...state.activity].slice(0, 8); state.message = message; emit({message}); }
  };
})();
