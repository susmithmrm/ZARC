// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
const fields=["generation","now_ms","sequence","measured_ms","temperature_mc","input_quality","simulated_demand_permille","fault"];
const check=(v,m)=>{if(!v)throw Error(m)};
const int=(v,lo,hi)=>Number.isSafeInteger(v)&&v>=lo&&v<=hi;
export const MAX_ASSET=4*1024*1024;
const hash=(v,n)=>typeof v==="string"&&v.length===n&&/^[a-f0-9]+$/.test(v);
export function validateRecord(r){
  check(r&&typeof r==="object"&&!Array.isArray(r)&&[1,2].includes(r.schema),"record schema");
  const metadata=["schema","provider","scenario","binary_sha256","source_commit","controller","clock","limitations","frames","qualification_asserted"];
  if(r.schema===2)metadata.push("provider_details");
  check(Object.keys(r).length===metadata.length&&metadata.every(k=>Object.hasOwn(r,k)),"record fields");
  check(r.provider===(r.schema===1?"native-host-c-reference":"zephyr-native-sim")&&
    ["nominal","stale","invalid","duplicate"].includes(r.scenario)&&r.controller==="thermal-reference"&&
    r.clock==="logical-ms"&&r.qualification_asserted===false&&hash(r.source_commit,40)&&hash(r.binary_sha256,64),"record identity");
  check(r.limitations===(r.schema===1?"Logical time; no plant, device, physical timing, or safety correlation.":
    "Zephyr native_sim logical inputs; no physical plant, MCU timing, or safety correlation."),"record limits");
  if(r.schema===2)check(r.provider_details&&typeof r.provider_details==="object"&&!Array.isArray(r.provider_details)&&
    Object.keys(r.provider_details).length===3&&["board","zephyr_commit","manifest_sha256"].every(k=>Object.hasOwn(r.provider_details,k))&&
    r.provider_details.board==="native_sim/native/64"&&
    hash(r.provider_details.zephyr_commit,40)&&hash(r.provider_details.manifest_sha256,64),"native identity");
  check(Array.isArray(r.frames)&&r.frames.length>0&&r.frames.length<=120,"frame count");
  r.frames.forEach((f,i)=>{
    check(f&&Object.keys(f).length===fields.length&&fields.every(k=>Object.hasOwn(f,k)&&Number.isSafeInteger(f[k])),"frame fields/JS exact integer limit");
    check(f.generation===i&&int(f.now_ms,0,86400000)&&(i===0||f.now_ms>r.frames[i-1].now_ms)&&
      f.sequence>=0&&f.measured_ms>=0&&int(f.temperature_mc,-2147483648,2147483647)&&
      [0,1].includes(f.input_quality)&&[0,1000].includes(f.simulated_demand_permille)&&int(f.fault,0,9),"frame bounds");
  });return r;
}

