// Sign in with Google, the member's own details, and the locked bonuses.
// The Supabase library and Google's button load only when someone opens sign-in or is already signed in.
window.tmcme = (() => {
  const c = window.TMC || {}, KEY = 'tmc-auth', root = document.documentElement;
  const el = (t, p = {}, ...kids) => { const n = Object.assign(document.createElement(t), p); n.append(...kids); return n; };
  const read = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const load = src => new Promise((ok, no) => { const s = el('script', { src, onload: ok, onerror: () => { s.remove(); no(new Error('Could not load ' + src)); } }); document.head.append(s); });
  const first = m => ((m && m.name) || '').trim().split(/\s+/)[0] || 'friend';
  let sb, me = null, dlg, body, lastNonce;

  const client = async () => {
    if (sb) return sb;
    if (!window.supabase) await load('vendor/supabase-2.121.0.js');
    return sb = window.supabase.createClient(c.url, c.key, { auth: { storageKey: KEY, detectSessionInUrl: false } });
  };
  const rpc = async (fn, args) => { const { data, error } = await (await client()).rpc(fn, args); if (error) throw error; return data; };

  const localDays = () => { const d = []; for (let i = 1; i <= 60; i++) if (read('tmc-done-' + i)) d.push(i); return d; };
  const clearDays = () => { try { for (let i = 1; i <= 60; i++) localStorage.removeItem('tmc-done-' + i); } catch (e) {} };
  const set = m => {
    me = m;
    root.toggleAttribute('data-member', !!m);
    if (m) try { m.days.forEach(d => localStorage.setItem('tmc-done-' + d, '1')); } catch (e) {}
    const b = document.getElementById('me'); if (b) b.textContent = m ? 'Hi, ' + first(m) : 'Sign in';
    document.dispatchEvent(new CustomEvent('tmc-member', { detail: m }));
  };
  const join = async () => set(await rpc('tmc_join', { p_days: localDays() }));

  // ---- the sign-in window
  const show = (...kids) => {
    if (!dlg) {
      body = el('div');
      const x = el('button', { type: 'button', className: 'x', textContent: '\u00d7', onclick: () => dlg.close() }); x.setAttribute('aria-label', 'Close');
      dlg = el('dialog', { className: 'mdl box' }, x, body);
      dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
      document.body.append(dlg);
    }
    body.replaceChildren(...kids);
    const h = body.querySelector('h2'); if (h) { h.id = 'mdl-h'; dlg.setAttribute('aria-labelledby', 'mdl-h'); }
    if (!dlg.open) dlg.showModal();
  };
  const say = (h, ...ps) => [el('h2', { textContent: h }), ...ps.map(t => typeof t === 'string' ? el('p', { textContent: t }) : t)];

  const nonce = async () => {
    const raw = btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(32))));
    const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(raw));
    return [raw, [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('')];
  };
  const gotCredential = async r => {
    show(...say('One second...', 'Nori is writing your name down.'));
    try {
      const { error } = await (await client()).auth.signInWithIdToken({ provider: 'google', token: r.credential, nonce: lastNonce });
      if (error) throw error;
      await join();
      show(...say(`Hi, ${first(me)}!`, `You're learner number ${me.number}. Nori won't forget you now.`), el('button', { type: 'button', className: 'btn', textContent: 'Keep learning', onclick: () => dlg.close() }));
    } catch (e) { console.warn(e); show(...say("That didn't work", 'Nothing was saved. Please try again.'), el('button', { type: 'button', className: 'btn', textContent: 'Try again', onclick: signIn })); }
  };
  const signIn = async () => {
    const spot = el('div', { className: 'gbtn' }), note = el('p', { className: 'fine' });
    note.append('Free, and only you can see your details here, apart from the channel owner. We keep your name, email, visits and finished days. ', el('a', { href: 'privacy.html', textContent: 'Privacy' }));
    show(...say("Nori doesn't know your name yet", 'Day 1 shows that an AI only knows what you tell it. So tell it.'),
      el('ul', {}, ...['Unlock the Day 1 bonus: an AI that remembers you', 'Find out your learner number', 'Keep your finished days on every device'].map(t => el('li', { textContent: t }))), spot, note);
    if (!c.google || !window.isSecureContext) { spot.append(el('b', { textContent: 'Sign-in opens soon.' })); return; }
    try {
      if (!(window.google && google.accounts)) await load('https://accounts.google.com/gsi/client');
      const [raw, hashed] = await nonce(); lastNonce = raw;
      google.accounts.id.initialize({ client_id: c.google, callback: gotCredential, nonce: hashed });
      google.accounts.id.renderButton(spot, { theme: 'filled_black', size: 'large', text: 'continue_with', shape: 'pill' });
      client().catch(() => {});
    } catch (e) { spot.append(el('b', { textContent: "Google's button didn't load. Check your connection or ad blocker, then try again." })); }
  };
  const account = () => {
    const n = me.days.length;
    const out = el('button', { type: 'button', className: 'btn w', textContent: 'Sign out', onclick: async () => { try { await (await client()).auth.signOut({ scope: 'local' }); } catch (e) {} clearDays(); set(null); dlg.close(); } });
    const del = el('button', { type: 'button', className: 'lnk', textContent: 'Delete my account', onclick: () => show(
      ...say('Delete your account?', 'This removes your name, email, learner number and finished days for good.'),
      el('div', { className: 'row' }, el('button', { type: 'button', className: 'btn w', textContent: 'Keep it', onclick: account }),
        el('button', { type: 'button', className: 'btn', textContent: 'Delete it', onclick: async e => {
          e.target.disabled = true;
          try { await rpc('tmc_leave'); } catch (x) { return show(...say("That didn't work", 'Your account is still here. Please try again later.')); }
          try { await (await client()).auth.signOut({ scope: 'local' }); } catch (x) {}
          clearDays(); set(null); show(...say('All gone', 'Your account and everything stored with it is deleted.'));
        } }))) });
    show(...say(`Hi, ${first(me)}!`, `Learner number ${me.number}. ${n} of 60 days done.`, `Signed in as ${me.email}.`), el('div', { className: 'row' }, out, del));
  };

  // ---- locked bonus on a lesson page: <div data-bonus="1">
  const bonus = async box => {
    const inn = box.querySelector('.un'), lock = box.querySelector('.lk');
    if (!me) { inn.replaceChildren(); inn.hidden = true; lock.hidden = false; return; }
    try {
      const b = await rpc('tmc_bonus', { p_day: Number(box.dataset.bonus) }); if (!b) return;
      const code = el('code', { textContent: b.code }), pre = el('pre', { tabIndex: 0 }, code), cp = el('button', { type: 'button', textContent: 'Copy' });
      cp.onclick = async () => { try { await navigator.clipboard.writeText(b.code); cp.textContent = 'Copied'; } catch (e) { cp.textContent = 'Press Ctrl+C'; getSelection().selectAllChildren(code); } setTimeout(() => cp.textContent = 'Copy', 1800); };
      inn.replaceChildren(el('h3', { textContent: 'Unlocked: ' + b.title }), el('p', { textContent: b.intro }), el('div', { className: 'cp f' }, el('span', { className: 'nm', textContent: b.file }), pre, cp), el('p', { textContent: b.outro }));
      inn.hidden = false; lock.hidden = true;
    } catch (e) { lock.querySelector('p').textContent = "You're signed in, but the bonus didn't load. Refresh the page to try again."; }
  };
  document.addEventListener('tmc-member', () => document.querySelectorAll('[data-bonus]').forEach(bonus));
  document.addEventListener('click', e => { if (e.target.closest('[data-signin]')) me ? account() : signIn(); });

  // Already signed in on this browser? Greet them.
  const ready = (async () => {
    if (!read(KEY)) return;
    try { const { data } = await (await client()).auth.getSession(); if (data.session) await join(); } catch (e) { console.warn(e); }
  })();
  return { ready, get me() { return me; }, done: day => me ? rpc('tmc_join', { p_days: [day] }).then(set, () => {}) : Promise.resolve() };
})();
