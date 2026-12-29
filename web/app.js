"use strict";
/* VISION PC 1.0 - web UI logic. EN is the base language, SK optional. */
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));

const I18N = {
  en: { talk:"TALK TO VISION", type_task:"TYPE A TASK", activity:"CURRENT ACTIVITY",
    two_reports:"TWO REPORTS", rep_good:"✔ Done / good news", rep_bad:"⚠ Waiting / problems",
    model:"Model", chat_hint:"Tip: start a message with “remember:” and VISION saves it to long-term memory.",
    studio_title:"Creative Studio", studio_intro:"Describe a business and VISION drafts a one-page website locally. It is a draft — nothing is published anywhere.",
    biz_name:"Business name", biz_type:"Type of business", biz_desc:"Short description",
    biz_style:"Style", studio_gen:"Generate draft", download_html:"Download HTML",
    studio_note:"Preview below — generated on this PC only.",
    memory_title:"Memory", memory_intro:"Facts VISION remembers about you. They are stored only on this PC (data/memory.json) and are added to the chat context.",
    add:"Add", clear_all:"Clear all", tools_title:"Tools", weather:"WEATHER (Open-Meteo, no key)",
    show:"Show", calculator:"CALCULATOR", compute:"Compute", password:"PASSWORD GENERATOR",
    generate:"Generate", system:"SYSTEM",
    api_intro:"Your keys are stored only on this PC (data/config.json) and are sent only to the provider you use. Auto mode tries free providers first (FREE FIRST), then paid ones you enabled.",
    settings_title:"Settings", ui_lang:"Interface language", your_name:"Your name (optional)",
    voice_lang:"Voice language", speak:"Speak answers aloud", voice_rate:"Voice speed", save:"Save",
    data_title:"DATA ON THIS PC", export:"Export memory + settings", wipe:"Delete keys + memory",
    data_note:"Unlike the phone, keys here are stored in a plain local JSON file on this PC — keep the folder private.",
    about:"ABOUT", nav_home:"Home", nav_chat:"Chat", nav_studio:"Studio", nav_memory:"Memory",
    nav_tools:"Tools", nav_api:"API", nav_settings:"Settings", nav_pilot:"Pilot PC",
    nav_agent:"Agent", nav_conn:"Connections",
    agent_title:"Agent", agent_task:"Task", agent_start:"Start agent",
    agent_intro:"Give VISION a task and it thinks and works by itself: it searches the web, reads pages, looks into this PC (files, folders, running apps, system) and uses your app connections. Opening apps and sending messages always waits for your confirmation.",
    agent_log:"AGENT STEPS", agent_answer:"ANSWER",
    web_title:"WEB IN VISION", web_ph:"Search the web…", web_search:"Search",
    conn_title:"Connections", conn_intro:"Connect your apps so the Agent can work with them. Keys and tokens are entered by you here and stay only on this PC. Test verifies the connection really works.",
    conn_save:"Save", conn_test:"Test", conn_set:"saved", conn_notset:"not set",
    pilot_title:"Pilot PC",
    pilot_intro:"Give VISION a task and it operates this PC for you — it looks at the screen, clicks, types and switches apps step by step, like ChatGPT Skydive. It uses the vision model of the provider you pick (set a vision-capable model in the API section).",
    pilot_task:"Task", pilot_provider:"Vision provider", pilot_maxsteps:"Max steps",
    pilot_dry:"Test mode (dry-run) — only plan and log the actions, do not click or type",
    pilot_confirm:"Ask me before sensitive actions (send, delete, pay, publish…)",
    pilot_start:"Start task", pilot_resume:"Resume", pilot_log:"PILOT LOG",
    pilot_speed:"Speed", pilot_speed_slow:"Deliberate", pilot_speed_mid:"Balanced", pilot_speed_fast:"Fast",
    pilot_instruct:"Change task", pilot_instruct_ph:"New instruction while the task runs…",
    pilot_approve:"Confirm", pilot_skip:"Skip",
    pilot_note:"Safety: STOP ends the task at once; pressing Escape or moving the mouse to the top-left corner of the screen also stops it, and moving your mouse pauses it. Real clicking and typing works on Windows; on other systems only the test mode plans. Screenshots are sent to the provider you choose — close anything private before you start." },
  sk: { talk:"HOVORIŤ S VISION", type_task:"NAPÍSAŤ ÚLOHU", activity:"AKTUÁLNA AKTIVITA",
    two_reports:"DVE SPRÁVY", rep_good:"✔ Hotové / dobré správy", rep_bad:"⚠ Čaká / problémy",
    model:"Model", chat_hint:"Tip: začni správu slovami „zapamätaj si:“ a VISION ju uloží do dlhodobej pamäte.",
    studio_title:"Kreatívne štúdio", studio_intro:"Opíš podnikanie a VISION lokálne navrhne jednostránkový web. Je to len návrh — nič sa nikam nepublikuje.",
    biz_name:"Názov podniku", biz_type:"Typ podnikania", biz_desc:"Krátky popis",
    biz_style:"Štýl", studio_gen:"Vygenerovať návrh", download_html:"Stiahnuť HTML",
    studio_note:"Náhľad nižšie — vygenerované len na tomto PC.",
    memory_title:"Pamäť", memory_intro:"Fakty, ktoré si VISION o tebe pamätá. Ukladajú sa len na tomto PC (data/memory.json) a pridávajú sa do kontextu chatu.",
    add:"Pridať", clear_all:"Vymazať všetko", tools_title:"Nástroje", weather:"POČASIE (Open-Meteo, bez kľúča)",
    show:"Zobraziť", calculator:"KALKULAČKA", compute:"Vypočítať", password:"GENERÁTOR HESIEL",
    generate:"Generovať", system:"SYSTÉM",
    api_intro:"Kľúče sa ukladajú len na tomto PC (data/config.json) a posielajú sa len providerovi, ktorého použiješ. Režim Auto skúša najprv free providerov (FREE FIRST), potom platených, ktorých zapneš.",
    settings_title:"Nastavenia", ui_lang:"Jazyk rozhrania", your_name:"Tvoje meno (nepovinné)",
    voice_lang:"Jazyk hlasu", speak:"Čítať odpovede nahlas", voice_rate:"Rýchlosť hlasu", save:"Uložiť",
    data_title:"ÚDAJE NA TOMTO PC", export:"Exportovať pamäť + nastavenia", wipe:"Zmazať kľúče + pamäť",
    data_note:"Na rozdiel od telefónu sú kľúče tu v obyčajnom lokálnom JSON súbore na tomto PC — drž priečinok v súkromí.",
    about:"O APLIKÁCII", nav_home:"Domov", nav_chat:"Chat", nav_studio:"Studio", nav_memory:"Pamäť",
    nav_tools:"Nástroje", nav_api:"API", nav_settings:"Nastavenia", nav_pilot:"Pilot PC",
    nav_agent:"Agent", nav_conn:"Pripojenia",
    agent_title:"Agent", agent_task:"Úloha", agent_start:"Spustiť agenta",
    agent_intro:"Zadaj VISION úlohu a ona sama rozmýšľa a pracuje: hľadá na webe, číta stránky, pozerá do tohto PC (súbory, priečinky, bežiace aplikácie, systém) a používa tvoje pripojenia na aplikácie. Otváranie aplikácií a odosielanie správ vždy čaká na tvoje potvrdenie.",
    agent_log:"KROKY AGENTA", agent_answer:"ODPOVEĎ",
    web_title:"WEB VO VISION", web_ph:"Hľadať na webe…", web_search:"Hľadať",
    conn_title:"Pripojenia", conn_intro:"Pripoj svoje aplikácie, aby s nimi Agent vedel pracovať. Kľúče a tokeny zadávaš ty sem a zostávajú len na tomto PC. Test overí, či pripojenie naozaj funguje.",
    conn_save:"Uložiť", conn_test:"Test", conn_set:"uložené", conn_notset:"nenastavené",
    pilot_title:"Pilot PC",
    pilot_intro:"Zadaj VISION úlohu a ona za teba ovláda tento počítač — pozerá sa na obrazovku, kliká, píše a prepína aplikácie krok za krokom, podobne ako ChatGPT Skydive. Používa vision model providera, ktorého si vyberieš (v sekcii API si nastav model, ktorý rozumie obrázkom).",
    pilot_task:"Úloha", pilot_provider:"Vision provider", pilot_maxsteps:"Max. krokov",
    pilot_dry:"Test režim (dry-run) — akcie len plánuj a zapisuj, neklikaj ani nepíš",
    pilot_confirm:"Pýtaj sa ma pred citlivými akciami (odoslanie, mazanie, platba, publikovanie…)",
    pilot_start:"Spustiť úlohu", pilot_resume:"Pokračovať", pilot_log:"ZÁZNAM PILOTA",
    pilot_speed:"Rýchlosť", pilot_speed_slow:"Rozvážna", pilot_speed_mid:"Vyvážená", pilot_speed_fast:"Rýchla",
    pilot_instruct:"Zmeniť úlohu", pilot_instruct_ph:"Nový pokyn počas behu úlohy…",
    pilot_approve:"Potvrdiť", pilot_skip:"Preskočiť",
    pilot_note:"Bezpečnosť: STOP úlohu okamžite ukončí; zastaví ju aj kláves Escape alebo presunutie myši do ľavého horného rohu obrazovky, a pohyb tvojej myši ju pozastaví. Reálne klikanie a písanie funguje na Windowse; inde Test režim len plánuje. Snímky obrazovky sa posielajú providerovi, ktorého si vyberieš — pred štartom pozatváraj súkromné veci." }
};

