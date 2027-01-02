'use strict';
const byId = id => document.getElementById(id);
let token = '', active = null;
const setStatus = text => { byId('status').textContent = text; };
function signOut() {
  const pending = active;
  active = null;
  if (pending) pending.abort();
  token = ''; byId('login-panel').hidden = false; byId('test-panel').hidden = true;
  byId('answer').hidden = true; byId('answer').textContent = ''; byId('consent').checked = false;
  byId('password').value = ''; byId('sign-in').disabled = false; byId('run').disabled = false;
  setStatus(pending
    ? 'Signed out of this tab. A dispatched request may still finish and consume quota.'
    : 'Signed out of this tab. Reconnect to run a test.');
}
async function post(path, body, auth, controller) {
  const res = await fetch(path, {method:'POST', redirect:'error', credentials:'omit', cache:'no-store',
    headers:{'Content-Type':'application/json', ...(auth ? {Authorization:'Bearer '+auth}: {})},
    body:JSON.stringify(body), signal:AbortSignal.any([controller.signal, AbortSignal.timeout(35000)])});
  if (!res.ok) throw Error('Request refused or unavailable.');
  return res.json();
}
byId('login').addEventListener('submit', async e => {
  e.preventDefault(); if (active) return;
  const controller = new AbortController();
  active = controller; byId('sign-in').disabled = true;
  let password = byId('password').value; byId('password').value = '';
  try {
    const data = await post('/session',{email:byId('email').value,password},'',controller);
    if (active !== controller) return;
    if (typeof data.access_token !== 'string' || data.access_token.length < 16) throw Error();
    token = data.access_token; byId('login-panel').hidden = true; byId('test-panel').hidden = false;
    setStatus('Signed in. Select a synthetic greeting and consent.');
  } catch {
    if (active === controller) {
      signOut(); setStatus('Sign-in refused or unavailable. Check the sandbox account.');
    }
  } finally {
    password = '';
    if (active === controller) { active = null; byId('sign-in').disabled = false; }
  }
});
byId('smoke').addEventListener('submit', async e => {
  e.preventDefault(); if (active || !token || !byId('consent').checked) return;
  const controller = new AbortController();
  active = controller; byId('run').disabled = true;
  byId('consent').checked = false; byId('answer').hidden = true; byId('answer').textContent = '';
  setStatus('Requesting one synthetic greeting...');
  try {
    const result = await post('/smoke',{language:byId('language').value,consent_external:true},token,controller);
    if (active !== controller) return;
    if (result.synthetic_only !== true || typeof result.answer !== 'string' ||
        result.model !== 'openai/gpt-oss-20b') throw Error();
    byId('answer').textContent = result.answer; byId('answer').hidden = false;
    setStatus('Synthetic provider response received. No computer action performed.');
  } catch {
    if (active === controller) setStatus('Test refused or unavailable. No automatic retry; a reservation may have been consumed.');
  } finally {
    if (active === controller) { active = null; byId('run').disabled = false; }
  }
});
byId('logout').addEventListener('click', signOut);
