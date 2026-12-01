// use_figma call: Column pickers that change the chart — Safe Limits (Rule 2 strip only for C18) and the
// predicted-resolution map (heat + suggested run move per column). Each card becomes a 6- or 6-variant component.
// made by Akshay Agrawal, intern at DRL
const FR={family:'Open Sans',style:'Regular'},FB={family:'Open Sans',style:'Bold'};
await Promise.all([figma.loadFontAsync(FR),figma.loadFontAsync(FB)]);
const rgb=(h)=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const solid=(h,o=1)=>({type:'SOLID',color:rgb(h),opacity:o});
const near=(c,h)=>{const t=rgb(h);return c&&Math.abs(c.r-t.r)<0.02&&Math.abs(c.g-t.g)<0.02&&Math.abs(c.b-t.b)<0.02};
const fill0=n=>Array.isArray(n.fills)&&n.fills.length?n.fills[0]:null;
const errs=[],info={};
const to=(id)=>({type:'NODE',destinationId:id,navigation:'CHANGE_TO',transition:{type:'SMART_ANIMATE',easing:{type:'EASE_OUT'},duration:0.25}});
const onClick=(a)=>[{trigger:{type:'ON_CLICK'},actions:[a]}];
const [F3,F6]=await Promise.all(['1:5','1:8'].map(id=>figma.getNodeByIdAsync(id)));
const sec=figma.createSection();sec.name='Interactive components (column pickers)';sec.x=0;sec.y=6200;let cy=100;
function newText(parent,s,x,y,size,color,bold){const t=figma.createText();t.fontName=bold?FB:FR;t.characters=s;t.fontSize=size;t.fills=[solid(color)];parent.appendChild(t);t.x=x;t.y=y;return t}
function cardOf(F,title){return F.findAll(n=>n.type==='FRAME'&&n.name==='div.card').find(c=>c.findOne(t=>t.type==='TEXT'&&t.characters===title))}
function openList(c,cols,sel){const dd=c.findOne(n=>n.name==='div.pe-4');const p=figma.createFrame();p.name='options';c.appendChild(p);
  p.x=dd.x;p.y=dd.y+dd.height+4;p.fills=[solid('#ffffff')];p.strokes=[solid('#dee2e6')];p.strokeWeight=1;p.cornerRadius=6;p.clipsContent=false;
  p.effects=[{type:'DROP_SHADOW',color:{r:0,g:0,b:0,a:0.12},offset:{x:0,y:6},radius:18,spread:0,visible:true,blendMode:'NORMAL'}];
  let y=4;for(const [k,col] of cols.entries()){const r=figma.createFrame();r.name='option: '+col;p.appendChild(r);r.resize(dd.width-8,34);r.x=4;r.y=y;r.cornerRadius=4;
    r.fills=k===sel?[solid('#ece9ff')]:[];newText(r,col,12,6,14.4,k===sel?'#4c48f7':'#212529',k===sel);y+=36}
  p.resize(dd.width,y+2)}
// variants: [default closed, other closed..., opens...]; dropdown opens the list, an option closes it on that column
async function columnCard(card,cols,edit,label){
  const specs=[];for(const col of cols)specs.push({name:'Column='+col+', State=Closed',col,open:false});
  for(const col of cols)specs.push({name:'Column='+col+', State=Open',col,open:true});
  const comps=specs.map(sp=>{const c=figma.createComponentFromNode(card.clone());c.name=sp.name;
    c.findOne(n=>n.name==='div.pe-4').findOne(t=>t.type==='TEXT').characters=sp.col;edit(c,sp.col);if(sp.open)openList(c,cols,cols.indexOf(sp.col));return c});
  const set=figma.combineAsVariants(comps,sec);set.name=label;let x=24,h=0;
  for(const c of set.children){c.x=x;c.y=24;x+=c.width+24;h=Math.max(h,c.height)}
  set.resizeWithoutConstraints(x,h+48);set.x=100;set.y=cy;cy+=set.height+120;
  const v=set.children,n=cols.length;
  for(let k=0;k<n;k++){await v[k].findOne(m=>m.name==='div.pe-4').setReactionsAsync(onClick(to(v[n+k].id)));
    await v[n+k].findOne(m=>m.name==='div.pe-4').setReactionsAsync(onClick(to(v[k].id)));
    for(const r of v[n+k].findAll(m=>m.name.startsWith('option: ')))await r.setReactionsAsync(onClick(to(v[cols.indexOf(r.name.slice(8))].id)))}
  const inst=v[0].createInstance();const p=card.parent;p.insertChild(p.children.indexOf(card),inst);inst.x=card.x;inst.y=card.y;card.remove();return set}