let S = null;              // server state
let LANG = "en";
let history = JSON.parse(localStorage.getItem("vision_history") || "[]");
let coreState = "idle";    // idle | thinking | speaking | listening
let aborter = null;

function t(k){ return (I18N[LANG] && I18N[LANG][k]) || I18N.en[k] || k; }
function applyI18n(){
  document.documentElement.lang = LANG;
  $$("[data-i18n]").forEach(el => { el.textContent = t(el.dataset.i18n); });
  $$("[data-i18n-ph]").forEach(el => { el.placeholder = t(el.dataset.i18nPh); });
}

async function api(path, opts){
  const r = await fetch(path, Object.assign({headers:{"Content-Type":"application/json"}}, opts||{}));
  return r.json();
}

/* ------------------------------------------------------------------ core */
const cv = $("#core"), ctx = cv.getContext("2d");
const P = [];
(function initParticles(){
  const N = 340;
  for (let i=0;i<N;i++){
    const th = Math.random()*Math.PI*2, ph = Math.acos(2*Math.random()-1), r = 78+Math.random()*46;
    P.push({x:r*Math.sin(ph)*Math.cos(th), y:r*Math.cos(ph)*0.92, z:r*Math.sin(ph)*Math.sin(th),
            s:Math.random()*1.6+0.6, tw:Math.random()*Math.PI*2});
  }
})();
let angle = 0;
function drawCore(ts){
  const W = cv.width, H = cv.height, cx = W/2, cy = H/2;
  ctx.clearRect(0,0,W,H);
  angle += coreState==="thinking" ? 0.014 : coreState==="speaking" ? 0.009 : 0.004;
  const pulse = coreState==="speaking" ? 1+Math.sin(ts/130)*0.05
              : coreState==="listening" ? 1+Math.sin(ts/300)*0.03 : 1;
  ctx.strokeStyle = "rgba(46,155,255,0.25)"; ctx.lineWidth = 1;
  for (let i=0;i<60;i++){
    const a = i/60*Math.PI*2;
    ctx.beginPath();
    ctx.moveTo(cx+Math.cos(a)*148*pulse, cy+Math.sin(a)*148*pulse);
    ctx.lineTo(cx+Math.cos(a)*154*pulse, cy+Math.sin(a)*154*pulse);
    ctx.stroke();
  }
  const cosA = Math.cos(angle), sinA = Math.sin(angle);
  const pts = P.map(p=>{
    const x = p.x*cosA - p.z*sinA, z = p.x*sinA + p.z*cosA;
    const sc = 300/(300+z);
    return {x:cx + x*sc*pulse, y:cy + p.y*sc*pulse, z, s:p.s*sc,
            a:0.35+0.65*Math.abs(Math.sin(ts/900+p.tw))};
  }).sort((a,b)=>a.z-b.z);
  for (const p of pts){
    ctx.beginPath(); ctx.arc(p.x, p.y, p.s, 0, Math.PI*2);
    ctx.fillStyle = `rgba(64,170,255,${p.a.toFixed(2)})`; ctx.fill();
  }
  requestAnimationFrame(drawCore);
}
requestAnimationFrame(drawCore);

