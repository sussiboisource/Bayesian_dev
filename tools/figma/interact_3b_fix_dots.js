// fix: run circles came in as vectors, not ellipses — move/remove them in the C18 and Polar variants. made by Akshay Agrawal, intern at DRL
const rgb=(h)=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const near=(c,h)=>{const t=rgb(h);return c&&Math.abs(c.r-t.r)<0.02&&Math.abs(c.g-t.g)<0.02&&Math.abs(c.b-t.b)<0.02};
const fill0=n=>Array.isArray(n.fills)&&n.fills.length?n.fills[0]:null;
const MOVE={'C18':{dx:-80,dy:87},'Polar-embedded':{dx:256,dy:29}};
const sec=await figma.getNodeByIdAsync('15:182');const set=sec.findOne(n=>n.type==='COMPONENT_SET'&&n.name.startsWith('Card · Predicted map'));
if(!set)return{err:'set not found'};const out=[];
for(const v of set.children){const col=Object.keys(MOVE).find(k=>v.name.includes('Column='+k+','));if(!col)continue;const m=MOVE[col];
  const chart=v.findOne(n=>n.name==='chart');const s=chart.width/860;let moved=0,removed=0;
  const dots=chart.findAll(n=>n.type!=='GROUP'&&n.type!=='TEXT'&&n.width>18&&n.width<30&&Math.abs(n.width-n.height)<1.5);
  for(const d of dots){const f=fill0(d);if(f&&near(f.color,'#30ab30')){d.remove();removed++}else if(f&&near(f.color,'#ffffff')){d.x+=m.dx*s;d.y+=m.dy*s;moved++}}
  out.push(v.name+': '+dots.length+' dots, moved '+moved+', removed '+removed)}
return{out};
