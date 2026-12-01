// use_figma call: give every button a job, add toasts/modals/loading overlays, slide transitions, sliding sidebar pill.
// made by Akshay Agrawal, intern at DRL
const FR={family:'Open Sans',style:'Regular'},FB={family:'Open Sans',style:'Bold'};
await Promise.all([figma.loadFontAsync(FR),figma.loadFontAsync(FB)]);
const FIDS=['1:3','1:4','1:5','1:6','1:7','1:8','1:9'];
const STEPS=['Product Details','Inputs & Outputs','Safe Limits','Starting Design','Results','Model & Next Runs','Narrow & Finish'];
const rgb=(h)=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const solid=(h,o=1)=>({type:'SOLID',color:rgb(h),opacity:o});
const BTN_GRAD={type:'GRADIENT_LINEAR',gradientTransform:[[0.81,0.19,0],[-0.19,0.81,0.19]],gradientStops:[{position:0,color:{...rgb('#6900ef'),a:0.75}},{position:1,color:{...rgb('#4c48f7'),a:0.75}}]};
const ease={type:'EASE_IN_AND_OUT'};
const T={fade:{type:'DISSOLVE',easing:{type:'EASE_OUT'},duration:0.2},
  left:{type:'PUSH',direction:'LEFT',matchLayers:false,easing:ease,duration:0.35},
  right:{type:'PUSH',direction:'RIGHT',matchLayers:false,easing:ease,duration:0.35},
  smart:{type:'SMART_ANIMATE',easing:ease,duration:0.35}};
const nav=(id,tr)=>({type:'NODE',destinationId:id,navigation:'NAVIGATE',transition:tr,preserveScrollPosition:false});
const ovl=(id)=>({type:'NODE',destinationId:id,navigation:'OVERLAY',transition:T.fade});
const click=(...a)=>[{trigger:{type:'ON_CLICK'},actions:a}];
const errs=[];const made=[];
function text(parent,s,x,y,size,bold,color,w){const t=figma.createText();t.fontName=bold?FB:FR;t.characters=s;t.fontSize=size;
  t.fills=[solid(color)];parent.appendChild(t);if(w){t.resize(w,t.height);t.textAutoResize='HEIGHT'}t.x=x;t.y=y;return t}
function box(parent,x,y,w,h,fill,r){const f=figma.createFrame();parent.appendChild(f);f.resize(w,h);f.x=x;f.y=y;f.fills=fill?[fill]:[];
  f.cornerRadius=r||0;f.clipsContent=false;return f}
function pill(parent,x,y,label,primary){const b=box(parent,x,y,150,35,primary?BTN_GRAD:solid('#ffffff'),17.5);
  b.strokes=[primary?solid('#ffffff',0.3):solid('#4c48f7')];b.strokeWeight=1;
  if(primary)b.effects=[{type:'DROP_SHADOW',color:{...rgb('#4c48f7'),a:0.25},offset:{x:0,y:4},radius:16,spread:0,visible:true,blendMode:'NORMAL'}];
  const t=text(b,label,0,0,13.6,false,primary?'#ffffff':'#4c48f7');t.x=(150-t.width)/2;t.y=(35-t.height)/2;b.name='btn:'+label;return b}
const cardShadow=[{type:'DROP_SHADOW',color:{r:0,g:0,b:0,a:0.18},offset:{x:0,y:8},radius:28,spread:0,visible:true,blendMode:'NORMAL'}];

// ---- overlay frames live in their own section under the screens
const sec=figma.createSection();sec.name='Prototype overlays (toasts, dialogs, loading)';sec.x=0;sec.y=3700;
let ox=100;const place=f=>{sec.appendChild(f);f.x=ox;f.y=100;ox+=f.width+120;made.push(f.id)};
function toast(key,title,sub){const f=figma.createFrame();f.name='toast: '+key;f.resize(1920,1080);f.fills=[];f.clipsContent=true;
  const c=box(f,730,88,460,64,solid('#ffffff'),12);c.effects=cardShadow;c.name='toast card';
  const dot=box(c,16,18,28,28,solid('#30ab30',0.15),14);const ck=figma.createNodeFromSvg('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="#30ab30" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>');dot.appendChild(ck);ck.x=6;ck.y=6;
  text(c,title,56,12,13.6,true,'#212529');text(c,sub,56,33,12,false,'#6c757d');
  place(f);return f}
function modal(key,title,body,primary,destId){const f=figma.createFrame();f.name='dialog: '+key;f.resize(1920,1080);f.fills=[solid('#000000',0.35)];f.clipsContent=true;
  const c=box(f,690,390,540,1,solid('#ffffff'),16);c.effects=cardShadow;c.name='dialog card';
  text(c,title,28,24,19.2,true,'#212529');const b=text(c,body,28,64,13,false,'#495057',484);
  const by=64+b.height+28;c.resize(540,by+35+28);c.y=(1080-c.height)/2;
  const close=pill(c,540-28-150-16-150,by,'Close',false);const go=pill(c,540-28-150,by,primary,true);
  place(f);return{f,close,go,destId}}
const toasts={export:toast('export','Downloaded inputs_outputs.xlsx','3 inputs and 4 outputs, ready to fill in Excel'),
  upload:toast('upload','Uploaded inputs_outputs.xlsx','3 continuous inputs, 1 categorical, 4 outputs read'),
  rule:toast('rule','Rule 3 added','Pick an input, a condition and a value'),
  dl_start:toast('dl_start','Downloaded starting_runs.xlsx','5 starting runs, Fast Flexible Filling'),
  dl_next:toast('dl_next','Downloaded next_runs_round1.xlsx','3 suggested runs for round 1'),
  report:toast('report','Downloaded method_report.pdf','Best method, narrowed ranges and confirmation runs'),
  modr:toast('modr','Handed off to MODR','Narrowed ranges sent as the starting space for MODR')};
