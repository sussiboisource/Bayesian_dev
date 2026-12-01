// use_figma call: interactive components — fields that "type" a sample value, a fake file upload, two working dropdowns.
// made by Akshay Agrawal, intern at DRL
const FR={family:'Open Sans',style:'Regular'},FB={family:'Open Sans',style:'Bold'};
await Promise.all([figma.loadFontAsync(FR),figma.loadFontAsync(FB)]);
const rgb=(h)=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const solid=(h,o=1)=>({type:'SOLID',color:rgb(h),opacity:o});
const errs=[];let sets=0,swapped=0;
const [F1,F2,F4,F5]=await Promise.all(['1:3','1:4','1:6','1:7'].map(id=>figma.getNodeByIdAsync(id)));
const rel=(n,F)=>({x:n.absoluteBoundingBox.x-F.absoluteBoundingBox.x,y:n.absoluteBoundingBox.y-F.absoluteBoundingBox.y});
const hasText=(n,s)=>!!n.findOne(t=>t.type==='TEXT'&&t.characters===s);
const frames=(F,name)=>F.findAll(n=>n.type==='FRAME'&&n.name===name);
const to=(id,anim)=>({type:'NODE',destinationId:id,navigation:'CHANGE_TO',transition:anim?{type:'SMART_ANIMATE',easing:{type:'EASE_OUT'},duration:0.18}:null});
const onClick=(a)=>[{trigger:{type:'ON_CLICK'},actions:[a]}];
const after=(s,a)=>[{trigger:{type:'AFTER_TIMEOUT',timeout:s},actions:[a]}];
const sec=figma.createSection();sec.name='Interactive components (typing, upload, dropdowns)';sec.x=0;sec.y=5200;let cx=100;
function makeSet(orig,specs,name){const comps=specs.map(sp=>{const c=figma.createComponentFromNode(orig.clone());c.name=sp.name;sp.edit(c);return c});
  const set=figma.combineAsVariants(comps,sec);set.name=name;let x=24,h=0;
  for(const c of set.children){c.x=x;c.y=24;x+=c.width+24;h=Math.max(h,c.height)}
  set.resizeWithoutConstraints(x,h+48);set.x=cx;set.y=100;cx+=set.width+120;sets++;return set}
function swapIn(orig,set,onTop){const inst=set.children[0].createInstance();const p=orig.parent;
  if(onTop)p.appendChild(inst);else p.insertChild(p.children.indexOf(orig),inst);inst.x=orig.x;inst.y=orig.y;orig.remove();swapped++;return inst}
function newText(parent,s,x,y,size,color,bold,L){const t=figma.createText();t.fontName=bold?FB:FR;t.characters=s;t.fontSize=size;t.fills=[solid(color)];
  if(L)t.lineHeight={unit:'PIXELS',value:L};parent.appendChild(t);t.x=x;t.y=y;return t}
const RING=[{type:'DROP_SHADOW',color:{...rgb('#bfbef5'),a:1},offset:{x:0,y:0},radius:0,spread:4,visible:true,blendMode:'NORMAL'}];

// ---- typing fields: Empty -> Focus -> one variant per keystroke -> Done
function typing(orig,steps,label){
  const base=orig.findOne(t=>t.type==='TEXT');const tx=base?base.x:13,ty=base?base.y:(orig.height-19.5)/2;
  const textOf=(c)=>{let t=c.findOne(n=>n.type==='TEXT');if(!t)t=newText(c,' ',tx,ty,13,'#212529',false,19.5);return t};
  const caret=(c,t,filled)=>{const r=figma.createRectangle();r.name='caret';r.resize(1,16);r.fills=[solid('#212529')];c.appendChild(r);
    r.x=filled?t.x+t.width+1:t.x;r.y=t.y+(t.height-16)/2};
  const focus=(c)=>{c.strokes=[solid('#bfbef5')];c.effects=RING;c.clipsContent=false};
  const specs=[{name:'State=0 Empty',edit:c=>{}},{name:'State=1 Focus',edit:c=>{focus(c);caret(c,textOf(c),false)}}];
  steps.forEach((s,k)=>specs.push({name:'State='+(k+2)+' Typing',edit:c=>{focus(c);const t=textOf(c);t.characters=s;t.fills=[solid('#212529')];caret(c,t,true)}}));
  specs.push({name:'State='+(steps.length+2)+' Done',edit:c=>{const t=textOf(c);t.characters=steps[steps.length-1];t.fills=[solid('#212529')]}});
  const set=makeSet(orig,specs,label);const v=set.children;
  return (async()=>{await v[0].setReactionsAsync(onClick(to(v[1].id)));await v[1].setReactionsAsync(after(0.4,to(v[2].id)));
    for(let k=2;k<v.length-1;k++)await v[k].setReactionsAsync(after(k===v.length-2?1.0:0.12,to(v[k+1].id)));
    await v[v.length-1].setReactionsAsync(onClick(to(v[1].id)));swapIn(orig,set,false)})()}
try{const s=frames(F1,'input.form-control').find(n=>hasText(n,'Enter Strength'));if(!s)throw Error('Strength input not found');
  await typing(s,['5','50','50 ','50 m','50 mg'],'Field · Strength (types 50 mg)')}catch(e){errs.push('strength: '+String(e).slice(0,150))}
try{const u=frames(F2,'input.form-control').find(n=>{const p=rel(n,F2);return Math.abs(p.x-1389.3)<2&&Math.abs(p.y-763.4)<2});if(!u)throw Error('Run time Upper not found');
  await typing(u,['2','20'],'Field · Run time upper (types 20)')}catch(e){errs.push('runtime: '+String(e).slice(0,150))}

