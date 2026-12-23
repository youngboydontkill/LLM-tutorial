'use strict';
const {docs, course, curve, other, notices, trial} = JSON.parse(document.getElementById('data').textContent);
const $ = (s, base=document) => base.querySelector(s);
const $$ = (s, base=document) => [...base.querySelectorAll(s)];
const main = $('#main');
const esc = v=>String(v).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num = n=>String(n).padStart(2,'0');
const titles = ['共同基础','模型原理与训练','应用系统与智能体'];
const key = 'llm-course-progress-v1';
let state = {notes:{}, done:{}, quiz:{}, recent:1, font:false, entry:{answers:{},marks:{},goal:''}};
let storeOK = true;
try {
  Object.assign(state, JSON.parse(localStorage.getItem(key) || '{}'));
  localStorage.setItem(key, JSON.stringify(state));
} catch(e){storeOK=false}
function save(){try{localStorage.setItem(key,JSON.stringify(state));storeOK=true}catch(e){storeOK=false}}
function today(offset=0, date=new Date()){
  const d=new Date(date);d.setDate(d.getDate()+offset);
  return `${d.getFullYear()}-${num(d.getMonth()+1)}-${num(d.getDate())}`;
}
const route = path=>'#'+encodeURI(path);
const link = (path,text,cls='')=>`<a class="${cls}" href="${route(path)}">${esc(text)}</a>`;
const countDone = ()=>course.filter(x=>state.done[x.n]).length;
const term = n=>Math.floor((n-1)/8);
const canonical = s=>s.toLocaleLowerCase().replace(/\s+/g,'');
let current = 'home';
const lessonByPath = p=>course.find(x=>x.path===p);
const groups = [
  ['home','课程首页'],['labs','互动实验室'],['KNOWLEDGE_MAP.md','知识地图'],['ROADMAP.md','24 周计划'],
  [entryPath,'入学自测'],['Exercises/README.md','练习与验收'],['Projects/README.md','十个实践项目'],['GLOSSARY.md','中英文术语'],
  ['Papers/README.md','论文导读'],['Frontier/README.md','前沿观察'],['Resources/README.md','学习资源'],
  ['Experiments/README.md','代码与 Notebook'],['SETUP.md','环境和排错'],['Tutor/BUILD_PROMPT.md','建课与续课提示词'],['Tutor/TUTOR.md','导师交接'],['README.md','项目说明']
];
function nav(filter=''){
  const q=canonical(filter);
  let rows='';
  const item=(path,txt,extra='')=>`<a class="navitem ${current===path?'selected':''}" ${current===path?'aria-current="page"':''} href="${route(path)}">${extra}<span>${esc(txt)}</span></a>`;
  if(!q){
    rows += groups.slice(0,4).map(([p,t],i)=>item(p,t,`<span class="navicon">${['⌂','◫','◇','☷'][i]}</span>`)).join('');
    const active=lessonByPath(current);
    for(let k=0;k<3;k++){
      const open = active? term(active.n)===k:term(state.recent)===k;
      rows+=`<details ${open?'open':''}><summary><b>${['01—08','09—16','17—24'][k]}</b>${titles[k]}</summary>`;
      rows+=course.filter(x=>term(x.n)===k).map(x=>item(x.path,x.title,`<small class="${state.done[x.n]?'tick':''}">${state.done[x.n]?'✓':num(x.n)}</small>`)).join('');
      rows+='</details>';
    }
    rows+='<div class="navlabel">资料与实践</div>'+groups.slice(4).map(([p,t])=>item(p,t)).join('');
  }else{
    const list = Object.entries(docs).map(([p,d])=>{
      const x=lessonByPath(p);
      const inTitle=canonical(d.title+' '+p+(x?' W'+num(x.n)+' '+x.title:'')).includes(q);
      const pos=canonical(d.search).indexOf(q);
      return [p,d,(inTitle?0:pos>=0?2:10)+(x?0:1)];
    }).filter(row=>row[2]<10).sort((a,b)=>a[2]-b[2]);
    rows=`<div class="navlabel">找到 ${list.length} 项 · 按 Esc 清空</div>`+list.map(([p,d])=>item(p,d.title)).join('');
  }
  $('#menu').innerHTML=rows;
  meter();
}
function meter(){
  $('#meter').value=countDone();
  $('#progressTitle').innerHTML=`<span>已完成</span> <b>${countDone()} / 24 周</b>`;
}
function header(eyebrow, title, sub){
  return `<div class="intro"><div class="eyebrow">${esc(eyebrow)}</div><h1>${esc(title)}</h1><p>${esc(sub)}</p></div>`;
}
function home(){
  const cont=course[state.recent-1]||course[0];
  main.innerHTML=`<section class="hero">
    <div class="heroCopy">
    <div class="eyebrow"><i></i> LLM 从零开始　 /　24 周实践课</div>
    <h1>周日，图书馆<br>开门吗<span>？</span></h1>
    <p>从一次答错的预测出发，学会训练小型语言模型，再让助手查阅公告、调用工具，为答案找到依据。</p>
    <div class="primaryRow">${link(cont.path,cont.n===1?'开始第一讲　→':'继续第 '+num(cont.n)+' 讲　→','primary')}${link('Exercises/diagnostic.md','12 分钟入学自测','textlink')}</div>
    <div class="caption">会一点 Python 就能开始 · 首讲无需安装软件</div>
    </div>${tokenLab()}</section>
    <div class="heading"><h2>学习路线</h2>${link('ROADMAP.md','查看逐周计划 →')}</div>
    <div class="tiles">${titles.map((s,k)=>`<a class="tile" href="${route(course[k*8].path)}"><div><b>${['01 – 08','09 – 16','17 – 24'][k]} 周</b><span>↗</span></div><h3>${s}</h3><p>${['从条件概率到自注意力。手算一行，再用代码验证。','训练 Mini-GPT，微调回答格式，检查缓存与推理成本。','查公告、读余座，交付一个有证据、有测试的助手。'][k]}</p></a>`).join('')}</div>
    <div class="heading"><h2>从这里动手</h2>${link('labs','全部实验 →')}</div>
    <div class="shortcuts">${[['SETUP.md','01','环境与运行说明','查看本机命令与排错方法'],['Experiments/README.md','02','打开实验目录','从标准库到本地开源模型'],['Projects/README.md','03','十个实践项目','从词频模型到完整智能助手'],['Tutor/TUTOR.md','04','请 AI 接着教我','把学习进度交给下一位导师']].map(([p,n,t,d])=>`<a href="${route(p)}"><small>${n}</small><span><b>${t}</b><em>${d}</em></span><i>→</i></a>`).join('')}</div>`;
  initToken();
}