function setCore(state, label){
  coreState = state;
  $("#coreState").textContent = label || (state==="idle" ? "● READY" : "● " + state.toUpperCase());
  $("#coreMode").textContent = state==="idle" ? "● ONLINE · NORMAL" : "● " + state.toUpperCase();
}

/* ------------------------------------------------------------------ voice */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
const voiceOK = !!SR, ttsOK = "speechSynthesis" in window;
function voiceBadge(){
  const b = $("#voiceBadge");
  if (voiceOK && ttsOK){ b.textContent = "🎙 voice OK"; b.className = "badge ok"; }
  else { b.textContent = "🎙 voice limited"; b.className = "badge no";
    b.title = "Speech recognition needs Chrome/Edge. Text chat always works."; }
}
function speak(text){
  if (!ttsOK || !S.settings.speak_answers) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.slice(0, 600));
  u.lang = S.settings.voice_lang; u.rate = S.settings.voice_rate || 1;
  u.onstart = ()=> setCore("speaking"); u.onend = ()=> setCore("idle");
  speechSynthesis.speak(u);
}
function listen(){
  if (!voiceOK){ addMsg("sys", LANG==="sk" ? "Rozpoznávanie hlasu tento prehliadač nepodporuje (skús Chrome alebo Edge). Textový chat funguje vždy."
                                           : "This browser does not support speech recognition (try Chrome or Edge). Text chat always works."); return; }
  const r = new SR();
  r.lang = S.settings.voice_lang; r.interimResults = false;
  setCore("listening"); $("#btnMic").classList.add("rec");
  r.onresult = e => { const txt = e.results[0][0].transcript; $("#chatText").value = txt; sendChat(); };
  r.onend = ()=> { $("#btnMic").classList.remove("rec"); if (coreState==="listening") setCore("idle"); };
  r.onerror = ()=> { $("#btnMic").classList.remove("rec"); setCore("idle"); };
  r.start();
}

/* ------------------------------------------------------------------ views */
$$(".tabbar button").forEach(b => b.addEventListener("click", () => show(b.dataset.view)));
function show(name){
  $$(".tabbar button").forEach(b => b.classList.toggle("active", b.dataset.view===name));
  $$(".view").forEach(v => v.classList.toggle("active", v.id==="view-"+name));
  if (name==="chat") $("#chatText").focus();
  window.scrollTo(0,0);
}

/* ------------------------------------------------------------------ home */
function greeting(){
  const h = new Date().getHours();
  const name = (S.settings.user_name||"").trim();
  let g;
  if (LANG==="sk") g = h<9 ? "Dobré ráno" : h<18 ? "Dobrý deň" : "Dobrý večer";
  else g = h<12 ? "Good morning" : h<18 ? "Good afternoon" : "Good evening";
  $("#greeting").textContent = g + (name ? ", " + name : "") + ".";
  $("#greetingSub").textContent = LANG==="sk"
    ? (name ? `Rád ťa vidím, ${name}. Na čom dnes pracujeme?` : "Na čom dnes pracujeme?")
    : (name ? `Good to see you, ${name}. What should we work on today?` : "What should we work on today?");
}
function reports(){
  const good = [], bad = [];
  const withKey = S.providers.filter(p=>p.has_key && p.enabled);
  if (withKey.length) good.push((LANG==="sk"?"AI pripravené: ":"AI ready: ") + withKey.map(p=>p.name).join(", "));
  if (S.memory_count) good.push(S.memory_count + (LANG==="sk"?" faktov v pamäti":" facts in memory"));
  const noKey = S.providers.filter(p=>!p.has_key && p.enabled);
  if (noKey.length) bad.push((LANG==="sk"?"Chýba kľúč: ":"Missing key: ") + noKey.map(p=>p.name).join(", "));
  const off = S.providers.filter(p=>!p.enabled);
  if (off.length) bad.push((LANG==="sk"?"Vypnuté: ":"Disabled: ") + off.map(p=>p.name).join(", "));
  if (!voiceOK) bad.push(LANG==="sk" ? "Hlasové rozpoznávanie v tomto prehliadači nejde" : "Voice recognition unavailable in this browser");
  $("#repGood").innerHTML = good.length ? good.map(x=>`<li>${x}</li>`).join("") : "<li>—</li>";
  $("#repBad").innerHTML = bad.length ? bad.map(x=>`<li>${x}</li>`).join("") : "<li>—</li>";
}

