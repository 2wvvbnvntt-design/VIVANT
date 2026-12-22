// 日本（西日本〜関東）と東京の拡大図を描く。海岸線は Natural Earth、東京は緯度経度をもとにした略図
// 使い方: npm i world-atlas topojson-client d3-geo → node maps.mjs → できた map_jp.html・map_tokyo.html をブラウザで開いて画像に保存 → ../img/map_jp.jpg・map_tokyo.jpg
import fs from 'node:fs'; import * as topo from 'topojson-client'; import {geoMercator,geoPath} from 'd3-geo';
const K=2.2, w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-10m.json'));
const jp=topo.feature(w,w.objects.countries).features.find(f=>f.id==='392');
const SEA='#12213f', LAND='#1f3b73', COAST='#9cc0ff', INK='#5479bd';
const page=(W,H,s)=>`<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:${SEA}}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="'Noto Sans CJK JP',sans-serif">${s}</svg>`;
/* ---- 日本 ---- */
{ const X0=1690,Y0=-45,WW=541,HH=350,DEG=51,LON0=130.2,LAT0=38.3, W=Math.round(WW*K),H=Math.round(HH*K);
  const pr=geoMercator().scale(DEG*K*180/Math.PI).center([0,0]).translate([0,0]); const o=pr([LON0,LAT0]); pr.translate([-o[0],-o[1]]).clipExtent([[-40,-40],[W+40,H+40]]);
  const path=geoPath(pr), at=(lo,la)=>pr([lo,la]);
  const T=(t,lo,la,fs,f=INK,sp=8,it=1,op=.85)=>{const [x,y]=at(lo,la);return `<text x="${x}" y="${y}" font-size="${fs}" font-weight="700" letter-spacing="${sp}" ${it?'font-style="italic"':''} text-anchor="middle" fill="${f}" opacity="${op}">${t}</text>`;};
  const [tx,ty]=at(139.72,35.68);
  fs.writeFileSync('map_jp.html',page(W,H,`<rect width="${W}" height="${H}" fill="${SEA}"/><path d="${path(jp)}" fill="${LAND}" stroke="${COAST}" stroke-width="4.5" stroke-linejoin="round"/>
  ${T('日本海',134.6,36.9,44)}${T('島根',132.95,35.93,24,'#a9c3f5',3,0,.95)}${T('太平洋',138.4,33.55,44)}
  <rect x="${tx-30}" y="${ty-32}" width="60" height="64" rx="6" fill="#ffd54a22" stroke="#ffd54a" stroke-width="4"/><text x="${tx}" y="${ty-44}" font-size="26" font-weight="800" text-anchor="middle" fill="#ffd54a">東京</text>`));
  console.log('JP',W,H,'東京の印(world)',(X0+tx/K).toFixed(0),(Y0+ty/K).toFixed(0),'奥出雲',at(133.0,35.19).map((v,i)=>((i?Y0:X0)+v/K).toFixed(0)));
}
/* ---- 東京（略図） ---- */
{ const WW=591,HH=625,W=Math.round(WW*K),H=Math.round(HH*K);
  const at=(lo,la)=>[(lo-139.56)*2000*K,(35.765-la)*2461*K], poly=a=>a.map((p,i)=>(i?'L':'M')+at(...p).map(v=>v.toFixed(1)).join(' ')).join('');
  // なめらかな線（Catmull-Rom → ベジェ）
  const smooth=a=>{const p=a.map(q=>at(...q));let d=`M${p[0]}`;for(let i=0;i<p.length-1;i++){const p0=p[i-1]||p[i],p1=p[i],p2=p[i+1],p3=p[i+2]||p2;d+=`C${p1[0]+(p2[0]-p0[0])/6} ${p1[1]+(p2[1]-p0[1])/6} ${p2[0]-(p3[0]-p1[0])/6} ${p2[1]-(p3[1]-p1[1])/6} ${p2[0]} ${p2[1]}`;}return d;};
  const bay=[[139.785,35.505],[139.79,35.52],[139.787,35.528],[139.765,35.533],[139.768,35.541],[139.79,35.533],[139.812,35.533],[139.815,35.55],[139.8,35.566],[139.781,35.567],[139.769,35.56],[139.766,35.57],[139.79,35.577],[139.788,35.583],[139.765,35.585],[139.763,35.6],[139.77,35.615],[139.76,35.622],[139.752,35.628],[139.757,35.64],[139.762,35.648],[139.768,35.655],[139.774,35.655],[139.78,35.648],[139.79,35.65],[139.792,35.642],[139.776,35.634],[139.773,35.622],[139.79,35.612],[139.8,35.62],[139.806,35.632],[139.82,35.64],[139.828,35.62],[139.838,35.62],[139.84,35.64],[139.849,35.64],[139.86,35.636],[139.9,35.63],[139.9,35.505]];
  const sumida=[[139.729,35.785],[139.745,35.776],[139.756,35.76],[139.775,35.749],[139.797,35.74],[139.812,35.735],[139.808,35.722],[139.801,35.712],[139.793,35.702],[139.788,35.693],[139.79,35.684],[139.786,35.676],[139.777,35.666],[139.77,35.656]];
  const ara=[[139.74,35.79],[139.77,35.77],[139.795,35.757],[139.815,35.752],[139.832,35.738],[139.848,35.72],[139.853,35.7],[139.852,35.68],[139.848,35.66],[139.848,35.638]];
  const tama=[[139.55,35.637],[139.59,35.622],[139.626,35.611],[139.645,35.6],[139.667,35.583],[139.68,35.572],[139.695,35.56],[139.71,35.546],[139.73,35.541],[139.755,35.537],[139.79,35.527]];
  const kanda=[[139.64,35.69],[139.67,35.69],[139.69,35.7],[139.715,35.712],[139.735,35.708],[139.745,35.701],[139.76,35.7],[139.773,35.697],[139.788,35.696]];
  const loop=[[139.7671,35.6812],[139.7633,35.6751],[139.7585,35.6663],[139.757,35.6553],[139.7476,35.6457],[139.7407,35.6356],[139.7388,35.6285],[139.7286,35.6197],[139.7236,35.6262],[139.7158,35.6339],[139.7101,35.6467],[139.7016,35.658],[139.7027,35.6702],[139.702,35.6834],[139.7003,35.6896],[139.7,35.7012],[139.7038,35.7126],[139.7066,35.7212],[139.7109,35.7295],[139.7286,35.7318],[139.7393,35.7334],[139.7469,35.7365],[139.7608,35.7381],[139.7668,35.732],[139.7709,35.7278],[139.778,35.7212],[139.777,35.7138],[139.7747,35.7075],[139.773,35.6984],[139.7709,35.6918],[139.7671,35.6812]];
  const chuo=[[139.55,35.703],[139.6,35.705],[139.65,35.706],[139.68,35.706],[139.7003,35.6896],[139.702,35.6834],[139.7113,35.6813],[139.7203,35.68],[139.7305,35.686],[139.7357,35.691],[139.745,35.702],[139.7535,35.702],[139.7653,35.6995],[139.7709,35.6918],[139.7671,35.6812]];
  const palace=[[139.745,35.69],[139.753,35.692],[139.761,35.688],[139.761,35.681],[139.756,35.677],[139.747,35.679],[139.744,35.684]];
  // 夜の街の明かり（中心ほど多い。乱数は固定）
  let seed=7; const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647; let dots='';
  const inside=(x,y,a)=>{let c=false;for(let i=0,j=a.length-1;i<a.length;j=i++){const [xi,yi]=a[i],[xj,yj]=a[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c;}return c;};
  for(let i=0;i<5200;i++){const lo=139.56+rnd()*.296,la=35.511+rnd()*.254; if(inside(lo,la,bay)||inside(lo,la,palace)) continue; const d=Math.hypot((lo-139.74)*.81,la-35.685); if(rnd()>Math.exp(-d*16)) continue;
    const [x,y]=at(lo,la), g=Math.round(x/9)*9, h=Math.round(y/9)*9; dots+=`<rect x="${g}" y="${h}" width="${rnd()<.12?5:3}" height="3" fill="${rnd()<.3?'#ffd98a':'#bcd2ff'}" opacity="${(.1+rnd()*.34).toFixed(2)}"/>`;}
  const T=(t,lo,la,fs,f=INK,sp=6,it=1,rot=0,op=.9)=>{const [x,y]=at(lo,la);return `<text transform="translate(${x} ${y}) rotate(${rot})" font-size="${fs}" font-weight="700" letter-spacing="${sp}" ${it?'font-style="italic"':''} text-anchor="middle" fill="${f}" opacity="${op}">${t}</text>`;};
  const river=(a,wd)=>`<path d="${smooth(a)}" fill="none" stroke="${COAST}" stroke-width="${wd+5}" stroke-linecap="round" opacity=".55"/><path d="${smooth(a)}" fill="none" stroke="${SEA}" stroke-width="${wd}" stroke-linecap="round"/>`;
  fs.writeFileSync('map_tokyo.html',page(W,H,`<rect width="${W}" height="${H}" fill="${LAND}"/>${dots}
  <path d="${poly(palace)}Z" fill="#17315f" stroke="#7fa2e6" stroke-width="3" stroke-linejoin="round"/>
  <path d="${smooth(kanda)}" fill="none" stroke="#7fa2e6" stroke-width="3" opacity=".6"/>
  <path d="${poly(bay)}Z" fill="${SEA}" stroke="${COAST}" stroke-width="4.5" stroke-linejoin="round"/>${river(tama,9)}${river(ara,15)}${river(sumida,10)}
  <path d="${smooth(chuo)}" fill="none" stroke="#6d8fd8" stroke-width="4" stroke-dasharray="14 8" opacity=".75"/><path d="${smooth(loop)}" fill="none" stroke="#7fb0a0" stroke-width="6" opacity=".7"/>
  ${T('東京湾',139.822,35.585,40)}${T('隅田川',139.818,35.722,20,'#a9c3f5',2,1,72,.8)}${T('荒川',139.836,35.747,20,'#a9c3f5',2,1,42,.8)}${T('多摩川',139.612,35.625,20,'#a9c3f5',2,1,18,.8)}`));
  console.log('TK',W,H);
}