const dialogs=[modal('empower_start','Send 5 starting runs to Empower?','A sequence with the 5 starting runs (pH, column temperature, gradient time, column) is created in Empower. Run it, then upload the export on the Results step.','Send & continue',FIDS[4]),
  modal('empower_next','Send 3 suggested runs to Empower?','Round 1 sequence: Exp 6 and 7 (best guesses) and Exp 8 (explore). Upload the results when the runs finish; the model then updates.','Send & continue',FIDS[6]),
  modal('finish','Method optimisation complete','Best method: pH 3.6, 33 °C, 22 min gradient, Phenyl-hexyl. Resolution 2.4 in 16.8 min, confirmed in 3 replicate runs.','Start new method',FIDS[0])];
// loading: two overlay frames; smart-animate between them makes the bar fill, then go to screen 6
function loading(key,barW){const f=figma.createFrame();f.name='loading: '+key;f.resize(1920,1080);f.fills=[solid('#000000',0.35)];f.clipsContent=true;
  const c=box(f,710,420,500,150,solid('#ffffff'),16);c.effects=cardShadow;c.name='loading card';
  text(c,'Training the model…',28,24,19.2,true,'#212529');text(c,'Fitting a Gaussian-process model to 5 runs (4 inputs, 4 outputs)',28,60,13,false,'#495057',444);
  const track=box(c,28,108,444,8,solid('#e9ecef'),4);track.name='track';track.clipsContent=true;
  const bar=box(track,0,0,barW,8,{type:'GRADIENT_LINEAR',gradientTransform:[[1,0,0],[0,1,0]],gradientStops:[{position:0,color:{...rgb('#6900ef'),a:1}},{position:1,color:{...rgb('#4c48f7'),a:1}}]},4);bar.name='bar';
  place(f);return f}
const LA=loading('start',24),LB=loading('done',444);
sec.resizeWithoutConstraints(ox,1280);

// ---- reactions on the overlays themselves
try{for(const k in toasts)await toasts[k].setReactionsAsync([{trigger:{type:'AFTER_TIMEOUT',timeout:1.8},actions:[{type:'CLOSE'}]}]);
  for(const d of dialogs){await d.close.setReactionsAsync(click({type:'CLOSE'}));await d.go.setReactionsAsync(click(nav(d.destId,T.left)))}
  await LA.setReactionsAsync([{trigger:{type:'AFTER_TIMEOUT',timeout:0.05},actions:[{type:'NODE',destinationId:LB.id,navigation:'SWAP',transition:{type:'SMART_ANIMATE',easing:ease,duration:1.4}}]}]);
  await LB.setReactionsAsync([{trigger:{type:'AFTER_TIMEOUT',timeout:1.5},actions:[nav(FIDS[5],T.fade)]}]);
}catch(e){errs.push('overlay reactions: '+String(e).slice(0,160))}

// ---- every button on every screen
const D=Object.fromEntries(dialogs.map(d=>[d.f.name.slice(8),d.f.id]));
let linked=0;
for(let i=0;i<7;i++){const F=await figma.getNodeByIdAsync(FIDS[i]);
  for(const n of F.findAll(n=>n.type==='FRAME'&&n.name.startsWith('btn:'))){const lab=n.name.slice(4);let r=null;
    if(lab==='Back'&&i>0)r=click(nav(FIDS[i-1],T.right));
    else if(lab==='Proceed')r=click(nav(FIDS[i+1],T.left));
    else if(lab==='Export Excel')r=click(ovl(toasts.export.id));
    else if(lab==='Upload Excel')r=click(ovl(toasts.upload.id));
    else if(lab==='Add Rule')r=click(ovl(toasts.rule.id));
    else if(lab==='Download Excel')r=click(ovl((i===3?toasts.dl_start:toasts.dl_next).id));
    else if(lab==='Send to Empower')r=click(ovl(i===3?D.empower_start:D.empower_next));
    else if(lab==='Train Model')r=click(ovl(LA.id));
    else if(lab==='Download Report')r=click(ovl(toasts.report.id));
    else if(lab==='Hand off to MODR')r=click(ovl(toasts.modr.id));
    else if(lab==='Finish')r=click(ovl(D.finish));
    if(r){try{await n.setReactionsAsync(r);linked++}catch(e){errs.push(lab+': '+String(e).slice(0,160))}}}
  // sidebar: same-named active pill on every screen, so Smart Animate slides it between steps
  const side=F.findOne(n=>n.name==='div.col-lg-2');
  if(side){const p=side.findOne(n=>n.type==='FRAME'&&n.name.startsWith('btn:'));if(p)p.name='nav-active';
    for(const t of side.findAll(n=>n.type==='TEXT')){const k=STEPS.indexOf(t.characters);
      if(k>=0&&k!==i){try{await t.setReactionsAsync(click(nav(FIDS[k],T.smart)));linked++}catch(e){errs.push('side: '+String(e).slice(0,160))}}}}}
// top bar (main component): logo and Home go back to the first step on every screen
try{const comp=await figma.getNodeByIdAsync('1:10');
  for(const n of comp.findAll(n=>(n.type==='TEXT'&&n.characters==='Home')||n.name==='logo')){await n.setReactionsAsync(click(nav(FIDS[0],T.fade)));linked++}}
catch(e){errs.push('topbar: '+String(e).slice(0,160))}
return{overlaySection:sec.id,overlays:made.length,linked,errs:[...new Set(errs)].slice(0,5)};
