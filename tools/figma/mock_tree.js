// mock with a real node tree (findAll/findOne/clone/children/parent) to exercise interact scripts end to end
const fs=require('fs');let id=0;
function node(type,props={}){const n={id:'9:'+(++id),type,name:'',x:0,y:0,width:100,height:20,children:[],parent:null,characters:type==='TEXT'?'':undefined,
  fills:[],strokes:[],effects:[],reactions:[],...props,
  get absoluteBoundingBox(){let x=this.x,y=this.y,p=this.parent;while(p){x+=p.x||0;y+=p.y||0;p=p.parent}return{x,y,width:this.width,height:this.height}},
  appendChild(c){if(c.parent)c.parent.children.splice(c.parent.children.indexOf(c),1);this.children.push(c);c.parent=this},
  insertChild(i,c){if(c.parent)c.parent.children.splice(c.parent.children.indexOf(c),1);this.children.splice(i,0,c);c.parent=this},
  remove(){if(this.parent)this.parent.children.splice(this.parent.children.indexOf(this),1);this.parent=null},
  resize(w,h){if(!(w>0&&h>0))throw Error('bad resize '+w+'x'+h);this.width=w;this.height=h},resizeWithoutConstraints(w,h){this.resize(w,h)},
  findAll(p){const out=[];const walk=m=>{for(const c of m.children){if(p(c))out.push(c);walk(c)}};walk(this);return out},
  findOne(p){return this.findAll(p)[0]||null},
  clone(){const c=node(this.type,{name:this.name,x:this.x,y:this.y,width:this.width,height:this.height,characters:this.characters});
    for(const ch of this.children)c.appendChild(ch.clone());if(this.parent)this.parent.appendChild(c);return c},
  createInstance(){return node('INSTANCE',{width:this.width,height:this.height})},
  async setReactionsAsync(r){for(const x of r)for(const a of x.actions)if(a.type==='NODE'&&!a.destinationId)throw Error('no dest');this.reactions=r},
  setRangeFontName(){},setRangeFills(){},setRangeFontSize(){}};
  return n}
const txt=(s,x=13,y=7)=>{const t=node('TEXT',{characters:s,x,y,width:s.length*7,height:19.5});return t};
function screen(){const F=node('FRAME',{name:'screen',x:0,y:0,width:1920,height:1080});const card=node('FRAME',{name:'div.card',x:344,y:96,width:1552,height:400});F.appendChild(card);
  const mk=(name,x,y,texts)=>{const f=node('FRAME',{name,x:x-344,y:y-96,width:362,height:33.5});texts.forEach(t=>f.appendChild(t));card.appendChild(f);return f};
  mk('input.form-control',1132,238.6,[txt('Enter Strength')]);mk('input.form-control',1389.3,763.4,[]);
  const fi=mk('input.form-control',360,171.8,[txt('Choose File'),txt('No file chosen',106)]);fi.appendChild(node('FRAME',{name:'file-button',width:93,height:31}));
  mk('div.pe-4',1518,168.8,[txt('India')]);mk('div.pe-4',360,168.8,[txt('Fast Flexible Filling')]);
  const side=node('FRAME',{name:'div.col-lg-2'});F.appendChild(side);
  const col=(r,g,b,o=1)=>({type:'SOLID',color:{r,g,b},opacity:o});
  const c3=node('FRAME',{name:'div.card',x:1263,y:96,width:632,height:439});F.appendChild(c3);c3.appendChild(txt('Search Area'));
  const d3=node('FRAME',{name:'div.pe-4',x:16,y:72,width:184,height:34.8});d3.appendChild(txt('C18'));c3.appendChild(d3);
  const ch3=node('FRAME',{name:'chart',x:16,y:120,width:600.7,height:268});['RECTANGLE','GROUP','GROUP'].forEach(t=>ch3.appendChild(node(t)));c3.appendChild(ch3);
  c3.appendChild(txt('Rule 2 · C18'));c3.appendChild(txt('Showing C18. Rule 1 applies to every column'));
  const c6=node('FRAME',{name:'div.card',x:344,y:289,width:895,height:495});F.appendChild(c6);c6.appendChild(txt('Predicted Resolution Map'));
  const d6=node('FRAME',{name:'div.pe-4',x:16,y:72,width:271,height:34.8});d6.appendChild(txt('Phenyl-hexyl'));c6.appendChild(d6);
  const ch6=node('FRAME',{name:'chart',x:16,y:120,width:863.3,height:341});c6.appendChild(ch6);
  ch6.appendChild(node('RECTANGLE',{width:27,height:10,fills:[col(0.298,0.282,0.969,0.5)]}));
  ch6.appendChild(node('ELLIPSE',{width:24,height:24,fills:[col(0.188,0.671,0.188)]}));ch6.appendChild(node('ELLIPSE',{width:24,height:24,fills:[col(1,1,1)]}));
  c6.appendChild(txt('2'));c6.appendChild(txt('6'));
  return F}
const page=node('PAGE');const store={};
const figma={loadFontAsync:async()=>{},createText:()=>node('TEXT'),createFrame:()=>node('FRAME'),createRectangle:()=>node('RECTANGLE'),
  createSection:()=>{const s=node('SECTION');page.appendChild(s);return s},createNodeFromSvg:()=>node('FRAME'),
  createComponentFromNode:n=>{n.type='COMPONENT';return n},
  combineAsVariants:(cs,parent)=>{for(const c of cs)if(!/^\w[^=]*=.+/.test(c.name))throw Error('bad variant name '+c.name);const s=node('COMPONENT_SET');parent.appendChild(s);cs.forEach(c=>s.appendChild(c));s.defaultVariant=cs[0];return s},
  getNodeByIdAsync:async k=>store[k]||(store[k]=screen()),currentPage:page};
(async()=>{for(const f of process.argv.slice(2)){try{const r=await new (Object.getPrototypeOf(async function(){}).constructor)('figma',fs.readFileSync(f,'utf8'))(figma);
  console.log(f.split(/[\/]/).pop(),'ran',JSON.stringify(r))}catch(e){console.log(f.split(/[\/]/).pop(),'THREW',e.stack.split('\n').slice(0,3).join(' | '))}}})();