function labs(){
  main.innerHTML=header('随手验证 / 06 个实验','把公式里的量，亲手改一次','所有互动都在本地计算。先写下预期，再改变一个变量。训练曲线来自本机实际运行，其余是简化教学模型。')+
  `<div class="pills">${['概率与温度','梯度下降','因果注意力','训练曲线','缓存容量','证据版本'].map((s,i)=>`<button class="outline jump" data-part="demo${[0,5,1,2,3,4][i]}">${s}</button>`).join('')}</div>
   <section id="demo0" class="labgrid"><div><div class="eyebrow">01　/　下一词预测</div><h2>更肯定，就更准确吗？</h2><p>先遮住星期，把温度调到 0。再让模型看见两个词。哪一次给了模型新的信息？</p><p>再换成“周六”，用两个词、温度 1，按“逐步续写一句”。核对关门时间，找出星期消失在哪一步。最后换成“周五”，观察没有匹配记录时发生什么。</p>${link(course[0].path,'回到第一讲 →')}<details id="corpusBox" ${innerWidth>720?'open':''}><summary>七条记录 · 对照当前窗口</summary><div id="corpusRows"></div><div class="caption" id="matchCount"></div></details></div>${tokenLab(true)}</section>
   <section id="demo5" class="labgrid"><div><div class="eyebrow">02　/　梯度下降</div><h2>一次更新，能学到什么？</h2><p>沿用第 3 周的四条记录。标签是“已闭馆”，x 是相对闭馆时刻的小时数。学习率为 0.5 时，第一次更新让 w 从 0 变成 0.375。换一个学习率，比较同样步数后的模型。</p>${link(course[2].path,'读第三讲 →')}</div><div class="experiment">
    <div class="labtop"><b id="stepLabel">从零开始</b><button class="outline" id="resetTrain">重置</button></div>
    <label class="slider">学习率 <input id="rate" type="range" min="0" max="2" step="0.1" value="0.5"><output id="rateNum"></output></label>
    <div id="gradStats" class="stats" aria-live="polite"></div><div id="gradBars" class="bars"></div><div class="draw"><button class="primary" id="trainOne">更新一步 →</button><button class="outline" id="trainTen">更新十步</button></div><div id="gradNext" class="hint"></div></div></section>
   <section id="demo1" class="labgrid"><div><div class="eyebrow">03　/　矩阵的一行</div><h2>让未来暂时不可见</h2><p>第 2 个位置的缩放分数为 [ln 2, 0, 4]。三个值向量是 [3, 0]、[0, 3]、[v, v]。先关掉掩码，试着让未来的 v 更大。</p>${link(course[6].path,'回到第七讲 →')}</div>
   <div class="experiment"><div class="labtop"><b>第 2 行的注意力</b><label><input type="checkbox" id="mask" checked> 遮住未来</label></div><div id="abars" class="bars"></div><label class="slider">未来 v <input id="future" type="range" min="0" max="20" value="9"><output id="vf"></output></label><div class="result" id="avec" aria-live="polite"></div><div class="hint">开启掩码后怎么改变 v 都不会影响第 2 行。掩码作用在归一化之前。</div></div></section>
   <section id="demo2" class="stacklab"><div class="eyebrow">04　/　真实 CPU 实验</div><h2>为什么全答对后，验证损失仍会上升？</h2>
   <div class="experiment"><div class="legend"><label>种子 <select id="seedChoice" style="display:inline-block"><option>7</option><option>11</option></select></label><b>每个有效标签的损失</b><span>训练整句</span><span>验证整句</span><span>验证回答</span></div>
   <div id="curve"></div>
   <label class="slider">取样点 <input type="range" id="step" min="0" max="${curve.length-1}" value="${curve.length-1}"><output id="stepNum"></output></label>
   <div id="summary" class="stats" aria-live="polite"></div><div class="hint">选第 50 步和第 100 步比较。每条句子有 4 个提示标签、4 个回答标签，验证整句的损失是这两项的均值。${link(course[10].path,'读第十一讲 →')}</div></div></section>
   <section id="demo3" class="labgrid"><div><div class="eyebrow">05　/　推理成本</div><h2>KV 缓存会占多少？</h2><p>假设 32 层、每个头 128 维、每项 2 字节。尝试让输入长度翻倍，再减少 KV 头。这里只计算键和值本身，未计入模型权重和工作区。</p>${link(course[14].path,'读第十五讲 →')}</div>
   <div class="experiment"><div class="controls"><label>缓存长度<select id="len"><option>1024</option><option selected>4096</option><option>8192</option><option>32768</option><option>131072</option></select></label><label>并发数<select id="batch"><option>1</option><option>2</option><option>4</option><option>8</option></select></label><label>KV 头<select id="heads"><option>1</option><option selected>8</option><option>32</option></select></label></div><div id="kv" aria-live="polite"></div></div></section>
   <section id="demo4" class="labgrid"><div><div class="eyebrow">06　/　时效性</div><h2>同一个问题，两份公告</h2><p>查询“周日开门吗？”改变查询时点，检查同一分馆的答案与编号是否一起变化。这里根据虚构数据过滤，没有调用生成模型。</p>${link(course[18].path,'读第十九讲 →')}</div><div class="experiment"><div class="controls"><label>分馆<select id="branch"><option>总馆</option><option>东馆</option></select></label><label>查询时点<select id="asof"><option>2026-06-30</option><option selected>2026-07-01</option><option>2027-01-01</option></select></label></div><div id="evidence" aria-live="polite"></div></div></section>`;
  initToken();
  $$('.jump').forEach(b=>b.onclick=()=>$('#'+b.dataset.part).scrollIntoView({block:'start'}));
  let w=0,step=0;
  const inputs=[-2,-1,1,2];
  function stats(){
    const p=inputs.map(x=>1/(1+Math.exp(-w*x)));
    const gradient=inputs.reduce((g,x,i)=>g+(p[i]-Number(x>0))*x/4,0);
    const loss=inputs.reduce((l,x,i)=>l-Math.log(x>0?p[i]:1-p[i])/4,0);
    return {p,gradient,loss};
  }
  function training(){
    const {p,gradient:g,loss:l}=stats(),r=+$('#rate').value;
    $('#rateNum').textContent=r.toFixed(1);
    $('#stepLabel').textContent='第 '+step+' 步 · 预测闭馆概率';
    $('#gradStats').innerHTML=[['权重 w',w],['梯度',g],['损失',l]].map(([name,value])=>`<span>${name}<b>${value.toFixed(4)}</b></span>`).join('');
    $('#gradBars').innerHTML=inputs.map((x,i)=>`<div class="bar"><span>${x>0?'+':''}${x} h</span><div><i style="width:${100*p[i]}%;background:${x>0?'#267960':'#cd773e'}"></i></div><b>${(100*p[i]).toFixed(2)}%</b></div>`).join('');
    $('#gradNext').textContent=`下一步　${w.toFixed(4)} − ${r.toFixed(1)} × (${g.toFixed(4)}) ≈ ${(w-r*g).toFixed(4)}。橙色为闭馆前，绿色为闭馆后。`;
  }
  function advance(n){for(let i=0;i<n;i++){w-=+$('#rate').value*stats().gradient;step++}training()}
  $('#rate').oninput=training;$('#trainOne').onclick=()=>advance(1);$('#trainTen').onclick=()=>advance(10);
  $('#resetTrain').onclick=()=>{w=0;step=0;training()};training();
  function weights(){
    const val=+$('#future').value, z=$('#mask').checked?0:Math.exp(4), t=3+z;
    $('#vf').textContent=val;
    $('#abars').innerHTML=[2,1,z].map((w,i)=>`<div class="bar"><span>${['位置 1','位置 2','未来'][i]}</span><div><i style="width:${100*w/t}%"></i></div><b>${(100*w/t).toFixed(2)}%</b></div>`).join('');
    $('#avec').textContent=`输出 [${((6+z*val)/t).toFixed(3)}, ${((3+z*val)/t).toFixed(3)}]`;
  }
  $('#mask').onchange=weights;$('#future').oninput=weights;weights();
  function chart(){
    const drawn=$('#seedChoice').value==='7'?curve:other;
    const point=drawn[+$('#step').value];
    $('#stepNum').textContent=point.step+' 步';
    const X=n=>42+6*n,Y=n=>238-54*n;
    const series=['train_nll','valid_nll','valid_answer_nll'], colors=['#116356','#bd5526','#5e62a0'];
    $('#curve').innerHTML=`<svg role="img" viewBox="0 0 674 276" aria-label="训练整句、验证整句、验证回答三条负对数损失曲线">
    ${[0,1,2,3,4].map(n=>`<path d="M42 ${Y(n)} h600" stroke="#dce5df"/><text x="19" y="${Y(n)+5}">${n}</text>`).join('')}
    ${[0,20,40,60,80,100].map(n=>`<text x="${X(n)}" y="262" text-anchor="middle">${n}</text>`).join('')}
    <path d="M${X(point.step)} 22 v216" stroke="#263e37" stroke-dasharray="4,4"/>
    ${series.map((k,i)=>`<polyline points="${drawn.map(r=>X(r.step)+','+Y(r[k])).join(' ')}" stroke="${colors[i]}" stroke-width="3" fill="none"/><circle cx="${X(point.step)}" cy="${Y(point[k])}" r="5" fill="${colors[i]}"/>`).join('')}</svg>`;
    $('#summary').innerHTML=['train_nll','valid_nll','valid_prompt_nll','valid_answer_nll','exact'].map((k,i)=>`<span>${['训练整句','验证整句','提示部分','回答部分','整句匹配'][i]}<b>${i===4?point.exact+'/'+point.n:(+point[k]).toFixed(4)}</b></span>`).join('');
  }
  $('#step').oninput=chart;$('#seedChoice').onchange=chart;chart();
  function calc(){
    const l=+$('#len').value,b=+$('#batch').value,h=+$('#heads').value, m=2*32*b*l*h*128*2/2**20;
    $('#kv').innerHTML=`<div class="result">${m.toLocaleString()} MiB</div><div class="hint">2 × 32 × ${b} × ${l} × ${h} × 128 × 2 字节<br>约合 ${+(m/1024).toFixed(4)} GiB</div>`;
  }
  ['len','batch','heads'].forEach(k=>$('#'+k).onchange=calc);calc();
  function evidence(){
    const branch=$('#branch').value, d=$('#asof').value;
    const hit=notices.find(x=>x.topic==='sunday'&&x.branch===branch&&x.start<=d&&d<x.end);
    $('#evidence').innerHTML=hit?`<div class="result">${esc(hit.answer)}</div><div class="hint"><b>${esc(hit.id)}</b>　${esc(hit.text)}<br>有效期 [${hit.start}, ${hit.end})</div>`:'<div class="result">暂无法回答</div><div class="hint">没有该时点的有效公告。过期公告不能证明仍然开放或闭馆。</div>';
  }
  $('#branch').onchange=evidence;$('#asof').onchange=evidence;evidence();
}

