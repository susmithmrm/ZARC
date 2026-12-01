// Run the actual renderer using a minimal DOM contract; not a pixel/browser test.
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),assert=require("node:assert/strict");
class Element{
 constructor(tag){this.tagName=tag;this.children=[];this.attributes={};this.style={};this.dataset={};this.events={};}
 setAttribute(k,v){this.attributes[k]=v;}
 append(...items){this.children.push(...items);}
 replaceChildren(...items){this.children=items;}
 addEventListener(k,fn){this.events[k]=fn;}
 querySelectorAll(tag){return this.children.filter(x=>x.tagName===tag);}
}
const ids=["sedan-model","sedan-components","sedan-detail","sedan-layers","sedan-left","sedan-right","sedan-top","sedan-side","sedan-cabin","sedan-reset","sedan-opacity","sedan-zoom","sedan-interior","sedan-cutaway","sedan-labels","sedan-wire","sedan-explode","sedan-fullscreen","sedan-perspective","sedan-pan","sedan-filter","sedan-network-motion","sedan-profile","sedan-profile-note","sedan-solid"];
const elements=Object.fromEntries(ids.map(id=>[id,new Element(id)]));
const document={getElementById:id=>elements[id],createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag)};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..","..","site","assets","js","sedan.js"),"utf8"),{document});
assert.equal(elements["sedan-components"].children.length,44);
assert.equal(elements["sedan-layers"].children.length,8);
const model=elements["sedan-model"];
elements["sedan-profile"].onchange({target:{value:"edge"}});assert.equal(model.attributes["data-profile"],"edge");
elements["sedan-profile"].onchange({target:{value:"all"}});
elements["sedan-perspective"].onclick();assert.equal(elements["sedan-perspective"].attributes["aria-pressed"],"false");
elements["sedan-pan"].onclick();assert.equal(elements["sedan-pan"].attributes["aria-pressed"],"true");
elements["sedan-filter"].onchange({target:{value:"zarc"}});elements["sedan-filter"].onchange({target:{value:"all"}});
elements["sedan-wire"].onclick();assert.equal(elements["sedan-wire"].attributes["aria-pressed"],"true");
elements["sedan-explode"].onclick();assert.equal(elements["sedan-explode"].attributes["aria-pressed"],"true");
assert.ok(model.children.filter(e=>e.tagName==="polygon").length>300);
for(const id of ["sedan-left","sedan-right","sedan-top","sedan-side","sedan-cabin","sedan-reset"])elements[id].onclick();
elements["sedan-zoom"].oninput({target:{value:"160"}});
elements["sedan-cutaway"].onchange({target:{checked:false}});
elements["sedan-interior"].onchange({target:{checked:false}});
elements["sedan-labels"].onchange({target:{checked:false}});
elements["sedan-components"].children.find(e=>e.dataset.id==="ioc").events.click();
assert.equal(elements["sedan-detail"].children[0].textContent,"ZARC companion IOC");
for(const node of model.children)for(const value of Object.values(node.attributes))assert.ok(!/NaN|Infinity/.test(value));
// A controlled GPU contract fixture exercises buffer/camera submission and fallback,
// not actual graphics-driver behavior or pixel quality.
const gpuElements=Object.fromEntries([...ids,"sedan-gpu","sedan-engine"].map(id=>[id,new Element(id)]));
let draws=0,uploaded=0;
const gl={VERTEX_SHADER:1,FRAGMENT_SHADER:2,COMPILE_STATUS:3,LINK_STATUS:4,TRIANGLES:5,LINES:6,COLOR_BUFFER_BIT:7,BLEND:8,SRC_ALPHA:9,ONE_MINUS_SRC_ALPHA:10,ONE:11,DEPTH_TEST:12,ARRAY_BUFFER:13,DYNAMIC_DRAW:14,FLOAT:15,NO_ERROR:0,
 createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),getShaderParameter:()=>true,getProgramParameter:()=>true,getAttribLocation:()=>0,getUniformLocation:()=>({}),isContextLost:()=>false,getError:()=>0,
 bufferData:(_target,data)=>{assert.ok(data.length>100);assert.ok(Array.from(data).every(Number.isFinite));uploaded++;},drawArrays:(_kind,_first,count)=>{assert.ok(count>0);draws++;}};
for(const name of ["shaderSource","compileShader","deleteShader","attachShader","linkProgram","deleteProgram","viewport","clearColor","clear","enable","blendFuncSeparate","disable","useProgram","bindBuffer","enableVertexAttribArray","vertexAttribPointer","uniform3f","uniform4f","uniform2f"])gl[name]=()=>{};
gpuElements["sedan-gpu"].getContext=()=>gl;
const gpuDocument={getElementById:id=>gpuElements[id],createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag)};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..","..","site","assets","js","sedan.js"),"utf8"),{document:gpuDocument});
assert.ok(draws>0&&uploaded>0);
assert.equal(gpuElements["sedan-gpu"].hidden,false);
gpuElements["sedan-gpu"].events.webglcontextlost({preventDefault:()=>{}});
assert.equal(gpuElements["sedan-gpu"].hidden,true);
assert.ok(gpuElements["sedan-model"].children.filter(e=>e.tagName==="polygon").length>300);
console.log("Sedan geometry, GPU submission and fallback control contracts passed");
