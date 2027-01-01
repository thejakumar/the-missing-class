// Talks to the three database functions. Every failure is silent: a lesson never depends on the database.
window.tmcdb = (() => {
  const c = window.TMC || {}, on = !!(c.url && c.key);
  const device = () => {
    try { let d = localStorage.getItem('tmc-device'); if (!d) localStorage.setItem('tmc-device', d = crypto.randomUUID()); return d; }
    catch (e) { return null; }
  };
  const call = async (fn, body) => {
    if (!on) return null;
    try {
      const r = await fetch(`${c.url}/rest/v1/rpc/${fn}`, { method: 'POST', headers: { apikey: c.key, 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(6000) });
      return r.ok ? await r.json() : null;
    } catch (e) { return null; }
  };
  return {
    stats: day => call('tmc_stats', { p_day: day }),
    guess: (day, choice) => { const d = device(); return d ? call('tmc_guess', { p_day: day, p_choice: choice, p_device: d }) : Promise.resolve(null); },
    finish: day => { const d = device(); return d ? call('tmc_finish', { p_day: day, p_device: d }) : Promise.resolve(null); },
    // Say nothing until there are enough guesses to mean something.
    line: s => { const n = s ? Number(s.yes) + Number(s.no) : 0; return n >= 10 ? `${Math.round(100 * s.no / n)}% of ${n} learners guessed no.` : ''; }
  };
})();
