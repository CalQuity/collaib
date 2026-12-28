'use strict';

const $ = id => document.getElementById(id);
const letters = 'ABCD';
const paths = {
  zoom: 'M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5',
  check: 'M5 12l4 4L19 6', close: 'M6 6l12 12M18 6L6 18',
  plus: 'M5 12h14M12 5v14', minus: 'M5 12h14',
  note: 'M21 14a3 3 0 0 1-3 3H9l-6 4V6a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3zM8 8h8m-8 4h5',
  arrow: 'M4 12h16m-7-7 7 7-7 7', reset:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
  back: 'M20 12H4m7-7-7 7 7 7', eye:'M2 12Q12 -3 22 12Q12 27 2 12M15 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
  screen:'M3 4h18v13H3zM8 21h8m-4 0v-4', code:'M8 6l-6 6 6 6m8-12 6 6-6 6'
};
function icon(name, size=16, cls='') {
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  const attrs={width:size,height:size,viewBox:'0 0 24 24',class:cls,'aria-hidden':true,
    fill:'none',stroke:'currentColor','stroke-width':name==='check'?2.5:1.7,
    'stroke-linecap':'round','stroke-linejoin':'round'};
  for (const [k,v] of Object.entries(attrs)) svg.setAttribute(k,v);
  const path=document.createElementNS(svg.namespaceURI,'path');
  path.setAttribute('d',paths[name]); svg.append(path);return svg;
}
function el(tag,cls,...children) {
  const n=document.createElement(tag);n.className=cls;
  n.append(...children.filter(c=>c!=null));return n;
}
function button(label,cls,fn,...children) {
  const b=el('button',cls,...(children.length?children:[label]));
  b.type='button'; b.setAttribute('aria-label',label); b.title=label;
  b.onclick=fn;return b;
}
function letter(i){
  const badge=el('span','letter',letters[i]||'–');badge.dataset.letter=i;return badge;
}
function pill(text,i){return el('span','chip',letter(i),text)}
let boards,tab=0,round=1,spec,answer,draft,savedKey,busy=false;
const modal=$('modal');
$('close').append(icon('close',19));
$('close').onclick=()=>modal.close();
$('reset').replaceChildren(icon('reset',15),'Clear picks');
$('history').onchange=e=>loadTab(tab,Number(e.target.value));
const focused=()=>boards[tab][round-1];
const newDraft=()=>({base:null,picks:spec.parts.map(()=>null),note:'',comments:{}});
function persist(){
  if(answer)return;
  try{localStorage.setItem(savedKey,JSON.stringify(draft))}catch{$('online').textContent='Draft in memory'}
}
function fromReply(reply){
  const d=newDraft();
  d.base=reply.base===null?null:spec.options.findIndex(o=>o.name===reply.base);
  for(const p of reply.selections)d.picks[spec.parts.indexOf(p.part)]=spec.options.findIndex(o=>o.name===p.option);
  for(const c of reply.comments)d.comments[spec.options.findIndex(o=>o.name===c.option)+'.'+(c.part===null?'all':spec.parts.indexOf(c.part))]=c.text;
  d.note=reply.note;return d;
}
function loadTab(index,n=boards[index].length){
  if(modal.open)modal.close();
  tab=index;round=n;spec=focused().spec;answer=focused().reply;
  savedKey='collaib:'+location.pathname+spec.id+':'+round;
  draft=answer?fromReply(answer):newDraft();
  if(!answer)try{draft=JSON.parse(localStorage.getItem(savedKey))||draft}catch{}
  $('title').textContent=spec.title;$('context').textContent=spec.context;
  document.title='collaib · '+spec.label;
  $('tabs').replaceChildren();
  if(boards.length>1)boards.forEach((rounds,i)=>{
    const name=rounds.at(-1).spec.label;
    const b=button(name,'',()=>loadTab(i),icon(i?'code':'screen'),name);
    b.setAttribute('aria-pressed',String(i===tab));$('tabs').append(b);
  });
  $('history').replaceChildren(...boards[tab].map((r,i)=>new Option('Round '+(i+1),i+1)));
  $('history').value=round;
  $('history').disabled=boards[tab].length===1;
  $('reset').hidden=!!answer;
  resizer.disconnect();
  $('cards').replaceChildren();$('cards').style.setProperty('--n',spec.options.length);
  $('cards').dataset.count=spec.options.length;
  spec.options.forEach(renderCard);
  $('overview').replaceChildren();
  spec.options.forEach((option,i)=>{
    const b=button('Inspect '+option.name,'mini',()=>inspect(i),
      option.preview?preview(i):null,el('span','mini-label',letter(i),option.name));
    $('overview').append(b);
  });
  inspect(0);
  paint();
}
function inspect(i){
  [...$('overview').children].forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
  [...$('cards').children].forEach((c,j)=>c.classList.toggle('inspect',i===j));
}

