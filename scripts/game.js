// Normal play is always 'photo' and scored. The other modes are practice: no points, never logged.
const MODES = {
  photo: {label:'Normal', pts:[4,3,2,1], clues:['sci','call','choices'], desc:"Name the bird from its photos. Up to three clues: scientific name, call, then four choices."},
  call:  {label:'Calls only', pts:[3,2,1], clues:['sci','choices'], desc:"Hear the call and type the name. Two clues if you need them: scientific name, then four choices."},
  choice:{label:'Multiple choice', pts:[1], clues:[], desc:"See the photos and pick the right name from four similar birds."},
  callchoice:{label:'Calls + choices', pts:[1], clues:[], desc:"Hear the call and pick the right name from four similar birds."},
};
const PRACTICE = ['call','choice','callchoice'];
const isCall = () => mode==='call' || mode==='callchoice';
const isChoice = () => mode==='choice' || mode==='callchoice';
const GUESSES = 3; // typed guesses per bird in normal games, at every difficulty; practice has no limit
const hard = () => !practice && !daily && S.difficulty==='hard'; // the daily game has the same rules for everyone
const REGIONS = [
  ['Australia','au','All Australian birds'],
  ['QLD','seq','SE Queensland'],['QLD','wettropics','Wet Tropics & Cairns'],['QLD','outbackqld','Outback Queensland'],
  ['NSW','sydney','Sydney & Central Coast'],['NSW','northcoast','NSW North Coast'],['NSW','inlandnsw','Inland NSW'],['ACT','canberra','Canberra & Southern Highlands'],
  ['VIC','melbourne','Melbourne & Port Phillip'],['VIC','regionalvic','Regional Victoria'],['TAS','tas','Tasmania'],
  ['SA','adelaide','Adelaide & surrounds'],['SA','outbacksa','Outback SA'],['WA','perth','Perth & South-West'],['WA','kimberley','Kimberley & Pilbara'],
  ['NT','topend','Top End'],['NT','redcentre','Red Centre']];
const REGION_NAME = Object.fromEntries(REGIONS.map(r=>[r[1],r[2]]));
const PACKS = { common:{label:'Regulars', desc:r=>r==='au' ? `The ${regionCount(r,true)} birds that are a regular in at least one region.` : `The 60 birds you're most likely to see in ${REGION_NAME[r]}.`},
                all:{label:'All birds', desc:r=>r==='au' ? `All ${regionCount(r)} birds in the game, from every region.` : `All ${regionCount(r)} regularly recorded species in ${REGION_NAME[r]}.`} };
const regionCount = (r,regulars) => BIRDS.filter(b=>b.reg&&b.reg[r]&&(!regulars||b.reg[r].r<=60)).length;
const packLabel = (p,r) => r==='au' ? (p==='all' ? 'All Australian birds' : 'All Australian birds, regulars') : `${REGION_NAME[r]||REGION_NAME.seq}, ${(PACKS[p]||PACKS.common).label.toLowerCase()}`;
const HABITATS = { any:'Any', W:'Wetlands', C:'Coast & mangroves', R:'Rainforest', B:'Bushland', U:'Gardens & suburbs', O:'Open country' };
const DEFAULTS = {difficulty:'easy', pmode:'choice', pfocus:'all', count:10, pack:'common', region:'seq', habitat:'any', autoplay:'on'};
let S = {...DEFAULTS};
try { S = {...DEFAULTS, ...(JSON.parse(localStorage.getItem('ntb-settings')||'{}')||{})}; } catch(e) {}
// Calls only and multiple choice used to be scored game modes; carry an old choice over to practice.
if(PRACTICE.includes(S.mode)) S.pmode=S.mode; delete S.mode;
if(!PRACTICE.includes(S.pmode)) S.pmode='choice'; if(!PACKS[S.pack]) S.pack='common'; if(!HABITATS[S.habitat]) S.habitat='any'; if(!REGION_NAME[S.region]) S.region='seq';
function saveSettings(){ try { localStorage.setItem('ntb-settings', JSON.stringify(S)); } catch(e) {} }
let BIRDS = [], round = null;

// Set only inside the phone app (app/web/app.js) and null on the website, where everything stays open.
// Free app players get one region they pick once, 10-bird rounds and no missed-birds or habitat practice.
const APP = window.NTBApp || null;
const locked = () => !!APP && !APP.unlocked;
let freeRegion = null;
try { freeRegion = localStorage.getItem('ntb-free-region'); } catch(e) {}
if(!REGION_NAME[freeRegion] || freeRegion==='au') freeRegion=null;
const needsRegion = () => locked() && !freeRegion;
function applyPlan(){ if(locked()) Object.assign(S, {region:freeRegion||DEFAULTS.region, count:10, habitat:'any', pfocus:'all'}); }
applyPlan();
let daily = null; // the daily game being played, or null
let practice = false, mode = 'photo', pack = S.pack, ROUND = S.count;
function applySettings(){ applyPlan(); pack=S.pack; ROUND=S.count; saveSettings(); }
const PTS = () => MODES[mode].pts;

