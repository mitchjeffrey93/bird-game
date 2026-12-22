// Connects the game to the phone: saved progress, the one-off upgrade, Game Center and sharing.
// Loaded before the game in the app only. The website never has it, so window.NTBApp stays unset there.
// The other side of each native() call is in ios/App/App/.
(() => {
  const native = (plugin, method, options={}) => Capacitor.nativePromise(plugin, method, options);
  const read = key => { try { return JSON.parse(localStorage.getItem(key)||'null'); } catch(e) { return null; } };

  // iOS may clear a web view's storage when the phone runs low on space, so every saved item is also
  // kept by the app itself and put back here before the game reads it.
  const kept = window.__ntbSaved || {};
  for(const [k,v] of Object.entries(kept)) if(localStorage.getItem(k)===null) localStorage.setItem(k,v);
  const setItem = Storage.prototype.setItem;
  Storage.prototype.setItem = function(key,value){
    setItem.call(this,key,value);
    if(this===localStorage && key.startsWith('ntb-')) native('Saved','keep',{key, value:String(value)}).catch(()=>{});
  };

  // Scoreboards. Each one restarts at midnight in Perth, the last place in Australia to reach the new
  // day, so a day's board stays open until everyone in Australia has finished that day.
  // A score played before its board opens is sent the next time the app is opened.
  const DAY = 864e5, PERTH = 8*36e5;
  let sending = null;
  function windows(done, start){
    const [y,m,d]=start.split('-').map(Number), day1=Date.UTC(y,m-1,d), out=[], weeks={};
    const recent=Object.keys(done).map(Number).sort((a,b)=>b-a).slice(0,2);
    for(const n of recent){
      const date=day1+(n-1)*DAY, monday=date-((new Date(date).getUTCDay()+6)%7)*DAY;
      out.push({board:'daily_score', score:done[n], opens:date-PERTH, closes:date+DAY-PERTH});
      let total=0; for(let k=0;k<7;k++) total+=done[Math.round((monday-day1)/DAY)+1+k]||0;
      weeks[monday]={board:'weekly_score', score:total, opens:monday-PERTH, closes:monday+7*DAY-PERTH};
    }
    return [...out, ...Object.values(weeks)];
  }
  async function sendScores(done, start){
    app.start=start;
    if(sending) return; sending=true;
    try {
      const now=Date.now(), sent=read('ntb-sent')||{};
      for(const w of windows(done,start)){
        const id=`${w.board}:${w.opens}`;
        if(now<w.opens || now>=w.closes || sent[id]===w.score) continue;
        const {ok}=await native('Scoreboard','submit',w);
        if(ok) sent[id]=w.score;
      }
      for(const id of Object.keys(sent)) if(+id.split(':')[1] < now-15*DAY) delete sent[id];
      localStorage.setItem('ntb-sent',JSON.stringify(sent));
    } catch(e) { /* offline or signed out: tried again next time */ }
    sending=null;
  }

  const app = window.NTBApp = {
    unlocked:false, price:'', onPlanChange:()=>{}, sendScores, windows,
    async buy(){
      try {
        const r=await native('Store','buy'); use(r);
        return r.result==='pending' ? 'Waiting for approval. It will unlock here as soon as it goes through.' : '';
      } catch(e) { return e.message || 'The purchase did not go through. You have not been charged.'; }
    },
    async restore(){
      try { use(await native('Store','restore')); return app.unlocked ? '' : 'No past purchase was found for this Apple Account.'; }
      catch(e) { return e.message || 'The App Store could not be reached. Try again in a moment.'; }
    },
    async showScoreboard(){
      try { await native('Scoreboard','show'); return ''; } catch(e) { return e.message; }
    },
    share(text){ native('Share','share',{text}).catch(()=>{}); },
  };
  const use = r => { app.unlocked=!!r.unlocked; };
  app.ready = native('Store','status').then(use).catch(()=>{});
  // The price comes from the App Store, in the player's own currency, so it can't hold up the start of the game.
  const loadPrice = () => native('Store','price').then(r=>{ app.price=r.price; const b=document.querySelector('#buy'); if(b&&r.price) b.textContent=`Unlock for ${r.price}`; }).catch(()=>{});
  loadPrice(); app.loadPrice=loadPrice;
  window.addEventListener('ntbPlanChange', async()=>{ const was=app.unlocked; use(await native('Store','status')); if(app.unlocked!==was) app.onPlanChange(); });
  window.addEventListener('ntbSignedIn', ()=>{ const d=read('ntb-daily'); if(d&&d.done&&app.start) sendScores(d.done, app.start); });
})();
