'use strict';
const $ = id => document.getElementById(id);
let key = '', pending = false, generation = 0;
function lock() {
  generation++;
  key = '';
  $('login').hidden = false;
  $('lock').hidden = $('panel').hidden = true;
  $('list').replaceChildren();
  $('add').reset();
  $('unlock').reset();
  for (const id of ['notice','summary','loginError']) $(id).textContent = '';
}
function show(accounts) {
  $('login').hidden = true;
  $('panel').hidden = $('lock').hidden = false;
  const count = accounts.filter(a => ['Online','Busy'].includes(a.state)).length;
  $('summary').textContent = count + ' online / ' + accounts.length + ' saved';
  $('list').replaceChildren();
  if (!accounts.length) {
    const empty = document.createElement('div');
    empty.className = 'empty';
    empty.textContent = 'Your first bot will appear here.';
    $('list').append(empty);
  }
  for (const {uid,state} of accounts) {
    const row = document.createElement('div'), info = document.createElement('div');
    const badge = document.createElement('span'), remove = document.createElement('button');
    row.className = 'row item';
    info.textContent = 'UID ' + uid;
    badge.className = 'state ' + state;
    badge.textContent = '● ' + state;
    info.append(badge);
    remove.textContent = 'Remove';
    remove.className = 'remove';
    remove.onclick = () => {
      if (!pending && confirm('Disconnect and remove UID ' + uid + '?')) update('DELETE',{uid});
    };
    row.append(info,remove);
    $('list').append(row);
  }
}
async function update(method='GET', data, silent=false) {
  if (pending) return;
  const active = generation;
  pending = true;
  if (!silent) $('notice').textContent = $('loginError').textContent = '';
  document.querySelectorAll('button:not(#lock)').forEach(b => b.disabled = true);
  try {
    const response = await fetch('/api/accounts', {
      method, headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},
      body:data ? JSON.stringify(data) : undefined, cache:'no-store', redirect:'error',
      signal:AbortSignal.timeout(15000)
    });
    const result = await response.json();
    if (active !== generation) return;
    if (response.status === 401) { lock(); $('loginError').textContent = result.error; return; }
    if (!response.ok) throw new Error(result.error || 'Request failed.');
    show(result.accounts);
    if (method === 'POST') { $('add').reset(); $('notice').textContent = 'Account saved. Check its connection status above.'; }
    if (method === 'DELETE') $('notice').textContent = 'Account removed.';
    if ($('notice').textContent.startsWith('Connection lost')) $('notice').textContent = '';
  } catch (error) {
    if (active === generation) $($('panel').hidden ? 'loginError' : 'notice').textContent =
      error.constructor === Error ? error.message : 'Connection lost. Refresh to check the latest status.';
  } finally {
    pending = false;
    document.querySelectorAll('button').forEach(b => b.disabled = false);
  }
}
$('unlock').onsubmit = e => {
  e.preventDefault();
  if (pending) return;
  key = $('key').value.trim(); $('key').value = ''; update();
};
$('add').onsubmit = e => {
  e.preventDefault();
  if (pending) return;
  const password = $('password').value; $('password').value = '';
  update('POST',{uid:$('uid').value.trim(),password});
};
$('refresh').onclick = () => update();
$('lock').onclick = lock;
window.addEventListener('pagehide',lock);
setInterval(() => { if (!$('panel').hidden && !document.hidden && !pending) update('GET',null,true); },10000);
