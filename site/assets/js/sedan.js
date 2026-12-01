(()=>{"use strict";
const svg=document.getElementById("sedan-model");if(!svg)return;
const ns="http://www.w3.org/2000/svg", $=id=>document.getElementById(id);
const colors={Ethernet:"#43e0ee",Services:"#ca8cff",CAN:"#ffcb69",LIN:"#7de79a",IPC:"#81aaff",UART:"#b6a3ff",Sensor:"#b8dce6",Cloud:"#8bceff"};
const components=[
["host","Central SoC / ZARC Host",[0,0.40,0],"host","AAOS / SDV applications run on the application processor; trusted ZARC Host mediates typed intent, identity and observed outcomes.","Reference broker / generated gRPC tested; OEM host deployment open."],
["ioc","ZARC companion IOC",[.65,.35,0],"zarc","Independent MCU with native Zephyr for allocated local policy, health, wake and power coordination.","Simulator profile; physical power/reset integration open."],
["rt","Integrated RT island",[-.60,.36,0],"zarc","Optional on-SoC real-time core running ZARC + Zephyr using a selected IPC backend. Alternative to external ownership for the same resource.","Simulated IPC profile; actual SoC isolation open."],
["fl","ZARC front-left zone",[1.35,.30,-.68],"zarc","Local front-left I/O ownership and bounded service admission.","Proposed zone; physical hardware qualification open."],
["fr","ZARC front-right zone",[1.35,.30,.68],"zarc","Local front-right I/O ownership, sensors and body peripherals.","Proposed zone; physical hardware qualification open."],
["rl","ZARC rear-left zone",[-1.40,.30,-.68],"zarc","Local rear-left body I/O, switches and lighting.","Proposed zone; physical hardware qualification open."],
["rr","ZARC rear-right zone",[-1.40,.30,.68],"zarc","Local rear-right I/O and independent observations.","Proposed zone; physical hardware qualification open."],
["edge","ZARC intelligent edge",[-.65,.55,.78],"zarc","A small standalone Zephyr node close to its allocated sensor or peripheral; host optional.","Simulator autonomy tested; device-specific validation open."],
["fc","Front camera",[.93,1.26,0],"sensor","Forward vision; perception processed in an independently allocated compute domain.","Illustrative sensor."],
["rc","Rear camera",[-2.24,.72,0],"sensor","Rear visibility and parking perception.","Illustrative sensor."],
["lc","Left surround camera",[.53,.85,-1.03],"sensor","Surround-view input; selected sensor link to perception compute.","Illustrative sensor."],
["sc","Right surround camera",[.53,.85,1.03],"sensor","Surround-view input; selected sensor link to perception compute.","Illustrative sensor."],
["radar","Front radar",[2.32,.48,0],"sensor","Independent perception input; not a ZARC safety function.","Illustrative sensor."],
["lidar","Optional lidar",[.05,1.53,0],"sensor","Optional high-bandwidth perception sensor.","Illustrative sensor."],
["usf","Front ultrasonic",[2.31,.33,.63],"sensor","Close-range sensing through a selected local interface.","Illustrative sensor."],
["usr","Rear ultrasonic",[-2.30,.33,-.63],"sensor","Close-range rear sensing through a selected local interface.","Illustrative sensor."],
["gnss","GNSS / telematics",[-.95,1.44,0],"host","Positioning, connectivity, and fleet update coordination via approved gateway.","Proposed integration."],
["imu","IMU",[0,.24,-.34],"sensor","Motion and attitude observations; placement and time synchronization depend on vehicle design.","Illustrative sensor."],
["adas","ADAS compute",[1.03,.48,-.32],"host","Separate perception and driving functions with independent safety allocation.","Not qualified by ZARC."],
["cockpit","Digital cockpit",[.78,.92,0],"host","Vehicle UI and infotainment consume semantic services through the host.","OEM integration open."],
["hvac","HVAC",[.98,.60,.34],"device","Selected body and comfort service candidate.","Illustrative endpoint."],
["doorl","Left doors / windows",[.00,.65,-.94],"device","Local body I/O through an allocated zone.","Illustrative endpoint."],
["doorr","Right doors / windows",[.00,.65,.94],"device","Local body I/O through an allocated zone or smart edge.","Illustrative endpoint."],
["lightf","Front lights",[2.17,.57,-.72],"device","Benign indicator and lighting concept; no production light safety claim.","Illustrative endpoint."],
["lightr","Rear lights",[-2.21,.57,.72],"device","Local rear lighting and observed status.","Illustrative endpoint."],
["drive","Powertrain / inverter",[1.78,.36,0],"legacy","Independently allocated propulsion control, exposed only through approved service or gateway boundaries.","Not a qualified ZARC function."],
["battery","Battery management",[-.15,.14,.40],"legacy","Independently allocated battery supervision and energy management.","Not a qualified ZARC function."],
["brake","Brake ECU",[1.69,.25,.33],"legacy","Retains independently approved braking authority.","Not a qualified ZARC function."],
["steer","Steering ECU",[1.51,.25,-.33],"legacy","Retains independently approved steering authority.","Not a qualified ZARC function."],
["switch","Automotive Ethernet switch",[0.05,0.29,-0.55],"host","Selected switched backbone connecting application compute and zone controllers; isolation and QoS require an approved configuration.","Architecture candidate."],
["gateway","Vehicle network gateway",[0.84,0.26,-0.12],"legacy","Approved gateway separates legacy and independently allocated domains from high-level service intent.","Product-specific gateway required."],
["charge","Charging / onboard charger",[-1.85,0.35,0.23],"legacy","Independent charging and high-voltage energy domain.","Not a qualified ZARC function."],
["restraint","Restraint / airbag ECU",[0.48,0.24,0],"legacy","Independent occupant protection ECU; no ZARC actuation path is claimed.","Not a qualified ZARC function."],
["suspension","Chassis / suspension ECU",[-1.65,0.27,-0.28],"legacy","Separate chassis and suspension control allocation.","Not a qualified ZARC function."],
["seat","Seat / comfort controller",[-0.25,0.42,0.46],"device","Selected comfort endpoint, potentially hosted on a local intelligent edge node.","Candidate local service."],
["mirror","Mirror controller",[0.72,0.8,-0.99],"device","Local mirror and convenience functions; distinct from camera perception.","Candidate local service."],
["wiper","Wiper / washer ECU",[1.22,0.73,0.35],"device","Allocated visibility service; safety and availability require product validation.","Candidate local service."],
["tpms","Tire pressure receiver",[-1.53,0.5,0.34],"sensor","Receiver for wheel-mounted pressure measurements.","Illustrative sensor interface."],
["rearEdge","ZARC rear smart edge",[-1.92,0.46,-0.52],"zarc","Optional Zephyr-native local endpoint for allocated rear-body behavior.","Candidate smart-edge placement."],
["frontEdge","ZARC front smart edge",[1.92,0.55,0.46],"zarc","Optional Zephyr-native local endpoint near front peripherals.","Candidate smart-edge placement."],
["thermal","Thermal management ECU",[1.54,0.38,0.44],"legacy","Independent thermal control for battery/powertrain, where allocated.","Not a qualified ZARC function."],
["dcdc","DC/DC converter ECU",[-0.93,0.3,-0.37],"legacy","Independent low-voltage power supply and conversion domain.","Not a qualified ZARC function."],
["access","Access / keyless ECU",[-0.55,0.78,-0.83],"device","Approved access and authentication boundary; not raw actuator access.","Candidate body interface."],
["cloud","Fleet / cloud",[-2.75,1.95,-.2],"host","Managed OTA campaigns and telemetry via telematics, not a direct actuator command path.","Production fleet deployment open."]
].map(([id,name,pos,kind,description,maturity])=>({id,name,pos,kind,description,maturity}));
const byId=Object.fromEntries(components.map(c=>[c.id,c]));
// Z18 placement emphasis, not an allocation or deployed-identity assertion.
const profiles={
 edge:{ids:["edge","frontEdge","rearEdge","doorl","doorr","seat","wiper","lightf","lightr","usf","usr"],note:"Standalone edge · local function and optional host. Highlight only; not a deployed topology."},
 companion:{ids:["host","ioc","gateway","drive","brake","steer","battery","thermal","dcdc","cockpit"],note:"Domain / companion · independent MCU beside host and legacy coexistence; actual allocation open."},
 zone:{ids:["host","switch","gateway","fl","fr","rl","rr","edge","frontEdge","rearEdge","doorl","doorr","lightf","lightr","usf","usr","hvac"],note:"Centralized zonal · four conceptual zones; physical portfolio acceptance requires four admitted controllers."},
 island:{ids:["host","rt","adas","cockpit","switch","ioc"],note:"Heterogeneous real-time island · selected IPC and independent ownership; SoC isolation evidence open."},
 bench:{ids:["host","ioc","fl","fr","rl","rr","lightf","lightr","doorl","doorr","usf","usr","hvac","wiper","seat","imu"],note:"Planned bench · companion, front/rear zone groupings and benign I/O; no road-vehicle wiring or actual node identities."}
};
let profile="all",reportedObservations={};
// UI associations only. Do not infer sensor ownership or physical allocation.
const related={ioc:[1,2,3,47,49,50],host:[46,47,48,49,50],rt:[48],gateway:[46],doorl:[21,23,27,29,43,45],doorr:[22,24,28,30,44,45],lightf:[6,34,35,39,40],lightr:[36,37,39,40],hvac:[4,5,32,41],wiper:[7,33,42],usf:[8,9,12,13],usr:[10,11,14,15],seat:[31,38],steer:[20],frontEdge:[8,9,12,13,16,17],rearEdge:[10,11,14,15,18,19],access:[21,22,23,24,25,26,45]};
function isEmphasized(id){return profile==="all"||profiles[profile]?.ids.includes(id);}
function updateRelated(){
 const panel=$("sedan-related");if(!panel)return;
 const title=document.createElement("h4");title.textContent="Conceptually related signals · not physical binding";
 panel.replaceChildren(title);
 const ids=related[selected]||[];
 if(!ids.length){const p=document.createElement("p");p.textContent="No bench signal association defined for this reference component.";panel.append(p);}
 for(const n of ids){
  const id="BENCH-"+String(n).padStart(3,"0"),row=reportedObservations[id],b=document.createElement("button");
  b.type="button";b.textContent=id+" · "+(row?.name||"Unavailable")+" · "+(row?.value===undefined?"—":row.value+" "+row.unit)+" · "+(row?.displayQuality||row?.quality||"MISSING");
  b.addEventListener("click",()=>{const trend=$("twin-trend");if(trend){trend.value=id;trend.dispatchEvent(new Event("change"));}});panel.append(b);
 }
}
const links=[
["host","switch","Ethernet"],["switch","fl","Ethernet"],["switch","fr","Ethernet"],["switch","rl","Ethernet"],["switch","rr","Ethernet"],["switch","gateway","Ethernet"],["host","adas","Ethernet"],["host","gnss","Ethernet"],["host","ioc","UART"],["host","rt","IPC"],["host","cockpit","Services"],["host","fl","Services"],["host","rr","Services"],
["gateway","drive","CAN"],["gateway","brake","CAN"],["gateway","steer","CAN"],["gateway","battery","CAN"],["gateway","charge","CAN"],["gateway","suspension","CAN"],["gateway","thermal","CAN"],["gateway","dcdc","CAN"],["gateway","restraint","CAN"],["rl","rearEdge","LIN"],["fr","frontEdge","LIN"],["edge","seat","LIN"],["fl","mirror","LIN"],["frontEdge","wiper","LIN"],["rearEdge","access","LIN"],["rl","tpms","Sensor"],["fr","hvac","LIN"],["fl","doorl","LIN"],["rr","edge","LIN"],["edge","doorr","LIN"],["fl","lightf","LIN"],["rr","lightr","LIN"],
["adas","fc","Sensor"],["adas","rc","Sensor"],["adas","lc","Sensor"],["adas","sc","Sensor"],["adas","radar","Sensor"],["adas","lidar","Sensor"],["adas","imu","Sensor"],["fr","usf","Sensor"],["rl","usr","Sensor"],["gnss","cloud","Cloud"]];
const visible=new Set(Object.keys(colors));let yaw=-.62,pitch=.34,opacity=.18,zoom=1,focus=[0,.45,0],showInterior=true,cutaway=true,showLabels=true,selected="host",drag=null;
let wireframe=false,exploded=false,observations={},observationMode="simulation",componentFilter="all",pulse=false,perspective=true,panMode=false,panX=0,panY=0,showroom=false,paint="#526c83",lighting=0;
const kindColor={zarc:"#7bf6d7",host:"#65d9ff",sensor:"#d5ecf4",legacy:"#f2b971",device:"#a8b9cc"};
function el(tag,attrs={},text){const node=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,String(v));if(text!==undefined)node.textContent=text;return node;}
function project(point){const [x,y,z]=point.map((v,i)=>v-focus[i]);const c=Math.cos(yaw),s=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch);const u=x*c-z*s,d=x*s+z*c;const depth=d*a+y*b,k=perspective?7/(7-depth):1;return [480+panX+u*143*zoom*k,280+panY-(y*a-d*b)*143*zoom*k,depth];}
function polygon(points,attrs){return el("polygon",{points:points.map(p=>project(p).slice(0,2).join(",")).join(" "),...attrs});}
function stroke(points,color,width,dash){return el("polyline",{points:points.map(p=>project(p).slice(0,2).join(",")).join(" "),fill:"none",stroke:color,"stroke-width":width,"stroke-linecap":"round","stroke-linejoin":"round",...(dash?{"stroke-dasharray":dash}:{})});}
function ring(x,y,r,z){return Array.from({length:25},(_,i)=>{const a=i/24*Math.PI*2;return [x+Math.cos(a)*r,y+Math.sin(a)*r,z];});}
function faceDepth(points){return points.reduce((sum,p)=>sum+project(p)[2],0)/points.length;}
// Original procedural geometry: all positions are illustrative, not vehicle CAD.
const faces=[],details=[],wheelSpokes=[];
function face(p,fill,kind="interior",edge="#73818a",alpha=1,normals=null,material=null){faces.push({p,fill,kind,edge,alpha,normals,material});}
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=a=>{const n=Math.hypot(...a);return n>1e-10?a.map(v=>v/n):[0,1,0];};
function faceNormal(p){return unit(cross(sub(p[1],p[0]),sub(p[2],p[0])));}
// Original parametric styling surfaces, nominal metres. Not measured or certified CAD.
const MODEL={body:[[-2.46,.57,.32,.56],[-2.39,.76,.26,.65],[-2.20,.91,.23,.74],[-1.60,.98,.20,.82],[-1.25,1.00,.20,.81],[-.40,1.00,.20,.80],[.50,1.00,.20,.81],[1.24,.99,.20,.80],[1.64,.98,.21,.76],[2.12,.93,.24,.68],[2.37,.78,.28,.59],[2.42,.59,.32,.51]],
 cabin:[[-1.46,.77,.76,.80],[-1.15,.76,.78,1.03],[-.91,.73,.79,1.28],[-.63,.69,.79,1.42],[-.20,.69,.79,1.47],[.23,.68,.79,1.45],[.49,.72,.79,1.33],[.78,.78,.78,1.04],[1.03,.82,.77,.82]],
 wheel:{x:1.53,y:.39,z:1.00,radius:.40,width:.245}, revision:"zarc-original-studio-mesh-v2"};