/* ------------------------------------------------------------------ chat */
function addMsg(cls, text, meta){
  const d = document.createElement("div");
  d.className = "msg " + cls; d.textContent = text;
  if (meta){ const m = document.createElement("span"); m.className="meta"; m.textContent = meta; d.appendChild(m); }
  $("#chatLog").appendChild(d); d.scrollIntoView({behavior:"smooth", block:"end"});
  return d;
}
function renderHistory(){
  $("#chatLog").innerHTML = "";
  history.forEach(m => addMsg(m.role==="user" ? "user" : "ai", m.content, m.meta||""));
  if (!history.length) addMsg("sys", LANG==="sk" ? "Zatiaľ žiadna konverzácia. Napíš správu alebo stlač mikrofón."
                                                  : "No conversation yet. Type a message or press the microphone.");
}
function fillModelSelect(){
  const sel = $("#chatModel"); sel.innerHTML = "";
  const o = document.createElement("option"); o.value = "auto"; o.textContent = "Auto (FREE FIRST)"; sel.appendChild(o);
  S.providers.forEach(p => {
    const op = document.createElement("option");
    op.value = p.id; op.textContent = `${p.name} — ${p.model}`;
    op.disabled = !p.has_key;
    sel.appendChild(op);
  });
}
async function sendChat(){
  const inp = $("#chatText"); const text = inp.value.trim();
  if (!text) return;
  inp.value = "";
  show("chat");
  // local memory command, as on mobile ("zapamatat si ...")
  const m = text.match(/^(zapam[äa]taj si|remember)[:\s]+(.+)/i);
  if (m){
    await api("/api/memory", {method:"POST", body:JSON.stringify({text:m[2]})});
    addMsg("user", text); addMsg("sys", LANG==="sk" ? "Uložené do pamäte." : "Saved to memory.");
    await refresh(); return;
  }
  addMsg("user", text);
  setCore("thinking"); $("#btnStop").hidden = false;
  $("#chatStatus").textContent = LANG==="sk" ? "Premýšľam…" : "Thinking…";
  aborter = new AbortController();
  try {
    const sel = $("#chatModel").value;
    const body = sel==="auto" ? {text, history, mode:"auto"}
                              : {text, history, mode:"manual", provider:sel};
    const r = await fetch("/api/chat", {method:"POST", headers:{"Content-Type":"application/json"},
                                        body:JSON.stringify(body), signal:aborter.signal});
    const res = await r.json();
    if (res.reply){
      const meta = `${res.provider_name} · ${res.model}`;
      addMsg("ai", res.reply, meta);
      history.push({role:"user", content:text}, {role:"assistant", content:res.reply, meta});
      history = history.slice(-40);
      localStorage.setItem("vision_history", JSON.stringify(history));
      $("#activityTitle").textContent = text.slice(0, 60);
      $("#activityText").textContent = meta;
      speak(res.reply);
    } else {
      const tried = (res.tried||[]).filter(x=>x.error && x.error!=="disabled")
        .map(x=>`${x.provider}: ${x.error}`).join(" · ");
      addMsg("sys", (LANG==="sk" ? "Žiadny provider neodpovedal. Skontroluj kľúče v sekcii API. "
                                  : "No provider answered. Check the keys in the API section. ") + tried);
    }
  } catch(e){
    if (e.name !== "AbortError") addMsg("sys", "Error: " + e.message);
    else addMsg("sys", LANG==="sk" ? "Zastavené." : "Stopped.");
  }
  $("#btnStop").hidden = true; $("#chatStatus").textContent = "";
  if (coreState==="thinking") setCore("idle");
}
$("#btnSend").addEventListener("click", sendChat);
$("#chatText").addEventListener("keydown", e => { if (e.key==="Enter") sendChat(); });
$("#btnStop").addEventListener("click", () => { if (aborter) aborter.abort(); speechSynthesis.cancel(); setCore("idle"); });
$("#btnMic").addEventListener("click", listen);
$("#btnTalk").addEventListener("click", () => { show("chat"); listen(); });
$("#btnTypeTask").addEventListener("click", () => show("chat"));

