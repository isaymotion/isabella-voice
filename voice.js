/* Shared read-aloud player for Dr. Navarro's study apps (isaymotion.github.io).
   Every app loads this one file from https://isaymotion.github.io/isabella-voice/voice.js; never copy a changed version into an app.
   Two voices: the device's built-in voice (default, works offline) and Isabella (recorded clips in audio/, streamed one section at a time).
   A clip plays only when its text hash matches the app's current text; otherwise that section is read by the device voice.

   App side:
     IsabellaVoice.init({ app:'stahl', get:function(key, dflt){}, set:function(key, value){}, tabbar:'.tabbar' })
       optional audioBase:'https://isaymotion.github.io/<audio repo>/' when an app's clips live in another repo (default: this one)
       a manifest may also hold bases:{ 'ch28/guide':'https://isaymotion.github.io/<second audio repo>/' } for tracks kept in a second repo
     IsabellaVoice.play({ key:'ch09/guide', title:'Chapter 9 study guide', sections:[{ id, title, href, items:['text', ...] }] }, startIndex)
     IsabellaVoice.toggle(track)   play, or pause/resume when that track is already open
     IsabellaVoice.settings()      the voice and speed sheet */
(function () {
  'use strict';
  if (window.IsabellaVoice) return;
  var me = document.currentScript, BASE = window.ISABELLA_VOICE_BASE || (me && me.src ? me.src.replace(/[^\/]*$/, '') : 'https://isaymotion.github.io/isabella-voice/');

  /* ---------- how text is spoken (device voice and recordings) ---------- */
  function say(s) {
    return String(s == null ? '' : s)
      .replace(/\s*\((?:see )?(?:Figures?|Tables?)\s[^()]*\)/g, '')
      .replace(/^(?:Figures?|Tables?) [\d\-–, and]+(?: and [\d\-–]+)?(?: \([^)]*\))?:\s*/, '')
      .replace(/5-?HT(\d)([A-Z])\/([A-Z])/g, '5HT$1$2 and 5HT$1$3')
      .replace(/α2δ/g, 'alpha 2 delta').replace(/α/g, 'alpha ').replace(/β/g, 'beta ').replace(/γ/g, 'gamma ').replace(/δ/g, 'delta ').replace(/κ/g, 'kappa ').replace(/μ/g, 'mew ')
      .replace(/\bA(beta|delta) /g, 'A $1 ')
      .replace(/\be\.g\.,?/g, 'for example,').replace(/\bi\.e\.,?/g, 'that is,').replace(/\betc\./g, 'and so on.').replace(/\bvs\.?(?=\s)/g, 'versus')
      .replace(/\s*↔\s*/g, ', linked to ').replace(/\s*→\s*/g, ', to ').replace(/\s*↑\s*/g, ' increased ').replace(/\s*↓\s*/g, ' decreased ')
      .replace(/\s=\s/g, ' means ').replace(/≥\s*/g, 'at least ').replace(/≤\s*/g, 'at most ').replace(/\s*±\s*/g, ' plus or minus ')
      .replace(/(\d)\s*[–-]\s*(?=\d)/g, '$1 to ').replace(/(\d)%/g, '$1 percent')
      .replace(/\bmg\/d(?:ay)?\b/g, 'milligrams a day').replace(/\bmg\b/g, 'milligrams')
      .replace(/\band\/or\b/g, 'and or').replace(/\b([A-Z])\/([A-Z])\b/g, '$1 and $2').replace(/([a-z])\/(?=[a-z])/g, '$1, ').replace(/–/g, ', ').replace(/\s*—\s*/g, ', ')
      .replace(/[“”"]/g, '').replace(/\s+-/g, ' ').replace(/ ([,.;:!?)])/g, '$1').replace(/-(?=\s)/g, '').replace(/([a-z]) -/g, '$1 ')
      .replace(/\s+/g, ' ').trim().replace(/([^.!?:;,])$/, '$1.');
  }
  function hash(items) {   // FNV-1a over the app's own text: changes when the wording changes
    var s = items.join('\n'), h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
    return ('0000000' + h.toString(16)).slice(-8);
  }
  function chunks(items) {   // short pieces: long utterances are cut off on some phones, and rewind steps by piece
    var out = [];
    items.forEach(function (it) {
      var cur = '';
      /* A sentence ends at . ! ? ; (and any closing quote or bracket) followed by a space, so "0.5" and "tired.’" stay whole. Every character is kept. */
      (say(it).match(/[^]*?[.!?;]+[’'”")\]]*(?=\s|$)|[^]+$/g) || []).forEach(function (p) {
        if (cur && (cur + p).length > 200) { out.push(cur.trim()); cur = ''; }
        cur += p;
      });
      if (cur.trim()) out.push(cur.trim());
    });
    return out;
  }

  /* ---------- state ---------- */
  var cfg = { app: '', get: function (k, d) { return d; }, set: function () {}, tabbar: '.tabbar' };
  var manifest = null, manifestP = null;
  var st = { track: null, i: 0, playing: false, mode: 'device', pieces: [], p: 0, note: '', loading: false, run: 0 };
  var audio = null, synth = window.speechSynthesis || null, bar, sheet, lastFocus, watchdog;
  var SPEEDS = [0.8, 0.9, 1, 1.15, 1.3, 1.5];
  function voice() { return cfg.get('voice', 'device') === 'isabella' ? 'isabella' : 'device'; }
  function speed() { var v = +cfg.get('voiceSpeed', 1); return SPEEDS.indexOf(v) > -1 ? v : 1; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function loadManifest() {
    if (manifest) return Promise.resolve(manifest);
    if (!manifestP) manifestP = fetch((cfg.audioBase || BASE) + 'audio/' + cfg.app + '/manifest.json').then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (m) { manifest = m && m.tracks ? m : null; if (!manifest) manifestP = null; return manifest; }, function () { manifestP = null; return null; });
    return manifestP;
  }
  function clip(track, sec) {
    var t = manifest && manifest.tracks[track.key], c = t && t[sec.id], h = c && hash(sec.items);
    return c && c[0] === h ? ((manifest.bases && manifest.bases[track.key]) || cfg.audioBase || BASE) + 'audio/' + cfg.app + '/' + track.key + '/' + sec.id + '-' + h + '.mp3' : null;
  }
  function recorded(track) { return !!track && track.sections.some(function (s) { return clip(track, s); }); }

  /* ---------- device voice ---------- */
  function pickVoice() {
    var vs = synth ? synth.getVoices() : [], gb = vs.filter(function (v) { return /^en[-_]GB/i.test(v.lang); }), en = vs.filter(function (v) { return /^en/i.test(v.lang); });
    function best(list) {
      var m = list.filter(function (v) { return /premium|enhanced|natural/i.test(v.name + v.voiceURI); })[0] ||
        list.filter(function (v) { return /Kate|Serena|Martha|Stephanie|Google UK English Female|Sonia|Hazel|Libby/i.test(v.name); })[0];
      return m || list.filter(function (v) { return v.localService; })[0] || list[0];
    }
    return best(gb) || best(en) || null;
  }
  function stopSounds() {
    st.run++; clearTimeout(watchdog);
    if (synth) synth.cancel();
    if (audio && !audio.paused) audio.pause();
  }
  function speakPiece() {
    if (!st.playing) return;
    if (st.p >= st.pieces.length) return next(true);
    if (!synth || !window.SpeechSynthesisUtterance) { st.playing = false; st.note = 'This browser has no built-in voice.'; return paint(); }
    var run = st.run, u = new SpeechSynthesisUtterance(st.pieces[st.p]), v = pickVoice(), began = false;
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'en-GB';
    u.rate = 0.95 * speed();
    u.onstart = function () { began = true; };
    u.onend = function () { if (run !== st.run) return; st.p++; paint(); speakPiece(); };
    u.onerror = function (e) {
      if (run !== st.run) return;
      if (e.error === 'interrupted' || e.error === 'canceled' || e.error === 'not-allowed') { st.playing = false; st.run++; st.note = 'Paused. Tap play to go on.'; return paint(); }
      st.p++; speakPiece();
    };
    st.utter = u;   // keep a reference: some browsers drop the end event otherwise
    synth.speak(u);
    clearTimeout(watchdog);
    watchdog = setTimeout(function () { if (run === st.run && !began && st.playing) { synth.cancel(); st.run++; st.playing = false; st.note = 'Tap play to go on.'; paint(); } }, 6000);
  }
  function startDevice(from) {
    st.mode = 'device'; st.loading = false;
    if (from != null) st.p = from;
    speakPiece(); paint();
  }

  /* ---------- Isabella (recorded clips) ---------- */
  function player() {
    if (audio) return audio;
    audio = new Audio(); audio.preload = 'auto';   // one element reused, so iPhones let the next section start by itself
    audio.addEventListener('ended', function () { if (st.mode === 'isabella' && st.playing) next(true); });
    audio.addEventListener('timeupdate', progress);
    audio.addEventListener('playing', function () { st.loading = false; paint(); });
    audio.addEventListener('waiting', function () { st.loading = true; paint(); });
    audio.addEventListener('pause', function () { if (st.mode === 'isabella' && st.playing && !audio.ended && !st.switching) { st.playing = false; paint(); } });   // a call, or the lock screen
    audio.addEventListener('play', function () { if (st.mode === 'isabella' && !st.playing) { st.playing = true; paint(); } });
    audio.addEventListener('error', function () { if (st.mode === 'isabella' && audio.getAttribute('src')) fallback(); });
    return audio;
  }
  function fallback() {
    if (st.mode !== 'isabella') return;
    st.note = 'Isabella could not load. Using the device voice.';
    if (st.playing) startDevice(0); else { st.mode = 'device'; st.p = 0; st.loading = false; paint(); }
  }
  function startClip(url) {
    var a = player(), run = st.run;
    st.mode = 'isabella'; st.loading = true; st.switching = true;
    a.src = url; a.defaultPlaybackRate = a.playbackRate = speed();
    var p = a.play();
    st.switching = false;
    if (p && p.catch) p.catch(function (e) {
      if (run !== st.run || !e || e.name === 'AbortError') return;
      if (e.name === 'NotAllowedError') { st.playing = false; st.loading = false; st.note = 'Tap play to go on.'; paint(); } else fallback();
    });
    paint();
  }

  /* ---------- transport ---------- */
  function begin() {   // read section st.i from its start
    stopSounds();
    var sec = st.track.sections[st.i], run = st.run;
    st.pieces = chunks([sec.title].concat(sec.items)); st.p = 0; st.playing = true; st.note = '';
    function go() {
      if (run !== st.run) return;
      var url = voice() === 'isabella' && navigator.onLine !== false ? clip(st.track, sec) : null;
      if (url) return startClip(url);
      if (voice() === 'isabella') st.note = navigator.onLine === false ? 'Offline: using the device voice.' : 'Not recorded yet: using the device voice.';
      startDevice(0);
    }
    if (voice() === 'isabella' && !manifest) { st.loading = true; paint(); loadManifest().then(go); } else go();
    media();
  }
  function play(track, i) { st.track = track; st.i = Math.max(0, Math.min(i || 0, track.sections.length - 1)); mount(); begin(); }
  function pause() {
    if (!st.playing) return;
    st.playing = false;
    if (st.mode === 'isabella') audio.pause(); else { st.run++; clearTimeout(watchdog); synth && synth.cancel(); }
    paint();
  }
  function resume() {
    if (!st.track || st.playing) return;
    st.note = '';
    if (st.mode === 'isabella' && audio && audio.getAttribute('src')) { st.playing = true; var p = audio.play(); if (p && p.catch) p.catch(function () { fallback(); }); paint(); }
    else if (st.done) { st.done = false; begin(); }
    else { st.playing = true; st.run++; startDevice(); }
  }
  function toggle(track) {
    if (!st.track || (track && track.key !== st.track.key)) return track && play(track, 0);
    if (st.playing) pause(); else resume();
  }
  function next(auto) {
    if (st.i >= st.track.sections.length - 1) {
      if (!auto) return;
      stopSounds(); st.playing = false; st.i = 0; st.mode = 'device'; st.done = true; st.p = 0; st.pieces = []; st.note = 'Finished. Play starts again.'; return paint();
    }
    st.i++; begin();
  }
  function prev() { if (st.i > 0) st.i--; begin(); }
  function back() {
    if (st.mode === 'isabella' && audio) { audio.currentTime = Math.max(0, audio.currentTime - 15); return progress(); }
    st.p = Math.max(0, st.p - 1); if (st.playing) { stopSounds(); startDevice(); } else paint();
  }
  function close() {
    stopSounds(); st.track = null; st.playing = false; st.mode = 'device';
    if (audio) { audio.removeAttribute('src'); audio.load(); }
    if (bar) bar.hidden = true;
    document.body.classList.remove('iv-on');
    if ('mediaSession' in navigator) { try { navigator.mediaSession.metadata = null; } catch (e) {} }
    announce();
  }
  function media() {
    if (!('mediaSession' in navigator) || !window.MediaMetadata) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({ title: st.track.sections[st.i].title, artist: st.track.title });
      [['play', resume], ['pause', pause], ['previoustrack', prev], ['nexttrack', function () { next(false); }], ['seekbackward', back]].forEach(function (h) { try { navigator.mediaSession.setActionHandler(h[0], h[1]); } catch (e) {} });
    } catch (e) {}
  }

  /* ---------- bar ---------- */
  var IC = {
    play: '<path d="M8 5l11 7-11 7z" fill="currentColor"/>', pause: '<path d="M7 5h4v14H7zM13 5h4v14h-4z" fill="currentColor"/>',
    prev: '<path d="M6 5h2.4v14H6zM19 5v14L9.5 12z" fill="currentColor"/>', next: '<path d="M15.6 5H18v14h-2.4zM5 5v14l9.500-7z" fill="currentColor"/>',
    back: '<path d="M11 5L5 9.500l6 4.500V11c4 0 6.500 1.800 6.500 4.700 0 1.300-.4 2.300-1 3.300 2-1.200 3-3 3-5.200C19.500 10 16 8 11 8z" fill="currentColor"/>',
    x: '<path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/>'
  };
  function ico(n) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + IC[n] + '</svg>'; }
  function css() {
    if (document.getElementById('iv-css')) return;
    var s = document.createElement('style'); s.id = 'iv-css';
    s.textContent =
      '.iv-bar{position:fixed;z-index:65;left:0;right:0;bottom:var(--iv-tab,0px);background:var(--surface,#fff);color:var(--ink,#1d2621);border-top:1px solid var(--rule,#d5ddd9);box-shadow:0 -8px 26px -14px rgba(0,0,0,.4);font-family:var(--sans,system-ui,sans-serif);transition:bottom .22s;padding:0 max(8px,env(safe-area-inset-right,0px)) 0 max(8px,env(safe-area-inset-left,0px))}' +
      '.iv-bar[hidden],.iv-sheet[hidden]{display:none}' +
      'body.tabbar-hidden .iv-bar,.iv-bar.iv-notab{bottom:0;padding-bottom:env(safe-area-inset-bottom,0px)}' +
      '.iv-prog{height:3px;margin:0 -8px;background:var(--tint,#e5eeea)}.iv-prog i{display:block;height:100%;width:0;background:var(--accent,#1c6e4c)}' +
      '.iv-in{max-width:900px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;gap:0 6px;padding:4px 0 6px}' +
      '.iv-t{flex:1 1 200px;min-width:0;min-height:44px;text-align:left;background:none;border:0;color:inherit;padding:4px 6px;cursor:pointer;font:inherit}' +
      '.iv-t b,.iv-t span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.iv-t b{font-weight:700;font-size:.95rem;line-height:1.35}.iv-t span{font-size:.8rem;line-height:1.35;color:var(--ink-3,#5e6b65)}' +
      '.iv-c{display:flex;align-items:center;justify-content:center;gap:2px}' +
      '.iv-b{width:44px;height:44px;display:grid;place-items:center;border:0;border-radius:50%;background:none;color:inherit;cursor:pointer;padding:0}.iv-b svg{width:24px;height:24px}.iv-b:disabled{opacity:.35;cursor:default}' +
      '.iv-b--main{background:var(--accent,#1c6e4c);color:var(--surface,#fff);margin:0 4px}' +
      '.iv-b--voice{width:auto;border-radius:22px;padding:0 10px;font:700 .82rem/1 var(--sans,system-ui,sans-serif);text-decoration:underline;text-underline-offset:3px}' +
      '.iv-bar :focus-visible,.iv-sheet :focus-visible{outline:3px solid var(--accent,#1c6e4c);outline-offset:2px}' +
      '@media(hover:hover){.iv-b:not(.iv-b--main):hover:not(:disabled){background:var(--tint,#e5eeea)}}' +
      '@media(max-width:560px){.iv-t{flex:1 1 calc(100% - 60px)}.iv-c{flex:1 1 100%;order:3;justify-content:space-between}.iv-b--main{width:48px;height:48px}}' +
      'body.iv-on{padding-bottom:120px}' +
      '.iv-sheet{position:fixed;inset:0;z-index:120;display:grid;place-items:end center;background:rgba(0,0,0,.45);font-family:var(--sans,system-ui,sans-serif)}' +
      '.iv-card{width:min(480px,100%);max-height:85vh;overflow:auto;box-sizing:border-box;background:var(--surface,#fff);color:var(--ink,#1d2621);border-radius:20px 20px 0 0;padding:18px 18px calc(20px + env(safe-area-inset-bottom,0px))}' +
      '@media(min-width:721px){.iv-sheet{place-items:center}.iv-card{border-radius:20px;padding:22px}}' +
      '.iv-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 10px}.iv-head h2{margin:0;font:700 1.2rem/1.3 var(--sans,system-ui,sans-serif)}' +
      '.iv-done{min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--rule,#d5ddd9);background:none;color:inherit;font:700 .95rem/1 var(--sans,system-ui,sans-serif);cursor:pointer}' +
      '.iv-opt{display:flex;gap:12px;align-items:flex-start;padding:12px;margin:0 0 8px;border:1px solid var(--rule,#d5ddd9);border-radius:12px;cursor:pointer}.iv-opt input{width:20px;height:20px;margin:2px 0 0;accent-color:var(--accent,#1c6e4c);flex:none}.iv-opt b{display:block;font-size:1rem}.iv-opt span span{display:block;font-size:.88rem;line-height:1.4;color:var(--ink-2,#3d4a44)}' +
      '.iv-lab{margin:16px 0 8px;font:700 .95rem/1.3 var(--sans,system-ui,sans-serif)}.iv-sp{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}.iv-sp label{position:relative}.iv-sp input{position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0;cursor:pointer}.iv-sp span{display:grid;place-items:center;min-height:44px;border:1px solid var(--rule,#d5ddd9);border-radius:10px;font-weight:600;font-size:.9rem}.iv-sp input:checked+span{background:var(--accent,#1c6e4c);color:var(--surface,#fff);border-color:transparent}.iv-sp input:focus-visible+span{outline:3px solid var(--accent,#1c6e4c);outline-offset:2px}' +
      '.iv-list{list-style:none;margin:0;padding:0}.iv-list button{width:100%;min-height:46px;text-align:left;padding:8px 10px;border:0;border-radius:10px;background:none;color:inherit;font:500 1rem/1.35 var(--sans,system-ui,sans-serif);cursor:pointer}.iv-list [aria-current]{background:var(--tint,#e5eeea);font-weight:700}' +
      '@media(prefers-reduced-motion:reduce){.iv-bar{transition:none}}@media print{.iv-bar,.iv-sheet{display:none!important}body.iv-on{padding-bottom:0}}' +
      'body.is-teaching .iv-bar{display:none}';
    document.head.appendChild(s);
  }
  function place() {
    if (!bar) return;
    var tb = document.querySelector(cfg.tabbar), h = tb && getComputedStyle(tb).display !== 'none' ? tb.offsetHeight : 0;
    bar.classList.toggle('iv-notab', !h);
    bar.style.setProperty('--iv-tab', h + 'px');
  }
  function mount() {
    css();
    if (!bar) {
      bar = document.createElement('div'); bar.className = 'iv-bar'; bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Read aloud');
      bar.innerHTML = '<div class="iv-prog"><i></i></div><div class="iv-in"><button type="button" class="iv-t" data-iv="list" aria-label="Choose a section"><b></b><span aria-live="polite"></span></button>' +
        '<div class="iv-c"><button type="button" class="iv-b iv-b--voice" data-iv="settings" aria-label="Voice and speed">Voice</button>' +
        '<button type="button" class="iv-b" data-iv="prev" aria-label="Previous section">' + ico('prev') + '</button>' +
        '<button type="button" class="iv-b" data-iv="back" aria-label="Go back a little">' + ico('back') + '</button>' +
        '<button type="button" class="iv-b iv-b--main" data-iv="toggle"></button>' +
        '<button type="button" class="iv-b" data-iv="next" aria-label="Next section">' + ico('next') + '</button></div>' +
        '<button type="button" class="iv-b iv-x" data-iv="close" aria-label="Stop and close">' + ico('x') + '</button></div>';
      document.body.appendChild(bar);
      bar.addEventListener('click', function (e) {
        var b = e.target.closest('[data-iv]'); if (!b) return;
        ({ list: list, settings: settings, prev: prev, back: back, toggle: function () { toggle(); }, next: function () { next(false); }, close: close })[b.getAttribute('data-iv')]();
      });
      window.addEventListener('resize', place);
    }
    bar.hidden = false; document.body.classList.add('iv-on'); place();
  }
  function progress() {
    if (!bar || !st.track) return;
    var f = st.mode === 'isabella' && audio ? (audio.duration ? audio.currentTime / audio.duration : 0) : st.pieces.length ? st.p / st.pieces.length : 0;
    bar.querySelector('.iv-prog i').style.width = Math.min(100, f * 100).toFixed(1) + '%';
  }
  function paint() {
    if (!bar || !st.track) return;
    var n = st.track.sections.length, set = function (el, v) { if (el.textContent !== v) el.textContent = v; };
    set(bar.querySelector('.iv-t b'), st.track.sections[st.i].title);
    set(bar.querySelector('.iv-t span'), st.note || (st.loading ? 'Loading Isabella…' : (st.i + 1) + ' of ' + n + ' · ' + (st.mode === 'isabella' ? 'Isabella' : 'Device voice')));
    var m = bar.querySelector('[data-iv="toggle"]'), want = st.playing ? 'Pause' : 'Play';
    if (m.getAttribute('aria-label') !== want) { m.setAttribute('aria-label', want); m.innerHTML = ico(st.playing ? 'pause' : 'play'); }
    bar.querySelector('[data-iv="next"]').disabled = st.i >= n - 1;
    progress(); announce();
  }
  function announce() { document.dispatchEvent(new CustomEvent('isabellavoice', { detail: { key: st.track ? st.track.key : null, section: st.track ? st.track.sections[st.i].id : null, playing: st.playing, voice: st.mode } })); }

  /* ---------- sheets ---------- */
  function openSheet(label, html) {
    css();
    if (!sheet) {
      sheet = document.createElement('div'); sheet.className = 'iv-sheet'; sheet.hidden = true;
      document.body.appendChild(sheet);
      sheet.addEventListener('click', function (e) {
        if (e.target === sheet || e.target.closest('.iv-done')) return closeSheet();
        var j = e.target.closest('[data-jump]'); if (j) { closeSheet(); st.i = +j.getAttribute('data-jump'); st.done = false; begin(); }
      });
      sheet.addEventListener('change', function (e) {
        if (e.target.name === 'iv-voice') { cfg.set('voice', e.target.value); if (st.track) { if (st.playing) begin(); else { stopSounds(); st.mode = 'device'; st.done = true; st.note = 'Press play to hear the new voice.'; paint(); } } }
        if (e.target.name === 'iv-speed') { cfg.set('voiceSpeed', +e.target.value); if (audio) audio.defaultPlaybackRate = audio.playbackRate = speed(); if (st.mode === 'device' && st.playing) { stopSounds(); startDevice(); } }
      });
      document.addEventListener('keydown', function (e) {
        if (sheet.hidden) return;
        if (e.key === 'Escape') { e.stopPropagation(); closeSheet(); }
        if (e.key === 'Tab') { var f = sheet.querySelectorAll('button,input'), a = f[0], z = f[f.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } }
      }, true);
    }
    lastFocus = document.activeElement;
    sheet.innerHTML = '<div class="iv-card" role="dialog" aria-modal="true" aria-label="' + esc(label) + '"><div class="iv-head"><h2>' + esc(label) + '</h2><button type="button" class="iv-done">Done</button></div>' + html + '</div>';
    sheet.hidden = false; (sheet.querySelector('[aria-current]') || sheet.querySelector('.iv-done')).focus();
  }
  function closeSheet() { sheet.hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus(); }
  function settings() {
    var v = voice(), sp = speed();
    openSheet('Voice and speed',
      '<label class="iv-opt"><input type="radio" name="iv-voice" value="device"' + (v === 'device' ? ' checked' : '') + '><span><b>Device voice</b><span>Built into your phone or computer. Uses no data and works offline.</span></span></label>' +
      '<label class="iv-opt"><input type="radio" name="iv-voice" value="isabella"' + (v === 'isabella' ? ' checked' : '') + '><span><b>Isabella</b><span>A natural British voice. Needs internet: about 0.5 MB for each section. <span id="iv-avail"></span></span></span></label>' +
      '<p class="iv-lab">Speed</p><div class="iv-sp">' + SPEEDS.map(function (s) { return '<label><input type="radio" name="iv-speed" value="' + s + '"' + (s === sp ? ' checked' : '') + '><span>' + s + '×</span></label>'; }).join('') + '</div>');
    loadManifest().then(function (m) { var el = document.getElementById('iv-avail'); if (el) el.textContent = m && m.available ? m.available : ''; });
  }
  function list() {
    openSheet('Sections', '<ol class="iv-list">' + st.track.sections.map(function (s, i) { return '<li><button type="button" data-jump="' + i + '"' + (i === st.i ? ' aria-current="true"' : '') + '>' + esc(s.title) + '</button></li>'; }).join('') + '</ol>');
  }

  window.IsabellaVoice = {
    init: function (o) {
      Object.keys(o).forEach(function (k) { cfg[k] = o[k]; });
      if (synth) synth.getVoices();   // starts loading the voice list on phones
      if (voice() === 'isabella') loadManifest();
      window.addEventListener('pagehide', function () { if (synth) synth.cancel(); });
      return this;
    },
    play: play, toggle: toggle, pause: pause, close: close, settings: settings, recorded: recorded,
    state: function () { return { key: st.track && st.track.key, index: st.i, playing: st.playing, voice: st.mode }; },
    say: say, hash: hash
  };
})();
