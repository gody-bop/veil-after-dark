// VEIL client. Ads SIMULATED locally; production = ad SDK + server callback.
let sessionId=null,currentChar=null,allChars=[],adsInBundle=0;
const $=id=>document.getElementById(id);
async function api(path,body){const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});return{status:r.status,data:await r.json()};}
function setCoins(n){$("coins").textContent=n;}
function renderChars(f="all"){
  const list=allChars.filter(c=>f==="all"||c.gender===f);
  $("characters").innerHTML=list.map(c=>`<button class="card char" data-id="${c.id}">
    <div class="type">${c.type} · ${c.age} · AI</div><h3>${c.name}</h3>
    <p class="small">${c.tagline}</p><p class="small">${c.interests.join(" · ")}</p></button>`).join("");
  document.querySelectorAll(".char").forEach(el=>el.onclick=()=>openChat(el.dataset.id));
}
$("enter").onclick=async()=>{
  const btn=$("enter");btn.disabled=true;btn.textContent="Entering…";
  try{
  const{status,data}=await api("/api/session",{age_confirmed:true});
  if(status!==200||!data.session_id)throw new Error(data.detail||"Session failed");
  sessionId=data.session_id;setCoins(data.coins);
  allChars=(await(await fetch("/api/characters")).json()).characters;renderChars();
  $("age-gate").hidden=true;$("app").hidden=false;
  }catch(e){btn.disabled=false;btn.textContent="I am 18+ — Enter";
    let n=$("enter-error");if(!n){n=document.createElement("p");
      n.id="enter-error";n.className="small";btn.after(n);}
    n.textContent="Could not enter: "+e.message+" — check connection / disable Shields for this site, then tap again.";return;}
  document.querySelectorAll(".chip[data-f]").forEach(b=>b.onclick=()=>{
    document.querySelectorAll(".chip[data-f]").forEach(x=>x.classList.remove("on"));
    b.classList.add("on");renderChars(b.dataset.f);});
};
function openChat(id){
  currentChar=allChars.find(c=>c.id===id);
  $("picker").hidden=true;$("town").hidden=true;$("chat").hidden=false;$("paywall").hidden=true;
  $("chat-title").textContent=`${currentChar.name} · ${currentChar.type}`;
  $("messages").innerHTML="";addMsg(currentChar.opening,"them");
  $("starters").innerHTML=currentChar.starters.map(s=>`<button class="chip starter">${s}</button>`).join("");
  document.querySelectorAll(".starter").forEach(b=>b.onclick=()=>{$("message").value=b.textContent;$("send-form").requestSubmit();});
}
$("back").onclick=()=>{$("chat").hidden=true;$("picker").hidden=false;};
function addMsg(text,who){const d=document.createElement("div");d.className="msg "+who;d.textContent=text;$("messages").appendChild(d);d.scrollIntoView({behavior:"smooth"});return d;}
$("send-form").onsubmit=async e=>{
  e.preventDefault();const text=$("message").value.trim();if(!text)return;
  $("message").value="";addMsg(text,"me");
  const typing=addMsg(`${currentChar.name} is typing…`,"them typing");
  const{status,data}=await api("/api/chat",{session_id:sessionId,character_id:currentChar.id,message:text});
  await new Promise(r=>setTimeout(r,700));typing.remove();
  if(status===200){addMsg(data.reply,"them");setCoins(data.coins);
    if(data.coins<10)showPaywall();}
  else if(status===402){setCoins(data.coins);showPaywall();}
  else addMsg(data.detail||"Something went wrong.","them");
};
function showPaywall(){$("paywall").hidden=false;updateAdUI();$("paywall").scrollIntoView({behavior:"smooth"});}
function updateAdUI(){
  $("ad-dots").textContent="● ".repeat(adsInBundle)+"○ ".repeat(4-adsInBundle);
  $("watch-ad").textContent=`Watch ad (${adsInBundle}/4) — earn +30 coins`;
}
$("watch-ad").onclick=async()=>{
  const btn=$("watch-ad");btn.disabled=true;
  const start=await api("/api/rewarded-ad/start",{session_id:sessionId});
  if(start.status!==200){$("ad-note").textContent=start.data.error==="daily_cap"
    ?"Daily ad limit reached. Come back tomorrow.":"Ad unavailable right now.";btn.disabled=false;return;}
  const secs=start.data.min_seconds||3;
  for(let i=0;i<=secs*5;i++){btn.textContent=`Ad playing… ${Math.ceil(secs-i/5)}s (simulated)`;
    $("ad-bar").style.width=(i/(secs*5)*100)+"%";await new Promise(r=>setTimeout(r,200));}
  const{status,data}=await api("/api/rewarded-ad/complete",
    {session_id:sessionId,ad_token:start.data.ad_token});
  $("ad-bar").style.width="0";btn.disabled=false;
  if(status!==200){$("ad-note").textContent="Ad did not count. Try again.";updateAdUI();return;}
  setCoins(data.coins);adsInBundle=data.ads_in_bundle;updateAdUI();
  if(data.bundle_granted){$("paywall").hidden=true;
    if(!$("chat").hidden)addMsg(`+30 coins added. Now, where were we?`,"them");
    else $("town-result").textContent="+30 coins added. Keep exploring!";}
};