/* ------------------------------------------------------------------ studio */
let studioHTML = "";
$("#btnStudio").addEventListener("click", () => {
  const name = $("#stName").value.trim() || "My Business";
  const type = $("#stType").value.trim() || "business";
  const desc = $("#stDesc").value.trim() || "Quality services with a personal approach.";
  const style = $("#stStyle").value;
  const pal = style==="light" ? {bg:"#f7f9fc", fg:"#12233d", acc:"#2687ff", card:"#ffffff"}
            : style==="warm" ? {bg:"#1d130c", fg:"#f7ead9", acc:"#ff9a3d", card:"#2b1c10"}
            : {bg:"#040912", fg:"#e8f1fc", acc:"#2687ff", card:"#091321"};
  studioHTML = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${name}</title>
<style>body{margin:0;font-family:Segoe UI,Arial;background:${pal.bg};color:${pal.fg}}
header{padding:56px 24px;text-align:center}h1{font-size:42px;margin:0}
.tag{color:${pal.acc};letter-spacing:3px;text-transform:uppercase;font-size:13px}
section{max-width:820px;margin:0 auto;padding:18px 24px}.card{background:${pal.card};border-radius:14px;padding:20px;margin:12px 0}
a.btn{display:inline-block;background:${pal.acc};color:#fff;padding:12px 22px;border-radius:10px;text-decoration:none}
footer{text-align:center;opacity:.6;padding:26px}</style></head><body>
<header><div class="tag">${type}</div><h1>${name}</h1><p>${desc}</p>
<a class="btn" href="#contact">Contact us</a></header>
<section><div class="card"><h2>About us</h2><p>${desc}</p></div>
<div class="card"><h2>What we offer</h2><p>Professional ${type} services, honest prices and a personal approach. This is a draft generated by VISION Studio — replace this text with your real offer.</p></div>
<div class="card" id="contact"><h2>Contact</h2><p>Add your phone, e-mail and address here.</p></div></section>
<footer>© ${new Date().getFullYear()} ${name} · Draft by VISION Studio</footer></body></html>`;
  $("#studioFrame").srcdoc = studioHTML;
  $("#studioOut").hidden = false;
});
$("#btnStudioDownload").addEventListener("click", () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([studioHTML], {type:"text/html"}));
  a.download = "vision-studio-draft.html"; a.click();
});

/* ------------------------------------------------------------------ memory */
async function renderMemory(){
  const mem = await api("/api/memory");
  const list = $("#memList"); list.innerHTML = "";
  if (!mem.facts.length){ list.innerHTML = `<p class="muted">${LANG==="sk"?"Pamäť je prázdna.":"Memory is empty."}</p>`; return; }
  mem.facts.forEach(f => {
    const d = document.createElement("div"); d.className = "mem-item";
    const when = new Date(f.ts*1000).toLocaleDateString();
    d.innerHTML = `<div class="txt"></div><span class="date">${when}</span>
      <button class="btn" data-act="edit">✎</button><button class="btn danger" data-act="del">✕</button>`;
    d.querySelector(".txt").textContent = f.text;
    d.querySelector('[data-act="del"]').onclick = async () => { await api("/api/memory?id="+f.id, {method:"DELETE"}); renderMemory(); refresh(); };
    d.querySelector('[data-act="edit"]').onclick = async () => {
      const nv = prompt(LANG==="sk" ? "Upraviť fakt:" : "Edit fact:", f.text);
      if (nv && nv.trim()){ await api("/api/memory", {method:"PUT", body:JSON.stringify({id:f.id, text:nv.trim()})}); renderMemory(); }
    };
    list.appendChild(d);
  });
}
$("#btnMemAdd").addEventListener("click", async () => {
  const v = $("#memNew").value.trim(); if (!v) return;
  await api("/api/memory", {method:"POST", body:JSON.stringify({text:v})});
  $("#memNew").value = ""; renderMemory(); refresh();
});
$("#btnMemClear").addEventListener("click", async () => {
  if (!confirm(LANG==="sk" ? "Vymazať všetky fakty?" : "Delete all facts?")) return;
  await api("/api/memory?id=ALL", {method:"DELETE"}); renderMemory(); refresh();
});

/* ------------------------------------------------------------------ tools */
const WMO = {0:"Clear sky",1:"Mainly clear",2:"Partly cloudy",3:"Overcast",45:"Fog",48:"Fog",
  51:"Light drizzle",53:"Drizzle",55:"Dense drizzle",61:"Slight rain",63:"Rain",65:"Heavy rain",
  71:"Slight snow",73:"Snow",75:"Heavy snow",80:"Rain showers",81:"Showers",82:"Violent showers",
  95:"Thunderstorm",96:"Thunderstorm + hail",99:"Thunderstorm + hail"};
$("#btnWeather").addEventListener("click", async () => {
  const city = $("#wCity").value.trim(); if (!city) return;
  $("#wOut").textContent = "…";
  const w = await api("/api/weather", {method:"POST", body:JSON.stringify({city})});
  if (w.error){ $("#wOut").textContent = "Error: " + w.error; return; }
  const c = w.current;
  let html = `<b>${w.place}, ${w.country}</b><br>${WMO[c.weather_code]||""} · <b>${c.temperature_2m}°C</b>` +
    `<br>Feels ${c.apparent_temperature}°C · Humidity ${c.relative_humidity_2m}% · Wind ${c.wind_speed_10m} km/h<br><br>`;
  w.daily.time.forEach((d,i)=>{ html += `${d}: ${w.daily.temperature_2m_min[i]}–${w.daily.temperature_2m_max[i]}°C, ${WMO[w.daily.weather_code[i]]||""}<br>`; });
  $("#wOut").innerHTML = html;
});
$("#btnCalc").addEventListener("click", () => {
  const ex = $("#calcExpr").value.trim();
  try {
    if (!/^[0-9+\-*/(). %^]+$/.test(ex)) throw new Error("bad chars");
    const v = Function("return (" + ex.replace(/\^/g, "**") + ")")();
    $("#calcOut").textContent = "= " + v;
  } catch(e){ $("#calcOut").textContent = "Error"; }
});
$("#btnPass").addEventListener("click", () => {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789!@#$%^&*";
  const buf = new Uint32Array(20); crypto.getRandomValues(buf);
  $("#passOut").textContent = Array.from(buf, n => chars[n % chars.length]).join("");
});

/* ------------------------------------------------------------------ api */
function renderProviders(){
  const wrap = $("#provList"); wrap.innerHTML = "";
  S.providers.forEach(p => {
    const d = document.createElement("div"); d.className = "prov";
    const guide = LANG==="sk" ? p.guide_sk : p.guide_en;
    d.innerHTML = `
      <div class="prov-head">
        <span class="prov-name">${p.name}</span>
        <span class="pill ${p.tier}">${p.tier.toUpperCase()}</span>
        <span class="pill ${p.has_key ? "key" : "nokey"}">${p.has_key ? "KEY ✓ " + p.key_hint : "NO KEY"}</span>
        <label class="switch"><input type="checkbox" data-f="enabled" ${p.enabled ? "checked" : ""}> ON</label>
      </div>
      <p class="guide"></p>
      <div class="row gap">
        <input type="password" data-f="key" placeholder="${p.has_key ? "•••••••• (change key)" : "API key"}">
        ${p.needs_account ? '<input type="text" data-f="account" placeholder="Account ID">' : ""}
        ${p.needs_base ? '<input type="text" data-f="base" placeholder="https://…/v1">' : ""}
      </div>
      <div class="row gap">
        <select data-f="model"></select>
        <input type="text" data-f="modelcustom" placeholder="…or type a model name">
        <button class="btn" data-f="catalog">↻</button>
        <button class="btn" data-f="savekey">${LANG==="sk" ? "Uložiť kľúč" : "Save key"}</button>
        <button class="btn primary" data-f="test">Test</button>
        <span data-f="result" class="small"></span>
      </div>`;
    d.querySelector(".guide").textContent = guide;
    const sel = d.querySelector('[data-f="model"]');
    const models = Array.from(new Set([p.model, ...p.models].filter(Boolean)));
    models.forEach(mn => { const o = document.createElement("option"); o.value = mn; o.textContent = mn; if (mn===p.model) o.selected = true; sel.appendChild(o); });
    if (p.needs_account) d.querySelector('[data-f="account"]').value = p.account || "";
    if (p.needs_base) d.querySelector('[data-f="base"]').value = S.custom_base || "";
    d.querySelector('[data-f="enabled"]').onchange = async e => {
      await api("/api/provider", {method:"POST", body:JSON.stringify({provider:p.id, enabled:e.target.checked})}); refresh();
    };
    sel.onchange = async () => { await api("/api/provider", {method:"POST", body:JSON.stringify({provider:p.id, model:sel.value})}); refresh(); };
    d.querySelector('[data-f="modelcustom"]').onchange = async e => {
      const v = e.target.value.trim(); if (!v) return;
      await api("/api/provider", {method:"POST", body:JSON.stringify({provider:p.id, model:v})}); refresh();
    };
    d.querySelector('[data-f="savekey"]').onclick = async () => {
      const body = {provider:p.id, key:d.querySelector('[data-f="key"]').value};
      if (p.needs_account) body.account = d.querySelector('[data-f="account"]').value;
      if (p.needs_base) body.base = d.querySelector('[data-f="base"]').value;
      await api("/api/key", {method:"POST", body:JSON.stringify(body)});
      d.querySelector('[data-f="result"]').textContent = "✓ saved (local only)";
      refresh();
    };
    d.querySelector('[data-f="test"]').onclick = async () => {
      const res = d.querySelector('[data-f="result"]');
      res.textContent = "…"; res.className = "small";
      const r = await api("/api/test", {method:"POST", body:JSON.stringify({provider:p.id})});
      res.textContent = r.ok ? `✓ OK (${r.model})` : "✕ " + (r.error || "failed");
      res.className = "small " + (r.ok ? "test-ok" : "test-err");
    };
    d.querySelector('[data-f="catalog"]').onclick = async () => {
      const res = d.querySelector('[data-f="result"]'); res.textContent = "…";
      const r = await api("/api/models?provider=" + p.id);
      if (r.models){ sel.innerHTML = ""; r.models.forEach(mn => { const o = document.createElement("option"); o.value = mn; o.textContent = mn; sel.appendChild(o); });
        res.textContent = "✓ " + r.models.length + " models"; }
      else res.textContent = "✕ " + (r.error || "");
    };
    wrap.appendChild(d);
  });
}

/* ------------------------------------------------------------------ pilot */
let pilotTimer = null;
function fillPilotProviders(){
  const sel = $("#pilotProvider"); if (!sel) return;
  const cur = sel.value; sel.innerHTML = "";
  const o = document.createElement("option"); o.value = ""; o.textContent = "Auto (FREE FIRST)"; sel.appendChild(o);
  S.providers.forEach(p => {
    const op = document.createElement("option");
    op.value = p.id; op.textContent = `${p.name} — ${p.model}`;
    op.disabled = !p.has_key;
    sel.appendChild(op);
  });
  if (cur) sel.value = cur;
}
function listenPilot(){
  if (!voiceOK){ alert(LANG==="sk" ? "Rozpoznávanie hlasu tento prehliadač nepodporuje (skús Chrome alebo Edge)."
                                   : "This browser does not support speech recognition (try Chrome or Edge)."); return; }
  const r = new SR();
  r.lang = S.settings.voice_lang; r.interimResults = false;
  $("#btnPilotMic").classList.add("rec");
  r.onresult = e => { $("#pilotTask").value = e.results[0][0].transcript; };
  r.onend = ()=> $("#btnPilotMic").classList.remove("rec");
  r.onerror = ()=> $("#btnPilotMic").classList.remove("rec");
  r.start();
}
$("#btnPilotMic").addEventListener("click", listenPilot);
async function pilotStart(){
  const task = $("#pilotTask").value.trim();
  if (!task){ $("#pilotTask").focus(); return; }
  const body = { task,
    max_steps: parseInt($("#pilotMaxSteps").value || "25", 10),
    dry_run: $("#pilotDry").checked,
    confirm_sensitive: $("#pilotConfirm").checked,
    speed: $("#pilotSpeed").value || "balanced",
    provider: $("#pilotProvider").value || null };
  const r = await api("/api/pilot/start", {method:"POST", body:JSON.stringify(body)});
  if (r.error){ $("#pilotStatus").textContent = "✕ " + r.error; return; }
  pilotPollStart();
}
async function pilotStop(){ await api("/api/pilot/stop", {method:"POST", body:JSON.stringify({})}); pilotTick(); }
async function pilotResume(){ await api("/api/pilot/resume", {method:"POST", body:JSON.stringify({})}); pilotTick(); }
async function pilotDecide(decision){
  const pending = pilotLast && pilotLast.pending;
  const body = { decision, text: $("#pilotAnswer").value.trim() };
  if (pending && pending.kind === "ask" && decision === "approve") body.decision = "answer";
  await api("/api/pilot/confirm", {method:"POST", body:JSON.stringify(body)});
  $("#pilotAnswer").value = "";
  pilotTick();
}
async function pilotInstruct(){
  const text = $("#pilotInstruct").value.trim();
  if (!text) return;
  const r = await api("/api/pilot/instruct", {method:"POST", body:JSON.stringify({text})});
  if (r.error){ $("#pilotStatus").textContent = "✕ " + r.error; return; }
  $("#pilotInstruct").value = "";
  pilotTick();
}
$("#btnPilotInstruct").addEventListener("click", pilotInstruct);
$("#btnPilotStart").addEventListener("click", pilotStart);
$("#btnPilotStop").addEventListener("click", pilotStop);
$("#btnPilotResume").addEventListener("click", pilotResume);
$("#btnPilotApprove").addEventListener("click", () => pilotDecide("approve"));
$("#btnPilotSkip").addEventListener("click", () => pilotDecide("skip"));
let pilotLast = null;
function pilotPollStart(){
  if (pilotTimer) return;
  pilotTimer = setInterval(pilotTick, 1000);
  pilotTick();
}
async function pilotTick(){
  let st;
  try { st = await api("/api/pilot/status"); } catch(e){ return; }
  pilotLast = st;
  const running = ["running", "paused_confirm", "paused_user"].includes(st.status);
  $("#btnPilotStop").disabled = !running;
  $("#btnPilotStart").disabled = running;
  $("#btnPilotResume").hidden = st.status !== "paused_user";
  const labels = { idle:"", running: LANG==="sk" ? "Beží…" : "Running…",
    paused_confirm: LANG==="sk" ? "Čaká na tvoje potvrdenie" : "Waiting for your confirmation",
    paused_user: LANG==="sk" ? "Pozastavené — pohla sa tvoja myš" : "Paused — you moved the mouse",
    stopped: LANG==="sk" ? "Zastavené" : "Stopped",
    done: LANG==="sk" ? "Hotovo" : "Done", error: "Error" };
  $("#pilotStatus").textContent = (labels[st.status] || st.status)
    + (st.provider ? ` · ${st.provider}${st.model ? " / " + st.model : ""}` : "")
    + (st.status === "done" && st.message ? " · " + st.message : "")
    + (st.status === "error" && st.message ? " · " + st.message : "");
  const pend = $("#pilotPending");
  if (st.status === "paused_confirm" && st.pending){
    pend.hidden = false;
    if (st.pending.kind === "ask"){
      $("#pilotPendingText").textContent = "❓ " + (st.pending.question || "");
      $("#pilotAnswer").style.display = "";
      $("#btnPilotApprove").textContent = LANG==="sk" ? "Odoslať odpoveď" : "Send answer";
    } else {
      $("#pilotPendingText").textContent = "⚠ " + (LANG==="sk" ? "Citlivá akcia: " : "Sensitive action: ") + (st.pending.summary || "");
      $("#pilotAnswer").style.display = "none";
      $("#btnPilotApprove").textContent = t("pilot_approve");
    }
  } else pend.hidden = true;
  const log = $("#pilotLog");
  if (st.steps && st.steps.length){
    log.innerHTML = st.steps.map(s => {
      const txt = s.summary || s.text || s.action || "";
      const cls = s.kind === "error" ? "pl-err" : s.kind === "confirm" ? "pl-confirm" : s.kind === "ask" ? "pl-ask" : "";
      const d = document.createElement("div"); d.className = cls; d.textContent = `#${s.n} ${txt}`;
      return d.outerHTML;
    }).join("");
    log.scrollTop = log.scrollHeight;
  }
  if (!running && pilotTimer){ clearInterval(pilotTimer); pilotTimer = null; }
}

