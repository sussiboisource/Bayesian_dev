// --- tail of batch3_B.js: create the 4b frame, build it, add its toast + dialog, wire everything
const STEPS=['Product Details','Inputs & Outputs','Safe Limits','Starting Design','Results','Model & Next Runs','Narrow & Finish'];
const FIDS=['1:3','1:4','1:5','1:6','1:7','1:8','1:9'];
const rgb=(h)=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const solid=(h,o=1)=>({type:'SOLID',color:rgb(h),opacity:o});
const ease={type:'EASE_IN_AND_OUT'};
const T={fade:{type:'DISSOLVE',easing:{type:'EASE_OUT'},duration:0.2},left:{type:'PUSH',direction:'LEFT',matchLayers:false,easing:ease,duration:0.35},
  right:{type:'PUSH',direction:'RIGHT',matchLayers:false,easing:ease,duration:0.35},smart:{type:'SMART_ANIMATE',easing:ease,duration:0.35}};
const go=(id,tr)=>({type:'NODE',destinationId:id,navigation:'NAVIGATE',transition:tr,preserveScrollPosition:false});
const ovl=(id)=>({type:'NODE',destinationId:id,navigation:'OVERLAY',transition:T.fade});
const click=(...a)=>[{trigger:{type:'ON_CLICK'},actions:a}];
const errs=[];let wired=0;
const sec=await figma.getNodeByIdAsync('1:2');
const F=figma.createFrame();sec.appendChild(F);F.name='4b · Starting Design (earlier results)';F.resize(1920,1330);
F.fills=[{type:'SOLID',color:{r:0.98,g:0.961,b:0.961}}];F.clipsContent=true;F.x=100+3*2120;F.y=100+1620;
const made=[];build(D,F,0,0,made);
const topbar=(await figma.getNodeByIdAsync('1:10')).createInstance();F.appendChild(topbar);topbar.x=0;topbar.y=0;
// overlays in the existing overlay section, after the last one
function text(parent,s,x,y,size,bold,color,w){const t=figma.createText();t.fontName=bold?FB:FR;t.characters=s;t.fontSize=size;
  t.fills=[solid(color)];parent.appendChild(t);if(w){t.resize(w,t.height);t.textAutoResize='HEIGHT'}t.x=x;t.y=y;return t}
function box(parent,x,y,w,h,fill,r){const f=figma.createFrame();parent.appendChild(f);f.resize(w,h);f.x=x;f.y=y;f.fills=fill?[fill]:[];f.cornerRadius=r||0;f.clipsContent=false;return f}
const BTN_GRAD={type:'GRADIENT_LINEAR',gradientTransform:[[0.81,0.19,0],[-0.19,0.81,0.19]],gradientStops:[{position:0,color:{...rgb('#6900ef'),a:0.75}},{position:1,color:{...rgb('#4c48f7'),a:0.75}}]};
function pill(parent,x,y,label,primary){const b=box(parent,x,y,150,35,primary?BTN_GRAD:solid('#ffffff'),17.5);
  b.strokes=[primary?solid('#ffffff',0.3):solid('#4c48f7')];b.strokeWeight=1;
  if(primary)b.effects=[{type:'DROP_SHADOW',color:{...rgb('#4c48f7'),a:0.25},offset:{x:0,y:4},radius:16,spread:0,visible:true,blendMode:'NORMAL'}];
  const t=text(b,label,0,0,13.6,false,primary?'#ffffff':'#4c48f7');t.x=(150-t.width)/2;t.y=(35-t.height)/2;b.name='btn:'+label;return b}
