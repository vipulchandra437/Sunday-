// Dependency-free UI state harness, not a real browser or visual acceptance.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';

const source = await readFile(new URL('../src/sunday_v2/smoke_web/smoke.js', import.meta.url), 'utf8');
function harness() {
  const nodes = new Map(), requests = [];
  const node = id => {
    if (!nodes.has(id)) nodes.set(id, {hidden:false, disabled:false, checked:false,
      textContent:'', value:'', handlers:{}, addEventListener(event, fn){this.handlers[event]=fn}});
    return nodes.get(id);
  };
  const context = {document:{getElementById:node}, AbortSignal, AbortController,
    fetch(path, options) {
      let resolve, reject;
      const pending = new Promise((yes,no)=>{resolve=yes;reject=no});
      requests.push({path, options, resolve:data=>resolve({ok:true,json:async()=>data}),reject});
      return pending; // intentionally ignores abort, simulates late network responses
    }};
  vm.runInNewContext(source, context);
  const submit = id => node(id).handlers.submit({preventDefault(){}});
  return {node,requests,submit,logout:()=>node('logout').handlers.click()};
}
async function login(h, token='synthetic-test-token') {
  h.node('email').value='synthetic@example.invalid';
  h.node('password').value='test-password';
  const pending = h.submit('login');
  h.requests.at(-1).resolve({access_token:token});
  await pending;
}
function smoke(h) {
  h.node('language').value='en';
  h.node('consent').checked=true;
  return h.submit('smoke');
}
const result = {answer:'Hello', model:'openai/gpt-oss-20b', synthetic_only:true};

test('one explicit consent; no automatic retry; only fixed request', async ()=>{
  const h=harness();
  await login(h);
  assert.equal(h.node('password').value,'');
  const pending=smoke(h);
  assert.equal(h.requests.length,2);
  assert.equal(h.node('consent').checked,false);
  assert.equal(h.requests[1].options.headers.Authorization,'Bearer synthetic-test-token');
  assert.deepEqual(JSON.parse(h.requests[1].options.body),{language:'en',consent_external:true});
  h.requests[1].reject(Error('synthetic failure'));
  await pending;
  assert.match(h.node('status').textContent,/No automatic retry/);
  await h.submit('smoke');
  assert.equal(h.requests.length,2);
});
test('sign-out available in flight; late response cannot restore display', async ()=>{
  const h=harness();
  await login(h);
  const pending=smoke(h), request=h.requests.at(-1);
  assert.equal(h.node('logout').disabled,false);
  h.logout();
  assert.equal(request.options.signal.aborted,true);
  assert.equal(h.node('test-panel').hidden,true);
  assert.match(h.node('status').textContent,/may.*consume/i);
  request.resolve(result);
  await pending;
  assert.equal(h.node('answer').hidden,true);
  assert.equal(h.node('answer').textContent,'');
  assert.match(h.node('status').textContent,/Signed out/);
});
test('old completion cannot unlock or overwrite a newer sign-in', async ()=>{
  const h=harness();
  await login(h);
  const old=smoke(h), request=h.requests.at(-1);
  h.logout();
  h.node('email').value='synthetic@example.invalid';
  h.node('password').value='test-password';
  const next=h.submit('login'), newRequest=h.requests.at(-1);
  request.resolve(result);
  await old;
  assert.equal(h.node('sign-in').disabled,true);
  assert.equal(h.node('answer').hidden,true);
  newRequest.resolve({access_token:'new-synthetic-token'});
  await next;
  const pending=smoke(h);
  assert.equal(h.requests.at(-1).options.headers.Authorization,'Bearer new-synthetic-token');
  h.requests.at(-1).resolve(result);
  await pending;
  assert.equal(h.node('answer').textContent,'Hello');
});