/* ------------------------------------------------------------------ settings */
function fillSettings(){
  $("#setLang").value = S.settings.ui_lang;
  $("#setName").value = S.settings.user_name || "";
  $("#setVoiceLang").value = S.settings.voice_lang;
  $("#setSpeak").checked = !!S.settings.speak_answers;
  $("#setRate").value = S.settings.voice_rate || 1;
  $("#sysOut").innerHTML = `OS: ${S.system.os}<br>Python: ${S.system.python}<br>Host: ${S.system.host}<br>VISION PC ${S.version}`;
  $("#aboutText").textContent = (LANG==="sk"
    ? `VISION PC ${S.version} — PC verzia asistenta VISION (parita s mobilnou 8.13.0), vrátane režimu Pilot PC na ovládanie počítača. Beží lokálne na tomto PC; kľúče a pamäť neopúšťajú počítač, okrem volaní na providerov, ktorých si vyberieš.`
    : `VISION PC ${S.version} — the PC version of the VISION assistant (parity with mobile 8.13.0), including the Pilot PC computer-control mode. It runs locally on this PC; keys and memory never leave the machine except for calls to the providers you choose.`);
}
$("#btnSaveSettings").addEventListener("click", async () => {
  const body = { ui_lang: $("#setLang").value, user_name: $("#setName").value.trim(),
    voice_lang: $("#setVoiceLang").value, speak_answers: $("#setSpeak").checked,
    voice_rate: parseFloat($("#setRate").value) };
  const r = await api("/api/settings", {method:"POST", body:JSON.stringify(body)});
  S.settings = r.settings; LANG = S.settings.ui_lang;
  applyI18n(); greeting(); fillSettings();
  $("#setSaved").textContent = "✓";
});
$("#btnExport").addEventListener("click", async () => {
  const mem = await api("/api/memory");
  const data = {settings: S.settings, memory: mem, exported: new Date().toISOString()};
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type:"application/json"}));
  a.download = "vision-pc-export.json"; a.click();
});
$("#btnWipe").addEventListener("click", async () => {
  if (!confirm(LANG==="sk" ? "Zmazať všetky kľúče a celú pamäť z tohto PC?" : "Delete all keys and all memory from this PC?")) return;
  await api("/api/data", {method:"DELETE"}); refresh(); renderMemory();
});