const cardShadow=[{type:'DROP_SHADOW',color:{r:0,g:0,b:0,a:0.18},offset:{x:0,y:8},radius:28,spread:0,visible:true,blendMode:'NORMAL'}];
const ovs=await figma.getNodeByIdAsync('13:170');let ox=Math.max(...ovs.children.map(n=>n.x+n.width))+120;
const place=f=>{ovs.appendChild(f);f.x=ox;f.y=100;ox+=f.width+120};
const tf=figma.createFrame();tf.name='toast: dl_topup';tf.resize(1920,1080);tf.fills=[];tf.clipsContent=true;
{const c=box(tf,730,88,460,64,solid('#ffffff'),12);c.effects=cardShadow;c.name='toast card';const dot=box(c,16,18,28,28,solid('#30ab30',0.15),14);
  const ck=figma.createNodeFromSvg('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="#30ab30" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>');dot.appendChild(ck);ck.x=6;ck.y=6;
  text(c,'Downloaded top_up_runs.xlsx',56,12,13.6,true,'#212529');text(c,'2 usable earlier runs + 3 top-up runs',56,33,12,false,'#6c757d')}
place(tf);
const df=figma.createFrame();df.name='dialog: empower_topup';df.resize(1920,1080);df.fills=[solid('#000000',0.35)];df.clipsContent=true;
const dc=box(df,690,390,540,1,solid('#ffffff'),16);dc.effects=cardShadow;dc.name='dialog card';
text(dc,'Send 3 top-up runs to Empower?',28,24,19.2,true,'#212529');
const db=text(dc,'The 2 usable earlier runs are already in the model; only the 3 top-up runs in the gaps need to be run. This prototype then continues with the new-experiment example.',28,64,13,false,'#495057',484);
const by=64+db.height+28;dc.resize(540,by+35+28);dc.y=(1080-dc.height)/2;
const dClose=pill(dc,540-28-150-16-150,by,'Close',false),dGo=pill(dc,540-28-150,by,'Send & continue',true);place(df);
ovs.resizeWithoutConstraints(ox,ovs.height);
try{await tf.setReactionsAsync([{trigger:{type:'AFTER_TIMEOUT',timeout:1.8},actions:[{type:'CLOSE'}]}]);await dClose.setReactionsAsync(click({type:'CLOSE'}));
  await dGo.setReactionsAsync(click(go(FIDS[4],T.left)));wired+=3}catch(e){errs.push('overlays: '+String(e).slice(0,140))}
// buttons on 4b
for(const n of F.findAll(n=>n.type==='FRAME'&&n.name.startsWith('btn:'))){const lab=n.name.slice(4);let r=null;
  if(lab==='Back')r=click(go(FIDS[2],T.right));else if(lab==='Download Excel')r=click(ovl(tf.id));else if(lab==='Send to Empower')r=click(ovl(df.id));
  if(r){try{await n.setReactionsAsync(r);wired++}catch(e){errs.push(lab+': '+String(e).slice(0,140))}}}
// sidebar: same steps-unlock rule as screen 4
const side=F.findOne(n=>n.name==='div.col-lg-2');
if(side){const p=side.findOne(n=>n.type==='FRAME'&&n.name.startsWith('btn:'));if(p)p.name='nav-active';
  for(const t of side.findAll(n=>n.type==='TEXT')){const k=STEPS.indexOf(t.characters);if(k<0||k===3)continue;
    try{if(k<3){await t.setReactionsAsync(click(go(FIDS[k],T.smart)));wired++}else{t.opacity=0.5}}catch(e){errs.push('side: '+String(e).slice(0,140))}}}
// the Start from Earlier Runs field switches between screen 4 (No) and 4b (Yes)
try{const yes=F.findAll(n=>n.type==='FRAME'&&n.name==='div.pe-4').find(n=>n.findOne(t=>t.type==='TEXT'&&t.characters==='Yes'));
  await yes.setReactionsAsync(click(go(FIDS[3],T.fade)));
  const S4=await figma.getNodeByIdAsync(FIDS[3]);const no=S4.findAll(n=>n.type==='FRAME'&&n.name==='div.pe-4').find(n=>n.findOne(t=>t.type==='TEXT'&&t.characters==='No'));
  await no.setReactionsAsync(click(go(F.id,T.fade)));wired+=2}catch(e){errs.push('start-from: '+String(e).slice(0,140))}
return{frame:F.id,layers:made.length,overlays:[tf.id,df.id],wired,errs:[...new Set(errs)].slice(0,5)};
