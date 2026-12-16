const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'), vm=require('node:vm');
for (const path of ['es/california','practice/new-jersey']) {
  const page=fs.readFileSync(path+'/index.html','utf8');
  const script=page.slice(page.indexOf('function showReview()'),page.indexOf('function updateScore()'));
  function run(misses) {
    let panel,focus;
    function node(type) {
      return {type,children:[],attrs:{},setAttribute(k,v){this.attrs[k]=v;},
        appendChild(el){this.children.push(el);},focus(){focus=this;},scrollIntoView(){},
        addEventListener(evt,cb){this[evt]=cb;}};
    }
    const questions=['A','B','B','A'].map((label,i)=>Object.assign(node('q'),{
      querySelector(sel){return sel==='.choice.wrong'?misses.includes(i):{textContent:'Q'+(i+1)+'.'};},
      getAttribute(){return label;}
    }));
    const scoreEl=node('score');
    vm.runInNewContext(script+';showReview()',{
      document:{createElement:node},questions,scoreEl,spanish:path.startsWith('es/'),
      total:4,correct:4-misses.length,T:{done:(x,y)=>x+'/'+y},
      quiz:{parentNode:{insertBefore(el){panel=el;}}}
    });
    return {panel,scoreEl,questions,focus:()=>focus};
  }
  test(path+' review orders misses and returns to results',()=>{
    const x=run([0,1,2]);
    assert.equal(x.panel.children.at(-1).textContent,'B');
    const groups=x.panel.children.filter(el=>el.type==='div');
    assert.equal(groups.length,2);
    assert.equal(groups[0].children.length,3);
    groups[0].children[1].click();
    assert.equal(x.focus(),x.questions[1]);
    x.questions[1].children[0].click();
    assert.equal(x.focus(),x.panel);
    assert.equal(x.questions[3].children.length,0);
  });
  test(path+' perfect score shows only the next step',()=>{
    const x=run([]);
    assert.equal(x.panel.children[0].textContent,'4/4');
    assert.equal(x.panel.children.length,2);
    x.scoreEl.children[0].click();
    assert.equal(x.focus(),x.panel);
  });
}
