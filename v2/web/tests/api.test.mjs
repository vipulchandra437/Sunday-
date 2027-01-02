import test from 'node:test';
import assert from 'node:assert/strict';
import {parseTask, loadTasks, request, ApiError} from '../.test-build/api.js';

const id='a'.repeat(32);
const preview={task_id:id,simulation_only:true,state:'preview',plan:{action:'app.focus',target:'Calculator'},expires_in_seconds:120,verified:false,result:null};
const completed={...preview,state:'completed',verified:true,result:{focused:'Calculator'}};
const reply=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{'content-type':'application/json'}});
test('accepts a preview and a verified simulated focus receipt',()=>{
  assert.equal(parseTask(preview).state,'preview');
  assert.equal(parseTask(completed).result.focused,'Calculator');
});
test('accepts only the known simulated list receipt',()=>{
  const list={...completed,plan:{action:'window.list',target:null},result:{apps:['Calculator','Notepad']}};
  assert.equal(parseTask(list).verified,true);
  for(const apps of [['Calculator'],['Calculator','Calculator'],['Calculator','Notepad','Explorer']]){
    assert.throws(()=>parseTask({...list,result:{apps}}));
  }
});
test('rejects real mode, malformed identifiers, unknown actions and targets',()=>{
  for(const change of [{simulation_only:false},{task_id:'../../health'},{plan:{action:'system.restart',target:null}},{plan:{action:'app.focus',target:'Explorer'}},{state:'unknown'},{expires_in_seconds:-1}]){
    assert.throws(()=>parseTask({...preview,...change}));
  }
});
test('rejects unverified success and premature receipts',()=>{
  assert.throws(()=>parseTask({...completed,verified:false}));
  assert.throws(()=>parseTask({...completed,result:{focused:'Notepad'}}));
  assert.throws(()=>parseTask({...preview,result:{focused:'Calculator'}}));
});
test('relative API request carries bearer and no cookie or redirect',async(t)=>{
  t.mock.method(globalThis,'fetch',async(path,options)=>{
    assert.equal(path,'/tasks/preview');
    assert.equal(options.method,'POST');
    assert.equal(options.credentials,'omit');
    assert.equal(options.redirect,'error');
    assert.equal(options.cache,'no-store');
    assert.equal(options.headers.Authorization,'Bearer ephemeral-test');
    assert.deepEqual(JSON.parse(options.body),{command:'focus calculator'});
    return reply(preview);
  });
  assert.deepEqual(await request('ephemeral-test','/tasks/preview',new AbortController().signal,{command:'focus calculator'}),preview);
});
test('blocks external and unvalidated paths before fetch',async(t)=>{
  const mock=t.mock.method(globalThis,'fetch',()=>{throw Error('should not fetch')});
  for(const path of ['https://example.com/tasks','//example.com/tasks','/tasks/../health','/tasks/unknown/simulate','/tasks?token=secret']) {
    await assert.rejects(request('token',path,new AbortController().signal),/Invalid API path/);
  }
  assert.equal(mock.mock.callCount(),0);
});
test('failure response never exposes arbitrary server detail',async(t)=>{
  t.mock.method(globalThis,'fetch',async()=>reply({detail:'secret from server'},422));
  await assert.rejects(request('token','/tasks/preview',new AbortController().signal,{}),e=>e instanceof ApiError && e.status===422 && !e.message.includes('secret'));
});
test('history rejects duplicate, invalid and excessive records',async(t)=>{
  const mock=t.mock.method(globalThis,'fetch',async()=>reply([preview,preview]));
  await assert.rejects(loadTasks('token',new AbortController().signal),/Duplicate/);
  mock.mock.mockImplementation(async()=>reply([preview,{...preview,simulation_only:false}]));
  await assert.rejects(loadTasks('token',new AbortController().signal),/Invalid/);
  mock.mock.mockImplementation(async()=>reply(Array(10001).fill(preview)));
  await assert.rejects(loadTasks('token',new AbortController().signal),/Invalid/);
});
