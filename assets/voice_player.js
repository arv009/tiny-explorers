// Tiny Explorers voice player.
// Installed once into the main Streamlit page (not the throwaway component
// iframe) so it survives reruns. Phones (especially iPhone/iPad) only allow
// sound after a tap, so the first tap anywhere "unlocks" one shared <audio>
// element; after that the game can play clips on its own.
(function () {
  const VERSION = "__VERSION__";  // filled in by app.py; a new version replaces the old player
  if (window.__teVoice && window.__teVoice.v === VERSION) return;
  if (window.__teVoice && window.__teVoice.stop) window.__teVoice.stop();

  const audio = document.createElement("audio");
  audio.setAttribute("playsinline", "");
  audio.preload = "auto";
  document.body.appendChild(audio);

  // 50 ms of silence, used to unlock audio on the first tap
  function silentWav() {
    const n = 800, buf = new ArrayBuffer(44 + n * 2), v = new DataView(buf);
    const w = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
    w(0, "RIFF"); v.setUint32(4, 36 + n * 2, true); w(8, "WAVE"); w(12, "fmt ");
    v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
    v.setUint32(24, 16000, true); v.setUint32(28, 32000, true);
    v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, "data"); v.setUint32(40, n * 2, true);
    return URL.createObjectURL(new Blob([buf], { type: "audio/wav" }));
  }
  const SILENT = silentWav();

  const state = { queue: [], token: 0, unlocked: false, base: null };

  // Where Streamlit serves ./static (works locally and on Streamlit Cloud).
  // item.file is a path inside static/, e.g. "voice/abc.mp3" or "sfx/clap.mp3".
  function candidateBases() {
    const dir = location.href.split(/[?#]/)[0].replace(/[^/]*$/, "");
    const list = [dir + "app/static/", location.origin + "/app/static/"];
    if (state.base) list.unshift(state.base);
    return [...new Set(list)];
  }

  // Backup if a clip is missing: the device's own voice, picking the most
  // natural one available.
  function speakWithDevice(text, done) {
    const synth = window.speechSynthesis;
    if (!synth) return done();
    const u = new SpeechSynthesisUtterance(text);
    u.rate = 0.9; u.pitch = 1.1;
    const voices = synth.getVoices().filter(v => (v.lang || "").startsWith("en"));
    for (const re of [/natural/i, /premium/i, /enhanced/i, /siri/i, /samantha/i, /google us english/i, /ava/i]) {
      const v = voices.find(v => re.test(v.name));
      if (v) { u.voice = v; break; }
    }
    u.onend = done; u.onerror = done;
    synth.speak(u);
  }

  function playNext(token) {
    if (token !== state.token) return;           // a newer line replaced this one
    const item = state.queue.shift();
    if (!item) return;
    if (!item.file) return item.text ? speakWithDevice(item.text, () => playNext(token)) : playNext(token);

    const urls = candidateBases().map(b => b + item.file);
    const tryUrl = (i) => {
      if (token !== state.token) return;
      if (i >= urls.length) return speakWithDevice(item.text, () => playNext(token));
      audio.onended = () => setTimeout(() => playNext(token), 120);  // tiny natural pause
      audio.onerror = () => tryUrl(i + 1);
      audio.onplaying = () => { state.base = urls[i].slice(0, -item.file.length); prefetch(); };
      audio.src = urls[i];
      const p = audio.play();
      if (p) p.catch(err => {
        // Still locked (no tap yet): the next tap will unlock it.
        if (err && err.name === "NotAllowedError") state.unlocked = false;
      });
    };
    tryUrl(0);
  }

  // Warm the cache for the rest of the sentence so clips follow each other quickly
  function prefetch() {
    if (!state.base) return;
    for (const it of state.queue) if (it.file) fetch(state.base + it.file).catch(() => {});
  }

  window.__teVoice = {
    v: VERSION,
    stop() { state.token += 1; audio.pause(); },
    play(json) {
      const items = JSON.parse(json);
      state.token += 1;
      state.queue = items;
      try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (e) {}
      audio.pause();
      playNext(state.token);
    },
  };

  function unlock() {
    if (state.unlocked) return;
    state.unlocked = true;
    audio.src = SILENT;
    const p = audio.play();
    if (p) p.catch(err => { if (err && err.name === "NotAllowedError") state.unlocked = false; });
    try {  // also wake up the device voice for the backup path
      const u = new SpeechSynthesisUtterance(" "); u.volume = 0; window.speechSynthesis.speak(u);
    } catch (e) {}
  }
  document.addEventListener("touchend", unlock, true);
  document.addEventListener("click", unlock, true);
})();
