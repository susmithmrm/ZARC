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
const ids=["sedan-model","sedan-components","sedan-detail","sedan-layers","sedan-left","sedan-right","sedan-top","sedan-side","sedan-cabin","sedan-reset","sedan-opacity","sedan-zoom","sedan-interior","sedan-cutaway","sedan-labels","sedan-wire","sedan-explode","sedan-fullscreen","sedan-perspective","sedan-pan","sedan-filter","sedan-network-motion","sedan-profile","sedan-profile-note","sedan-solid","sedan-showroom","sedan-paint","sedan-lighting","sedan-mesh-stats"];
const elements=Object.fromEntries(ids.map(id=>[id,new Element(id)]));
const document={getElementById:id=>elements[id],createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag)};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..","..","site","assets","js","sedan.js"),"utf8"),{document});
assert.equal(elements["sedan-components"].children.length,44);
assert.equal(elements["sedan-layers"].children.length,8);
const model=elements["sedan-model"];
elements["sedan-showroom"].onclick();assert.equal(model.attributes["data-showroom"],"true");
elements["sedan-paint"].onchange({target:{value:"#b6bbc3"}});elements["sedan-lighting"].onchange({target:{value:"1"}});
elements["sedan-showroom"].onclick();assert.equal(model.attributes["data-showroom"],"false");
elements["sedan-profile"].onchange({target:{value:"edge"}});assert.equal(model.attributes["data-profile"],"edge");
elements["sedan-profile"].onchange({target:{value:"all"}});
elements["sedan-perspective"].onclick();assert.equal(elements["sedan-perspective"].attributes["aria-pressed"],"false");
elements["sedan-pan"].onclick();assert.equal(elements["sedan-pan"].attributes["aria-pressed"],"true");
elements["sedan-filter"].onchange({target:{value:"zarc"}});elements["sedan-filter"].onchange({target:{value:"all"}});
elements["sedan-wire"].onclick();assert.equal(elements["sedan-wire"].attributes["aria-pressed"],"true");
elements["sedan-explode"].onclick();assert.equal(elements["sedan-explode"].attributes["aria-pressed"],"true");
assert.ok(model.children.filter(e=>e.tagName==="polygon").length>300);
// Pointer gestures belong to the pointer that started them. A second touch or
// a late move after capture loss must not rotate the model accidentally.
elements["sedan-pan"].onclick();
const captureIds=[];model.setPointerCapture=id=>captureIds.push(id);
const firstPolygon=()=>model.children.find(e=>e.tagName==="polygon").attributes.points;
let points=firstPolygon();
model.events.pointerdown({pointerId:1,button:0,clientX:10,clientY:10});
assert.deepEqual(captureIds,[1]);
model.events.pointerdown({pointerId:2,button:0,clientX:10,clientY:10});
model.events.pointermove({pointerId:2,clientX:80,clientY:10});assert.equal(firstPolygon(),points);
model.events.pointermove({pointerId:1,clientX:80,clientY:10});assert.notEqual(firstPolygon(),points);
model.events.lostpointercapture({pointerId:1});points=firstPolygon();
model.events.pointermove({pointerId:1,clientX:120,clientY:10});assert.equal(firstPolygon(),points);
model.events.pointerdown({pointerId:3,button:0,clientX:10,clientY:10});
model.events.pointermove({pointerId:3,clientX:60,clientY:10});points=firstPolygon();
model.events.pointercancel({pointerId:3});
model.events.pointermove({pointerId:3,clientX:100,clientY:10});assert.equal(firstPolygon(),points);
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
let draws=0,uploaded=0,largest=0;
const gl={VERTEX_SHADER:1,FRAGMENT_SHADER:2,COMPILE_STATUS:3,LINK_STATUS:4,TRIANGLES:5,LINES:6,COLOR_BUFFER_BIT:7,BLEND:8,SRC_ALPHA:9,ONE_MINUS_SRC_ALPHA:10,ONE:11,DEPTH_TEST:12,ARRAY_BUFFER:13,DYNAMIC_DRAW:14,FLOAT:15,NO_ERROR:0,DEPTH_BUFFER_BIT:16,LEQUAL:17,
 createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),getShaderParameter:()=>true,getProgramParameter:()=>true,getAttribLocation:()=>0,getUniformLocation:()=>({}),isContextLost:()=>false,getError:()=>0,
 bufferData:(_target,data)=>{assert.ok(data.length>100);assert.ok(Array.from(data).every(Number.isFinite));uploaded++;largest=Math.max(largest,data.length);},drawArrays:(_kind,_first,count)=>{assert.ok(count>0);draws++;}};
for(const name of ["shaderSource","compileShader","deleteShader","attachShader","linkProgram","deleteProgram","viewport","clearColor","clear","enable","blendFuncSeparate","disable","useProgram","bindBuffer","enableVertexAttribArray","vertexAttribPointer","uniform3f","uniform4f","uniform2f","uniform1f","depthMask","clearDepth","depthFunc"])gl[name]=()=>{};
gpuElements["sedan-gpu"].getContext=()=>gl;
const gpuDocument={getElementById:id=>gpuElements[id],createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag)};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..","..","site","assets","js","sedan.js"),"utf8"),{document:gpuDocument});
assert.ok(draws>0&&draws<=3&&uploaded>0&&largest<2000000);
assert.equal(gpuElements["sedan-gpu"].hidden,false);
gpuElements["sedan-gpu"].events.webglcontextlost({preventDefault:()=>{}});
assert.equal(gpuElements["sedan-gpu"].hidden,true);
assert.ok(gpuElements["sedan-model"].children.filter(e=>e.tagName==="polygon").length>300);
const meshContext={document:gpuDocument};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..","..","site","assets","js","sedan.js"),"utf8"),meshContext);
const obj=meshContext.zarcSedan.exportMesh(),lines=obj.split("\n"),vertices=lines.filter(l=>l.startsWith("v ")).map(l=>l.slice(2).split(" ").map(Number)),normals=lines.filter(l=>l.startsWith("vn ")).map(l=>l.slice(3).split(" ").map(Number)),triangles=lines.filter(l=>l.startsWith("f ")).map(l=>l.slice(2).split(" ").map(v=>v.split("//").map(Number)));
assert.ok(vertices.length>10000&&triangles.length>8000&&normals.length===vertices.length);
assert.ok(vertices.every(p=>p.length===3&&p.every(Number.isFinite)));
assert.ok(normals.every(p=>p.length===3&&p.every(Number.isFinite)&&Math.abs(Math.hypot(...p)-1)<.00001));
for(const triangle of triangles){
 assert.ok(triangle.length===3&&triangle.every(pair=>pair.length===2&&pair[0]===pair[1]&&pair[0]>=1&&pair[0]<=vertices.length));
 const [a,b,c]=triangle.map(pair=>vertices[pair[0]-1]),u=b.map((v,i)=>v-a[i]),v=c.map((n,i)=>n-a[i]);
 assert.ok(Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])>1e-10);
}
assert.match(obj,/not manufacturing CAD/);
console.log("Original concept mesh: "+vertices.length+" vertices, "+triangles.length+" nondegenerate triangles, unit normals");
console.log("Sedan smooth mesh, GPU submission, export and fallback contracts passed");
