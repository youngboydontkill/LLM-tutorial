// One small conditional model is shared by the home page and the worksheet.
function tokenLab(extended=false){
  return `<div id="token" class="experiment token">
    <div class="labtop"><b>预测下一个词</b><span>七条虚构记录</span></div>
    ${extended?`<label class="dayChoice">改变前缀<select id="chooseDay">${['周日','周一','周二','周三','周四','周五','周六','假日'].map(d=>'<option>'+d+'</option>').join('')}</select></label>`:''}
    <div class="tokens"><span id="day">周日</span><span>图书馆</span><span class="unknown">?</span></div>
    <div class="seg" aria-label="可见的词数"><button id="one" aria-pressed="true">只看最后一个词</button><button id="two" aria-pressed="false">看两个词</button></div>
    <div class="bars" id="bars"></div>
    <label class="slider">温度 T <input id="temp" type="range" min="0" max="2" step="0.1" value="1"><output id="temperature">1.0</output></label>
    <div class="draw"><button id="draw" class="outline">抽取一次</button><span id="sample" aria-live="polite"></span></div>
    <div class="hint" id="tokenHint" aria-live="polite"></div>
    ${extended?`<div class="trialPanel"><b>复现实验 · 固定种子 7</b>
      <p>先猜“闭馆”会出现多少次。两项实验都从同一组 Python 随机数的起点算起。</p>
      <div class="primaryRow"><button class="outline" id="traceOne">逐步续写一句</button><button class="outline" id="trialMany">重抽首词 10,000 次</button></div>
      <div id="trialTrace" aria-live="polite"></div><div id="trialResult" aria-live="polite"></div>
      <div class="primaryRow"><button class="textlink" id="recordRun" hidden>追加到首讲笔记</button><span class="caption" id="runMessage" aria-live="polite"></span></div></div>`:link('demo0','试试逐步续写与一万次抽样 →','textlink')}</div>`;
}
function initToken(){
  if(!$('#token'))return;
  let ctx=1,day='周日',probs=[],seen=0,reference;
  const labels=['开门','闭馆','待定'],days=$('#chooseDay');
  const pct=p=>(p*100).toFixed(2)+'%';
  const prefix=()=>[day,'图书馆'];
  function next(sequence){
    const key=sequence.slice(-ctx),counts=new Map(),temperature=+$('#temp').value;
    for(const line of trial.rows){
      for(let i=ctx;i<=line.length;i++){
        if(!key.every((v,j)=>v===line[i-ctx+j]))continue;
        const word=line[i]??'<EOS>';
        counts.set(word,(counts.get(word)||0)+1);
      }
    }
    if(!counts.size)return [];
    const best=Math.max(...counts.values());
    let first=true;
    const weights=[...counts].map(([word,n])=>{
      const maximum=first&&n===best;
      if(maximum)first=false;
      return [word,temperature===0?Number(maximum):Math.exp((Math.log(n)-Math.log(best))/temperature)];
    });
    const sum=weights.reduce((s,p)=>s+p[1],0);
    return weights.map(([word,w])=>[word,w/sum]);
  }
  function pick(scores,u){
    let edge=0,last='';
    for(const [word,p] of scores){
      if(p>0)last=word;
      edge+=p;
      if(u<edge)return word;
    }
    return last;
  }
  let evidence={};
  function showRecord(){
    $('#recordRun').hidden=false;
    $('#runMessage').textContent='';
  }
  function trace(){
    const words=prefix(),lines=[];
    let joint=1;
    for(let step=0;step<12;step++){
      const scores=next(words),u=trial.draws[step];
      const word=pick(scores,u);
      if(!word)break;
      const prob=new Map(scores).get(word);
      joint*=prob;
      lines.push(`<li>看到「<b>${esc(words.slice(-ctx).join(' '))}</b>」<br>随机数 ${u.toFixed(4)} → ${esc(word)}　·　${pct(prob)}</li>`);
      if(word==='<EOS>')break;
      words.push(word);
    }
    const result=words.join(' ');
    let note='';
    if(!reference)note='没有完整的同日记录可供核对。';
    else if(result===reference.join(' '))note='这一次与整条记录相符。';
    else if(reference[2]===words[2])note='状态正确，后面的时间却错了。回看预测时间那一步，窗口里还剩星期吗？';
    else note='第一个新词就和该日记录不同。回看此时的可见窗口。';
    evidence.trace=`生成「${result}」，这条续写的概率为 ${pct(joint)}。${reference?'对照「'+reference.join(' ')+'」。':'无同日对照。'}`;
    $('#trialTrace').innerHTML=`<ol>${lines.join('')}</ol><p><b>${esc(evidence.trace)}</b></p><p>${esc(note)}</p>`;
    showRecord();
  }
  function many(){
    const observed=new Map(labels.map(k=>[k,0])),dist=new Map(probs);
    for(const u of trial.draws){
      const w=pick(probs,u);observed.set(w,observed.get(w)+1);
    }
    const n=trial.draws.length;
    const diff=(k)=>100*(observed.get(k)/n-(dist.get(k)||0));
    const sign=x=>(x>0?'+':'')+x.toFixed(3);
    evidence.many=`独立重抽首词 ${n} 次，闭馆 ${observed.get('闭馆')} 次。理论 ${pct(dist.get('闭馆')||0)}，实测 ${pct(observed.get('闭馆')/n)}，相差 ${sign(diff('闭馆'))} 个百分点。`;
    $('#trialResult').innerHTML=`<div class="trialTable"><b>首词</b><b>理论</b><b>次数</b><b>实测</b>${labels.map(k=>`<span>${k}</span><span>${pct(dist.get(k)||0)}</span><span>${observed.get(k)}</span><span>${pct(observed.get(k)/n)}</span>`).join('')}</div>
      <p>闭馆的实测值减去理论值，得到 ${sign(diff('闭馆'))} 个百分点。每次都从同一个前缀开始，统计范围仅限第一个新词。</p>`;
    showRecord();
  }
  function update(){
    const t=+$('#temp').value;
    if(days)day=days.value;
    reference=trial.rows.find(row=>row[0]===day);
    probs=next(prefix());
    const dist=new Map(probs);
    $('#one').setAttribute('aria-pressed',ctx===1);$('#two').setAttribute('aria-pressed',ctx===2);
    $('#day').textContent=day;$('#day').classList.toggle('dim',ctx===1);
    $('#temperature').textContent=t===0?'贪心':t.toFixed(1);
    $('#bars').innerHTML=probs.length?labels.map(w=>`<div class="bar"><span>${w}</span><div><i style="width:${100*(dist.get(w)||0)}%"></i></div><b>${pct(dist.get(w)||0)}</b></div>`).join(''):'<p>没有见过窗口“'+esc(day)+' 图书馆”。</p>';
    let hint=ctx===1?'七次后继里有 4 次开门、2 次闭馆、1 次待定。':'看到“'+day+'”后，只剩 1 条匹配记录。看看概率还会随温度变化吗？';
    if(ctx===1)hint+=reference?'记录里'+day+reference[2]+'，试试让模型读到“'+day+'”。':'没有周五记录。还有概率，是因为查表时没有使用星期。';
    if(!probs.length)hint='七条记录都没提周五。这里无法计算分布，也不能据此断言闭馆。试试缩小窗口。';
    $('#tokenHint').textContent=hint;
    seen=0;$('#sample').textContent='';$('#draw').disabled=!probs.length;
    if(days){
      let matches=0;
      $('#corpusRows').innerHTML=trial.rows.map(([d,place,word,...rest])=>{
        const hit=ctx===1||d===day;
        if(hit)matches++;
        return `<div class="${hit?'activeRow':''}"><span class="${ctx===1?'dim':''}">${esc(d)}</span><span>${esc(place)}</span><b>${esc(word)}</b><span>${esc(rest.join(' '))}</span></div>`;
      }).join('');
      $('#matchCount').textContent='匹配 '+matches+' 条记录。'+(ctx===1?'星期被遮住，七条都参与计数。':'只有相同的两个词才参与计数。');
      evidence={};$('#trialTrace').replaceChildren();$('#trialResult').replaceChildren();
      $('#recordRun').hidden=true;$('#runMessage').textContent='';
      $('#traceOne').disabled=$('#trialMany').disabled=!probs.length;
    }
  }
  $('#one').onclick=()=>{ctx=1;update()};$('#two').onclick=()=>{ctx=2;update()};$('#temp').oninput=update;
  $('#draw').onclick=()=>{
    const word=pick(probs,Math.random());
    const match=!reference?'，无同日记录':word===reference[2]?'，符合记录':'，与记录不符';
    $('#sample').textContent=`第 ${++seen} 次 · ${word}${match}`;
  };
  if(days){
    days.onchange=update;$('#traceOne').onclick=trace;$('#trialMany').onclick=many;
    $('#recordRun').onclick=()=>{
      const text=`${today()}　前缀「${prefix().join(' ')}」，窗口 ${ctx}，T=${$('#temp').value}，种子 7。${Object.values(evidence).join(' ')}`;
      const previous=state.notes[1]||'';
      if(!previous.split('\n').includes(text)){
        state.notes[1]=[previous,text].filter(Boolean).join('\n');save();
      }
      $('#runMessage').textContent=storeOK?'本组结果已在首讲笔记中。':'请在关闭前导出记录。';
    };
  }
  update();
}
