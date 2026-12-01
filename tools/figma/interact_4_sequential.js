// use_figma call: steps unlock one at a time (future sidebar steps dimmed to 50 % and not clickable; done steps stay
// clickable) + the round-1 Empower dialog says the prototype jumps ahead. made by Akshay Agrawal, intern at DRL
const FR={family:'Open Sans',style:'Regular'},FB={family:'Open Sans',style:'Bold'};
await Promise.all([figma.loadFontAsync(FR),figma.loadFontAsync(FB)]);
const FIDS=['1:3','1:4','1:5','1:6','1:7','1:8','1:9'];
const STEPS=['Product Details','Inputs & Outputs','Safe Limits','Starting Design','Results','Model & Next Runs','Narrow & Finish'];
const errs=[];let locked=0,kept=0;
for(let i=0;i<7;i++){const F=await figma.getNodeByIdAsync(FIDS[i]);const side=F.findOne(n=>n.name==='div.col-lg-2');
  if(!side){errs.push('no sidebar on '+FIDS[i]);continue}
  for(const t of side.findAll(n=>n.type==='TEXT')){const k=STEPS.indexOf(t.characters);if(k<0||k===i)continue;
    try{if(k>i){await t.setReactionsAsync([]);t.opacity=0.5;locked++}else{t.opacity=1;kept++}}catch(e){errs.push(String(e).slice(0,120))}}}
let dialog='not found';
try{const sec=await figma.getNodeByIdAsync('13:170');const d=sec.findOne(n=>n.type==='FRAME'&&n.name==='dialog: empower_next');
  const card=d.findOne(n=>n.name==='dialog card');const body=card.findOne(n=>n.type==='TEXT'&&n.characters.startsWith('Round 1 sequence'));
  const h0=body.height;body.characters='Round 1 sequence: Exp 6 and 7 (best guesses) and Exp 8 (explore). In the real tool you upload these results on Results and the loop repeats; this prototype jumps ahead to the final round.';
  const dh=body.height-h0;for(const b of card.children.filter(n=>n.type==='FRAME'&&n.name.startsWith('btn:')))b.y+=dh;
  card.resize(card.width,card.height+dh);card.y=(1080-card.height)/2;dialog='updated, grew '+Math.round(dh)+' px'}
catch(e){errs.push('dialog: '+String(e).slice(0,120))}
return{locked,kept,dialog,errs:[...new Set(errs)].slice(0,5)};
