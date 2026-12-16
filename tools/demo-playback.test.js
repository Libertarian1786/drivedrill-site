const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const html = fs.readFileSync(require('node:path').resolve(__dirname, '../plan/index.html'), 'utf8');
const script = html.match(/<script id="demo-playback">([\s\S]*?)<\/script>/)[1];
function setup({fast=false, reduced=false, supports=true}={}) {
  let now=fast?500:3000, tick, swipe, ready=false, fallback=false, see;
  const watched=[], playing=new Set();
  const videos = Array.from({length:5},(_,i)=>({
    src:'original-'+i,
    getBoundingClientRect(){return {bottom:120}},
    addEventListener(name,fn,options){
      assert.equal(name,'error');assert.equal(options.once,true);this.fail=fn;
    },
    play(){playing.add(i);return Promise.resolve()},pause(){playing.delete(i)}}));
  const strip={addEventListener(name,f){assert.equal(name,'scroll');swipe=f}};
  const ctx={performance:{now:()=>now},matchMedia:()=>({matches:reduced}),
    document:{addEventListener(name,f){assert.equal(name,'DOMContentLoaded');f()},
      querySelectorAll:()=>videos,querySelector:s=>s==='.shots'?strip:ready,
      getElementById:()=>({hidden:!fallback})},setInterval(f){tick=f;return 1},clearInterval(){tick=null}};
  ctx.window=ctx;
  if(supports)ctx.IntersectionObserver=class{constructor(fn){see=fn}observe(v){watched.push(videos.indexOf(v))}};
  vm.runInNewContext(script,ctx);
  return {videos,watched,playing,swipe,load(){ready=true;tick()},error(){fallback=true;tick()},limit(){now+=12500;tick()},
    view(i,r){see([{target:videos[i],isIntersecting:r>0,intersectionRatio:r}])}};
}
test('fast devices start all demo observers',()=>assert.equal(setup({fast:true}).watched.length,5));
test('reduced motion prevents playback',()=>assert.deepEqual(setup({reduced:true}).watched,[]));
test('missing observer keeps prior fallback',()=>assert.deepEqual([...setup({supports:false}).playing],[0,1]));
for(const action of ['swipe','load','error','limit'])test('slow load releases on '+action,()=>{
 const c=setup();assert.deepEqual(c.watched,[0]);c.view(0,1);assert.ok(c.playing.has(0));c.view(0,0.1);assert.equal(c.playing.size,0);
 c[action]();c.swipe();assert.deepEqual(c.watched,[0,1,2,3,4]);c.view(2,0.6);assert.deepEqual([...c.playing],[2]);
});

test('slow device requests small first demo and can recover the original',()=>{
  const {videos,playing}=setup();
  assert.equal(videos[0].src,'/plan/vid/app-ambulancia-mobile.mp4');
  assert.equal(videos[1].src,'original-1');
  videos[0].fail();
  assert.equal(videos[0].src,'original-0');
  assert.ok(playing.has(0));
});
test('failed offscreen demo restores source without starting playback',()=>{
  const {videos,playing}=setup();
  videos[0].getBoundingClientRect=()=>({bottom:-10});
  videos[0].fail();
  assert.equal(videos[0].src,'original-0');
  assert.equal(playing.size,0);
});