// -- VEIL Town mini game -------------------------------------------------
let townLoc=null,townEvent=null;
function hearts(n){return "♥".repeat(n)+"♡".repeat(5-n);}
function showTab(townTab){
  $("tab-town").classList.toggle("on",townTab);
  $("tab-chars").classList.toggle("on",!townTab);
  $("town").hidden=!townTab;$("picker").hidden=townTab;
  $("chat").hidden=true;$("paywall").hidden=true;
  if(townTab)loadTown();
}
$("tab-town").onclick=()=>showTab(true);
$("tab-chars").onclick=()=>showTab(false);
async function loadTown(){
  const{data}=await api("/api/town",{session_id:sessionId});
  setCoins(data.coins);
  $("town-scene").hidden=true;$("town-locations").hidden=false;
  $("town-locations").innerHTML=data.locations.map(l=>`<button class="card char loc" data-id="${l.id}">
    <div class="type">${l.icon} ${l.name}</div>
    <p class="small">${l.desc}</p>
    ${l.hosts.map(h=>`<p class="small">${h.name} · ${h.type} · ${h.age} · AI<br>
      <span class="hearts">${hearts(h.hearts)}</span> ${h.level} (${h.affection})</p>`).join("")}
    </button>`).join("");
  document.querySelectorAll(".loc").forEach(el=>el.onclick=()=>visitTown(el.dataset.id));
}
async function visitTown(id){
  const{data}=await api("/api/town/visit",{session_id:sessionId,location_id:id});
  townLoc=data.location;townEvent=data.event;setCoins(data.coins);
  $("town-locations").hidden=true;$("town-scene").hidden=false;
  $("town-title").textContent=`${townLoc.icon} ${townLoc.name} — ${townEvent.title}`;
  $("town-hosts").innerHTML=townLoc.hosts.map(h=>
    `${h.name} <span class="hearts">${hearts(h.hearts)}</span> ${h.level} (${h.affection})`).join(" · ");
  $("town-text").textContent=townEvent.scene;
  $("town-result").textContent="";
  $("town-choices").innerHTML=townEvent.choices.map(c=>
    `<button class="primary choice" data-id="${c.id}">${c.label} · 5🪙</button>`).join("");
  document.querySelectorAll(".choice").forEach(el=>el.onclick=()=>chooseTown(el.dataset.id));
  renderPrivate(townLoc);
  $("town-scene").scrollIntoView({behavior:"smooth"});
}
// Private scene placeholder: unlock at Close (50 affection), 30 coins once,
// then a tasteful fade to black. Provider not wired — see providers.py.
function renderPrivate(loc){
  const ps=loc.private_scene;if(!ps){$("town-private").innerHTML="";return;}
  $("town-private").innerHTML=ps.hosts.map(h=>{
    const host=loc.hosts.find(x=>x.id===h.character_id);
    const label=h.unlocked?`🌙 Replay private scene with ${host.name} · free`
      :h.eligible?`🌙 Unlock private scene with ${host.name} · ${ps.cost}🪙`
      :`🔒 Private scene with ${host.name} · needs ${ps.required_level} (${h.affection}/${ps.required_affection})`;
    return `<button class="ghost private-btn" data-id="${h.character_id}" ${h.eligible||h.unlocked?"":"disabled"}>${label}</button>`;
  }).join("");
  document.querySelectorAll(".private-btn").forEach(el=>el.onclick=()=>unlockPrivate(el.dataset.id));
}
async function unlockPrivate(characterId){
  const{status,data}=await api("/api/town/private-scene",
    {session_id:sessionId,location_id:townLoc.id,character_id:characterId});
  if(status===402){setCoins(data.coins);showPaywall();return;}
  if(status!==200){$("town-result").textContent=data.detail||"That private scene is still locked.";return;}
  setCoins(data.coins);
  // Mark unlocked locally so the button becomes a free replay.
  const h=townLoc.private_scene.hosts.find(x=>x.character_id===characterId);
  if(h){h.unlocked=true;h.eligible=true;}
  renderPrivate(townLoc);
  showFade(data.scene,data.provider);
}
function showFade(scene,provider){
  $("fade-title").textContent=scene.title;
  $("fade-text").textContent=scene.fade;
  $("fade-morning").textContent="";
  $("fade-note").textContent="";
  const ov=$("fade-overlay");ov.hidden=false;
  requestAnimationFrame(()=>ov.classList.add("show"));  // fade to black
  setTimeout(()=>{  // morning-after card, still tasteful placeholder
    $("fade-morning").textContent=scene.morning_after;
    $("fade-note").textContent=scene.note;
  },2600);
}
$("fade-close").onclick=()=>{
  const ov=$("fade-overlay");ov.classList.remove("show");
  setTimeout(()=>{ov.hidden=true;},400);
};
async function chooseTown(choiceId){
  document.querySelectorAll(".choice").forEach(el=>el.disabled=true);
  const{status,data}=await api("/api/town/choose",
    {session_id:sessionId,location_id:townLoc.id,event_id:townEvent.id,choice_id:choiceId});
  if(status===402){setCoins(data.coins);showPaywall();
    document.querySelectorAll(".choice").forEach(el=>el.disabled=false);return;}
  if(status!==200){$("town-result").textContent="Something went wrong. Try again.";
    document.querySelectorAll(".choice").forEach(el=>el.disabled=false);return;}
  setCoins(data.coins);
  $("town-text").textContent=data.response;
  $("town-hosts").innerHTML=data.characters.map(h=>
    `${h.name} <span class="hearts">${hearts(h.hearts)}</span> ${h.level} (${h.affection})`+
    (h.delta?` <b>${h.delta>0?"+":""}${h.delta}</b>`:"")+
    (h.level_up?` 🎉 Level up: ${h.level}!`:"")).join(" · ");
  $("town-result").textContent=data.repeat?"A familiar moment, revisited.":"";
  $("town-choices").innerHTML=
    `<button class="primary" id="town-next">Stay here — next moment · 5🪙</button>
     <button class="ghost" id="town-leave">← Explore elsewhere</button>`;
  $("town-next").onclick=()=>visitTown(townLoc.id);
  $("town-leave").onclick=loadTown;
  // Affection may have just crossed the private-scene threshold.
  if(townLoc.private_scene){
    data.characters.forEach(c=>{
      const h=townLoc.private_scene.hosts.find(x=>x.character_id===c.character_id);
      if(h){h.affection=c.affection;
        h.eligible=c.affection>=townLoc.private_scene.required_affection;}
      const host=townLoc.hosts.find(x=>x.id===c.character_id);
      if(host){host.affection=c.affection;host.level=c.level;host.hearts=c.hearts;}
    });
    renderPrivate(townLoc);
  }
  if(data.coins<5)showPaywall();
}
$("town-back").onclick=loadTown;
