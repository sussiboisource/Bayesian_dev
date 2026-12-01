// permissive fake `figma` for catching ReferenceErrors/TypeErrors in use_figma scripts (no API validation)
const fs=require('fs');let id=0;
function node(type){const t={id:'9:'+(++id),type,width:100,height:20,x:0,y:0,name:'',children:[],characters:'',
  appendChild(c){this.children.push(c);c.parent=this},insertChild(i,c){this.children.splice(i,0,c);c.parent=this},
  resize(w,h){this.width=w;this.height=h},resizeWithoutConstraints(w,h){this.width=w;this.height=h},remove(){},
  findAll(){return []},findOne(){return null},clone(){return node(type)},createInstance(){return node('INSTANCE')},
  setReactionsAsync:async r=>{if(!Array.isArray(r))throw Error('reactions not array')},
  setRangeFontName(){},setRangeFills(){},setRangeFontSize(){}, absoluteBoundingBox:{x:0,y:0,width:100,height:20}};
  return t}
const figma={loadFontAsync:async()=>{},createText:()=>node('TEXT'),createFrame:()=>node('FRAME'),createSection:()=>node('SECTION'),
  createComponent:()=>node('COMPONENT'),createComponentFromNode:n=>{n.type='COMPONENT';return n},createRectangle:()=>node('RECTANGLE'),
  createNodeFromSvg:()=>node('FRAME'),combineAsVariants:(c)=>{const s=node('COMPONENT_SET');s.children=c;s.defaultVariant=c[0];return s},
  getNodeByIdAsync:async()=>node('FRAME'),currentPage:node('PAGE')};
(async()=>{for(const f of process.argv.slice(2)){try{const r=await new (Object.getPrototypeOf(async function(){}).constructor)('figma',fs.readFileSync(f,'utf8'))(figma);
  console.log(f.split(/[\/]/).pop(),'ran ok',JSON.stringify(r).slice(0,200))}catch(e){console.log(f.split(/[\/]/).pop(),'THREW',e.stack.split('\n').slice(0,3).join(' | '))}}})();