function previewHTML(index, picks){
  const o=spec.options[index];
  return !o.slots?o.preview:o.preview.replace(/\{\{(\d+)\}\}/g,(_,p)=>spec.options[picks?.[p]??index].slots[p]);
}
// Each option is an opaque, scriptless static document. Its links cannot receive input.
const resizer=new ResizeObserver(entries=>entries.forEach(({target,contentRect})=>{
  const iframe=target.querySelector('iframe');
  if(iframe)iframe.style.transform='scale('+contentRect.width/Number(iframe.width)+')';
}));
function preview(index, picks, small=false){
  const width=spec.width||900,height=spec.height||630;
  const name='Enlarge '+spec.options[index].name;
  const box=small?button(name,'art',()=>zoom(index)):el('div','art');
  box.style.aspectRatio=width+'/'+height;
  const frame=document.createElement('iframe');
  frame.setAttribute('sandbox','');frame.setAttribute('inert','');frame.tabIndex=-1;
  frame.width=width;frame.height=height;frame.title=spec.options[index].name+' preview';
  frame.srcdoc='<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src data:; base-uri \'none\'; form-action \'none\'"><style>*{box-sizing:border-box}body{margin:0;overflow:hidden;font-family:system-ui}</style>'+previewHTML(index,picks);
  box.append(frame);
  if(small)box.append(el('span','zoom',icon('zoom')));
  resizer.observe(box);return box;
}
function commentButton(i,p){
  const key=i+'.'+p;
  const target=spec.options[i].name+(p==='all'?'':' · '+spec.parts[p]);
  const b=button('Comment on '+target,'icon',()=>editComment(key,target),icon('note',16));
  b.dataset.comment=key;return b;
}
function use(i){
  draft.picks.fill(i);draft.base=i;persist();paint();
}
function pick(i,p){
  draft.picks[p]=draft.picks[p]===i?null:i;
  if(draft.base===null||!draft.picks.includes(draft.base))draft.base=draft.picks.find(t=>t!==null)??null;
  persist();paint();
}
$('reset').onclick=()=>{draft.picks.fill(null);draft.base=null;persist();paint()};
function renderCard(o,i){
  const all=button('Use all of '+o.name,'use',()=>use(i),'Use all');
  const header=el('div','card-head',letter(i),el('h3','',o.name),all,commentButton(i,'all'));
  const pros=el('div','pros',el('p','',icon('plus',16,'gain'),o.benefit),
      el('p','',icon('minus',16,'cost'),o.cost));
  const parts=el('div','parts');
  spec.parts.forEach((k,p)=>{
    const choice=button(k+' from '+o.name,'pick',()=>pick(i,p),
      el('span','mark',icon('check',13)),el('span','',el('small','',k),o.values[p]));
    parts.append(el('div','part',choice,commentButton(i,p)));
  });
  const card=el('article','card',header,o.preview?preview(i,null,true):null,pros,parts);
  card.setAttribute('aria-label',o.name);$('cards').append(card);
}
function paint(){
  const count=draft.picks.filter(i=>i!==null).length;
  const selected=new Set(draft.picks.filter(i=>i!==null));
  $('reset').disabled=!count;
  document.querySelectorAll('.card').forEach((card,i)=>{
    const all=draft.picks.every(v=>v===i);
    const b=card.querySelector('.use');
    card.classList.toggle('base',all);
    b.setAttribute('aria-pressed',all);b.disabled=!!answer;
    b.replaceChildren(...(all?[icon('check',14),'Picked']:[answer?'—':'Use all']));
    card.querySelectorAll('.part').forEach((part,p)=>{
      const on=draft.picks[p]===i;
      part.setAttribute('aria-pressed',on);
      part.querySelector('button').setAttribute('aria-pressed',on);
      part.querySelector('button').disabled=!!answer;
    });
    card.querySelectorAll('[data-comment]').forEach(b=>{
      const has=!!draft.comments[b.dataset.comment];
      b.classList.toggle('marked',has);b.disabled=!!answer&&!has;
    });
  });
  const summary=el('div','selection',el('b','',answer?'Saved for Codex':'Your mix'));
  if(count)draft.picks.forEach((i,p)=>summary.append(pill(spec.parts[p],i)));
  else summary.append(el('span','empty',answer?'Feedback only':'Pick a direction or individual parts.'));
  const controls=el('div','controls');
  const notes=Object.keys(draft.comments).length+Number(!!draft.note.trim());
  if(answer){
    $('hint').textContent=answer.action==='choose'?'Direction confirmed. This round is read-only.':'Another round requested. It will appear here when Codex publishes it.';
    if(round<boards[tab].length)controls.append(button('Latest round','btn',()=>loadTab(tab)));
    controls.append(button('View response','btn primary',review));
  }else{
    controls.append(button('Add a note','quiet',()=>editComment(null,'Overall feedback'),icon('note'),notes?notes+' note'+(notes===1?'':'s'):'Add note'));
    const submit=button('Review choices','btn primary',review,'Review choices',icon('arrow',17));
    submit.disabled=!count&&!notes;
    controls.append(submit);
    $('hint').textContent=selected.size>1&&spec.options[0].slots?
      'The combined preview uses the frame from '+letters[draft.base]+'. Review your mix before confirming.':
      '';
  }
  $('tray').replaceChildren(summary,controls);
}
function show(title,wide=false){
  $('modalTitle').textContent=title;$('body').replaceChildren();$('actions').replaceChildren();
  modal.classList.toggle('big',wide);
  if(!modal.open)modal.showModal();
  $('body').scrollTop=0;
}
function zoom(i){
  const o=spec.options[i];show(o.name,true);
  $('body').append(preview(i));
  $('actions').append(button('Close preview','btn',()=>modal.close()));
  if(!answer)$('actions').append(button('Use all of '+o.name,'btn primary',()=>{use(i);modal.close()},'Use all of '+letters[i]));
}
function editComment(key,target){
  show(target);
  const field=el('textarea','');field.maxLength=key?2000:4000;
  field.value=key?draft.comments[key]||'':draft.note;field.readOnly=!!answer;
  field.placeholder='What should stay? What would you change?';
  $('body').append(el('label','inputLabel',key?'Comment':'Note for Codex',field));
  const save=()=>{
    if(!key)draft.note=field.value;
    else if(field.value.trim())draft.comments[key]=field.value.trim();
    else delete draft.comments[key];
    persist();paint();modal.close();
  };
  if(!answer){
    if(field.value)$('actions').append(button('Remove note','quiet',()=>{field.value='';save()}));
    $('actions').append(button('Save note','btn primary',save));
    field.onkeydown=e=>{if((e.metaKey||e.ctrlKey)&&e.key==='Enter')save()};
  }
  field.focus();
}
function review(){
  const complete=draft.picks.every(i=>i!==null);
  const mixed=new Set(draft.picks).size>1;
  const canSee=complete&&spec.options[0].preview&&(!mixed||spec.options[0].slots);
  show(answer?'Saved for Codex':'Review your mix',!!canSee);
  const body=$('body');
  if(canSee){
    const art=preview(draft.base,draft.picks);
    art.style.maxWidth='min(100%, '+(spec.width||900)/(spec.height||630)*42+'vh)';
    body.append(art);
  }
  if(answer)body.append(el('p','sub',answer.action==='iterate'?'Another round requested.':'This direction is confirmed.',
    ' If the Codex turn has ended, say “Read my collaib choices” in the same chat.'));
  else body.append(el('p','sub',complete?
    (mixed&&!canSee?'This is a proposed combination. Codex will check compatibility before implementing.':'Confirm to use these choices, or ask Codex for another round.'):
    'Select every part to confirm a direction, or leave parts open for another round.'));
  draft.picks.forEach((i,p)=>body.append(el('div','summary',letter(i),
    el('div','',el('b','',spec.parts[p]),el('p','',i===null?'Open for exploration':spec.options[i].values[p])))));
  Object.entries(draft.comments).forEach(([k,t])=>{
    const [i,p]=k.split('.');
    body.append(el('p','comment-text',el('b','',spec.options[i].name+(p==='all'?'':' · '+spec.parts[p])),t));
  });
  if(!answer){
    const field=el('textarea','');field.value=draft.note;field.maxLength=4000;field.rows=2;
    field.placeholder='Optional instructions or changes for the next round';
    field.oninput=()=>{draft.note=field.value;persist();paint()};
    body.append(el('label','inputLabel','Note for Codex',field));
    const confirm=button('Confirm direction','btn primary',()=>send('choose'));
    confirm.disabled=!complete;
    $('actions').append(button('Another round','btn',()=>send('iterate')),confirm);
  }else{
    if(draft.note)body.append(el('p','comment-text',el('b','','Overall feedback'),draft.note));
    $('actions').append(button('Done','btn primary',()=>modal.close()));
  }
}
async function send(action){
  if(busy||answer)return;
  busy=true;
  const btns=[...$('actions').querySelectorAll('button')];
  btns.forEach(b=>b.disabled=true);
  $('close').disabled=true;
  try{
    const r=await fetch('feedback',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({...draft,id:spec.id,round,action})});
    const result=await r.json();
    if(!r.ok)throw new Error(result);
    answer=focused().reply=result;
    try{localStorage.removeItem(savedKey)}catch{}
    paint();review();
  }catch(err){
    $('body').querySelector('.warn')?.remove();
    $('body').append(el('p','warn','Could not save. '+err.message));
    btns[0].disabled=false;btns[1].disabled=draft.picks.includes(null);
  }finally{busy=false;$('close').disabled=false}
}
modal.oncancel=e=>{if(busy)e.preventDefault()};
async function refresh(){
  try {
    const response=await fetch(boards?'changes':'boards');
    if(!response.ok)throw new Error();
    const data=await response.json();
    if(!boards){boards=data;loadTab(0)}
    else if(JSON.stringify(data)!==JSON.stringify(boards.map(rs=>rs.map(r=>!!r.reply)))&&!busy){
      const wasLatest=round===boards[tab].length;
      const old=boards[tab].length;
      const update=data[tab].length!==old||data[tab][round-1]!==!!answer;
      const next=await (await fetch('boards')).json();
      if(!busy){
        boards=next;
        if(update&&wasLatest)loadTab(tab);
      }
    }
    $('online').classList.remove('off');$('online').textContent='Local session';
  }catch{
    $('online').classList.add('off');$('online').textContent='Reconnecting';
    if(!boards)$('title').textContent='Waiting for the local server…';
  }finally{setTimeout(refresh,document.hidden?4500:1500)}
}
refresh();

