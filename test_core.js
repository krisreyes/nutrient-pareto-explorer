/* Test the actual script from index.html in Node, with mock DOM/canvas. */
const vm=require('node:vm'), fs=require('node:fs'), assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const data=html.match(/<script id="food-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const els=new Map(),callbacks=[];
function get(id){
 if(!els.has(id)){
   const element={id,value:'',checked:false,style:{},textContent:'',innerHTML:'',listeners:{},attributes:{},children:[],offsetWidth:210,offsetHeight:60,appendChild(x){this.children.push(x)},replaceChildren(){this.children=[]},add(x){this.children.push(x)},setAttribute(k,v){this.attributes[k]=v},addEventListener(k,fn){this.listeners[k]=fn},querySelectorAll(){return []},getBoundingClientRect(){return {width:920,height:600,left:0,top:0}},getContext(){return new Proxy({}, {get:(t,k)=>t[k]??(()=>{}),set:(t,k,v)=>(t[k]=v,true)})},setPointerCapture(){}};
   els.set(id,element);
 }
 return els.get(id);
}
get('food-data').textContent=data;get('log').checked=true;get('ratio').value='energy';get('minProtein').value='0';
let nodeId=0;
const context=vm.createContext({console,document:{getElementById:get,createElement(){return get('created-'+(++nodeId))}},Option:class{},ResizeObserver:class{observe(){}},devicePixelRatio:1,requestAnimationFrame:f=>callbacks.push(f)});
vm.runInContext(source,context);
const run=src=>vm.runInContext(src,context);
function flush(){while(callbacks.length)callbacks.shift()()}
flush();
assert.equal(run('DB.foods.length'),7756);
assert(run('filtered.every(d => frontIds.has(d.id) === !filtered.some(a => dominates(a,d)))'));
const global=run('({plotted:filtered.length,front:front.length})');
console.log('Global counts:',global);
for(let category of ['1','2','15','16','17']){
 get('category').value=category;
 run('recompute()');flush();
 assert(run('filtered.every(d => frontIds.has(d.id) === !filtered.some(a => dominates(a,d)))'));
}
get('category').value='';get('search').value='chicken leg';run('recompute()');flush();
assert(run('filtered.length>2'));
run('select(filtered[0].id,false);select(filtered[1].id,true)');flush();
assert.equal(run('selected.size'),2);
assert.equal((get('sideContent').innerHTML.match(/class="detail"/g)||[]).length,2);
assert.equal(get('selectedLabels').children.length,2);
assert(get('selectedLabels').children.every(el=>el.innerHTML.includes('Protein : fat')&&el.innerHTML.includes('g / 100 kcal')));
run('camera.az+=.3;drawSoon()');flush();assert.equal(run('selected.size'),2);
run('zoom(1.2)');flush();assert.equal(run('selected.size'),2);
get('frontOnly').checked=true;run('recompute()');flush();assert.equal(run('selected.size'),2);
get('frontOnly').checked=false;get('search').value='salmon';run('recompute()');flush();assert.equal(run('selected.size'),2);
assert.equal((get('sideContent').innerHTML.match(/Outside current view/g)||[]).length,2);
assert.equal(get('selectedLabels').children.length,0);
run('select([...selected][0],true)');flush();assert.equal(run('selected.size'),1);
get('clear').onclick();flush();assert.equal(run('selected.size'),0);
assert.equal(run('filtered.every(d => frontIds.has(d.id) === !filtered.some(a => dominates(a,d)))'),true);
assert(run('lastProjected.length>0 && lastProjected.every(p=>Number.isFinite(p.x)&&Number.isFinite(p.y))'));
const point=run('lastProjected.at(-1)'); 
get('canvas').listeners.pointerdown({clientX:point.x,clientY:point.y,pointerId:1,button:0,ctrlKey:false,metaKey:false});
get('canvas').listeners.pointerup({clientX:point.x,clientY:point.y,pointerId:1,button:0});flush();
assert.equal(run('selected.size'),1);
const inf=run('foods.filter(x=>x.z===Infinity).length');assert(inf>0);
assert.equal(run('zscale(Infinity)'),1);
assert(!/<script\s+src=/i.test(html));
console.log('PASS: data, exhaustive Pareto equivalence (global and categories), filters, toggle selections, persistent details, canvas point hit-test, infinity positions.');
