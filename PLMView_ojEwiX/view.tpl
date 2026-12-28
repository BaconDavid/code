<!doctype html><html lang="zh-CN"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>PLMView · 打分矩阵与比对路径</title>
<style>
*{box-sizing:border-box}body{margin:30px auto;padding:0 18px;max-width:1160px;color:#172e42;background:#f4f7f8;font:15px/1.65 system-ui}h1{font-size:clamp(23px,3vw,34px);margin:4px 0 10px}h2{font-size:18px;margin:0 0 8px}small,a{color:#08675c}header{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:16px 0}select{font:inherit;padding:7px;border-radius:6px;border:1px solid #b5c6d1;background:white;color:inherit}section{background:white;border:1px solid #d7e1e5;border-radius:10px;padding:18px;min-width:0;margin-bottom:12px}main{display:grid;grid-template-columns:1.18fr 1fr;gap:14px}canvas{width:100%;display:block}#map{cursor:crosshair}#legend{height:8px;background:linear-gradient(90deg,#112c50,#118d8d,#ffe3a4);border-radius:5px}#scale{display:flex;justify-content:space-between}pre{overflow:auto;padding:10px;color:#e4fbf5;background:#112c42;font:15px/1.65 monospace;letter-spacing:1px}table{width:100%;font-variant-numeric:tabular-nums;font-size:14px;border-collapse:collapse}td,th{padding:5px 4px;text-align:right;border-bottom:1px solid #e1e8eb}th:first-child,td:first-child{text-align:left}#cell{margin:12px 0;background:#e4f7f2;padding:12px;min-height:80px;font-variant-numeric:tabular-nums}#info{font-weight:600;color:#00665a}#map{max-height:530px;object-fit:fill}#hist{margin-top:8px}p{margin:8px 0}label{white-space:nowrap}@media(max-width:760px){main{display:block}section{padding:12px}td,th{padding:4px 2px;font-size:12px}}
</style>
<small>PLMView　/　ESM2-3B + MuLAN　/　CPU 比对</small>
<h1>残基打分与零罚分路径</h1>
<p>每个格子代表一对残基。天然蛋白组以牛 β-酪蛋白 P02666 的完整序列为行，所选蛋白为列。合成组单独列在下方选项里。</p>
<header><select id="which" aria-label="序列对"></select><select id="metric" aria-label="热图数值"><option value="cos">cosine</option><option value="rbf">RBF · 对数色阶</option><option value="SM">加权总分 SM</option></select><label><input id="toggle" type="checkbox" checked> 标出比对路径</label></header>
<section id="info"></section>
<main><section><h2 id="caption"></h2><canvas id="map"></canvas><div id="legend"></div><small id="scale"></small><p>粉线标记被选中的残基对。颜色按当前矩阵第 1 至 99 百分位展开，超出范围的值用端点色表示。点击格子查看原始数值。</p><div id="cell"></div></section>
<section><h2>所有格子的分布</h2><canvas id="hist" width=840 height=390></canvas><small id="axis"></small><table id="stats"></table><p>RBF 采用 exp(−‖x−y‖²)，理论上严格为正。零值可能来自浮点下溢。SM = m × (RBF + cosine)。表中 RBF 与 cosine 为加权前数值，极小正值指 0 到 10⁻⁶ 之间的开区间。</p></section></main>
<section><h2>实际比对</h2><pre id="aln"></pre><p id="links"></p><p>空位总数为两条序列中短横线的合计。连续的短横线算一段。多出的空位 = 空位总数 − 长度差的绝对值。</p></section>
<p><a href="distribution.csv">全部统计</a>　<a href="index.html">8 × 11 小例子</a>　<a href="opening.csv">额外的 gap 开启罚分对照</a>　<a href="https://gitlab.lcqb.upmc.fr/Vinh-Son/PLMView">PLMView 源码</a></p>
<script>
const data=@@DATA@@;
const $=id=>document.getElementById(id), names={P05814:"人 β-酪蛋白",P02668:"牛 κ-酪蛋白",P02754:"牛 β-乳球蛋白",P02662:"牛 αS1-酪蛋白",P02663:"牛 αS2-酪蛋白",P02666:"牛 β-酪蛋白 · 自身",random200:"随机 150 × 200",long_insert:"插入 50 个残基",random150:"随机 150 × 150",insert:"短序列 8 × 11"};
for (let [key,n] of Object.entries(names)) if(data[key])$('which').add(new Option(n+(key[0]=='P'?' · '+key:''),key));
const fmt=x=>x===0?'0':Math.abs(x)<.001?x.toExponential(2):x.toFixed(4);
let o,arr,m,n;
function cell(i,j){
 let k=i*n+j;
 $('cell').textContent='A '+o.a[i]+(i+1)+' × B '+o.b[j]+(j+1)+(o.path.includes(k)?'　已配对':'　未配对')+'　｜　m = '+fmt(o.weight[i])+'　cosine = '+fmt(arr.cos[k])+'　RBF = '+fmt(arr.rbf[k])+'　SM = '+fmt(arr.SM[k]);
}
function draw(){
 let id=$('which').value;o=data[id];m=o.a.length;n=o.b.length;
 let metric=$('metric').value,log=metric=='rbf',map=$('map');
 arr={};for (let key of ['cos','rbf','SM']) arr[key]=new Float32Array(Uint8Array.from(atob(o[key][0]),c=>c.charCodeAt(0)).buffer);
 $('info').textContent=m+' × '+n+'　共 '+(m*n).toLocaleString()+' 格　｜　配对 '+o.path.length+' 对　｜　空位 '+o.gaps+' 个，分成 '+o.runs+' 段　｜　超出长度差 '+o.extra+' 个';
 $('caption').textContent=(log?'RBF':metric==='SM'?'加权总分 SM':'cosine')+'　·　行 A × 列 B';
 let values=Float64Array.from(arr[metric],x=>log?Math.log10(Math.max(x,1e-45)):x),sorted=values.slice().sort(),lo=sorted[Math.floor(.01*m*n)],hi=sorted[Math.floor(.99*m*n)];
 let scale=m<20?56:3; map.width=n*scale; map.height=m*scale;
 let ctx=map.getContext('2d'), palette=[[17,44,80],[17,141,141],[255,227,164]];
 values.forEach((v,k)=>{
 let q=Math.max(0,Math.min(1,(v-lo)/(hi-lo||1)))*2,i=q>=1?1:0;
 ctx.fillStyle='rgb('+palette[i].map((c,z)=>Math.round(c+(q-i)*(palette[i+1][z]-c))).join(',')+')';
 ctx.fillRect((k%n)*scale,Math.floor(k/n)*scale,scale,scale)});
 if($('toggle').checked){ctx.fillStyle='#ff4388';for(let k of o.path)ctx.fillRect(k%n*scale,Math.floor(k/n)*scale,scale,scale)}
 $('scale').innerHTML=[lo,hi].map(x=>'<span>'+fmt(log?10**x:x)+'</span>').join('');
 let h=$('hist').getContext('2d'),bins=Array(44).fill(0),l=sorted[0],r=sorted.at(-1);
 values.forEach(x=>bins[Math.min(43,Math.floor(44*(x-l)/(r-l||1)))]++);
 h.clearRect(0,0,840,390);h.fillStyle='#0a807a';let peak=Math.max(...bins);
 bins.forEach((z,i)=>{let height=z/peak*286;h.fillRect(32+17.6*i,320-height,16,height)});
 h.fillStyle='#274154';h.font='24px system-ui'; h.textAlign='left';h.fillText('峰值 '+(100*peak/(m*n)).toFixed(1)+'%',32,26);
 for(let i=0;i<5;i++){h.textAlign=i==0?'left':i==4?'right':'center';h.fillText((l+(r-l)*i/4).toFixed(2),32+i*193.6,356)}
 $('axis').textContent=(log?'横轴 log₁₀(RBF)，零值在 −45 显示':'横轴为实际分数')+'，柱高是各区间格子数占比。';
 $('stats').innerHTML='<tr><th>指标</th><th>cosine</th><th>RBF</th><th>SM</th></tr>'+['最小','5%','中位数','95%','最大','负值数','零值数','极小正值数','全矩阵均值','路径均值'].map((s,i)=>'<tr><td>'+s+'</td>'+['cos','rbf','SM'].map(k=>'<td>'+(i>=5&&i<=7?o[k][1][i]:fmt(o[k][1][i]))+'</td>').join('')+'</tr>').join('');
 let [a,b]=o.alignment,lines=[];
 for(let i=0;i<a.length;i+=62)lines.push('A  '+a.slice(i,i+62)+'\nB  '+b.slice(i,i+62));
 $('aln').textContent=lines.join('\n\n');
 $('links').innerHTML=['cos','rbf','SM','DP','path','m'].map(k=>'<a href="'+o.base+'/'+k+'.csv">'+k+'.csv</a>').join('　');
 let p=o.path[Math.floor(o.path.length/2)];cell(Math.floor(p/n),p%n);
}
$('map').onclick=e=>{let b=e.target.getBoundingClientRect();cell(Math.min(m-1,Math.floor((e.clientY-b.top)*m/b.height)),Math.min(n-1,Math.floor((e.clientX-b.left)*n/b.width)))};
for(let k of ['which','metric','toggle'])$(k).onchange=draw;
draw();
</script></html>