// ---- fake upload: click Choose File -> uploading -> done
try{const f=frames(F5,'input.form-control').find(n=>hasText(n,'Choose File'));if(!f)throw Error('file input not found');
  const nameT=c=>c.findOne(t=>t.type==='TEXT'&&t.characters==='No file chosen');
  const set=makeSet(f,[{name:'State=Empty',edit:c=>{}},
    {name:'State=Uploading',edit:c=>{const t=nameT(c);t.characters='Uploading results_round0.xlsx…';t.fills=[solid('#6c757d')];
      const tr=figma.createRectangle();tr.name='progress';c.appendChild(tr);tr.resize(c.width-2,3);tr.x=1;tr.y=c.height-4;tr.fills=[solid('#4c48f7')];}},
    {name:'State=Done',edit:c=>{const t=nameT(c);t.characters='results_round0.xlsx';t.fills=[solid('#212529')];
      const ok=newText(c,'· uploaded',t.x+t.width+6,t.y,13,'#30ab30',true);ok.lineHeight=t.lineHeight}}],'Field · Results upload');
  const v=set.children;await v[0].setReactionsAsync(onClick(to(v[1].id)));await v[1].setReactionsAsync(after(0.9,to(v[2].id)));
  swapIn(f,set,false)}catch(e){errs.push('upload: '+String(e).slice(0,150))}

// ---- dropdowns: closed variants open a list; picking an option closes it with that value
function boxify(c){const b=figma.createFrame();b.name='box';c.appendChild(b);b.resize(c.width,c.height);b.x=0;b.y=0;
  b.fills=c.fills;b.strokes=c.strokes;b.strokeAlign=c.strokeAlign;b.strokeTopWeight=c.strokeTopWeight;b.strokeRightWeight=c.strokeRightWeight;
  b.strokeBottomWeight=c.strokeBottomWeight;b.strokeLeftWeight=c.strokeLeftWeight;b.topLeftRadius=c.topLeftRadius;b.topRightRadius=c.topRightRadius;
  b.bottomLeftRadius=c.bottomLeftRadius;b.bottomRightRadius=c.bottomRightRadius;b.clipsContent=true;
  for(const ch of [...c.children])if(ch!==b)b.appendChild(ch);c.fills=[];c.strokes=[];c.clipsContent=false;return b}
function openList(c,opts,sel){const bh=c.height,w=c.width;const p=figma.createFrame();p.name='options';c.appendChild(p);p.x=0;p.y=bh+4;
  p.fills=[solid('#ffffff')];p.strokes=[solid('#dee2e6')];p.strokeWeight=1;p.cornerRadius=6;p.clipsContent=false;
  p.effects=[{type:'DROP_SHADOW',color:{r:0,g:0,b:0,a:0.12},offset:{x:0,y:6},radius:18,spread:0,visible:true,blendMode:'NORMAL'}];
  let y=4;const rows=[];for(const [k,o] of opts.entries()){const h=o.note?52:34;const r=figma.createFrame();r.name='option: '+o.v;p.appendChild(r);
    r.resize(w-8,h);r.x=4;r.y=y;r.cornerRadius=4;r.fills=k===sel?[solid('#ece9ff')]:[];
    newText(r,o.v,12,o.note?6:6,14.4,o.disabled?'#adb5bd':(k===sel?'#4c48f7':'#212529'),k===sel);
    if(o.tag){const tg=newText(r,o.tag,0,9,11,'#30ab30',true);tg.x=r.width-tg.width-12}
    if(o.note)newText(r,o.note,12,30,11,'#6c757d',false);rows.push(r);y+=h+2}
  p.resize(w,y+2);c.resize(w,bh+4+p.height);return rows}
async function dropdown(orig,values,opts,label,openVal){
  const vT=c=>c.findOne(t=>t.type==='TEXT');
  const specs=values.map(v=>({name:'State=Closed, Value='+v,edit:c=>{const b=boxify(c);vT(b).characters=v}}));
  specs.push({name:'State=Open, Value='+openVal,edit:c=>{const b=boxify(c);vT(b).characters=openVal;openList(c,opts,values.indexOf(openVal))}});
  const set=makeSet(orig,specs,label);const v=set.children,open=v[v.length-1];
  for(let k=0;k<values.length;k++)await v[k].findOne(n=>n.name==='box').setReactionsAsync(onClick(to(open.id,true)));
  const back=v[Math.max(0,values.indexOf(openVal))];await open.findOne(n=>n.name==='box').setReactionsAsync(onClick(to(back.id,true)));
  for(const r of open.findAll(n=>n.name.startsWith('option: '))){const k=values.indexOf(r.name.slice(8));if(k>=0)await r.setReactionsAsync(onClick(to(v[k].id,true)))}
  swapIn(orig,set,true)}
try{const m=frames(F1,'div.pe-4').find(n=>hasText(n,'India'));if(!m)throw Error('Market dropdown not found');
  const vals=['India','United States','Europe','Japan'];
  await dropdown(m,vals,vals.map(v=>({v})),'Dropdown · Market','India')}catch(e){errs.push('market: '+String(e).slice(0,150))}
try{const d=frames(F4,'div.pe-4').find(n=>hasText(n,'Fast Flexible Filling'));if(!d)throw Error('Starting Design dropdown not found');
  await dropdown(d,['Fast Flexible Filling'],[{v:'Fast Flexible Filling',tag:'recommended'},
    {v:'Latin hypercube',disabled:true,note:'Not available: Column is categorical and 2 combinations are blocked'}],'Dropdown · Starting Design','Fast Flexible Filling')}
catch(e){errs.push('design: '+String(e).slice(0,150))}
sec.resizeWithoutConstraints(Math.max(cx,400),700);
return{componentSection:sec.id,sets,swapped,errs:[...new Set(errs)].slice(0,5)};