/* ------------------------------------------------------------------ agent */
let agentTimer = null, agentLast = null;
async function agentStart(){
  const task = $("#agentTask").value.trim();
  if (!task){ $("#agentTask").focus(); return; }
  const r = await api("/api/agent/start", {method:"POST", body:JSON.stringify({task})});
  if (r.error){ $("#agentStatus").textContent = "✕ " + r.error; return; }
  if (agentTimer) return;
  agentTimer = setInterval(agentTick, 1000); agentTick();
}
async function agentTick(){
  let st;
  try { st = await api("/api/agent/status"); } catch(e){ return; }
  agentLast = st;
  const running = ["running", "paused_confirm"].includes(st.status);
  $("#btnAgentStop").disabled = !running;
  $("#btnAgentStart").disabled = running;
  const labels = { idle:"", running: LANG==="sk" ? "Pracuje…" : "Working…",
    paused_confirm: LANG==="sk" ? "Čaká na tvoje potvrdenie" : "Waiting for your confirmation",
    stopped: LANG==="sk" ? "Zastavené" : "Stopped",
    done: LANG==="sk" ? "Hotovo" : "Done", error: "Error" };
  $("#agentStatus").textContent = (labels[st.status] || st.status)
    + (st.provider ? " · " + st.provider + "/" + (st.model || "") : "");
  $("#agentLog").innerHTML = st.steps.length
    ? st.steps.map(s => `<div class="log-line ${s.kind}"><b>${s.n}.</b> ${s.text.replace(/</g,"&lt;")}</div>`).join("")
    : '<span class="muted">—</span>';
  $("#agentAnswer").textContent = st.answer || "—";
  const pend = $("#agentPending");
  if (st.status === "paused_confirm" && st.pending){
    pend.hidden = false;
    $("#agentPendingText").textContent = (LANG==="sk" ? "Agent chce vykonať: " : "The agent wants to run: ")
      + st.pending.tool + " " + JSON.stringify(st.pending.action);
  } else pend.hidden = true;
  if (!running && agentTimer && st.status !== "idle"){ /* keep last state visible */ }
}
async function agentDecide(decision){
  await api("/api/agent/confirm", {method:"POST", body:JSON.stringify({decision})});
  agentTick();
}
$("#btnAgentStart").addEventListener("click", agentStart);
$("#btnAgentStop").addEventListener("click", async () => { await api("/api/agent/stop", {method:"POST", body:JSON.stringify({})}); agentTick(); });
$("#btnAgentApprove").addEventListener("click", () => agentDecide("approve"));
$("#btnAgentSkip").addEventListener("click", () => agentDecide("skip"));

