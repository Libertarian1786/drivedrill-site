const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
for (const [page,spanish] of [['es/california',true],['practice/florida',false]]) {
 const html=fs.readFileSync(page+'/index.html','utf8');
 const fn=html.slice(html.indexOf('function offerShare'),html.indexOf('function openChallenge'));
 const expected='https://drivedrill.app/'+page+'/#question-123';
 function simulate(navigator) {
   let button, click, manual;
   const doc={title:'DriveDrill',createElement:()=>({setAttribute:()=>{},addEventListener:(_,f)=>click=f, replaceWith:n=>manual=n.value, select:()=>{}})};
   const q={id:'question-123',appendChild:n=>button=n};
   vm.runInNewContext(fn+';offerShare(q)',{q,spanish,document:doc,navigator,setTimeout:()=>{},canonical:{href:expected.split('#')[0]+'?utm_example=private#old'}});
   assert.equal(button.textContent,spanish?'Compartir esta pregunta':'Share this question');
   click();
   return ()=>manual;
 }
 test(page+' share has canonical question URL, no response or tracking',()=>{
   let payload;
   simulate({share:o=>{payload=o;return Promise.resolve()}});
   assert.deepEqual(Object.keys(payload).sort(),['text','title','url']);
   assert.equal(payload.url,expected);
 });
 test(page+' copy and manual fallback',async()=>{
   let url;
   simulate({clipboard:{writeText:s=>{url=s;return Promise.resolve()}}});
   assert.equal(url,expected);
   assert.equal(simulate({})(),expected);
   const result=simulate({share:()=>Promise.reject({name:'AbortError'})});
   await Promise.resolve();
   assert.equal(result(),undefined);
 });
}
