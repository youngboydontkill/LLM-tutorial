// All questions and worked answers come from the two printable Markdown pages.
const entryPath='Exercises/diagnostic.md';
const entryIds=Array.from({length:12},(_,i)=>(i<6?'A':'B')+(i%6+1));
function entrySummary(){
  const {marks,goal}=state.entry;
  const summary=start=>{
    const keys=entryIds.slice(start,start+6);
    const n=keys.filter(k=>marks[k]!==undefined).length;
    const correct=keys.filter(k=>marks[k]===1).length;
    return n===6?correct+' / 6':'已核对 '+n+' / 6';
  };
  const missed=entryIds.filter(k=>marks[k]===0);
  const full=entryIds.every(k=>marks[k]!==undefined);
  const result='A 组 '+summary(0)+'　·　B 组 '+summary(6);
  const python=missed.some(k=>k==='A1'||k==='A2');
  const maths=missed.filter(k=>/^A[3-6]$/.test(k)).length>=2;
  const quick=missed.filter(k=>k.startsWith('B')).length<=2;
  const advice=[];
  if(python)advice.push('先花 20 分钟做 Python 热身，亲手切一次列表，再用字典计数。');
  if(maths)advice.push('第一讲可照常开始。把第二周的向量与概率拆成两节，在第三周前重做 A3–A6。');
  if(full)advice.push(quick?'每讲可以先试课后题。能独立解释并跑通实验的部分，可加快阅读。':'从第一讲按顺序学。每做一次实验，先写预测，再解释差异。');
  if(!full)advice.push('核对全部 12 题后会给出完整的起步建议。');
  return {full,result,missed,advice,goal,python,maths};
}
function entryPanel(){
  const {full,result,missed,advice,goal,python,maths}=entrySummary();
  return `<section class="entryReport"><div class="rowtitle"><b>入学自测　·　自评</b><span>${result}</span></div>
    ${missed.length?`<p>建议补练　${missed.join('、')}</p>`:''}
    ${goal&&current!==entryPath?`<p>想做的项目　${esc(goal)}</p>`:''}
    <p>${advice.join(' ')}</p>
    <div class="primaryRow">${!full?link(entryPath,'继续自测 →','primary'):''}
    ${python?link('01-Foundations/README.md','Python 热身 →','outline'):''}
    ${link(course[0].path,'第一讲 →',full&&!python?'primary':'outline')}
    ${maths?link(course[1].path,'第二讲 · 数学基础 →','outline'):''}
    ${current===entryPath?link('progress','查看及导出记录','textlink'):full?link(entryPath,'核对自测','textlink'):''}</div></section>`;
}
function entryExport(){
  const {result,missed,advice,goal}=entrySummary();
  const lines=['## 入学诊断（学习者自评）','',result,''];
  if(goal)lines.push('想做的项目　'+goal,'');
  if(missed.length)lines.push('建议补练　'+missed.join('、'),'');
  for(const id of entryIds){
    const m=state.entry.marks[id],answer=state.entry.answers[id];
    if(m!==undefined||answer)lines.push('- '+id+'　'+(['待练习','独立答对'][m]||'未核对')+'　'+(answer||'未输入答案'));
  }
  return [...lines,'',advice.join(' '),''];
}
function mergeEntry(data){
  if(!data||typeof data!=='object')return 0;
  const e=state.entry;
  let added=0;
  if(!e.goal&&typeof data.goal==='string'&&data.goal){e.goal=data.goal;added++}
  for(const id of entryIds){
    const text=data.answers?.[id],mark=data.marks?.[id];
    if(!e.answers[id]&&e.marks[id]===undefined){
      if(typeof text==='string'&&text){e.answers[id]=text;added++}
      if(mark===0||mark===1){e.marks[id]=mark;added++}
    }
  }
  return added;
}
function initEntry(article){
  const template=document.createElement('template');
  template.innerHTML=docs['Exercises/answers/diagnostic.md'].html;
  const questions=$$('ol > li',article),answers=$$('ol > li',template.content);
  if(questions.length!==12||answers.length!==12)return;
  const e=state.entry;
  let at=entryIds.findIndex(k=>e.marks[k]===undefined);
  if(at<0)at=12;
  const section=document.createElement('section');
  section.className='entry';
  const original=document.createElement('div');
  original.className='paperQuestions';
  const first=$('h2',article);
  while(first.nextSibling)original.append(first.nextSibling);
  original.prepend(first);article.append(original);
  article.before(section);
  section.append($('h1',article),$('p',article));
  section.insertAdjacentHTML('beforeend',`<div class="entryNav" aria-label="选择题号"></div>
    <div class="experiment" id="entryCard"></div>
    <div class="caption" id="entryStatus"></div>
    <div class="primaryRow">${link('Exercises/answers/diagnostic.md','查看整份解析','textlink')}${link('progress','查看学习记录','textlink')}</div>`);
  const bar=$('.entryNav',section),card=$('#entryCard',section);
  function status(){
    $('#entryStatus').textContent=storeOK?'按自己的理解核对，允许写在纸上。自评和输入内容只保存在当前浏览器，可在“我的记录”导出。':'浏览器未开放本地存储，离开前请导出学习记录。';
  }
  function numbers(){
    const label=(k,i)=>i===12?'建议':k+([' · 补练',' ✓'][e.marks[k]]||'');
    bar.innerHTML=[...entryIds,'结果'].map((k,i)=>`<button data-at="${i}" class="${e.marks[k]===0?'revisit':e.marks[k]===1?'passed':''}" aria-pressed="${at===i}">${label(k,i)}</button>`).join('');
    $$('[data-at]',bar).forEach(btn=>btn.onclick=()=>open(+btn.dataset.at));
  }
  function open(i,focus=true){
    at=i;numbers();status();
    if(at===12){
      card.innerHTML=`<h2 tabindex="-1">从哪里开始学？</h2>
        <label for="entryGoal">我最想做成的小项目</label>
        <textarea id="entryGoal" rows="2" placeholder="例如，让助手在我的课程笔记中找出支持答案的段落。">${esc(e.goal)}</textarea>
        <div id="entrySummary">${entryPanel()}</div>`;
      $('#entryGoal').oninput=event=>{e.goal=event.target.value;save();status()};
      const resume=$('a[href="#Exercises/diagnostic.md"]',card);
      if(resume)resume.onclick=ev=>{ev.preventDefault();open(entryIds.findIndex(k=>e.marks[k]===undefined))};
    }else{
      const id=entryIds[at],marked=e.marks[id]!==undefined;
      card.innerHTML=`<div class="labtop"><b>${at<6?'A 组 · 读代码与计算':'B 组 · 已有直觉'}</b><span>第 ${at+1} / 12 题</span></div>
        <h2 tabindex="-1" id="entryQ">${questions[at].innerHTML}</h2>
        <textarea rows="3" id="entryAnswer" aria-labelledby="entryQ" placeholder="先写下答案或理由。暂时不会也可以。">${esc(e.answers[id]||'')}</textarea>
        <details id="entryKey" ${marked?'open':''}><summary>展开本题解析，给自己打分</summary>
        <div class="entryKeyText">${answers[at].innerHTML}</div>
        <div class="primaryRow"><button class="outline" data-grade="1">独立答对</button><button class="outline" data-grade="0">需要补练</button></div></details>
        <div class="rowtitle"><button id="prevEntry" class="textlink" ${at===0?'disabled':''}>← 上一题</button>
        <span id="entryMark" aria-live="polite"></span><button id="nextEntry" class="primary">${at===11?'查看建议':'下一题'} →</button></div>`;
      function update(){
        const m=e.marks[id];
        $('#entryMark').textContent=['需要补练','独立答对'][m]||'尚未核对';
        $$('[data-grade]',card).forEach(b=>b.setAttribute('aria-pressed',+b.dataset.grade===m));
      }
      $('#entryAnswer').oninput=ev=>{
        e.answers[id]=ev.target.value;
        if(e.marks[id]!==undefined){delete e.marks[id];update();numbers()}
        save();status();
      };
      $$('[data-grade]',card).forEach(b=>b.onclick=()=>{
        e.marks[id]=+b.dataset.grade;save();update();numbers();status();
      });
      $('#prevEntry').onclick=()=>open(at-1);
      $('#nextEntry').onclick=()=>open(at+1);update();
    }
    if(focus){$('h2',card).focus({preventScroll:true});bar.scrollIntoView({block:'start'})}
  }
  open(at,false);
}
