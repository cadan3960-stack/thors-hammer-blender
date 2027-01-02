/* Only in the Android app, loaded right after app.js: saving, sharing and the back button. Main.java is the other half. */
(() => {
  const N = window.BounceApp; if (!N) return; const $ = s => document.querySelector(s), TYPE = { mp3: 'audio/mpeg', wav: 'audio/wav', zip: 'application/zip', json: 'application/json', mp4: 'video/mp4', webm: 'video/webm' }, STEP = 786432; // a multiple of 3, so the pieces join up
  const b64 = b => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result.slice(r.result.indexOf(',') + 1)); r.onerror = no; r.readAsDataURL(b); });
  let busy = false;
  App.native = {
    async save(name, blob) {
      if (busy) return App.toast('Another file is still being saved.'); busy = true; const type = TYPE[name.split('.').pop()] || 'application/octet-stream'; let uri = '';
      try { if (N.begin(name, type)) { let ok = true; for (let i = 0; ok && i < blob.size; i += STEP) ok = N.write(await b64(blob.slice(i, i + STEP))); if (ok) uri = N.end(); } } catch (e) { console.error(e); } busy = false;
      if (!uri) return App.toast('The file could not be saved. Check that the phone has free space.', 6000);
      setTimeout(() => { const d = App.dialog('<div class="b"><h2>Saved</h2><p></p><div class="grp end"><button class="soft" data-n="ok">Done</button><button class="cta" data-n="go">Share it</button></div></div>'); d.querySelector('p').textContent = `${name} is in your Downloads, in the Bouncehouse folder.`; d.onclick = e => { const k = e.target.dataset.n; if (k === 'go') N.share(uri, type); if (k) d.close(); }; }, 250);
    },
    /* true if the back button closed something, false if it should leave the app */
    back() {
      const d = $('#dlg'), esc = () => dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }));
      if (d.open) { if (!d.dataset.busy && d.dispatchEvent(new Event('cancel', { cancelable: true }))) d.close(); return true; }
      if (!$('#sing').hidden) { esc(); return true; } if (!$('#home').hidden) return false;
      if (App.panel) { App.panel = null; App.renderPanel(); App.renderTL(); App.renderDock(); return true; } App.fns.home(); return true;
    } };
  let was = null; setInterval(() => { const on = !!(App.eng && (App.eng.playing || App.eng.rec) || App.fns.splitting?.()); if (on !== was) N.awake(was = on); }, 1000); // the screen stays on while something plays, records or splits
})();