function sampleProfile(rows,x){
 let i=0;while(i<rows.length-2&&x>rows[i+1][0])i++;
 const a=rows[i],b=rows[i+1],dx=b[0]-a[0],t=Math.max(0,Math.min(1,(x-a[0])/dx));
 return [1,2,3].map(k=>{
  const sec=(b[k]-a[k])/dx,prev=i? (a[k]-rows[i-1][k])/(a[0]-rows[i-1][0]):sec,next=i+2<rows.length?(rows[i+2][k]-b[k])/(rows[i+2][0]-b[0]):sec;
  const slope=(u,v)=>u*v>0?2*u*v/(u+v):0;
  const m0=slope(prev,sec),m1=slope(sec,next);
  const v=(2*t*t*t-3*t*t+1)*a[k]+(t*t*t-2*t*t+t)*dx*m0+(-2*t*t*t+3*t*t)*b[k]+(t*t*t-t*t)*dx*m1;
  return Math.max(Math.min(a[k],b[k]),Math.min(Math.max(a[k],b[k]),v));
 });
}
const spow=(v,n)=>Math.sign(v)*Math.pow(Math.abs(v),n);
function surfacePoint(rows,x,theta,body){
 const [w,lo,hi]=sampleProfile(rows,x),s=Math.sin(theta),q=Math.cos(theta);
 const z=w*spow(s,body?.48:.76)*(q>0?1-.12*q:1-.10*(-q));
 let y=(hi+lo)/2+(hi-lo)/2*spow(q,body?.60:.78);
 if(body&&q<0){
  const dist=Math.min(Math.abs(x-MODEL.wheel.x),Math.abs(x+MODEL.wheel.x)),arch=.445;
  if(dist<arch){const archY=MODEL.wheel.y+Math.sqrt(arch*arch-dist*dist),side=Math.min(1,Math.pow(Math.abs(s)*1.25,2));
   y=Math.max(y,Math.min(hi-.018,lo+(archY-lo)*side*(-q)**.25));}
 }
 return [x,y,z];
}
function smoothShell(rows,kind,fill,segments,around){
 const first=rows[0][0],last=rows[rows.length-1][0],body=kind==="body";
 const grid=[],norm=[];
 for(let i=0;i<=segments;i++){
  const x=first+(last-first)*i/segments;grid.push([]);norm.push([]);
  for(let k=0;k<around;k++)grid[i].push(surfacePoint(rows,x,k/around*Math.PI*2,body));
 }
 for(let i=0;i<=segments;i++)for(let k=0;k<around;k++){
  const tangent=sub(grid[i][(k+1)%around],grid[i][(k+around-1)%around]),long=sub(grid[Math.min(segments,i+1)][k],grid[Math.max(0,i-1)][k]);
  norm[i][k]=unit(cross(tangent,long));
 }
 for(let i=0;i<segments;i++)for(let k=0;k<around;k++){
  const n=(k+1)%around,theta=(k+.5)/around*Math.PI*2,x=first+(last-first)*(i+.5)/segments;
  const roof=!body&&x>-.72&&x<.38&&Math.cos(theta)>.72;
  const pillar=!body&&Math.abs(x+.38)<.045&&Math.abs(Math.sin(theta))>.70;
  const group=roof?"roof":pillar?"trim":kind,mat=body||roof?"paint":pillar?"trim":"glass";
  face([grid[i][k],grid[i][n],grid[i+1][n],grid[i+1][k]],roof?"#526c83":pillar?"#17232d":fill,group,"#78b6c8",1,[norm[i][k],norm[i][n],norm[i+1][n],norm[i+1][k]],mat);
 }
 face(grid[0].slice().reverse(),fill,kind,"#78b6c8",1,null,body?"paint":"glass");
 face(grid[segments],fill,kind,"#78b6c8",1,null,body?"paint":"glass");
}
function latheWheel(x,y,z,profile,color,mat,segments=40){
 const sign=Math.sign(z),rings=profile.map(([radius,offset])=>Array.from({length:segments},(_,i)=>{const a=i/segments*Math.PI*2;return [x+radius*Math.cos(a),y+radius*Math.sin(a),z+sign*offset];}));
 for(let i=0;i<rings.length-1;i++)for(let k=0;k<segments;k++){
  const n=(k+1)%segments,a=k/segments*Math.PI*2,b=n/segments*Math.PI*2;
  const [ra,za]=profile[i],[rb,zb]=profile[i+1],dr=rb-ra,dz=zb-za;
  const normal=theta=>unit([Math.cos(theta)*dz,Math.sin(theta)*dz,-sign*dr]);
  face([rings[i][k],rings[i][n],rings[i+1][n],rings[i+1][k]],color,"wheel","#42545d",1,[normal(a),normal(b),normal(b),normal(a)],mat);
 }
}
function box(x,y,z,l,h,w,fill,kind="interior",edge="#687b87"){
 const p=[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],[-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]].map(([a,b,c])=>[x+a*l/2,y+b*h/2,z+c*w/2]);
 const indices=[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]];
 indices.forEach((f,i)=>face(f.map(j=>p[j]),fill,kind,edge,i===1?1:.88));
}
function shell(sections,kind,fill){
 const rings=sections.map(([x,w,lo,hi])=>[[x,lo,-w*.80],[x,lo,w*.80],[x,lo+.14,w*.98],[x,hi-.13,w],[x,hi,w*.78],[x,hi,-w*.78],[x,hi-.13,-w],[x,lo+.14,-w*.98]]);
 for(let i=0;i<rings.length-1;i++)for(let j=0;j<8;j++)face([rings[i][j],rings[i][(j+1)%8],rings[i+1][(j+1)%8],rings[i+1][j]],fill,kind,"#a8c6d2");
 face(rings[0],fill,kind);face(rings[rings.length-1],fill,kind);
}
function cylinder(center,r,width,fill,kind="interior",segments=24){
 const [x,y,z]=center,near=ring(x,y,r,z+width/2),far=ring(x,y,r,z-width/2);
 face(near.slice(0,segments),fill,kind,"#70818b");face(far.slice(0,segments),fill,kind,"#70818b");
 for(let i=0;i<segments;i++)face([near[i],near[i+1],far[i+1],far[i]],fill,kind,"#263943",.95);
}
function detail(p,color,width=1.5,kind="interior"){details.push({p,color,width,kind});}
smoothShell(MODEL.body,"body","#526c83",68,24);
smoothShell(MODEL.cabin,"glass","#203b50",42,24);
// Structural floor, sill rails, axle and battery modules.
box(0,.19,0,4.25,.13,1.64,"#344752");
for(const z of [-.83,.83])box(0,.24,z,3.72,.20,.13,"#9daab1");
for(const x of [-1.53,1.53])box(x,.36,0,.16,.16,1.75,"#82909a");
for(let i=0;i<7;i++)for(const z of [-.33,.33])box(-1.0+i*.31,.32,z,.29,.17,.60,"#465c69","interior","#97a8b0");
box(1.91,.37,0,.54,.33,.77,"#697a83","interior","#adb8be");
for(let i=0;i<8;i++)box(1.69+i*.063,.56,0,.026,.045,.70,"#b4c4cb");
// Front seats with cushions, sculpted backs, head restraints, rails.
for(const z of [-.43,.43]){
 box(.12,.58,z,.61,.17,.56,"#5d6972");
 box(-.15,.84,z,.18,.59,.55,"#7a858e");
 box(-.17,1.16,z,.14,.20,.31,"#8f9ca4");
 for(const dz of [-.18,.18])box(.12,.44,z+dz,.64,.07,.055,"#a1b3bc");
 box(.20,.63,z-.27,.50,.12,.045,"#929ea6");
 box(.20,.63,z+.27,.50,.12,.045,"#929ea6");
}
// Rear bench, cabin console and dashboard.
box(-1.12,.58,0,.56,.17,1.42,"#626f78");
box(-1.39,.84,0,.18,.54,1.42,"#78848c");
for(const z of [-.48,0,.48])box(-1.41,1.14,z,.14,.16,.28,"#8a989f");
box(.05,.57,0,.95,.23,.25,"#293e49");
box(.77,.91,0,.34,.25,1.54,"#374c58");
box(.67,1.07,.0,.055,.30,.48,"#122f40","interior","#9de1f5");
box(.66,1.03,-.51,.055,.20,.40,"#143743","interior","#82c6d8");
for(let i=0;i<4;i++)detail([[.637,1.01+i*.036,-.19],[.637,1.01+i*.036,.19]],"#60c9e7",1.2);
const steering=Array.from({length:33},(_,i)=>[.58,.97+Math.sin(i/32*Math.PI*2)*.17,-.43+Math.cos(i/32*Math.PI*2)*.17]);
detail(steering,"#bccbd3",4.8);
detail([[.58,.97,-.60],[.58,.97,-.26]],"#a4b4be",3);
detail([[.58,.80,-.43],[.58,.97,-.43]],"#a4b4be",3);
// Pillars and roof rails remain recognizable with the skin removed.
for(const z of [-.76,.76]){
 detail([[-1.42,.80,z],[-.85,1.38,z*.86],[.40,1.40,z*.86],[1.0,.80,z]],"#b9c9d1",4.5,"frame");
 detail([[-2.20,.70,z],[-1.42,.80,z],[1,.80,z],[2.24,.60,z]],"#a8bec8",2.2,"frame");
 detail([[-.40,.80,z],[-.40,1.39,z*.86]],"#b5c8d0",2.7,"frame");
}
for(const x of [-1.53,1.53])for(const z of [-1.0,1.0]){
 // Rounded shoulder, sidewall, bead and barrel; retain a separate alloy face.
 latheWheel(x,.39,z,[[.28,-.125],[.35,-.125],[.385,-.106],[.40,-.075],[.40,.075],[.385,.106],[.35,.125],[.28,.125]],"#171e24","rubber");
 latheWheel(x,.39,z,[[.28,.12],[.295,.128],[.30,.139],[.283,.146],[.265,.137],[.25,.11]],"#99aeb9","metal");
 const s=Math.sign(z),outerZ=z+s*.135;
 const disk=ring(x,.39,.245,outerZ-s*.027).slice(0,24);
 face(disk,"#354550","wheel","#546771",1,null,"metal");
 for(let i=0;i<10;i++){
  const a=i/10*Math.PI*2,point=(r,theta,depth)=>[x+r*Math.cos(theta),.39+r*Math.sin(theta),outerZ+s*depth];
  face([point(.065,a-.25,.005),point(.25,a-.07,.002),point(.27,a+.055,.002),point(.085,a+.25,.005)],"#bccbd2","wheel","#687f8c",1,null,"metal");
 }
 face(ring(x,.39,.072,outerZ+s*.009).slice(0,24),"#9cabb6","wheel","#6b8795",1,null,"metal");
 const outer=z+(z>0?.151:-.151);
 wheelSpokes.push({x,z,outer,id:"BENCH-"+(x>0?(z<0?"016":"017"):(z<0?"018":"019"))});
 for(const radius of [.34,.40])detail(ring(x,.37,radius,outer),radius===.40?"#263d4a":"#607b8b",1.3,"wheel");
}
// Original exterior design details and wheel arch contours; not manufacturer CAD.
for(const z of [-1,1]){
 detail([[-2.25,.67,z*.84],[-1.3,.77,z*.98],[.4,.78,z],[1.35,.72,z*.98],[2.25,.59,z*.84]],"#9fc8d6",1.8,"body");
 for(const x of [-1.53,1.53])detail(Array.from({length:25},(_,i)=>[x+.46*Math.cos(i*Math.PI/24),.32+.46*Math.sin(i*Math.PI/24),z]),"#8eb6c4",1.7,"body");
 for(const x of [-.78,.44])detail([[x,.76,z*.96],[x,.38,z*.99]],"#6c9eac",1.1,"body");
 for(const x of [-.95,.25])box(x,.68,z*.995,.15,.035,.025,"#9eb8c2","body","#9bd9e8");
 box(.55,.93,z*.96,.24,.10,.24,"#799ba8","body","#b6d2dc");
 detail([[2.26,.55,z*.45],[2.34,.57,z*.74],[2.18,.64,z*.90]],"#c1edff",3,"body");
 detail([[-2.30,.57,z*.45],[-2.35,.58,z*.74],[-2.20,.69,z*.87]],"#db5b64",3,"body");
}
for(let i=0;i<9;i++)detail([[2.37,.35+i*.021,-.45],[2.37,.35+i*.021,.45]],"#527080",1.2,"body");
// Sculpted lower intake, light lenses and original trim pieces.
for(const s of [-1,1]){
 face([[2.42,.37,s*.12],[2.39,.49,s*.13],[2.34,.52,s*.48],[2.40,.39,s*.52]],"#111b23","trim","#263643",1,null,"trim");
 face([[2.38,.54,s*.42],[2.33,.63,s*.53],[2.22,.68,s*.84],[2.31,.57,s*.83]],"#b7e7fa","trim","#92c5d6",1,null,"lamp");
 face([[-2.41,.53,s*.40],[-2.35,.66,s*.53],[-2.22,.69,s*.84],[-2.34,.55,s*.80]],"#b93045","trim","#e97d86",1,null,"lamp");
 box(.54,.91,s*1.005,.24,.07,.19,"#526c83","trim","#a9c5d0");
}
box(2.40,.38,0,.045,.09,.76,"#151f29","trim","#51616c");
box(-2.41,.38,0,.05,.07,.85,"#151f29","trim","#51616c");
for(const c of components){
 if(c.kind==="zarc"||c.id==="host"||c.id==="adas"){
  const [x,y,z]=c.pos,l=c.id==="host"?.48:.28,w=c.id==="host"?.38:.23,h=c.id==="host"?.18:.11;
  box(x,y,z,l,h,w,"#647d8b","electronics","#b0d1db");
  for(let i=0;i<5;i++)box(x-l*.39+i*l*.195,y+h*.62,z,l*.075,h*.32,w*.86,"#b1c4cc","electronics","#d4e8ed");
  box(x,y-h*.56,z,l*1.04,.023,w*1.04,c.kind==="zarc"?"#22bca8":"#39bce9","electronics");
 }else if(c.kind==="sensor"){
  const [x,y,z]=c.pos;box(x,y,z,.105,.09,.10,"#76858d","electronics","#d3e7ee");
 }
}
function baseColor(f){return f.material==="paint"?paint:f.fill;}
function shade(f){
 const n=f.normals?unit(f.normals.reduce((a,b)=>a.map((v,i)=>v+b[i]),[0,0,0])):faceNormal(f.p);
 const light=.47+.53*Math.abs(n[0]*.34+n[1]*.87+n[2]*.35);
 return "#"+baseColor(f).slice(1).match(/../g).map(v=>Math.min(255,Math.round(parseInt(v,16)*light)).toString(16).padStart(2,"0")).join("");
}
// Native WebGL uses the same procedural scene, camera and face ordering as SVG.
// No remote scripts or model assets. SVG remains the accessible interaction layer.
const gpuCanvas=$("sedan-gpu"),engine=$("sedan-engine");
let gpu=null;
function setupGpu(){
 if(!gpuCanvas||typeof gpuCanvas.getContext!=="function")return null;
 const gl=gpuCanvas.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:true});
 if(!gl)return null;
 const shader=(type,source)=>{const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){gl.deleteShader(s);throw Error("shader compile");}return s;};
 const vs=shader(gl.VERTEX_SHADER,`attribute vec3 world; attribute vec4 rgba; attribute vec3 normal; attribute float material;
 uniform vec3 focus; uniform vec4 camera; uniform vec2 pan;
 varying vec4 color; varying vec3 nrm; varying vec3 viewDir; varying float mat;
 void main(){vec3 p=world-focus;float c=cos(camera.x),s=sin(camera.x),a=cos(camera.y),b=sin(camera.y);
 float u=p.x*c-p.z*s,d=p.x*s+p.z*c;float depth=d*a+p.y*b;float k=mix(1.0,7.0/(7.0-depth),camera.w);
 vec2 screen=vec2(480.0+pan.x+u*143.0*camera.z*k,280.0+pan.y-(p.y*a-d*b)*143.0*camera.z*k);
 float w=1.0/k;gl_Position=vec4((screen.x/480.0-1.0)*w,(1.0-screen.y/270.0)*w,-depth/8.0*w,w);
 vec3 eye=vec3(s*a,b,c*a);viewDir=normalize(eye*7.0-p*camera.w);nrm=normal;color=rgba;mat=material;}`);
 const fs=shader(gl.FRAGMENT_SHADER,`precision mediump float; varying vec4 color; varying vec3 nrm; varying vec3 viewDir; varying float mat; uniform float lighting;
 void main(){
 if(mat<-.5){gl_FragColor=color;return;}
 vec3 V=normalize(viewDir),N=normalize(nrm);if(dot(N,V)<0.0)N=-N;
 vec3 L=normalize(vec3(.35,.86,.37)),H=normalize(L+V),R=reflect(-V,N);
 float diffuse=max(0.0,dot(N,L)),fresnel=pow(1.0-max(0.0,dot(N,V)),4.0);
 float roof=smoothstep(.35,.92,R.y),stripe=exp(-pow((R.y-.42)*12.0,2.0))*(.45+.55*abs(R.x));
 float side=exp(-pow((R.z+.52)*8.0,2.0))*(.35+.65*max(0.0,R.y));
 vec3 env=mix(vec3(.12,.19,.28),vec3(.75,.85,.96),roof)+stripe*vec3(.80,.90,1.0)+side*vec3(.45,.65,.82);
 if(lighting>.5)env=mix(env,env*vec3(1.18,.88,.64),.8);
 if(lighting>1.5)env=mix(env,vec3(.12,.62,.86)*(roof+stripe+.22),.7);
 float gloss=pow(max(0.0,dot(N,H)),mat>2.5?72.0:36.0);vec3 col=color.rgb*(.28+.58*diffuse)+env*.07;
 if(mat>.5&&mat<1.5)col=color.rgb*(.29+.48*diffuse)+env*(.23+.40*fresnel)+gloss*.35;
 else if(mat>1.5&&mat<2.5)col=color.rgb*(.34+.20*diffuse)+env*(.22+.68*fresnel)+gloss*.28;
 else if(mat>2.5&&mat<3.5)col=color.rgb*(.25+.75*diffuse)+env*.30+gloss*.30;
 else if(mat>3.5&&mat<4.5)col=color.rgb*(.40+.45*diffuse)+gloss*.035;
 else if(mat>4.5&&mat<5.5)col=color.rgb*(.55+.50*diffuse)+env*.16;
 gl_FragColor=vec4(clamp(col,0.0,1.0),color.a);
 }`);
 const program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);gl.deleteShader(vs);gl.deleteShader(fs);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS)){gl.deleteProgram(program);throw Error("shader link");}
 const buffer=gl.createBuffer();if(!buffer)throw Error("buffer unavailable");
 return {gl,program,buffer,world:gl.getAttribLocation(program,"world"),rgba:gl.getAttribLocation(program,"rgba"),focus:gl.getUniformLocation(program,"focus"),camera:gl.getUniformLocation(program,"camera"),pan:gl.getUniformLocation(program,"pan"),normal:gl.getAttribLocation(program,"normal"),material:gl.getAttribLocation(program,"material"),lighting:gl.getUniformLocation(program,"lighting")};
}
function gpuStatus(active){
 if(gpuCanvas)gpuCanvas.hidden=!active;
 if(engine){const label=active?"WebGL · perspective scene / SVG interaction":"SVG · procedural fallback";if(engine.textContent!==label)engine.textContent=label;}
}
try{gpu=setupGpu();}catch(_error){gpu=null;}
if(gpuCanvas&&gpuCanvas.addEventListener){
 gpuCanvas.addEventListener("webglcontextlost",e=>{e.preventDefault();gpu=null;gpuStatus(false);render();});
 gpuCanvas.addEventListener("webglcontextrestored",()=>{try{gpu=setupGpu();}catch(_error){gpu=null;}render();});
}
const isSkin=f=>["body","glass","roof","trim"].includes(f.kind);
function faceStyle(f){
 const skin=isSkin(f);
 return {fill:wireframe?"#08232c":shade(f),"fill-opacity":wireframe?.035:skin?opacity*(f.kind==="glass"?(showroom?.88:.67):1):f.alpha,stroke:wireframe?"#55e7ff":f.edge,"stroke-opacity":showroom?0:wireframe?.52:skin?.13:.40,"stroke-width":skin?.65:.45};
}
function skipFace(f){const side=f.p.reduce((sum,p)=>sum+p[2],0)/f.p.length;return isSkin(f)&&cutaway&&Math.abs(side)>.38&&side*Math.cos(yaw)>0;}
const materialCodes={paint:1,glass:2,metal:3,rubber:4,lamp:5,trim:0};
function drawGpu(drawFaces){
 if(!gpu)return false;
 try{
  const {gl,program,buffer}=gpu;if(gl.isContextLost())return false;
  const scale=Math.min(2,Math.max(1,globalThis.devicePixelRatio||1)),w=Math.round(960*scale),h=Math.round(540*scale);
  if(gpuCanvas.width!==w)gpuCanvas.width=w;if(gpuCanvas.height!==h)gpuCanvas.height=h;
  const opaque=[],transparent=[],edges=[];
  const rgb=hex=>hex.slice(1).match(/../g).map(v=>parseInt(v,16)/255);
  const vertex=(target,p,col,alpha,normal,material)=>target.push(...p,...col,alpha,...normal,material);
  for(const f of drawFaces){if(skipFace(f))continue;const style=faceStyle(f),fill=rgb(wireframe?"#08232c":baseColor(f)),edge=rgb(style.stroke),normal=faceNormal(f.p),alpha=style["fill-opacity"],target=alpha>=.999?opaque:transparent,mat=wireframe?-1:materialCodes[f.material]??0;
   if(alpha>0)for(let i=1;i<f.p.length-1;i++)for(const n of [0,i,i+1])vertex(target,f.p[n],fill,alpha,f.normals?.[n]||normal,mat);
   if(style["stroke-opacity"]>0)for(let i=0;i<f.p.length;i++)for(const n of [i,(i+1)%f.p.length])vertex(edges,f.p[n],edge,style["stroke-opacity"],normal,-1);
  }
  const data=new Float32Array(opaque.length+transparent.length+edges.length);data.set(opaque);data.set(transparent,opaque.length);data.set(edges,opaque.length+transparent.length);
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
  gl.useProgram(program);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,data,gl.DYNAMIC_DRAW);
  for(const [index,count,offset] of [[gpu.world,3,0],[gpu.rgba,4,12],[gpu.normal,3,28],[gpu.material,1,40]]){gl.enableVertexAttribArray(index);gl.vertexAttribPointer(index,count,gl.FLOAT,false,44,offset);}
  gl.uniform3f(gpu.focus,...focus);gl.uniform4f(gpu.camera,yaw,pitch,zoom,perspective?1:0);gl.uniform2f(gpu.pan,panX,panY);gl.uniform1f(gpu.lighting,lighting);
  if(opaque.length)gl.drawArrays(gl.TRIANGLES,0,opaque.length/11);
  gl.depthMask(false);if(transparent.length)gl.drawArrays(gl.TRIANGLES,opaque.length/11,transparent.length/11);
  if(edges.length){if(wireframe)gl.disable(gl.DEPTH_TEST);gl.drawArrays(gl.LINES,(opaque.length+transparent.length)/11,edges.length/11);}
  gl.depthMask(true);
  return gl.getError()===gl.NO_ERROR;
 }catch(_error){return false;}
}
function render(){
 svg.replaceChildren(el("title",{},"Transparent sedan, selected component "+byId[selected].name));
 const defs=el("defs"),glow=el("filter",{id:"sedan-glow",x:"-50%",y:"-50%",width:"200%",height:"200%"});
 glow.append(el("feGaussianBlur",{stdDeviation:2.6}));defs.append(glow);svg.append(defs);
 const lift=(p,k)=>exploded?[p[0],p[1]+({body:.52,glass:.85,roof:.85,trim:.52,frame:.52,electronics:.30}[k]||0),p[2]]:p;
 const drawFaces=faces.filter(f=>showroom?isSkin(f)||f.kind==="wheel":showInterior||f.kind!=="interior").map(f=>({...f,p:f.p.map(p=>lift(p,f.kind))})).sort((a,b)=>faceDepth(a.p)-faceDepth(b.p));
 const gpuActive=drawGpu(drawFaces);gpuStatus(gpuActive);
 if(!gpuActive){
  for(let x=-3;x<=3;x++)svg.append(stroke([[x,0,-1.7],[x,0,1.7]],"#264452",.7));
  for(let z=-1.5;z<=1.5;z+=.5)svg.append(stroke([[-3,0,z],[3,0,z]],"#264452",.7));
  for(const f of drawFaces)if(!skipFace(f))svg.append(polygon(f.p,faceStyle(f)));
 }
 if(showroom){svg.append(el("text",{x:18,y:24,fill:"#c2dbe5","font-size":12,"font-family":"Arial,sans-serif"},"ZARC ORIGINAL CONCEPT / STUDIO LIGHTING / NOT OEM CAD"));return;}
 for(const d of details)if(showInterior||d.kind!=="interior")svg.append(stroke(d.p.map(p=>lift(p,d.kind)),wireframe?"#65ddfa":d.color,d.width));
 // Only synthetic mode uses a declared illustrative 48 pulses/revolution;
 // external raw counts do not imply road speed, steering ratio or wheel rotation.
 for(const wheel of wheelSpokes){
  const count=observations[wheel.id]?.value,offset=observationMode==="simulation"&&Number.isFinite(count)?count/48*Math.PI*2:0;
  for(let i=0;i<10;i++){const a=i*Math.PI/5+offset;svg.append(stroke([[wheel.x,.37,wheel.outer],[wheel.x+Math.cos(a)*.265,.37+Math.sin(a)*.265,wheel.outer]],wireframe?"#65ddfa":"#b8c8d0",2.7));}
 }
 // Bundled schematic cable paths along the floor rails, not electrical wiring specifications.
 if(visible.has("Ethernet")||visible.has("CAN"))for(const z of [-.67,.67])for(let i=0;i<3;i++){
  const color=i===2?colors.Ethernet:"#b87050";
  if(i===2&&!visible.has("Ethernet")||i!==2&&!visible.has("CAN"))continue;
  svg.append(stroke([[-2.1,.29,z+i*.022],[-1.4,.29,z+i*.022],[.1,.29,z+i*.022],[1.45,.29,z+i*.022],[2.05,.40,z+i*.022]],color,2));
 }
 for(const [a,b,kind] of links){if(!visible.has(kind))continue;if(!isEmphasized(a)||!isEmphasized(b))continue;if(componentFilter!=="all"&&byId[a].kind!==componentFilter&&byId[b].kind!==componentFilter)continue;const p=lift(byId[a].pos,"electronics"),q=lift(byId[b].pos,"electronics"),active=a===selected||b===selected;
 const route=kind==="Ethernet"?[p,[p[0],.25,p[2]],[q[0],.25,p[2]],[q[0],.25,q[2]],q]:[p,q];
 if(active){const halo=stroke(route,colors[kind],5);halo.setAttribute("filter","url(#sedan-glow)");halo.setAttribute("opacity",".55");svg.append(halo);} const linkDown=(kind==="CAN"&&observations["BENCH-046"]?.value===0)||(kind==="UART"&&observations["BENCH-047"]?.value===0);const line=stroke(route,linkDown?"#fb7185":colors[kind],active?3:1.4,linkDown?"3 7":pulse||kind==="Services"||kind==="Cloud"?"6 5":null);if(pulse&&!linkDown)line.setAttribute("class","schematic-pulse");svg.append(line);}
 for(const c of components.slice().filter(c=>componentFilter==="all"||c.kind===componentFilter||c.id===selected).filter(c=>isEmphasized(c.id)||c.id===selected).sort((a,b)=>project(a.pos)[2]-project(b.pos)[2])){
 const [x,y]=project(lift(c.pos,"electronics")),active=c.id===selected,large=c.kind==="zarc"||c.id==="host";const color=kindColor[c.kind];
 const g=el("g",{cursor:"pointer","data-component":c.id});g.append(el("title",{},c.name));
 g.append(el("circle",{cx:x,cy:y,r:active?12:large?8:5,fill:color,"fill-opacity":.15,stroke:color,"stroke-width":active?2.5:1.3}));
 g.append(el("rect",{x:x-(large?6:3),y:y-(large?5:3),width:large?12:6,height:large?10:6,rx:2,fill:color}));
 if(showLabels&&c.kind==="zarc"&&!active){const short={ioc:"IOC",rt:"RT island",fl:"FL zone",fr:"FR zone",rl:"RL zone",rr:"RR zone",edge:"Edge",frontEdge:"Front edge",rearEdge:"Rear edge"}[c.id];g.append(el("text",{x:x+10,y:y-10,fill:color,stroke:"#081c29","stroke-width":3,"paint-order":"stroke","font-size":11,"font-weight":700,"font-family":"Arial,sans-serif"},short));}
 g.addEventListener("click",()=>{if(!drag?.moved)select(c.id);});svg.append(g);
 }
 const chosen=byId[selected],[x,y]=project(lift(chosen.pos,"electronics")),labelX=Math.max(12,Math.min(720,x+24)),labelY=Math.max(22,Math.min(490,y-42));
 svg.append(el("path",{d:"M"+x+" "+y+" L"+labelX+" "+(labelY+15),stroke:kindColor[chosen.kind],"stroke-width":1.5,fill:"none"}));
 const group=el("g",{"pointer-events":"none"});group.append(el("rect",{x:labelX,y:labelY,width:228,height:32,rx:5,fill:"#102b39",stroke:kindColor[chosen.kind]}));group.append(el("text",{x:labelX+9,y:labelY+20,fill:"#f1ffff","font-size":13,"font-weight":700,"font-family":"Arial,sans-serif"},chosen.name));svg.append(group);
 // Overlays show observations, never inferred control commands.
 const v=id=>observations[id]?.value;
 const glowLine=(points,color)=>{const line=stroke(points,color,5);line.setAttribute("filter","url(#sedan-glow)");svg.append(line);svg.append(stroke(points,color,2.4));};
 for(const [id,x,z] of [["BENCH-034",2.3,-.68],["BENCH-035",2.3,.68],["BENCH-036",-2.3,-.68],["BENCH-037",-2.3,.68]])if(v(id)===1)glowLine([[x,.59,z-.12],[x,.59,z+.12]],x>0?"#c5fcff":"#ff6464");
 for(const [id,x,z] of [["BENCH-021",.5,-1],["BENCH-022",.5,1],["BENCH-023",-.45,-1],["BENCH-024",-.45,1]])if(v(id)===1){
  const p=[[x,.76,z],[x-.58,.76,z*1.48],[x-.58,.28,z*1.48],[x,.28,z]];
  svg.append(polygon(p,{fill:"#22d3ee","fill-opacity":.18,stroke:"#67e8f9","stroke-width":2,"data-signal":id}));
 }
 if(Number.isFinite(v("BENCH-033"))){const a=v("BENCH-033")*Math.PI/180;glowLine([[.87,1.02,0],[.87-.42*Math.sin(a),1.02,.42*Math.cos(a)]],"#a4f9ff");}
 for(const [id,x,z] of [["BENCH-012",2.35,-.65],["BENCH-013",2.35,.65],["BENCH-014",-2.35,-.65],["BENCH-015",-2.35,.65]])if(Number.isFinite(v(id))){
  const p=project([x+Math.sign(x)*Math.min(1.2,v(id)/2500),.35,z]);svg.append(el("circle",{cx:p[0],cy:p[1],r:8,stroke:"#7bf6d7","stroke-width":2,fill:"none"}));
 }
 if(v("BENCH-025")===1)glowLine([[-2.35,.72,-.68],[-2.1,1.15,-.68],[-2.1,1.15,.68],[-2.35,.72,.68]],"#67e8f9");
 if(v("BENCH-026")===1)glowLine([[2.35,.65,-.68],[2.05,1.10,-.68],[2.05,1.10,.68],[2.35,.65,.68]],"#67e8f9");
 for(const [id,x,z] of [["BENCH-027",.30,-.91],["BENCH-028",.30,.91],["BENCH-029",-.75,-.91],["BENCH-030",-.75,.91]])if(Number.isFinite(v(id))){
  const y=.78+.42*v(id)/100;svg.append(polygon([[x,.78,z],[x+.42,.78,z],[x+.42,y,z],[x,y,z]],{fill:"#38bdf8","fill-opacity":.28,stroke:"#67e8f9","stroke-width":1}));
 }
 for(const [id,x,z] of [["BENCH-016",1.53,-1.15],["BENCH-017",1.53,1.15],["BENCH-018",-1.53,-1.15],["BENCH-019",-1.53,1.15]])if(Number.isFinite(v(id))){
  const [px,py]=project([x,.37,z]);svg.append(el("text",{x:px,y:py+20,fill:"#f1ffff","font-size":10,"text-anchor":"middle"},v(id)+" pulses"));
 }
 if(Number.isFinite(v("BENCH-020"))){const a=Math.max(-Math.PI,Math.min(Math.PI,v("BENCH-020")*Math.PI/180));glowLine([[.58,.97,-.43],[.58,.97+.16*Math.cos(a),-.43+.16*Math.sin(a)]],"#facc15");}
 if(Number.isFinite(v("BENCH-032"))){const [x,y]=project([1.54,.58,.44]),fan=el("g",{"data-signal":"BENCH-032",transform:"translate("+x+" "+y+")"});fan.append(el("circle",{cx:0,cy:0,r:12,fill:"#102b39",stroke:"#67e8f9"}));const blades=el("g",{class:v("BENCH-032")>0?"fan-indicator":"",style:"animation-duration:"+Math.max(.4,Math.min(3,1200/Math.max(1,v("BENCH-032"))))+"s"});for(let i=0;i<4;i++){const a=i*Math.PI/2;blades.append(el("line",{x1:0,y1:0,x2:9*Math.cos(a),y2:9*Math.sin(a),stroke:"#a4f9ff","stroke-width":3}));}fan.append(blades);svg.append(fan);svg.append(el("text",{x:x+15,y:y+4,fill:"#67e8f9","font-size":12},v("BENCH-032")+" rpm (indicator)"));}
 if(v("BENCH-049")===0||v("BENCH-050")>0)svg.append(el("text",{x:18,y:486,fill:"#fb7185","font-size":13},"BENCH HEALTH / DIAGNOSTIC WARNING"));
 svg.append(el("text",{x:18,y:510,fill:"#7bf6d7","font-size":12,"font-family":"Arial,sans-serif"},observationMode.toUpperCase()+" · "+Object.keys(observations).length+" mapped values"));
 svg.append(el("text",{x:18,y:24,fill:"#a8c9d2","font-size":12,"font-family":"Arial,sans-serif"},"CONCEPT SEDAN  /  FRONT → +X  /  NOT A WIRING DIAGRAM"));
}
function select(id){exitShowroom();selected=id;const c=byId[id],detail=$("sedan-detail");detail.replaceChildren();for(const [tag,content] of [["h3",c.name],["p",c.description],["small",c.maturity]]){const e=document.createElement(tag);e.textContent=content;detail.append(e);}
 for(const b of $("sedan-components").querySelectorAll("button"))b.setAttribute("aria-pressed",String(b.dataset.id===id));updateRelated();render();}
