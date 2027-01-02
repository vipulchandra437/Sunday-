'use strict';
const byId = id => document.getElementById(id);
let token = '', busy = false;
const setStatus = text => { byId('status').textContent = text; };
function signOut() {
  token = ''; byId('login-panel').hidden = false; byId('test-panel').hidden = true;
  byId('answer').hidden = true; byId('answer').textContent = ''; byId('consent').checked = false;
  byId('password').value = ''; setStatus('Signed out of this tab. Reconnect to run a test.');
}
async function post(path, body, auth) {
  const res = await fetch(path, {method:'POST', redirect:'error', credentials:'omit', cache:'no-store',
    headers:{'Content-Type':'application/json', ...(auth ? {Authorization:'Bearer '+auth}: {})},
    body:JSON.stringify(body), signal:AbortSignal.timeout(35000)});
  if (!res.ok) throw Error('Request refused or unavailable.');
  return res.json();
}
byId('login').addEventListener('submit', async e => {
  e.preventDefault(); if (busy) return; busy=true; byId('sign-in').disabled=true;
  let password=byId('password').value; byId('password').value='';
  try {
    const data=await post('/session',{email:byId('email').value,password});
    if(typeof data.access_token!=='string'||data.access_token.length<16) throw Error();
    token=data.access_token; byId('login-panel').hidden=true; byId('test-panel').hidden=false;
    setStatus('Signed in. Select a synthetic greeting and consent.');
  } catch { signOut(); setStatus('Sign-in refused or unavailable. Check the sandbox account.'); }
  finally { password=''; busy=false; byId('sign-in').disabled=false; }
});
byId('smoke').addEventListener('submit', async e => {
  e.preventDefault(); if (busy||!token||!byId('consent').checked) return;
  busy=true; byId('run').disabled=true; byId('logout').disabled=true; 
  byId('consent').checked=false; byId('answer').hidden=true; byId('answer').textContent='';
  setStatus('Requesting one synthetic greeting...');
  try {
    const result=await post('/smoke',{language:byId('language').value,consent_external:true},token);
    if(result.synthetic_only!==true||typeof result.answer!=='string'||result.model!=='openai/gpt-oss-20b')throw Error();
    byId('answer').textContent=result.answer; byId('answer').hidden=false;
    setStatus('Synthetic provider response received. No computer action performed.');
  } catch { setStatus('Test refused or unavailable. No automatic retry; a reservation may have been consumed.'); }
  finally { busy=false; byId('run').disabled=false; byId('logout').disabled=false; }
});
byId('logout').addEventListener('click', signOut);
