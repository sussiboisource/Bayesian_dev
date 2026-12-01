// --- tail of batch3_C.js: replace the screen 6 picker component set with variants built from the measured column pages
const errs=[],info={};
const rgb=(h)=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const solid=(h,o=1)=>({type:'SOLID',color:rgb(h),opacity:o});
const to=(id)=>({type:'NODE',destinationId:id,navigation:'CHANGE_TO',transition:{type:'SMART_ANIMATE',easing:{type:'EASE_OUT'},duration:0.25}});
const onClick=(a)=>[{trigger:{type:'ON_CLICK'},actions:[a]}];
const COLS=['Phenyl-hexyl','C18','Polar-embedded'];
const csec=await figma.getNodeByIdAsync('15:182');const F=await figma.getNodeByIdAsync('1:8');const main=F.findOne(n=>n.name==='div.col-lg-10');
const oldInst=main.children.find(n=>n.type==='INSTANCE'&&n.findOne(t=>t.type==='TEXT'&&t.characters==='Predicted Resolution Map'));
if(!oldInst)return{err:'old picker instance not found'};
const oldSet=csec.findOne(n=>n.type==='COMPONENT_SET'&&n.name.startsWith('Card · Predicted map'));
function newText(parent,s,x,y,size,color,bold){const t=figma.createText();t.fontName=bold?FB:FR;t.characters=s;t.fontSize=size;t.fills=[solid(color)];parent.appendChild(t);t.x=x;t.y=y;return t}
function openList(c,sel){const dd=c.findOne(n=>n.name==='div.pe-4');const card=dd.parent;const p=figma.createFrame();p.name='options';card.appendChild(p);
  p.x=dd.x;p.y=dd.y+dd.height+4;p.fills=[solid('#ffffff')];p.strokes=[solid('#dee2e6')];p.strokeWeight=1;p.cornerRadius=6;p.clipsContent=false;
  p.effects=[{type:'DROP_SHADOW',color:{r:0,g:0,b:0,a:0.12},offset:{x:0,y:6},radius:18,spread:0,visible:true,blendMode:'NORMAL'}];
  let y=4;for(const col of COLS){const r=figma.createFrame();r.name='option: '+col;p.appendChild(r);r.resize(dd.width-8,34);r.x=4;r.y=y;r.cornerRadius=4;
    r.fills=col===sel?[solid('#ece9ff')]:[];newText(r,col,12,6,14.4,col===sel?'#4c48f7':'#212529',col===sel);y+=36}
  p.resize(dd.width,y+2)}
function makeCard(col,open){const c=figma.createComponent();c.fills=[];c.clipsContent=false;PAL=CARDS[col].pal;const d=CARDS[col].d;
  const made=[];build(d,c,d[0].x,d[0].y,made);c.resize(d[0].w,d[0].h);c.name='Column='+col+', State='+(open?'Open':'Closed');if(open)openList(c,col);return c}
try{const comps=[...COLS.map(c=>makeCard(c,false)),...COLS.map(c=>makeCard(c,true))];
  const set=figma.combineAsVariants(comps,csec);set.name='Card · Predicted map (column picker)';let x=24,h=0;
  for(const c of set.children){c.x=x;c.y=24;x+=c.width+24;h=Math.max(h,c.height)}set.resizeWithoutConstraints(x,h+48);
  if(oldSet){set.x=oldSet.x;set.y=oldSet.y}
  const v=set.children,n=COLS.length;
  for(let k=0;k<n;k++){await v[k].findOne(m=>m.name==='div.pe-4').setReactionsAsync(onClick(to(v[n+k].id)));
    await v[n+k].findOne(m=>m.name==='div.pe-4').setReactionsAsync(onClick(to(v[k].id)));
    for(const r of v[n+k].findAll(m=>m.name.startsWith('option: ')))await r.setReactionsAsync(onClick(to(v[COLS.indexOf(r.name.slice(8))].id)))}
  const idx=main.children.indexOf(oldInst),ix=oldInst.x,iy=oldInst.y;const inst=v[0].createInstance();main.insertChild(idx,inst);inst.x=ix;inst.y=iy;
  oldInst.remove();if(oldSet)oldSet.remove();info.set=set.id;info.instance=inst.id;info.variants=v.length;
  info.heat=COLS.map(c=>c+':'+(CARDS[c].d.find(i=>i.hx)||{hx:[0,0,[]]}).hx[2].length).join(' ')}
catch(e){errs.push(String(e).slice(0,180))}
return{info,errs};
