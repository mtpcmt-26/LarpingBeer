// SPDX-License-Identifier: MIT
'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const model=require('../launcher/lb-model.js');
test('launch requires a detected game and an installed, current engine',()=>{
  const boot={game_ok:true},engines={active:'classic',classic:{installed:true}};
  assert.equal(model.launchAvailable(boot,engines),true);
  assert.equal(model.launchAvailable({game_ok:false},engines),false);
  assert.equal(model.launchAvailable(boot,{active:'native',native:{installed:true,old:true}}),false);
  assert.equal(model.launchAvailable(boot,{}),false);
  assert.equal(model.launchAvailable(null,null),false);
});
test('only blocking checks prevent a launch',()=>{
  assert.equal(model.blocked([{level:'warn'},{level:'ok'}]),false);
  assert.equal(model.blocked([{level:'block'}]),true);
  assert.equal(model.blocked(null),false);
});
test('storage sizes handle boundaries and invalid values',()=>{
  for(const [n,expected] of [[0,'0 B'],[1023,'1023 B'],[1024,'1.0 KiB'],[1048576,'1.0 MiB'],[-1,'Unknown'],[NaN,'Unknown']])
    assert.equal(model.formatBytes(n),expected);
});

test('setup checks require CPU support, writable storage and free space',()=>{
  const ready={cpu_ok:true,writable:true,free_gib:1};
  assert.equal(model.setupAllowed(ready),true);
  for(const changes of [{cpu_ok:false},{writable:false},{free_gib:0},{free_gib:null}])
    assert.equal(model.setupAllowed({...ready,...changes}),false);
  assert.equal(model.setupAllowed(null),false);
});