const list=(v,max)=>{check(Array.isArray(v)&&v.length<=max,"geometry array bounds");return v};
const idx=(i,n)=>int(i,0,n-1);
// glTF extras are inert metadata; bound their shape and exclude special object keys.
function checkExtras(value,depth=0){
  check(depth<=4,"geometry extras depth");
  if(value===null||typeof value==="boolean")return;
  if(typeof value==="number"){check(Number.isFinite(value),"geometry extras number");return}
  if(typeof value==="string"){check(value.length<=512,"geometry extras string");return}
  check(typeof value==="object","geometry extras type");
  if(Array.isArray(value)){check(value.length<=32,"geometry extras count");for(const v of value)checkExtras(v,depth+1);return}
  const keys=Object.keys(value);check(keys.length<=32&&keys.every(k=>/^[A-Za-z0-9_.-]{1,64}$/.test(k)&&!["__proto__","prototype","constructor"].includes(k)),"geometry extras keys");
  for(const k of keys)checkExtras(value[k],depth+1);
}
const noExtra=(o,keys)=>{
  check(o&&typeof o==="object"&&!Array.isArray(o)&&Object.keys(o).every(k=>keys.includes(k)||k==="extras"),"unsupported geometry property: "+(o&&typeof o==="object"?Object.keys(o).filter(k=>!keys.includes(k)&&k!=="extras").join(","):"not object"));
  if(Object.hasOwn(o,"extras"))checkExtras(o.extras);
};
export function inspectAsset(buffer){
  check(buffer instanceof ArrayBuffer&&buffer.byteLength>0&&buffer.byteLength<=MAX_ASSET,"asset size");
  const view=new DataView(buffer);
  let raw,bin=0,glb=false;
  if(buffer.byteLength>=12&&view.getUint32(0,true)===0x46546c67){
    glb=true;check(view.getUint32(4,true)===2&&view.getUint32(8,true)===buffer.byteLength&&buffer.byteLength>=20,"GLB header");
    const length=view.getUint32(12,true);
    check(length>0&&length<=1024*1024&&length%4===0&&view.getUint32(16,true)===0x4e4f534a&&20+length<=buffer.byteLength,"GLB JSON chunk");
    raw=new TextDecoder("utf-8",{fatal:true}).decode(new Uint8Array(buffer,20,length));
    const at=20+length;
    if(at<buffer.byteLength){
      check(at+8<=buffer.byteLength&&view.getUint32(at+4,true)===0x004e4942,"GLB BIN chunk");
      bin=view.getUint32(at,true);check(bin%4===0&&at+8+bin===buffer.byteLength,"GLB BIN bounds");
    }
  }else{
    check(buffer.byteLength<=1024*1024,"glTF JSON size");
    raw=new TextDecoder("utf-8",{fatal:true}).decode(buffer);
  }
  const doc=JSON.parse(raw);
  noExtra(doc,["asset","scene","scenes","nodes","meshes","materials","buffers","bufferViews","accessors"]);
  check(doc.asset?.version==="2.0","glTF version");
  const buffers=list(doc.buffers,1);check(buffers.length===1,"one geometry buffer required");
  const b=buffers[0];noExtra(b,["byteLength","uri","name"]);check(int(b.byteLength,1,MAX_ASSET),"buffer length");
  if(glb)check(b.uri===undefined&&bin>=b.byteLength&&bin-b.byteLength<=3,"embedded GLB buffer");
  else{
    check(typeof b.uri==="string"&&/^data:application\/(octet-stream|gltf-buffer);base64,[A-Za-z0-9+/]+={0,2}$/.test(b.uri),"only embedded binary URI permitted");
    check(atob(b.uri.split(",")[1]).length===b.byteLength,"embedded buffer length");
  }
  const views=list(doc.bufferViews,256), accessors=list(doc.accessors,256);
  for(const v of views){
    noExtra(v,["buffer","byteOffset","byteLength","byteStride","target","name"]);
    check(v.buffer===0&&int(v.byteOffset??0,0,b.byteLength)&&int(v.byteLength,1,b.byteLength)&&
      (v.byteOffset??0)+v.byteLength<=b.byteLength&&
      (v.byteStride===undefined||int(v.byteStride,4,252)&&v.byteStride%4===0),"buffer view bounds");
  }
  const types={SCALAR:1,VEC2:2,VEC3:3,VEC4:4},bytes={5121:1,5123:2,5125:4,5126:4};
  let total=0;
  for(const a of accessors){
    noExtra(a,["bufferView","byteOffset","componentType","count","type","min","max","normalized","name"]);
    check(idx(a.bufferView,views.length)&&Object.hasOwn(types,a.type)&&Object.hasOwn(bytes,a.componentType)&&int(a.count,1,100000),"accessor type/count");
    total+=a.count;check(total<=300000,"total accessor elements");
    const v=views[a.bufferView],unit=bytes[a.componentType],width=types[a.type]*unit,offset=a.byteOffset??0,stride=v.byteStride??width;
    check(int(offset,0,v.byteLength)&&offset%unit===0&&(v.byteOffset??0)%unit===0&&stride>=width&&
      stride%unit===0&&offset+(a.count-1)*stride+width<=v.byteLength,"accessor bounds");
    for(const k of ["min","max"])if(a[k]!==undefined)check(Array.isArray(a[k])&&a[k].length===types[a.type]&&a[k].every(x=>Number.isFinite(x)&&Math.abs(x)<=1000000),"accessor metadata");
  }
  const materials=list(doc.materials??[],32);
  for(const m of materials){
    noExtra(m,["name","pbrMetallicRoughness","doubleSided","alphaMode","alphaCutoff","emissiveFactor"]);
    if(m.pbrMetallicRoughness)noExtra(m.pbrMetallicRoughness,["baseColorFactor","metallicFactor","roughnessFactor"]);
  }
  const meshes=list(doc.meshes,64);
  for(const m of meshes){
    noExtra(m,["name","primitives"]);
    for(const p of list(m.primitives,16)){
      noExtra(p,["attributes","indices","material","mode"]);
      check(p.mode===undefined||p.mode===4,"triangles only");
      noExtra(p.attributes,["POSITION","NORMAL","TEXCOORD_0","COLOR_0"]);
      check(idx(p.attributes.POSITION,accessors.length)&&accessors[p.attributes.POSITION].type==="VEC3"&&
        accessors[p.attributes.POSITION].componentType===5126,"position accessor");
      for(const a of Object.values(p.attributes))check(idx(a,accessors.length)&&accessors[a].count===accessors[p.attributes.POSITION].count,"attribute accessor");
      if(p.indices!==undefined)check(idx(p.indices,accessors.length)&&accessors[p.indices].type==="SCALAR"&&[5121,5123,5125].includes(accessors[p.indices].componentType),"index accessor");
      if(p.material!==undefined)check(idx(p.material,materials.length),"material index");
    }
  }
  const nodes=list(doc.nodes,128), parents=new Array(nodes.length).fill(0);
  for(const n of nodes){
    noExtra(n,["name","mesh","children","matrix","translation","rotation","scale"]);
    if(n.mesh!==undefined)check(idx(n.mesh,meshes.length),"mesh index");
    for(const [k,len] of [["matrix",16],["translation",3],["rotation",4],["scale",3]])if(n[k]!==undefined)
      check(Array.isArray(n[k])&&n[k].length===len&&n[k].every(x=>Number.isFinite(x)&&Math.abs(x)<=10000),"node transform");
    check(!(n.matrix&&(n.translation||n.rotation||n.scale)),"ambiguous transforms");
    for(const c of list(n.children??[],128)){check(idx(c,nodes.length)&&++parents[c]===1,"node reference/parent");}
  }
  const scenes=list(doc.scenes,1);check(scenes.length===1&&(doc.scene??0)===0,"single scene");
  noExtra(scenes[0],["name","nodes"]);
  const seen=new Set();
  function visit(i,depth){check(depth<32&&!seen.has(i)&&idx(i,nodes.length),"cyclic or deep geometry");seen.add(i);for(const c of nodes[i].children??[])visit(c,depth+1)}
  for(const root of list(scenes[0].nodes,128)){check(idx(root,nodes.length)&&parents[root]===0,"scene root");visit(root,0)}
  check(seen.size===nodes.length&&nodes.length>0&&meshes.length>0,"disconnected or empty geometry");
  return {glb,doc};
}