// ---- Safe Limits: Rule 2 (C18 only) disappears for the other columns
try{const card=cardOf(F3,'Search Area');if(!card)throw Error('Search Area card not found');
  const g=card.findOne(n=>n.name==='chart');info.safeGroups=g?g.children.filter(n=>n.type==='GROUP').length:-1;
  await columnCard(card,['C18','Phenyl-hexyl','Polar-embedded'],(c,col)=>{if(col==='C18')return;
    const chart=c.findOne(n=>n.name==='chart');const groups=chart.children.filter(n=>n.type==='GROUP');if(groups.length>=2)groups[groups.length-1].remove();
    const lbl=c.findOne(t=>t.type==='TEXT'&&t.characters==='Rule 2 · C18');if(lbl)lbl.remove();
    const note=c.findOne(t=>t.type==='TEXT'&&t.characters.startsWith('Showing C18'));
    if(note)note.characters='Showing '+col+'. Only Rule 1 applies here; Rule 2 blocks pH above 6.5 for C18 only.'},'Card · Search Area (column picker)');
}catch(e){errs.push('safe limits: '+String(e).slice(0,160))}

// ---- Model & Next Runs: heat and the suggested run move with the column
try{const card=cardOf(F6,'Predicted Resolution Map');if(!card)throw Error('Predicted Resolution Map card not found');
  const chart0=card.findOne(n=>n.name==='chart');
  const isHeat=n=>n.type!=='GROUP'&&n.type!=='TEXT'&&n.width<30&&n.height<12&&near(fill0(n)&&fill0(n).color,'#4c48f7');
  info.heat=chart0.findAll(isHeat).length;info.ellipses=chart0.findAll(n=>n.type==='ELLIPSE').length;
  const MOVE={'C18':{hx:53,hy:-20,ho:0.85,run:'7',dx:-80,dy:87},'Polar-embedded':{hx:187,hy:-10,ho:0.6,run:'8',dx:256,dy:29}};
  await columnCard(card,['Phenyl-hexyl','C18','Polar-embedded'],(c,col)=>{const m=MOVE[col];if(!m)return;
    const chart=c.findOne(n=>n.name==='chart');const s=chart.width/860;
    for(const h of chart.findAll(isHeat)){h.x+=m.hx*s;h.y+=m.hy*s;const f=fill0(h);h.fills=[{...f,opacity:Math.min(1,(f.opacity??1)*m.ho)}]}
    for(const e of chart.findAll(n=>n.type==='ELLIPSE')){const f=fill0(e);
      if(f&&near(f.color,'#30ab30'))e.remove();else if(f&&near(f.color,'#ffffff')){e.x+=m.dx*s;e.y+=m.dy*s}}
    const two=c.findOne(t=>t.type==='TEXT'&&t.characters==='2');if(two)two.remove();
    const six=c.findOne(t=>t.type==='TEXT'&&t.characters==='6');if(six){six.characters=m.run;six.x+=m.dx*s;six.y+=m.dy*s}},'Card · Predicted map (column picker)');
}catch(e){errs.push('model map: '+String(e).slice(0,160))}
sec.resizeWithoutConstraints(Math.max(...sec.children.map(n=>n.x+n.width),400)+100,cy);
return{componentSection:sec.id,info,errs:[...new Set(errs)].slice(0,5)};