/* ------------------------------------------------------------------ web */
$("#btnWebSearch").addEventListener("click", async () => {
  const q = $("#webQuery").value.trim(); if (!q) return;
  const box = $("#webResults");
  box.innerHTML = '<span class="muted">…</span>';
  const r = await api("/api/tools/search?q=" + encodeURIComponent(q));
  if (r.error){ box.innerHTML = '<span class="muted">✕ ' + r.error + "</span>"; return; }
  box.innerHTML = "";
  (r.results || []).forEach(res => {
    const d = document.createElement("div"); d.className = "web-res";
    d.innerHTML = `<a href="#" class="web-title"></a><div class="web-url"></div><div class="muted small"></div>`;
    d.querySelector(".web-title").textContent = res.title;
    d.querySelector(".web-url").textContent = res.url;
    d.querySelector(".muted").textContent = res.snippet;
    d.querySelector(".web-title").addEventListener("click", async ev => {
      ev.preventDefault();
      const rd = $("#webReader"); rd.hidden = false; rd.textContent = "…";
      const rr = await api("/api/tools/read?url=" + encodeURIComponent(res.url));
      rd.textContent = rr.error ? ("✕ " + rr.error) : rr.text;
    });
    box.appendChild(d);
  });
});

/* ------------------------------------------------------------------ connections */
function renderConn(){
  const wrap = $("#connList"); if (!wrap || !S || !S.connections) return;
  wrap.innerHTML = "";
  S.connections.forEach(c => {
    const d = document.createElement("div"); d.className = "prov";
    const guide = LANG==="sk" ? c.guide_sk : c.guide_en;
    d.innerHTML = `<div class="prov-head"><span class="prov-name">${c.name}</span>
      <span class="pill ${c.configured ? "key" : "nokey"}">${c.configured ? "✓" : "—"}</span></div>
      <p class="guide"></p><div class="conn-fields"></div>
      <div class="row gap"><button class="btn primary" data-a="save">${t("conn_save")}</button>
      <button class="btn" data-a="test">${t("conn_test")}</button>
      <span class="muted conn-status"></span></div>`;
    d.querySelector(".guide").textContent = guide;
    const fw = d.querySelector(".conn-fields");
    c.fields.forEach(f => {
      const row = document.createElement("div"); row.className = "row gap";
      row.innerHTML = `<input type="password" class="grow" data-k="${f.key}">
        <span class="muted small">${f.set ? "✓ " + t("conn_set") : t("conn_notset")}</span>`;
      row.querySelector("input").placeholder = f.label;
      fw.appendChild(row);
    });
    d.querySelector('[data-a="save"]').addEventListener("click", async () => {
      const fields = {};
      d.querySelectorAll("input[data-k]").forEach(i => { fields[i.dataset.k] = i.value; });
      await api("/api/conn/set", {method:"POST", body:JSON.stringify({id:c.id, fields})});
      refresh();
    });
    d.querySelector('[data-a="test"]').addEventListener("click", async () => {
      const st = d.querySelector(".conn-status"); st.textContent = "…";
      const r = await api("/api/conn/test", {method:"POST", body:JSON.stringify({id:c.id})});
      st.textContent = r.ok ? ("✓ " + (r.detail || "OK")) : ("✕ " + (r.error || ""));
    });
    wrap.appendChild(d);
  });
}

/* ------------------------------------------------------------------ boot */
async function refresh(){
  try {
    S = await api("/api/state");
    $("#connDot").className = "dot ok"; $("#connText").textContent = "ONLINE";
    LANG = S.settings.ui_lang || "en";
    applyI18n(); greeting(); reports(); fillModelSelect(); renderProviders(); fillSettings(); fillPilotProviders(); renderConn();
  } catch(e){
    $("#connDot").className = "dot bad"; $("#connText").textContent = "OFFLINE";
  }
}
(async function boot(){
  await refresh(); voiceBadge(); renderHistory(); renderMemory();
})();