for(const c of components){const b=document.createElement("button");b.type="button";b.textContent=c.name;b.dataset.id=c.id;b.style.borderLeft="3px solid "+kindColor[c.kind];b.addEventListener("click",()=>select(c.id));$("sedan-components").append(b);}
for(const [kind,color] of Object.entries(colors)){const label=document.createElement("label"),input=document.createElement("input"),name=document.createElement("span");input.type="checkbox";input.checked=true;input.style.accentColor=color;name.textContent=({Services:"SOME/IP / SDV services",CAN:"CAN / CAN FD",Sensor:"Sensor links",Cloud:"Fleet link"})[kind]||kind;name.style.color=color;label.append(input,name);$("sedan-layers").append(label);input.addEventListener("change",()=>{if(input.checked)visible.add(kind);else visible.delete(kind);render();});}
function view(a,b,z=1,f=[0,.45,0]){yaw=a;pitch=b;zoom=z;focus=f;panX=panY=0;$("sedan-zoom").value=Math.round(z*100);render();}
$("sedan-left").onclick=()=>{yaw-=.22;render();};$("sedan-right").onclick=()=>{yaw+=.22;render();};
$("sedan-top").onclick=()=>{perspective=false;const button=$("sedan-perspective");if(button)button.setAttribute("aria-pressed","false");view(0,1.56);};$("sedan-side").onclick=()=>view(0,.12,1.12);$("sedan-cabin").onclick=()=>view(-.35,.23,1.65,[.04,.70,0]);
$("sedan-reset").onclick=()=>{showroom=false;svg.setAttribute("data-showroom","false");const studio=$("sedan-showroom");if(studio)studio.setAttribute("aria-pressed","false");wireframe=exploded=panMode=false;const solid=$("sedan-solid");if(solid)solid.setAttribute("aria-pressed","false");perspective=true;const perspectiveButton=$("sedan-perspective"),panButton=$("sedan-pan");if(perspectiveButton)perspectiveButton.setAttribute("aria-pressed","true");if(panButton)panButton.setAttribute("aria-pressed","false");for(const id of ["sedan-wire","sedan-explode"]){const b=$(id);if(b)b.setAttribute("aria-pressed","false");}opacity=.18;showInterior=true;cutaway=true;showLabels=true;$("sedan-opacity").value=18;$("sedan-interior").checked=$("sedan-cutaway").checked=$("sedan-labels").checked=true;view(-.62,.34);};
$("sedan-opacity").oninput=e=>{exitShowroom();opacity=Number(e.target.value)/100;const solid=$("sedan-solid");if(solid)solid.setAttribute("aria-pressed","false");render();};$("sedan-zoom").oninput=e=>{zoom=Number(e.target.value)/100;render();};
$("sedan-interior").onchange=e=>{showInterior=e.target.checked;render();};$("sedan-cutaway").onchange=e=>{exitShowroom();cutaway=e.target.checked;render();};$("sedan-labels").onchange=e=>{showLabels=e.target.checked;render();};
const studio=$("sedan-showroom");if(studio)studio.onclick=()=>{showroom=!showroom;svg.setAttribute("data-showroom",String(showroom));studio.setAttribute("aria-pressed",String(showroom));if(showroom){wireframe=exploded=false;cutaway=false;opacity=1;for(const id of ["sedan-wire","sedan-explode"]){const b=$(id);if(b)b.setAttribute("aria-pressed","false");}$("sedan-opacity").value=100;$("sedan-cutaway").checked=false;view(-.70,.27,1.08);}else{opacity=.18;cutaway=true;$("sedan-opacity").value=18;$("sedan-cutaway").checked=true;render();}};
const colorControl=$("sedan-paint");if(colorControl)colorControl.onchange=e=>{if(/^#[0-9a-f]{6}$/i.test(e.target.value)){paint=e.target.value;render();}};
const lightControl=$("sedan-lighting");if(lightControl)lightControl.onchange=e=>{lighting=Math.max(0,Math.min(2,Number(e.target.value)||0));render();};
function exitShowroom(){if(!showroom)return;showroom=false;svg.setAttribute("data-showroom","false");if(studio)studio.setAttribute("aria-pressed","false");}
const solid=$("sedan-solid");if(solid)solid.onclick=()=>{exitShowroom();const enabled=opacity!==1||cutaway||wireframe;if(enabled){wireframe=exploded=false;for(const id of ["sedan-wire","sedan-explode"]){const b=$(id);if(b)b.setAttribute("aria-pressed","false");}}opacity=enabled?1:.18;cutaway=!enabled;$("sedan-opacity").value=opacity*100;$("sedan-cutaway").checked=cutaway;solid.setAttribute("aria-pressed",String(enabled));render();};
for(const [id,toggle] of [["sedan-wire",()=>wireframe=!wireframe],["sedan-explode",()=>exploded=!exploded]]){const b=$(id);if(b)b.onclick=()=>{exitShowroom();b.setAttribute("aria-pressed",String(toggle()));if(solid)solid.setAttribute("aria-pressed","false");render();};}
const perspectiveButton=$("sedan-perspective");if(perspectiveButton)perspectiveButton.onclick=()=>{perspective=!perspective;perspectiveButton.setAttribute("aria-pressed",String(perspective));render();};
const panButton=$("sedan-pan");if(panButton)panButton.onclick=()=>{panMode=!panMode;panButton.setAttribute("aria-pressed",String(panMode));};
const search=$("sedan-search");if(search)search.oninput=()=>{const q=search.value.toLowerCase();for(const b of $("sedan-components").querySelectorAll("button"))b.hidden=!byId[b.dataset.id].name.toLowerCase().includes(q);};
const profileControl=$("sedan-profile");if(profileControl)profileControl.onchange=e=>{profile=e.target.value in profiles?e.target.value:"all";svg.setAttribute("data-profile",profile);const note=$("sedan-profile-note");if(note)note.textContent=profiles[profile]?.note||"Reference placement overview · illustrative, not an admitted topology.";if(!isEmphasized(selected))select(profiles[profile].ids[0]);else render();};
const filter=$("sedan-filter");if(filter)filter.onchange=e=>{componentFilter=e.target.value;render();};
const motion=$("sedan-network-motion");if(motion)motion.onchange=e=>{pulse=e.target.checked;render();};
// Neutral mesh exchange: triangular surfaces in nominal metres, no tolerances or solid topology.
function exportMesh(){
 const lines=["# ZARC original concept visualization mesh; not manufacturing CAD","# Units: nominal metres, +X front, +Y up, +Z right","# Revision: "+MODEL.revision];let index=1,last="";
 for(const f of faces){
  if(f.kind!==last){lines.push("g "+f.kind);last=f.kind;}
  for(const p of f.p)lines.push("v "+p.map(v=>v.toFixed(6)).join(" "));
  for(let i=1;i<f.p.length-1;i++)lines.push("f "+[index,index+i,index+i+1].join(" "));
  index+=f.p.length;
 }
 return lines.join("\n")+"\n";
}
const exportButton=$("sedan-export-mesh");if(exportButton)exportButton.onclick=()=>{const blob=new Blob([exportMesh()],{type:"text/plain"}),url=URL.createObjectURL(blob),link=document.createElement("a");link.href=url;link.download="zarc-original-concept.obj";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
const stats=$("sedan-mesh-stats");if(stats)stats.textContent=faces.reduce((n,f)=>n+Math.max(0,f.p.length-2),0).toLocaleString("en-US")+" triangles · nominal geometry · not OEM CAD";
const full=$("sedan-fullscreen");if(full)full.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await svg.closest(".sedan-explorer").requestFullscreen();}catch(_error){full.textContent="Full screen unavailable";}};
let lastObservationKey="";globalThis.zarcSedan={exportMesh,observe:(mode,channels,reported=channels)=>{const key=JSON.stringify([mode,channels.map(c=>[c.id,c.value]),reported.map(c=>[c.id,c.value,c.displayQuality||c.quality,c.source])]);if(key===lastObservationKey)return;lastObservationKey=key;observationMode=mode;observations=Object.fromEntries(channels.map(c=>[c.id,c]));reportedObservations=Object.fromEntries(reported.map(c=>[c.id,c]));updateRelated();if(!showroom)render();}};
svg.addEventListener("keydown",e=>{if(!["ArrowLeft","ArrowRight","ArrowUp","ArrowDown","+","-","="].includes(e.key))return;e.preventDefault();if(e.key==="ArrowLeft")yaw-=.15;else if(e.key==="ArrowRight")yaw+=.15;else if(e.key==="ArrowUp")pitch=Math.min(1.56,pitch+.12);else if(e.key==="ArrowDown")pitch=Math.max(.08,pitch-.12);else zoom=Math.max(.75,Math.min(1.8,zoom+(e.key==="-"?-.10:.10)));$("sedan-zoom").value=Math.round(zoom*100);render();});
svg.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.max(.75,Math.min(1.8,zoom-e.deltaY*.001));$("sedan-zoom").value=Math.round(zoom*100);render();},{passive:false});
svg.addEventListener("pointerdown",e=>{drag={x:e.clientX,y:e.clientY,moved:false};});svg.addEventListener("pointermove",e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.abs(dx)+Math.abs(dy)>2){drag.moved=true;svg.setPointerCapture(e.pointerId);if(panMode){const rect=svg.getBoundingClientRect();const scale=960/Math.max(1,rect.width);panX=Math.max(-480,Math.min(480,panX+dx*scale));panY=Math.max(-270,Math.min(270,panY+dy*scale));}else{yaw+=dx*.008;pitch=Math.max(.08,Math.min(1.56,pitch+dy*.008));}drag.x=e.clientX;drag.y=e.clientY;render();}});svg.addEventListener("pointerup",()=>{drag=null;});svg.addEventListener("pointercancel",()=>{drag=null;});svg.addEventListener("pointerleave",()=>{if(!drag?.moved)drag=null;});select("host");
})();