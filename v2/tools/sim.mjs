// 自動対戦：../index.html のルールをそのまま Node で動かし、全員CPUの対戦を回す（画面の演出だけ止める）
// 使い方: node sim.mjs n=4 g=1000 v=1　（n=人数 g=試合数 v=1で任務の内訳も表示 mole=0で内通者なし patch='元>>>後;;元>>>後' で数字を仮に変えて試せる）
import fs from 'node:fs'; import vm from 'node:vm';
const a=Object.fromEntries(process.argv.slice(2).map(x=>[x.slice(0,x.indexOf('=')),x.slice(x.indexOf('=')+1)]));
const N=+(a.n||4), GAMES=+(a.g||1000), mole=a.mole!=='0', patch=a.patch||'';
let code=[...fs.readFileSync(new URL('../index.html',import.meta.url),'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).join('\n').replace(/\(async function boot\(\)\{[\s\S]*?\}\)\(\);/,'');
for(const p of patch.split(';;').filter(Boolean)){ const [f,t]=p.split('>>>'); if(!code.includes(f)) throw new Error('patch not found: '+f); code=code.replace(f,t); }
const el=()=>new Proxy(function(){}, {get:(t,k)=>{ if(k==='classList') return {add(){},remove(){},toggle(){},contains(){return true;}}; if(k==='style') return {setProperty(){}}; if(k==='children') return []; if(k===Symbol.toPrimitive) return ()=>''; if(k==='getBoundingClientRect') return ()=>({width:400,height:500,left:0,top:0}); if(k==='querySelectorAll') return ()=>[]; if(k==='getAttribute') return ()=>''; if(k==='then') return undefined; return t[k]!==undefined?t[k]:el(); }, set:(t,k,v)=>{t[k]=v;return true;}, apply:()=>el()});
const document={querySelector:()=>el(),getElementById:()=>null,createElement:()=>el(),createElementNS:()=>el(),addEventListener(){},hidden:false};
const errs=[]; const ctx={document,location:{search:'?fast=1',reload(){}},localStorage:{getItem:()=>null,setItem(){},removeItem(){}},console:{log(){},warn(){},error:(...x)=>errs.push(x.map(e=>e&&e.stack||String(e)).join(' '))},performance:{now:()=>0},requestAnimationFrame(){},setTimeout:f=>{queueMicrotask(f);return 0;},clearTimeout(){},Image:function(){},fetch(){},Math,JSON,Set,Map,Promise,Array,Object,String,Number,Infinity};
ctx.window=ctx; ctx.addEventListener=()=>{}; ctx.MutationObserver=class{observe(){}}; vm.createContext(ctx);
vm.runInContext(code+`
;render=()=>{}; renderPieces=()=>{}; renderLog=()=>{}; toast=()=>{}; hopAnim=async()=>{}; flyAnim=async()=>{}; stepBadge=()=>{}; camFollow=()=>{}; updateButtons=()=>{}; syncHud=()=>{}; showScreen=()=>{};
ui.cardReveal=async()=>{}; ui.dice=async()=>{}; ui.fx=async()=>{}; ui.cine=async()=>{}; ui.modal=async()=>true; ui.viewCards=async()=>true; ui.voteReveal=async()=>{}; knockGame=async(a,b,x,y)=>x===y;
const LAND={}, DUD={ev:0,dud:0}, MI={}, CAPS={esc:0,fail:0};
{const o=resolveTile; resolveTile=async(pi,d=0)=>{ if(!P(pi).rank && !(T.stop&&pi===S.turn)){const t=tileOf(P(pi).pos); LAND[t.type]=(LAND[t.type]||0)+1;} return o(pi,d);} }
{const o=dud; dud=async(pi,r)=>{ DUD.dud++; return o(pi,r); }} {const o=drawEvent; drawEvent=async(...x)=>{ DUD.ev++; return o(...x); }}
{const o=makeMission; makeMission=(pi,id)=>o(pi,id);}
{const o=offerMission; offerMission=async(pi,m)=>{ const r=await o(pi,m); if(r){ const id=P(pi).missions[P(pi).missions.length-1].id; (MI[id]=MI[id]||{n:0,ok:0}).n++; } return r; }}
window.__run=async function(n,mo){
  const cs=shuffle([0,1,2,3,4,5]).slice(0,n);
  newGame(cs.map(c=>({name:'',cpu:true,chara:c})),mo); 
  await intro();
  while(!S.finished){ const pi=S.turn; if(P(pi).rank){nextTurn();continue;} await playTurn(pi); T.phase='idle'; flushLimbo(); checkEnd();
    const cnt=S.decks.support.length+S.discards.support.length+S.players.reduce((a,p)=>a+p.hand.length,0); if(cnt!==34) throw new Error('サポートの枚数が合わない '+cnt+' '+S.log.slice(-6).join(' / '));
    const ce=S.decks.event.length+S.discards.event.length; if(ce!==18) throw new Error('イベントの枚数 '+ce);
    if(S.finished)break; nextTurn(); if(S.turnNo>MAX_TURNS){forceEnd();break;} }
  await finale(); const r=scoreRows(); const J=S.moleOn?judge():null; const ti=giveTitles(r);
  S.players.forEach(p=>p.done.forEach(d=>{ MI[d.id].ok++; }));
  return {turnNo:S.turnNo, rows:r.map(x=>({...x,ch:P(x.i).chara})), mole:J?J.m:-1, caught:J?J.caught:false, hit:J?J.hit.length:0, voters:J?J.voters.length:0, tips:S.tipLog.length, titles:Object.values(ti),
    st:S.players.map(p=>({ch:p.chara,...p.stat,done:p.done.length,rank:p.rank})), log:S.log.length};
};
window.__stat=()=>({LAND,DUD,MI});`,ctx,{filename:'v2.js'});
const out=[]; for(let g=0;g<GAMES;g++){ try{ out.push(await ctx.__run(N,mole)); }catch(e){ errs.push(e.stack||String(e)); if(errs.length>4) break; } }
const G=out.length, T=out.map(o=>o.turnNo).sort((x,y)=>x-y), st=ctx.__stat(), avg=f=>out.reduce((s,o)=>s+f(o),0)/G, C=['乃木','黒須','野崎','新庄','ノコル','薫'];
console.log(`■ ${N}人 ${G}試合 ${mole?'内通者あり':'なし'} ${patch?'【'+patch.slice(0,60)+'】':''} エラー${errs.length}`); if(errs.length) console.log(errs.slice(0,3).join('\n').slice(0,1500));
console.log(` 手番 平均${avg(o=>o.turnNo).toFixed(1)} 中央${T[G>>1]} 90%点${T[Math.floor(G*.9)]} 最大${T[G-1]}（1人あたり${(avg(o=>o.turnNo)/N).toFixed(1)}）`);
const w={},pl={}; out.forEach(o=>{ o.rows.forEach((r,k)=>{ pl[r.ch]=(pl[r.ch]||0)+1; if(k===0) w[r.ch]=(w[r.ch]||0)+1; }); });
console.log(' 優勝率（キャラ） '+C.map((c,i)=>c+(100*(w[i]||0)/(pl[i]||1)).toFixed(1)).join(' ')+`  目安${(100/N).toFixed(1)}`);
const rk=[...Array(N)].map((_,k)=>(100*avg(o=>o.rows[0].rank===k+1?1:0)).toFixed(1)); console.log(' 優勝者の着順 '+rk.map((v,i)=>`${i+1}着${v}%`).join(' '));
const all=out.flatMap(o=>o.rows), m=f=>(all.reduce((s,r)=>s+f(r),0)/all.length).toFixed(1);
console.log(` 平均点 合計${m(r=>r.total)} 着順${m(r=>r.rp)} チップ${m(r=>r.chips*10)} 任務${m(r=>r.mis)} 潜伏${m(r=>r.lurk*10)} 告発${m(r=>r.vote)}  1位と2位の差${avg(o=>o.rows[0].total-o.rows[1].total).toFixed(1)}`);
if(mole){ const mg=out.filter(o=>o.mole>=0); const mw=mg.filter(o=>o.rows[0].i===o.mole).length; console.log(` 内通者がいる試合${(100*mg.length/G).toFixed(0)}% 見破られた${(100*mg.filter(o=>o.caught).length/mg.length).toFixed(0)}% 内通者の優勝率${(100*mw/mg.length).toFixed(1)}%（目安${(100/N).toFixed(0)}） 密告${(mg.reduce((s,o)=>s+o.tips,0)/mg.length).toFixed(2)}回 シロの的中率${(100*mg.reduce((s,o)=>s+o.hit,0)/mg.reduce((s,o)=>s+o.voters,0)).toFixed(0)}%`); }
const L=st.LAND, tot=Object.values(L).reduce((x,y)=>x+y,0), none=['airport','airport_balka_out','start','plain','blank'].reduce((s,k)=>s+(L[k]||0),0);
console.log(` 何も起きないマス${(100*none/tot).toFixed(1)}% イベントの対象なし→カード${(100*st.DUD.dud/st.DUD.ev).toFixed(0)}% 拘束${avg(o=>o.st.reduce((s,p)=>s+p.cap,0)).toFixed(2)}回 奪還成功${avg(o=>o.st.reduce((s,p)=>s+p.rescue,0)).toFixed(2)}回 任務達成/人${(avg(o=>o.st.reduce((s,p)=>s+p.done,0))/N).toFixed(2)}`);
if(a.v){ console.log(' 任務ごとの達成率 '+Object.entries(st.MI).sort((x,y)=>y[1].n-x[1].n).map(([k,v])=>`${k}:${(100*v.ok/v.n).toFixed(0)}%(${(v.n/G).toFixed(2)})`).join(' ')); const tc={}; out.forEach(o=>o.titles.forEach(t=>tc[t]=(tc[t]||0)+1)); console.log(' 称号 '+Object.entries(tc).sort((x,y)=>y[1]-x[1]).map(([k,v])=>k+(v/G).toFixed(2)).join(' ')); }
