/* ModalBridge demonstration: complex MAC and exhaustive global assignment for the 4x4 fixture. */
function solve(fixture,n,minMac,maxShift,frequencyWeight,unmatchedCost,ambiguityMargin){
 const a=fixture.reference,b=fixture.candidate;
 const ids=a.ids.filter(id=>b.ids.includes(id)).sort().slice(0,n);
 if(ids.length<3)throw Error('At least three common physical DOFs required.');
 const x=ids.map(id=>a.shapes[a.ids.indexOf(id)]),y=ids.map(id=>b.shapes[b.ids.indexOf(id)]);
 const mac=a.frequencies.map((_,i)=>b.frequencies.map((_,j)=>{
  let re=0,im=0,na=0,nb=0;
  for(let k=0;k<ids.length;k++){const [ar,ai]=x[k][i],[br,bi]=y[k][j];re+=ar*br+ai*bi;im+=ar*bi-ai*br;na+=ar*ar+ai*ai;nb+=br*br+bi*bi;}
  if(na<=0||nb<=0)throw Error('Zero shape energy');return Math.max(0,Math.min(1,(re*re+im*im)/(na*nb)));
 }));
 const shift=a.frequencies.map(f=>b.frequencies.map(g=>Math.abs(g-f)/f));
 const cost=mac.map((row,i)=>row.map((v,j)=>1-v+frequencyWeight*shift[i][j]));
 const valid=mac.map((row,i)=>row.map((v,j)=>v>=minMac&&shift[i][j]<=maxShift));
 let best=Infinity,assignment=[];
 function search(i,used,path,total){if(i===mac.length){if(total<best){best=total;assignment=path.slice()}return;}
  for(let j=0;j<b.frequencies.length;j++)if(!used.has(j)&&valid[i][j]){used.add(j);search(i+1,used,[...path,j],total+cost[i][j]);used.delete(j);}
  search(i+1,used,[...path,null],total+unmatchedCost);
 }
 search(0,new Set(),[],0);
 const pairs=assignment.map((j,i)=>{if(j===null||cost[i][j]>=unmatchedCost)return {reference:i,candidate:null,status:'unmatched',mac:null,cost:unmatchedCost,margin:null};
  const margin=Math.min(unmatchedCost,...cost[i].filter((_,k)=>k!==j&&valid[i][k]))-cost[i][j];
  return {reference:i,candidate:j,status:margin<ambiguityMargin?'ambiguous':'matched',mac:mac[i][j],cost:cost[i][j],margin};});
 return {mac,shift,cost,valid,pairs,ids};
}
if(typeof module!=='undefined')module.exports={solve};