function readLesson(x){
  const q=x.quiz,i=x.n;
  return `<div class="after"><div class="eyebrow">随堂回忆　/　W${num(i)}</div><h2>${esc(q.q)}</h2>
   <div class="answers">${q.choices.map((s,j)=>`<button data-opt="${j}"><b>${String.fromCharCode(65+j)}</b>${esc(s)}</button>`).join('')}</div>
   <div id="feedback" aria-live="polite"></div>
   <div class="writing"><h3>本周过关证据</h3><p>${esc(x.pass)}。</p>
   <label for="note">记下预测、实测结果和想追问的地方</label>
   <textarea id="note" rows="4" placeholder="我原先以为……　改动一个条件后，我观察到……">${esc(state.notes[i]||'')}</textarea>
   <div id="noteMessage" class="caption">${storeOK?'保存在当前浏览器，建议定期导出。':'浏览器未开放本地存储，请在离开前导出。'}</div>
   <div class="primaryRow"><button class="primary" id="complete"></button>${link('progress','查看学习记录','textlink')}</div></div></div>`;
}
function wireLesson(x){
  const i=x.n,q=x.quiz;
  function showQuiz(){
    const z=state.quiz[i], picked=z!==undefined;
    $$('[data-opt]').forEach(b=>{
      const j=+b.dataset.opt, selected=j===z;
      b.classList.toggle('right',selected&&j===q.answer);
      b.classList.toggle('wrong',selected&&j!==q.answer);
      b.setAttribute('aria-pressed',selected);
    });
    $('#feedback').textContent=!picked?'':z===q.answer?'答对了。'+q.why:'再试一次。回到本周例题，先说明每个量代表什么。';
  }
  $$('[data-opt]').forEach(b=>b.onclick=()=>{state.quiz[i]=+b.dataset.opt;save();showQuiz()});showQuiz();
  const button=$('#complete');
  const update=()=>{button.textContent=state.done[i]?'已完成　✓　撤回标记':'我已完成本周练习　✓'};
  update();
  button.onclick=()=>{if(state.done[i])delete state.done[i];else state.done[i]=today();save();update();nav()};
  $('#note').oninput=()=>{state.notes[i]=$('#note').value;save();$('#noteMessage').textContent=storeOK?'笔记已保存到此浏览器。':'本次仅保存在内存，请导出学习记录。'};
}
function progress(){
  const now=today();
  const reviewed=x=>state.done[x.n]?[2,7,21].map(n=>today(n,state.done[x.n]+'T12:00:00')):[];
  const mark=x=>state.quiz[x.n]===undefined?'未做':state.quiz[x.n]===x.quiz.answer?'已答对':'需再练';
  main.innerHTML=header('学习记录　/　'+countDone()+' 周完成','下次从哪里开始？','先核对过关证据，再在课末标记完成。建议在完成后的第 2、7、21 天闭卷回忆。以下是建议日期，未自动安排提醒。')+
   `<div class="primaryRow"><button id="export" class="primary">导出学习记录 .md</button><button id="backup" class="outline">备份数据</button><button id="restore" class="outline">导入备份</button><input id="restoreFile" type="file" accept=".json" hidden>${link('Tutor/TUTOR.md','导师交接说明 →')}</div>
    <p class="caption">${storeOK?'数据只保存在此浏览器内。清除浏览器数据、更换文件位置或设备可能导致记录不可见。':'本地存储不可用，请在关闭前导出。'}导出文件可交给下一位导师，不会覆盖 PROGRESS.md。</p>
    <div id="restoreInfo" class="hint" aria-live="polite">换设备时导入课堂生成的 JSON 备份。导入只补充空白记录，已有笔记会保留。</div>${entryPanel()}<div class="progressList">${course.map(x=>`<div><div class="rowtitle">${link(x.path,num(x.n)+'　'+x.title)}<span>${state.done[x.n]?'已完成 '+esc(state.done[x.n]):'未标记'}　·　随堂题 ${mark(x)}</span></div>
    ${state.notes[x.n]?`<p>${esc(state.notes[x.n])}</p>`:''}${state.done[x.n]?`<small>复习日　${reviewed(x).map(d=>d===now?'今天':d).join('　')}</small>`:''}</div>`).join('')}</div>`;
  $('#export').onclick=()=>{
    const lines=['# LLM 学习记录 · '+now,'','已标记完成 '+countDone()+'/24 周。最近阅读 W'+num(state.recent)+'。完成标记为自报，随堂题记录最后一次选择。',''];
    lines.push(...entryExport());
    for(const x of course){
      lines.push('## W'+num(x.n)+' '+x.title,'','- 完成日期　'+(state.done[x.n]||'未标记'),'- 随堂题　'+mark(x),'- 验收条件　'+x.pass,
        '- 建议复习　'+(reviewed(x).join('、')||'完成后安排'),'',state.notes[x.n]||'尚无笔记。','');
    }
    downloadText('LLM-progress-'+now+'.md','\ufeff'+lines.join('\n'),'text/markdown');
  };
  $('#backup').onclick=()=>downloadText('LLM-backup-'+now+'.json',JSON.stringify({version:1,notes:state.notes,done:state.done,quiz:state.quiz,entry:state.entry},null,2),'application/json');
  $('#restore').onclick=()=>$('#restoreFile').click();
  $('#restoreFile').onchange=async e=>{
    const file=e.target.files[0];if(!file)return;
    try{
      if(file.size>4000000)throw Error();
      const saved=JSON.parse(await file.text());
      if(saved.version!==1||!['notes','quiz','done'].every(k=>saved[k]&&typeof saved[k]==='object'&&!Array.isArray(saved[k])))throw Error();
      let count=mergeEntry(saved.entry);
      for(const {n} of course){
        const note=saved.notes[n],done=saved.done[n],answer=saved.quiz[n];
        if(!state.notes[n]&&typeof note==='string'&&note.length>0){state.notes[n]=note;count++}
        if(!state.done[n]&&typeof done==='string'&&/^\d{4}-\d\d-\d\d$/.test(done)&&today(0,done+'T12:00:00')===done){state.done[n]=done;count++}
        if(state.quiz[n]===undefined&&[0,1,2].includes(answer)){state.quiz[n]=answer;count++}
      }
      save();progress();nav();$('#restoreInfo').textContent='本次补充 '+count+' 项，原有记录保持不变。';
    }catch(e){$('#restoreInfo').textContent='无法读取，请选用从本课堂导出的 JSON 备份。'}
  };
}
function resolvePath(from,ref){
  const segments=from.split('/').slice(0,-1);
  for(const bit of ref.split('/')){
    if(bit==='..')segments.pop();else if(bit!=='.'&&bit)segments.push(bit);
  }
  return segments.join('/');
}
function reader(path){
  const doc=docs[path], x=lessonByPath(path);
  if(!doc){main.innerHTML=header('路径未找到','未找到这份资料','请在目录中重新选择资料。')+link('home','返回首页','primary');return}
  let top='',bottom='';
  if(x){
    state.recent=x.n;save();
    top=`<div class="lessonMeta"><b>第 ${num(x.n)} 周</b>　${titles[term(x.n)]}　·　${x.priority}　·　全周约 ${x.hours} 小时</div>`;
    bottom=readLesson(x)+`<div class="pager">${x.n>1?link(course[x.n-2].path,'← '+course[x.n-2].title):link('home','← 首页')}${x.n<24?link(course[x.n].path,course[x.n].title+' →'):link('progress','导出记录 →')}</div>`;
  }else if(!path.endsWith('.md')){
    top=`<a class="textlink" download href="${esc(path)}">下载源文件　↓</a>`;
  }
  main.innerHTML=`<section class="reading">${top}<article>${doc.html}</article>${bottom}</section>`;
  const article=$('article');
  const download=$('.reading a[download]');
  if(download && doc.raw!==undefined){
    download.onclick=e=>{e.preventDefault();downloadText(path.split('/').pop(),doc.raw,'text/plain')};
  }
  $$('a',article).forEach(a=>{
    const href=a.getAttribute('href');
    if(!href)return;
    if(/^https?:/i.test(href)){a.rel='noopener noreferrer';a.target='_blank';a.classList.add('external');return}
    const resolved=resolvePath(path,decodeURI(href).split('#')[0]);
    if(resolved==='Start.html')a.href=route(href.split('#')[1]||'home');
    else if(docs[resolved])a.href=route(resolved);
    else a.href=resolved;
  });
  $$('table',article).forEach(table=>{const wrap=document.createElement('div');wrap.className='overflow';wrap.tabIndex=0;table.before(wrap);wrap.appendChild(table)});
  $$('pre',article).forEach(p=>{
    const wrap=document.createElement('div');wrap.className='code';p.before(wrap);wrap.append(p);
    const copy=document.createElement('button');copy.textContent='复制';copy.className='copy';wrap.append(copy);
    copy.onclick=async()=>{try{await navigator.clipboard.writeText(p.textContent);copy.textContent='已复制'}catch(e){const range=document.createRange();range.selectNodeContents(p);const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);copy.textContent='按 Ctrl+C'}setTimeout(()=>copy.textContent='复制',2300)};
  });
  const mermaid=$('code.language-mermaid',article);
  if(mermaid){
    const block=mermaid.closest('.code'),details=document.createElement('details');
    details.innerHTML='<summary>查看 Mermaid 源码</summary>';block.before(details);details.append(block);
    details.insertAdjacentHTML('beforebegin',`<div class="map"><div>${link(course[0].path,'词频与概率')} → ${link(course[3].path,'梯度与网络')} → ${link(course[6].path,'因果注意力')}</div><strong>↓</strong><div>${link(course[7].path,'Transformer')}</div><strong>↙　　　↘</strong>
      <section><div>${link(course[9].path,'预训练')} → ${link(course[11].path,'后训练')}<br>↓<br>${link(course[14].path,'推理成本与评测')}</div>
      <div>${link(course[17].path,'检索')} → ${link(course[19].path,'工具')}<br>↓<br>${link(course[20].path,'有边界的 Agent')}</div></section>
      <strong>↘　　　↙</strong><div>${link(course[23].path,'毕业项目 · 有证据的助手')}</div></div>`);
  }
  if(path===entryPath)initEntry(article);
  if(x)wireLesson(x);
}
function downloadText(name,body,type){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([body],{type:type+';charset=utf-8'}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function menu(open){document.body.classList.toggle('navopen',open);$('#shade').hidden=!open}
function render(){
  let hash=location.hash.slice(1);
  try{hash=decodeURI(hash)}catch(e){hash='home'}
  const focusLab=/^demo[0-5]$/.test(hash);
  current=focusLab?'labs':hash||'home';
  if(current==='main')current='home';
  $('#search').value='';menu(false);
  const x=lessonByPath(current);
  const label=({home:'课程首页',labs:'互动实验室',progress:'我的记录'})[current]||x?.title||docs[current]?.title||'课程资料';
  document.title=label+' · LLM 从零开始';$('#where').textContent=label;
  if(current==='home')home();else if(current==='labs')labs();else if(current==='progress')progress();else reader(current);
  nav();
  const rail=$('#menu'),sel=$('.selected',rail);
  rail.scrollTop=sel?Math.max(0,sel.offsetTop-rail.offsetTop-rail.clientHeight/2):0;
  document.body.classList.toggle('larger',state.font);
  window.scrollTo(0,0);main.focus({preventScroll:true});if(focusLab)$('#'+hash).scrollIntoView({block:'start'});
}
$('#search').oninput=e=>{nav(e.target.value);$('#menu').scrollTop=0};
$('#open').onclick=()=>menu(true);$('#close').onclick=$('#shade').onclick=()=>menu(false);
$('#menu').onclick=e=>{if(e.target.closest('a'))menu(false)};
$('#font').onclick=()=>{state.font=!state.font;document.body.classList.toggle('larger',state.font);save()};
$('#print').onclick=()=>print();
$('.skip').onclick=e=>{e.preventDefault();main.focus()};
window.addEventListener('hashchange',render);
window.addEventListener('keydown',e=>{
  if(e.key==='Escape'){if($('#search').value){$('#search').value='';nav()}else menu(false)}
  if(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)){e.preventDefault();if(innerWidth<=880)menu(true);$('#search').focus()}
  if(e.key==='Enter'&&e.target===$('#search'))$('#menu a')?.click();
});
render();