// Spaced repetition (Leitner boxes), saved in this browser only
const BOX_WEIGHT = [3, 8, 4, 2, 1, 0.4]; // box 0 = never seen, 1 = just missed ... 5 = mastered
let SR = {};
try { SR = JSON.parse(localStorage.getItem('ntb-sr') || '{}') || {}; } catch(e) { SR = {}; }
const srKey = (b,m=mode) => m+':'+b.code;
const boxOf = (b,m=mode) => (SR[srKey(b,m)]||{}).box || 0;
function srUpdate(b, ok, used){
  const k=srKey(b), cur=boxOf(b);
  const box = !ok ? 1 : used===0 ? Math.min(5, Math.max(cur,1)+1) : used===1 ? Math.max(cur,2) : Math.max(1, Math.min(cur,2));
  const prev=SR[k]||{};
  SR[k]={box, seen:(prev.seen||0)+1, miss:(prev.miss||0)+(ok?0:1), last:Date.now()};
  try { localStorage.setItem('ntb-sr', JSON.stringify(SR)); } catch(e) {}
}
// Birds to work on: a miss in any mode adds the bird, and it leaves after two right answers in
// practice, or one in normal mode without clues. Starts from misses already saved in SR.
const RIGHTS_TO_CLEAR = 2;
let MISSED = null;
try { MISSED = JSON.parse(localStorage.getItem('ntb-missed') || 'null'); } catch(e) {}
if(!MISSED){ MISSED={}; for(const [k,v] of Object.entries(SR)) if(v.box===1) MISSED[k.split(':')[1]]=RIGHTS_TO_CLEAR; }
function missedUpdate(b, ok, used){
  if(!ok) MISSED[b.code]=RIGHTS_TO_CLEAR;
  else if(MISSED[b.code]){ if(practice ? --MISSED[b.code]<=0 : used===0) delete MISSED[b.code]; }
  try { localStorage.setItem('ntb-missed', JSON.stringify(MISSED)); } catch(e) {}
}
let LOG = [];
try { LOG = JSON.parse(localStorage.getItem('ntb-log') || '[]') || []; } catch(e) { LOG = []; }
function logGame(entry){ LOG.push(entry); try { localStorage.setItem('ntb-log', JSON.stringify(LOG)); } catch(e) {} }
function weightedPick(list,n){
  const out=[], rest=[...list];
  while(out.length<n && rest.length){
    const w=rest.map(b=>BOX_WEIGHT[boxOf(b)]), tot=w.reduce((a,c)=>a+c,0);
    let x=Math.random()*tot, i=0; while(i<rest.length-1 && (x-=w[i])>0) i++;
    out.push(rest.splice(i,1)[0]);
  }
  return out;
}
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z]/g,'');
const words = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').split(/[^a-z']+/).map(w=>w.replace(/'/g,'')).filter(Boolean);
function lev(a,b){const m=a.length,n=b.length,d=Array.from({length:m+1},(_,i)=>[i]);for(let j=1;j<=n;j++)d[0][j]=j;
  for(let i=1;i<=m;i++)for(let j=1;j<=n;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));return d[m][n];}
const tol = t => t.length>12 ? 2 : 1;
const names = b => [b.name, ...(b.alt||[])];
function matches(guess,b){const g=norm(guess); if(!g) return false;
  return names(b).some(n=>{const t=norm(n); return lev(g,t)<=tol(t);});}
const wordHit = (w,list) => list.find(x => x===w || (x.length>4 && lev(w,x)<=1));

// Feedback for a wrong guess: how close was it?
function feedback(guess,b){
  if(hard()) return {close:false, text:'Wrong.'};
  const g=norm(guess), gw=words(guess);
  let best=null;
  for(const n of names(b)){
    const tw=words(n), t=norm(n);
    const hits=gw.filter(w=>wordHit(w,tw));
    const missing=tw.filter(w=>!wordHit(w,gw));
    const extra=gw.filter(w=>!wordHit(w,tw));
    const r={n,hits,missing,extra,dist:lev(g,t),len:t.length};
    if(!best || r.hits.length>best.hits.length || (r.hits.length===best.hits.length && r.dist<best.dist)) best=r;
  }
  const other = BIRDS.find(x=>x.code!==b.code && names(x).some(n=>lev(g,norm(n))<=tol(norm(n))));
  if(best.hits.length && !best.extra.length && best.missing.length)
    return {close:true, text: best.missing.length===1 ? 'So close! Everything you typed is right, but the name has one more word in it.'
                                                    : `Getting warmer: “${best.hits.join(' ')}” is right, but the name has ${best.missing.length} more words.`};
  if(best.hits.length && !best.missing.length && best.extra.length)
    return {close:true, text:`Very close. You have the whole name, plus ${best.extra.length===1?'a word':'some words'} that shouldn't be there.`};
  if(best.dist<=Math.max(3,Math.round(best.len*0.25)))
    return {close:true, text:'Very close. Check your spelling.'};
  if(other && other.family===b.family)
    return {close:true, text:`${other.name} is the right family, but not this bird.`};
  if(best.hits.length)
    return {close:true, text:`Getting warmer: “${best.hits.join(' ')}” is part of the name.`};
  if(other) return {close:false, text:`Not a ${other.name}. Try again or take a clue.`};
  return {close:false, text:'Not quite. Try again or take a clue.'};
}

const shuffle = (a,rnd=Math.random) => { a=[...a]; for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; };
const inRegion = (r=S.region) => BIRDS.filter(b=>b.reg&&b.reg[r]).map(b=>Object.assign(b,{rank:b.reg[r].r, where:b.reg[r].w}));
// Australia-wide entry for each bird, worked out from its regions so birds.json needs no extra data.
// Rank is its best rank anywhere, so the regulars are every bird that is a regular in some region.
function addAustralia(){
  const all = REGIONS.map(r=>r[1]).filter(k=>k!=='au' && BIRDS.some(b=>b.reg&&b.reg[k]));
  const list = a => a.length<2 ? a.join('') : a.slice(0,-1).join(', ')+' and '+a[a.length-1];
  for(const b of BIRDS){
    const ks = all.filter(k=>b.reg&&b.reg[k]); if(!ks.length) continue;
    const top = [...ks].sort((x,y)=>b.reg[x].r-b.reg[y].r).slice(0,3).map(k=>REGION_NAME[k]);
    b.reg.au = { r:Math.min(...ks.map(k=>b.reg[k].r)),
      w: ks.length<=3 ? `Regularly recorded in ${list(top)}.` : `Regularly recorded in ${ks.length} of ${all.length} regions. Ranks highest in ${list(top)}.` };
  }
}
const missedPool = () => inRegion().filter(b=>MISSED[b.code] && (!isCall()||b.sound));
const pool = () => (pack==='common' ? inRegion().filter(b=>b.rank<=60) : inRegion()).filter(b=>(!isCall()||b.sound) && (S.habitat==='any'||(b.hab||[]).includes(S.habitat)));

function similar(bird, region=S.region, rnd=Math.random){
  const local = BIRDS.filter(b=>b.code!==bird.code && b.reg && b.reg[region]);
  const others = local.length>=20 ? local : BIRDS.filter(b=>b.code!==bird.code);
  const fam = shuffle(others.filter(b=>b.family===bird.family),rnd);
  const ord = shuffle(others.filter(b=>b.order===bird.order && b.family!==bird.family),rnd);
  const rest = shuffle(others.filter(b=>b.order!==bird.order),rnd);
  return shuffle([bird, ...[...fam,...ord,...rest].slice(0,3)],rnd);
}

// Daily game: one scored game a day, the same 10 Australian birds for everyone. The birds come from
// daily.json (scripts/daily_schedule.py), and the day changes at midnight where the player is.
const DAILY_URL = 'https://name-that-birb.netlify.app';
let SCHEDULE = null;
// cur = the latest game: {n, res:[{c,ok,pts,clues}], clues, wrong}, saved as you play so leaving or
// reloading can't restart it. done = points by day number, used for the streak.
let DAILY = {cur:null, done:{}};
function loadDaily(){ try { DAILY = {cur:null, done:{}, ...(JSON.parse(localStorage.getItem('ntb-daily')||'{}')||{})}; } catch(e) {} }
loadDaily();
function saveDaily(){ try { localStorage.setItem('ntb-daily', JSON.stringify(DAILY)); } catch(e) {} }
function dayNumber(){
  const now=new Date(), [y,m,d]=SCHEDULE.start.split('-').map(Number);
  return Math.round((Date.UTC(now.getFullYear(),now.getMonth(),now.getDate())-Date.UTC(y,m-1,d))/864e5)+1;
}
function seeded(text){ // small repeatable random numbers, so everyone sees the same four choices
  let h=2166136261; for(const c of text) h=Math.imul(h^c.charCodeAt(0),16777619);
  return ()=>{ h=(h+0x6D2B79F5)|0; let t=Math.imul(h^(h>>>15),1|h); t=(t+Math.imul(t^(t>>>7),61|t))^t; return ((t^(t>>>14))>>>0)/4294967296; };
}
function dailyBirds(n){
  const D=SCHEDULE.days, codes=D[(((n-1)%D.length)+D.length)%D.length];
  // A bird taken out of the game since the list was made, or whose photos can't be used in the app, is swapped for the same regular for everyone.
  const spare=shuffle(BIRDS.filter(b=>b.reg&&b.reg.au&&b.reg.au.r<=60&&!codes.includes(b.code)),seeded('spare'+n));
  return codes.map(c=>BIRDS.find(b=>b.code===c&&!b.photos.some(p=>p.nc))||spare.pop());
}
const dailyToday = () => { const n=dayNumber(); return DAILY.cur&&DAILY.cur.n===n ? DAILY.cur : {n, res:[], clues:0, wrong:0}; };
function streak(n){ let k=DAILY.done[n]!==undefined?n:n-1, c=0; while(DAILY.done[k]!==undefined){c++;k--;} return c; }
function startDaily(){
  loadDaily(); // another tab may have moved it on
  practice=false; mode='photo'; daily=DAILY.cur=dailyToday(); inRegion('au');
  const birds=dailyBirds(daily.n);
  round = { birds, i:daily.res.length, results:daily.res.map((r,k)=>({bird:birds[k], ok:r.ok, pts:r.pts, clues:r.clues})) };
  saveDaily(); window.scrollTo(0,0);
  round.i<birds.length ? showBird() : dailyResults();
}
function dailyFinish(r){
  daily.res.push({c:r.bird.code, ok:r.ok, pts:r.pts, clues:r.clues}); daily.clues=daily.wrong=0;
  if(daily.res.length===round.birds.length){
    const score=daily.res.reduce((s,x)=>s+x.pts,0); DAILY.done[daily.n]=score;
    if(APP) APP.sendScores(DAILY.done, SCHEDULE.start);
    logGame({t:Date.now(), daily:daily.n, mode:'photo', pack:'all', region:'au', difficulty:'easy', score, max:round.birds.length*PTS()[0], named:daily.res.filter(x=>x.ok).length,
      n:round.birds.length, habitat:'any', clueless:daily.res.filter(x=>x.ok&&!x.clues).length, missed:daily.res.filter(x=>!x.ok).map(x=>x.c)});
  }
  saveDaily();
}
const squares = res => res.map(r=>({4:'🟩',3:'🟨',2:'🟧',1:'🟥'}[r.pts]||'⬛')).join('');
function shareText(cur){
  const k=streak(cur.n);
  return `Name That Bird #${cur.n}: ${DAILY.done[cur.n]}/${cur.res.length*MODES.photo.pts[0]}\n${squares(cur.res)}\n${k>1?`🔥 ${k} day streak\n`:''}${DAILY_URL}`;
}
const shareRow = cur => `<div class="squares" role="img" aria-label="Points for each bird: ${cur.res.map(r=>r.pts).join(', ')}">${squares(cur.res)}</div>`;
function wireShare(cur){
  const btn=$('#share'), text=shareText(cur);
  btn.onclick=async()=>{
    if(APP){ APP.share(text); return; }
    if(navigator.share && matchMedia('(pointer:coarse)').matches){
      try { await navigator.share({text}); return; } catch(e) { if(e.name==='AbortError') return; }
    }
    try { await navigator.clipboard.writeText(text); btn.textContent='Copied'; setTimeout(()=>{btn.textContent='Share result';},2000); }
    catch(e) { const t=document.createElement('textarea'); t.className='sharetext'; t.readOnly=true; t.rows=4; t.value=text; t.setAttribute('aria-label','Your result to copy'); btn.parentNode.after(t); t.select(); btn.disabled=true; }
  };
}
const streakStats = n => { const k=streak(n); return `<div class="stats"><span><b>${k}</b> day streak</span><span><b>${Object.keys(DAILY.done).length}</b> daily game${Object.keys(DAILY.done).length===1?'':'s'} played</span></div>`; };
function dailyCard(){
  if(!SCHEDULE) return `<div class="panel"><h2>Today's game</h2><p class="summary">Today's birds could not load. Refresh the page to try again.</p></div>`;
  const cur=dailyToday(), n=cur.n, left=10-cur.res.length, going=cur.res.length||cur.clues||cur.wrong, k=streak(n);
  const date=new Date().toLocaleDateString('en-AU',{weekday:'long',day:'numeric',month:'long'});
  const top=`<div><p class="eyebrow">Daily game #${n} · ${date}</p>`;
  if(!left) return `<div class="panel daily">${top}<h2>You scored ${DAILY.done[n]} out of 40</h2></div>${shareRow(cur)}${streakStats(n)}
    <div class="row"><button class="primary" id="share">Share result</button>${boardButton()}<button id="daily">See today's birds</button></div>
    <p class="summary">New birds at midnight.</p></div>`;
  return `<div class="panel daily">${top}<h2>${going?`You're on bird ${cur.res.length+1} of 10`:'10 Australian birds, one go a day'}</h2></div>
    <p class="summary">Everyone gets the same birds, from common to tricky. You have ${GUESSES} guesses per bird, and each clue costs a point.</p>
    ${k?streakStats(n):''}
    <div class="row"><button class="primary play" id="daily">${going?"Continue today's game":"Play today's game"}</button>${boardButton()}</div></div>`;
}
function dailyResults(){
  const cur=daily||dailyToday(), R=round.results, score=R.reduce((s,r)=>s+r.pts,0);
  $('#app').innerHTML = `
  <div><p class="eyebrow">Daily game #${cur.n}</p><h1>Today's result</h1></div>
  <div class="panel">
    <div class="row" style="gap:16px"><span class="big">${score}</span><span>out of ${R.length*PTS()[0]} points<br>${R.filter(r=>r.ok).length} of ${R.length} birds named</span></div>
    ${shareRow(cur)}${streakStats(cur.n)}
    <div class="row"><button class="primary" id="share">Share result</button>${boardButton()}<button id="practice">Practice</button><button id="home">Home</button></div>
    ${resultTable(R)}
    <p class="credit">New birds at midnight. Sharing shows your points, not the birds.</p>
  </div>`;
  wireShare(cur); wireApp(dailyResults); $('#home').onclick=home; $('#practice').onclick=openPractice;
}
const resultTable = R => `<table>${R.map(r=>`<tr><td>${r.ok?'✓':'✗'}</td><td>${esc(r.bird.name)}<br><span class="credit">${r.clues?`${r.clues} clue${r.clues>1?'s':''}`:'no clues'}</span></td><td class="n">${r.pts}</td></tr>`).join('')}</table>`;

// App only: Game Center scoreboard, the free region and the one-off upgrade
const boardButton = () => APP ? '<button id="board">Scoreboard</button><p class="msg" id="boardmsg" aria-live="polite" hidden></p>' : '';
const upgradeButton = text => `<button data-upgrade>${text}</button>`;
function wireApp(back){
  const board=$('#board');
  if(board) board.onclick=async()=>{ const m=$('#boardmsg'); m.hidden=true;
    const problem=await APP.showScoreboard(); if(problem){ m.textContent=problem; m.hidden=false; } };
  document.querySelectorAll('[data-upgrade]').forEach(b=>b.onclick=()=>upgrade(back));
}
const openPractice = () => { needsRegion() ? chooseRegion(openPractice) : practiceMenu(); window.scrollTo(0,0); };
function chooseRegion(next){
  homeDay=null;
  const states=[...new Set(REGIONS.map(r=>r[0]))].filter(st=>st!=='Australia');
  let pick=null;
  $('#app').innerHTML = `
  <div><p class="eyebrow">Name That Bird</p><h1>Pick your free region</h1></div>
  <div class="panel">
    <p class="summary">Practice and scored rounds use birds from this region. You can only pick once, so choose the one you know best. The daily game always covers all of Australia.</p>
    ${states.map(st=>`<fieldset class="setting"><legend>${st}</legend><div class="row">${REGIONS.filter(r=>r[0]===st).map(([,k,n])=>`<button data-region="${k}" aria-pressed="false">${esc(n)}</button>`).join('')}</div></fieldset>`).join('')}
    <div class="row"><button class="primary" id="keep" disabled>Pick a region</button><button id="home">Home</button></div>
  </div>`;
  document.querySelectorAll('[data-region]').forEach(b=>b.onclick=()=>{ pick=b.dataset.region;
    document.querySelectorAll('[data-region]').forEach(x=>x.setAttribute('aria-pressed',x===b));
    $('#keep').disabled=false; $('#keep').textContent=`Use ${REGION_NAME[pick]}`; });
  $('#keep').onclick=()=>{ freeRegion=pick; try { localStorage.setItem('ntb-free-region',pick); } catch(e) {} applySettings(); next(); window.scrollTo(0,0); };
  $('#home').onclick=home;
}
function upgrade(back){
  homeDay=null; window.scrollTo(0,0);
  $('#app').innerHTML = `
  <div><p class="eyebrow">Name That Bird</p><h1>Unlock every region</h1></div>
  <div class="panel" id="upgrade">
    <ul class="perks"><li>All 16 regions, plus All Australian birds</li><li>Rounds of 20 or 30 birds</li><li>Practise only the birds you've missed</li><li>Pick birds by habitat, like wetlands or rainforest</li></ul>
    <p class="summary">You pay once and keep it. The daily game and scoreboard stay free for everyone.</p>
    <div class="row"><button class="primary play" id="buy">${APP.price?`Unlock for ${esc(APP.price)}`:'Unlock'}</button><button id="back">Not now</button></div>
    <p class="msg" id="buymsg" aria-live="polite" hidden></p>
    <button class="link" id="restore" style="align-self:flex-start">Restore a past purchase</button>
  </div>`;
  const run=async action=>{
    const m=$('#buymsg'), btns=[$('#buy'),$('#restore')]; m.hidden=true; btns.forEach(b=>b.disabled=true);
    const problem=await action(); if(!$('#upgrade')) return;
    if(APP.unlocked){ applySettings(); back(); window.scrollTo(0,0); return; }
    btns.forEach(b=>b.disabled=false); if(problem){ m.textContent=problem; m.hidden=false; }
  };
  $('#buy').onclick=()=>run(APP.buy); $('#restore').onclick=()=>run(APP.restore);
  if(!APP.price) APP.loadPrice();
  $('#back').onclick=()=>{ back(); window.scrollTo(0,0); };
}
// A purchase can also arrive later, such as after a parent approves it, or be refunded.
if(APP) APP.onPlanChange=()=>{ applySettings(); if($('#upgrade')||homeDay) home(); };

function birdOfDay(){
  const now=new Date(), day=Math.floor((Date.UTC(now.getFullYear(),now.getMonth(),now.getDate()))/864e5);
  const today=SCHEDULE?dailyBirds(dayNumber()):[]; // don't give away one of today's birds
  const L=inRegion().filter(b=>!today.includes(b)); return L[(day*37)%L.length];
}
const summary = () => [`${Math.min(ROUND,pool().length)} birds`, packLabel(pack,S.region)+(S.habitat==='any'?'':' ('+HABITATS[S.habitat]+')'), S.difficulty==='hard'?'Hard':'Easy'].join(' · ');
let homeDay = null; // the date the home page was drawn, to refresh it when the day changes
document.addEventListener('visibilitychange',()=>{ if(!document.hidden && APP && SCHEDULE) APP.sendScores(DAILY.done, SCHEDULE.start); if(!document.hidden && homeDay && homeDay!==new Date().toDateString()) home(); });
function home(){
  daily=null; practice=false; mode='photo'; loadDaily(); window.scrollTo(0,0);
  const bd=birdOfDay(), over=SCHEDULE && dailyToday().res.length>=10;
  $('#app').innerHTML = `
  <div><p class="eyebrow">Bird memory game</p><h1>Name That Bird</h1></div>
  ${dailyCard()}
  <div class="panel">
    <div><h2>Practice</h2><p class="summary">Calls only or multiple choice, as many rounds as you like, with no points.</p></div>
    <div class="row"><button class="${over?'primary play':'play'}" id="practice">Practice</button></div>
  </div>
  <div class="panel">
    <div><h2 class="sub">Extra scored rounds</h2><p class="summary">${needsRegion()?'Pick your free region to start.':esc(summary())}</p></div>
    ${needsRegion()?'':progressLine()}
    <div class="row"><button id="start">Play a round</button><button id="settings">Settings</button>${LOG.length?'<button id="hist">History</button>':''}</div>
  </div>
  ${locked()?`<div class="panel"><div><h2 class="sub">Unlock every region</h2><p class="summary">All 16 regions, longer rounds, and practice by habitat or missed birds. Pay once.</p></div><div class="row">${upgradeButton('See what you get')}</div></div>`:''}
  <div class="panel botd">
    <p class="eyebrow">Bird of the day</p>
    ${carousel(bd)}
    <div><h2>${esc(bd.name)}</h2><span class="sci">${esc(bd.sci)} · ${esc(bd.family)}</span></div>
    ${bd.sound?`<audio controls preload="none" src="${esc(bd.sound)}"></audio>`:''}
    ${infoCard(bd)}
  </div>`;
  wireCarousel(bd);
  wireReset(home);
  const h=$('#hist'); if(h) h.onclick=history;
  const openSettings=()=>{ needsRegion() ? chooseRegion(openSettings) : settings(); window.scrollTo(0,0); };
  $('#settings').onclick=openSettings;
  $('#practice').onclick=openPractice;
  $('#start').onclick=()=>{ needsRegion() ? chooseRegion(startRound) : startRound(); window.scrollTo(0,0); };
  wireApp(home);
  if($('#daily')) $('#daily').onclick=startDaily;
  if($('#share')) wireShare(dailyToday());
  homeDay=new Date().toDateString();
}

function seg(id,label,opts,val,note){
  return `<fieldset class="setting"><legend>${label}</legend>
    <div class="seg" role="group" aria-label="${label}">${opts.map(([v,l,dis,paid])=>`<button ${paid&&locked()?'data-upgrade':'data-set'}="${id}" data-v="${v}" aria-pressed="${String(val)===String(v)}" ${dis?'disabled':''}>${l}${paid&&locked()?' <span aria-label="in the full version">🔒</span>':''}</button>`).join('')}</div>
    ${note?`<p class="credit">${note}</p>`:''}</fieldset>`;
}
function regionSelect(){
  if(locked()) return `<fieldset class="setting"><legend>Region</legend><p class="summary">${esc(REGION_NAME[S.region])}</p><div class="row">${upgradeButton('Unlock all 16 regions')}</div></fieldset>`;
  return `<fieldset class="setting"><legend>Region</legend>
      <select id="region" class="regsel" aria-label="Region">${[...new Set(REGIONS.map(r=>r[0]))].map(st=>`<optgroup label="${st}">${REGIONS.filter(r=>r[0]===st).map(([,k,n])=>{const ok=BIRDS.some(b=>b.reg&&b.reg[k]);return `<option value="${k}" ${S.region===k?'selected':''} ${ok?'':'disabled'}>${esc(n)}${ok?'':' (coming soon)'}</option>`;}).join('')}</optgroup>`).join('')}</select>
    </fieldset>`;
}
function wireOptions(redraw){
  wireApp(redraw);
  if($('#region')) $('#region').onchange=e=>{ S.region=e.target.value; applySettings(); redraw(); };
  document.querySelectorAll('[data-set]').forEach(b=>b.onclick=()=>{
    const k=b.dataset.set; S[k]= k==='count' ? +b.dataset.v : b.dataset.v; applySettings(); redraw(); });
}
function practiceMenu(){
  homeDay=null; daily=null; practice=true; mode=S.pmode;
  const missed=missedPool().length;
  if(!missed) S.pfocus='all';
  const focus = S.pfocus, n=focus==='missed' ? missed : pool().length;
  const from = focus==='missed' ? '' : ` from ${packLabel(pack,S.region)}${S.habitat==='any'?'':' ('+HABITATS[S.habitat]+')'}`;
  $('#app').innerHTML = `
  <div><p class="eyebrow">Name That Bird</p><h1>Practice</h1></div>
  <div class="panel">
    <p class="summary">Play as many rounds as you like. Practice has no points and stays out of your score history.</p>
    ${seg('pmode','Practise with',PRACTICE.map(k=>[k,MODES[k].label]),S.pmode,MODES[S.pmode].desc)}
    ${seg('pfocus','Birds',[['all','All in my settings'],['missed',`Ones I've missed (${missed})`,!missed,true]],focus,
      focus==='missed'?'Birds you got wrong in any mode. Each one drops off after two right answers in practice.':missed?'Birds you find hard turn up more often.':`Birds you get wrong${isCall()?' that have a call':''} in this region will collect here to practise.`)}
    ${regionSelect()}
    <p class="credit" style="margin:0">${n ? `${Math.min(ROUND,n)} bird${Math.min(ROUND,n)===1?'':'s'} per round${esc(from)}.` : 'No birds match your settings. Try a different habitat.'}</p>
    <div class="row"><button class="primary" id="start" ${n?'':'disabled'}>Start practice</button><button id="settings">Settings</button><button id="home">Home</button></div>
  </div>`;
  wireOptions(practiceMenu);
  $('#start').onclick=startPractice; $('#home').onclick=home; $('#settings').onclick=()=>{ settings(practiceMenu); window.scrollTo(0,0); };
}
function settings(back=home){
  homeDay=null; daily=null; practice=false; mode='photo';
  $('#app').innerHTML = `
  <div><p class="eyebrow">Name That Bird</p><h1>Settings</h1></div>
  <div class="panel">
    <p class="summary">For practice and extra scored rounds. The daily game is the same for everyone.</p>
    ${seg('difficulty','Difficulty',[['easy','Easy'],['hard','Hard']],S.difficulty,
      S.difficulty==='hard'?`You get ${GUESSES} guesses per bird with no hints about how close you were, and photos lose their male, female and juvenile labels until you answer.`:`You get ${GUESSES} guesses per bird. Wrong guesses tell you how close you were, like a missing word or a spelling slip.`)}
    ${seg('count','Birds per round',[[10,'10'],[20,'20',false,true],[30,'30',false,true]],S.count)}
    ${regionSelect()}
    ${seg('pack','Birds',Object.entries(PACKS).map(([k,p])=>[k,p.label]),S.pack,PACKS[S.pack].desc(S.region))}
    ${seg('habitat','Habitat',Object.entries(HABITATS).map(([k,l])=>[k,l,false,k!=='any']),S.habitat, (()=>{const n=pool().length; return S.habitat==='any'?'Birds from every habitat.':`${n} ${S.region==='au'?'Australian birds':'birds in this region'} are found in ${HABITATS[S.habitat].toLowerCase()}.${n<ROUND?` Rounds will be ${n} birds long.`:''}`;})())}
    ${seg('autoplay','Autoplay calls',[['on','On'],['off','Off']],S.autoplay, S.autoplay==='on'?'Calls start playing as soon as they appear.':'Press play to hear each call.')}
    <div class="row"><button class="primary" id="done">Done</button><button class="link" id="defaults">Restore defaults</button></div>
  </div>`;
  wireOptions(()=>settings(back));
  $('#done').onclick=()=>{ back(); window.scrollTo(0,0); };
  $('#defaults').onclick=()=>{ S={...DEFAULTS}; applySettings(); settings(back); };
}

function progressLine(){
  const p=pool(), seen=p.filter(b=>boxOf(b)>0).length, known=p.filter(b=>boxOf(b)>=4).length, miss=p.filter(b=>boxOf(b)===1).length;
  if(!seen) return '';
  return `<div class="stats"><span><b>${known}</b> of ${p.length} known</span><span><b>${miss}</b> to revisit</span><span><b>${p.length-seen}</b> not seen yet</span>
    <button class="link" id="reset">Reset progress</button></div><p class="credit" style="margin:0">Progress in ${practice?'practice, '+esc(MODES[mode].label.toLowerCase()):'normal mode'}, ${esc(packLabel(pack,S.region))}.</p>`;
}
function wireReset(after){
  const rs=$('#reset'); if(!rs) return;
  rs.onclick=()=>{ if(rs.dataset.armed){ for(const k of Object.keys(SR)) if(k.startsWith(mode+':')) delete SR[k];
      try{localStorage.setItem('ntb-sr',JSON.stringify(SR));}catch(e){} after(); } else { rs.dataset.armed=1; rs.textContent='Tap again to reset'; } };
}
function startPractice(){
  daily=null; practice=true; mode=S.pmode; applySettings();
  const missed = S.pfocus==='missed' ? missedPool() : [], from = S.pfocus==='missed' ? missed : pool();
  if(!from.length){ practiceMenu(); return; }
  round = { birds: weightedPick(from,ROUND), i:0, results:[] };
  showBird(); window.scrollTo(0,0);
}
function startRound(){
  daily=null; practice=false; mode='photo'; applySettings();
  if(!pool().length){ settings(); return; }
  round = { birds: weightedPick(pool(),ROUND), i:0, results:[] };
  showBird(); window.scrollTo(0,0);
}

function carousel(b,hideLabels=false){
  const n=b.nPhotos||1;
  return `<div class="photo" id="ph" data-k="0" ${hideLabels?'data-hl="1"':''}>
      <div class="strip" style="width:${n*100}%"><img src="${esc(b.strip)}" alt="Photos of the mystery bird" draggable="false"></div>
      <span class="tag" ${(b.photos[0]||{}).label&&!hideLabels?'':'hidden'}>${esc((b.photos[0]||{}).label)}</span>
      ${n>1?`<button class="nav prev" aria-label="Previous photo">‹</button><button class="nav next" aria-label="Next photo">›</button>
      <div class="dots">${Array.from({length:n},(_,k)=>`<i class="${k?'':'on'}"></i>`).join('')}</div>`:''}
    </div>`;
}
function wireCarousel(b){
  const n=b.nPhotos||1, ph=$('#ph'); if(!ph) return; if(n<2){ ph._go=()=>{const t=ph.querySelector('.tag'); t.hidden=!(b.photos[0]||{}).label||!!ph.dataset.hl;}; return; }
  const go=k=>{k=(k+n)%n; ph.dataset.k=k; ph.querySelector('.strip').style.transform=`translateX(${-k*100/n}%)`;
    ph.querySelectorAll('.dots i').forEach((d,j)=>d.classList.toggle('on',j===k));
    const t=ph.querySelector('.tag'), l=(b.photos[k]||{}).label; t.textContent=l||''; t.hidden=!l||!!ph.dataset.hl;};
  ph._go=go;
  ph.querySelector('.prev').onclick=()=>go(+ph.dataset.k-1);
  ph.querySelector('.next').onclick=()=>go(+ph.dataset.k+1);
  let x0=null;
  ph.addEventListener('pointerdown',e=>{x0=e.clientX;});
  ph.addEventListener('pointerup',e=>{if(x0===null)return; const dx=e.clientX-x0; x0=null; if(Math.abs(dx)>40) go(+ph.dataset.k+(dx<0?1:-1));});
}

// Birds without a recording have no call clue, so they have one clue fewer and lose at most two points.
const cluesFor = b => MODES[mode].clues.filter(c=>c!=='call'||b.sound);
function showBird(){
  homeDay=null;
  const b = round.birds[round.i];
  const st = round.cur = { clues:0, done:false, choices:null }, clues=cluesFor(b);
  $('#app').innerHTML = `
  <div class="topbar"><p class="eyebrow">${daily?`Daily #${daily.n} · `:practice?'Practice · ':''}Bird ${round.i+1} of ${round.birds.length}</p><span class="score">${practice ? `${round.results.filter(r=>r.ok).length} right` : `${round.results.reduce((s,r)=>s+r.pts,0)} pts`}</span></div>
  <div class="progress">${round.birds.map((_,k)=>`<i class="${k<round.i?'done':k===round.i?'now':''}"></i>`).join('')}</div>
  <div class="panel">
    ${!isCall() ? carousel(b, hard()) : `<div class="listen"><span class="eyebrow">Listen</span><audio controls ${S.autoplay==='on'?'autoplay':''} src="${esc(b.sound)}"></audio></div>`}
 ${isChoice()?'':`<form class="guess" id="gf" autocomplete="off"><input id="g" autocapitalize="words" autocorrect="off" spellcheck="false" enterkeyhint="go" placeholder="What's this bird?${practice?'':` (${GUESSES} guesses)`}" aria-label="Bird name"><button class="primary">Guess</button></form>`}
    <p class="msg" id="msg" aria-live="polite" ${isChoice()?'hidden':''}></p>
    <div class="clues" ${isChoice()?'hidden':''} style="grid-template-columns:repeat(${clues.length},1fr)">
      ${clues.map((c,k)=>`<button data-c="${k+1}" ${k?'disabled':''}><span>${{sci:'Scientific name',call:'🔊 Call',choices:'Four choices'}[c]}</span>${practice?'':'<small>−1 point</small>'}</button>`).join('')}
    </div>
    <div id="cluebox" style="display:flex;flex-direction:column;gap:12px"></div>
    <div class="row" ${isChoice()?'hidden':''}><button id="skip">Give up</button></div>
    ${practice?'<div class="row"><button class="link" id="stop">End practice</button></div>':''}
    ${daily?'<div class="row"><button class="link" id="later">Finish later</button></div>':''}
  </div>`;
  if(!isCall()) wireCarousel(b);
  if(practice) $('#stop').onclick=()=>{ round.results.length?results():practiceMenu(); window.scrollTo(0,0); };
  if(daily) $('#later').onclick=home;
  $('#skip').onclick=()=>finish(false);
  document.querySelectorAll('.clues button').forEach(btn=>btn.onclick=()=>clue(+btn.dataset.c));
  if(isChoice()){ showChoices(b,isCall()?'Which bird is calling?':'Which bird is this?'); return; }
  if(daily) resumeBird(st);
  if(!APP) $('#g').focus(); // on a phone this would open the keyboard over the photo
  $('#gf').onsubmit = e => { e.preventDefault(); if(st.done) return;
    const v=$('#g').value; if(!v.trim()) return;
    if(matches(v,b)) return finish(true);
    st.wrong=(st.wrong||0)+1;
    const left = practice ? Infinity : GUESSES-st.wrong;
    if(left<=0) return finish(false);
    if(daily){ daily.wrong=st.wrong; saveDaily(); }
    const f=feedback(v,b), m=$('#msg'); m.textContent = practice ? f.text : `${f.text} ${left} guess${left===1?'':'es'} left.`; m.classList.toggle('close',f.close); $('#g').select(); };
}

// Puts back the clues and wrong guesses already used on this bird
function resumeBird(st){
  const {clues,wrong}=daily;
  for(let k=1;k<=Math.min(clues,cluesFor(round.birds[round.i]).length);k++) clue(k);
  if(wrong){ st.wrong=wrong; $('#msg').textContent=`${GUESSES-wrong} guess${GUESSES-wrong===1?'':'es'} left.`; }
}
function clue(n){
  const b=round.birds[round.i], st=round.cur; if(st.done||n!==st.clues+1) return;
  st.clues=n; if(daily){ daily.clues=n; saveDaily(); }
  document.querySelectorAll('.clues button').forEach(btn=>{const c=+btn.dataset.c; btn.disabled=c!==st.clues+1; if(c<=st.clues) btn.classList.add('used');});
  const d=document.createElement('div'); d.className='clue';
  const kind=cluesFor(b)[n-1];
  if(kind==='sci'){
    d.innerHTML = `<span class="eyebrow">Scientific name</span><span class="sciclue"><i>${esc(b.sci)}</i></span>`;
  } else if(kind==='call'){
    d.innerHTML = `<span class="eyebrow">Call</span><audio controls ${S.autoplay==='on'?'autoplay':''} src="${esc(b.sound)}"></audio>`;
  } else { showChoices(b,'Which one is it?'); return; }
  $('#cluebox').appendChild(d);
}
function showChoices(b,title){
  const st=round.cur, d=document.createElement('div'); d.className='clue';
  st.choices = daily ? similar(b,'au',seeded(daily.n+b.code)) : similar(b);
  d.innerHTML = `<span class="eyebrow">${title}</span><div class="choices">${st.choices.map((c,k)=>`<button data-k="${k}">${esc(c.name)}</button>`).join('')}</div>`;
  d.querySelectorAll('.choices button').forEach(btn=>btn.onclick=()=>{
    const pick=st.choices[+btn.dataset.k]; d.querySelectorAll('.choices button').forEach(x=>x.disabled=true);
    btn.classList.add(pick.code===b.code?'right':'wrong');
    if(pick.code!==b.code){ const r=d.querySelector(`[data-k="${st.choices.indexOf(b)}"]`); if(r) r.classList.add('right'); }
    finish(pick.code===b.code);
  });
  $('#cluebox').appendChild(d);
}

function infoCard(b){
  const link=(url,text)=>url?`<a href="${esc(url)}" target="_blank" rel="noopener">${esc(text)}</a>`:esc(text);
  const licence=l=>{ const m=/^CC (BY[A-Z-]*) ([\d.]+)$/.exec(l||''); return link(m?`https://creativecommons.org/licenses/${m[1].toLowerCase()}/${m[2]}/`:l==='CC0'?'https://creativecommons.org/publicdomain/zero/1.0/':'', l||''); };
  const site=u=>/xeno-canto/.test(u)?'xeno-canto':'iNaturalist';
  const credits=[...(b.photos||[]).map((p,k)=>`Photo ${k+1}${p.label?' ('+esc(p.label.toLowerCase())+')':''}: ${p.src?`${esc(p.by)}, ${link(p.src,'iNaturalist')}, ${licence(p.lic)}, cropped`:`${esc(p.by)} via iNaturalist`}`),
    b.sound?`Call: ${esc(b.soundBy)}, ${link(b.soundSrc,site(b.soundSrc))}, ${licence(b.soundLic)}, trimmed`:''].filter(Boolean).join('<br>');
  return `<div class="info">
    <dl>
      ${b.id?`<dt>Key features</dt><dd class="keyf">${esc(b.id)}</dd>`:''}
      <dt>Where</dt><dd>${esc(b.where)}${b.hab?`<br><span class="credit">Habitat: ${esc(b.hab.map(h=>HABITATS[h]).join(', '))}</span>`:''}</dd>
      <dt>What</dt><dd>${esc(b.desc)}</dd>
      ${b.alt&&b.alt.length?`<dt>Also</dt><dd>${esc(b.alt.join(', '))}</dd>`:''}
    </dl>
    <span class="credit">${credits}<br>Description: ${link(`https://en.wikipedia.org/wiki/${encodeURIComponent(b.sci.replace(/ /g,"_"))}`,"Wikipedia")}, ${licence("CC BY-SA 4.0")}, shortened</span>
  </div>`;
}

function finish(ok){
  const b=round.birds[round.i], st=round.cur; if(st.done) return; st.done=true;
  const used = isChoice() ? 0 : st.clues;
  const pts = ok ? PTS()[Math.min(used,PTS().length-1)] : 0;
  round.results.push({bird:b, ok, pts, clues:st.clues});
  if(daily) dailyFinish(round.results[round.results.length-1]);
  srUpdate(b, ok, used); missedUpdate(b, ok, used);
  document.querySelectorAll('.clues button, #gf button, #g').forEach(x=>x.disabled=true); $('#skip').hidden=true;
  const ph=$('#ph'); if(ph && ph.dataset.hl){ delete ph.dataset.hl; ph._go && ph._go(+ph.dataset.k); }
  if(round.i+1<round.birds.length){ const nb=round.birds[round.i+1]; if(nb.strip) new Image().src=nb.strip; }
  const r=document.createElement('div'); r.className='result '+(ok?'ok':'no');
  r.innerHTML = `<span class="eyebrow">${ok?(practice?'Correct':`Correct · +${pts} pt${pts===1?'':'s'}`):'The answer was'}</span><h2>${esc(b.name)}</h2><span class="sci">${esc(b.sci)} · ${esc(b.family)}</span>
    ${isCall() ? carousel(b) : ''}
    ${infoCard(b)}
    <div class="row"><button class="primary" id="next">${round.i+1<round.birds.length?'Next bird':'See results'}</button></div>`;
  $('#cluebox').after(r); $('#msg').textContent='';
  if(isCall()) wireCarousel(b);
  $('#next').focus({preventScroll:true}); r.scrollIntoView({behavior:'smooth',block:'nearest'});
  $('#next').onclick=()=>{ round.i++; round.i<round.birds.length?showBird():results(); window.scrollTo(0,0); };
}

function practiceResults(){
  const R=round.results, right=R.filter(r=>r.ok).length, left=missedPool().length;
  $('#app').innerHTML = `
  <div><p class="eyebrow">Practice · ${esc(MODES[mode].label)}</p><h1>Practice round done</h1></div>
  <div class="panel">
    <div class="row" style="gap:16px"><span class="big">${right}</span><span>of ${R.length} bird${R.length===1?'':'s'} right</span></div>
    <table>${R.map(r=>`<tr><td>${r.ok?'✓':'✗'}</td><td>${esc(r.bird.name)}${r.clues?`<br><span class="credit">${r.clues} clue${r.clues>1?'s':''}</span>`:''}</td></tr>`).join('')}</table>
    ${progressLine()}
    <div class="row"><button class="primary" id="again">Practise again</button>${left?`<button id="missed">Practise missed birds (${left})${locked()?' <span aria-label="in the full version">🔒</span>':''}</button>`:''}<button id="change">Change practice</button><button id="home">Home</button></div>
  </div>`;
  $('#again').onclick=startPractice; $('#change').onclick=()=>{ practiceMenu(); window.scrollTo(0,0); }; $('#home').onclick=home; wireReset(practiceResults);
  if(left) $('#missed').onclick=()=>{ if(locked()) return upgrade(practiceResults); S.pfocus='missed'; startPractice(); };
}
function results(){
  if(practice) return practiceResults();
  if(daily) return dailyResults();
  const N=round.birds.length, total=round.results.reduce((s,r)=>s+r.pts,0), max=N*PTS()[0];
  if(!round.logged){ round.logged=true; logGame({t:Date.now(), mode, pack, region:S.region, difficulty:S.difficulty, score:total, max, named:round.results.filter(r=>r.ok).length, n:N, habitat:S.habitat,
    clueless:round.results.filter(r=>r.ok&&r.clues===0).length, missed:round.results.filter(r=>!r.ok).map(r=>r.bird.code)}); }
  $('#app').innerHTML = `
  <div><p class="eyebrow">Round complete</p><h1>Results</h1></div>
  <div class="panel">
    <div class="row" style="gap:16px"><span class="big">${total}</span><span>out of ${max} points<br>${round.results.filter(r=>r.ok).length} of ${N} birds named</span></div>
    ${resultTable(round.results)}
    <p class="credit">Missed birds will turn up more often in your next rounds.</p>
    ${progressLine()}
    <div class="row"><button class="primary" id="again">Play again</button><button id="home">Home</button><button id="hist">Your history</button></div>
  </div>`;
  $('#again').onclick=startRound; $('#home').onclick=home; $('#hist').onclick=history; wireReset(home);
}

const fmtDate = t => new Date(t).toLocaleDateString(undefined,{day:'numeric',month:'short'});
function trendChart(games){
  const W=360,H=200,L=38,R=10,T=12,B=26, n=games.length;
  if(n<2) return '<p class="credit">Play another round to see your trend.</p>';
  const x=i=>L+(n===1?0:i*(W-L-R)/(n-1)), y=v=>T+(1-v)*(H-T-B);
  const pct=g=>g.score/g.max;
  const avg=games.map((g,i)=>{const w=games.slice(Math.max(0,i-4),i+1);return w.reduce((a,c)=>a+pct(c),0)/w.length;});
  const grid=[0,.25,.5,.75,1].map(v=>`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" class="gl"/><text x="${L-6}" y="${y(v)+4}" text-anchor="end" class="ax">${v*100}%</text>`).join('');
  const dots=games.map((g,i)=>`<circle cx="${x(i)}" cy="${y(pct(g))}" r="4" class="${{call:'dc',choice:'dm'}[g.mode]||'dp'}"><title>${fmtDate(g.t)} · ${(MODES[g.mode]||MODES.photo).label} · ${g.score}/${g.max}</title></circle>`).join('');
  const path='M'+avg.map((v,i)=>`${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' L');
  const ticks=[0,Math.floor((n-1)/2),n-1].filter((v,i,a)=>a.indexOf(v)===i).map(i=>`<text x="${x(i)}" y="${H-6}" text-anchor="${i===0?'start':i===n-1?'end':'middle'}" class="ax">Game ${i+1}</text>`).join('');
  return `<div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Score per game, with a 5-game average line">${grid}<path d="${path}" class="avg"/>${dots}${ticks}</svg></div>
    <div class="legend"><span><i class="dp"></i>Normal</span><span><i class="dc"></i>Calls only</span><span><i class="dm"></i>Multiple choice</span><span><i class="ln"></i>5-game average</span></div>`;
}
function history(){
  homeDay=null;
  const games=LOG.slice(-60), last10=LOG.slice(-10);
  const avg=a=>a.length?Math.round(100*a.reduce((s,g)=>s+g.score/g.max,0)/a.length):0;
  const best=LOG.reduce((b,g)=>!b||g.score/g.max>b.score/b.max?g:b,null);
  const misses=Object.entries(SR).filter(([k,v])=>v.miss).map(([k,v])=>({b:BIRDS.find(x=>x.code===k.split(':')[1]),m:k.split(':')[0],...v}))
    .filter(r=>r.b).sort((a,c)=>c.miss-a.miss||c.last-a.last).slice(0,8);
  $('#app').innerHTML = `
  <div><p class="eyebrow">Your history</p><h1>${LOG.length} game${LOG.length===1?'':'s'} played</h1></div>
  <div class="panel">
    <div class="stats big3">
      <span><b>${avg(last10)}%</b>average, last 10 games</span>
      <span><b>${avg(LOG)}%</b>average, all games</span>
      <span><b>${best?best.score+'/'+best.max:'–'}</b>best round${best?' ('+(MODES[best.mode]||MODES.photo).label.toLowerCase()+')':''}</span>
    </div>
    <h2 class="sub">Score per game</h2>
    ${trendChart(games)}
    ${misses.length?`<h2 class="sub">Birds you miss most</h2><table>${misses.map(r=>`<tr><td>${esc(r.b.name)}<br><span class="credit">${(MODES[r.m]||MODES.photo).label}</span></td><td class="n">${r.miss} miss${r.miss>1?'es':''}</td></tr>`).join('')}</table>`:''}
    <h2 class="sub">Recent games</h2>
    <table>${LOG.slice(-10).reverse().map(g=>`<tr><td>${fmtDate(g.t)}</td><td>${g.daily?`Daily #${g.daily}`:(MODES[g.mode]||MODES.photo).label}<br><span class="credit">${esc(packLabel(g.pack,g.region||'seq'))}${g.n?' · '+g.n+' birds':''}${g.difficulty==='hard'?' · Hard':''}</span></td><td class="n">${g.score}/${g.max}</td></tr>`).join('')}</table>
    <p class="credit">History is saved ${APP?'on this phone':'in this browser'} only, so it won't follow you to another device yet.</p>
    <div class="row"><button class="primary" id="home">Back</button></div>
  </div>`;
  $('#home').onclick=home;
}

const daysFile = fetch('daily.json').then(r=>r.json()).catch(()=>null);
fetch('birds.json').then(r=>r.json()).then(async d=>{BIRDS=d; SCHEDULE=await daysFile; addAustralia(); inRegion();
    if(APP){ await APP.ready; applySettings(); if(SCHEDULE) APP.sendScores(DAILY.done, SCHEDULE.start); }
    home();})
  .catch(()=>{$('#app').innerHTML='<p class="msg">The bird list could not load. Refresh the page to try again.</p>';});
