import React from 'react';
import {createPortal} from 'react-dom';
import {TerminalCard,lineTokens} from './hero.js';
const h=React.createElement;
const snippets=[
 {name:'Python',file:'main.py',color:'#ffd27d',code:'def build(idea):\n    return idea + "!"\n\nprint(build("Mirae"))'},
 {name:'C++',file:'algo.cpp',color:'#83bfff',code:'int sum = 0;\nfor (int x : nums) {\n    sum += x;\n}'},
 {name:'C#',file:'App.cs',color:'#c5a4ff',code:'var app = "Desktop";\nConsole.WriteLine(app);'},
 {name:'Go',file:'main.go',color:'#78dce8',code:'func main() {\n    fmt.Println("Hello!")\n}'},
 {name:'PHP',file:'index.php',color:'#b9aeff',code:'<?php\n$name = "Shogird";\necho "Salom, $name!";'},
 {name:'Django',file:'views.py',color:'#81f2af',code:'def home(request):\n    return JsonResponse({\n        "ok": True\n    })'},
];
function CodeWindow({item,index,kind='ambient'}){return h('div',{className:'code-window code-window-'+kind,'aria-hidden':true,style:{'--tone':item.color,'--i':index}},h('div',{className:'code-window-bar'},h('span',{className:'window-dots'},'● ● ●'),h('span',null,item.file),h('b',null,item.name)),h('pre',null,item.code.split('\n').map((line,i)=>h('span',{className:'window-line',key:i},h('span',{className:'window-num'},i+1),h('code',null,lineTokens(line))))),h('div',{className:'window-footer'},'●  '+item.name,h('span',null,'UTF-8')));}
export function AmbientCodeCards({paused}){return h('div',{className:'ambient-code-field'+(paused?' motion-paused':''),'aria-hidden':true},Array.from({length:10},(_,i)=>h(CodeWindow,{key:i,item:snippets[i%snippets.length],index:i})));}
export function CodeRibbon({paused}){return h('section',{className:'code-ribbon'+(paused?' motion-paused':''),'aria-label':'Dasturlash olami'},h('div',{className:'code-ribbon-label'},h('span',null,'// DEVELOPER UNIVERSE'),h('span',null,'01 — 06')),h('div',{className:'code-ribbon-grid'},snippets.map((item,i)=>h(CodeWindow,{key:item.name,item,index:i,kind:'ribbon'}))));}
// A real Three.js CSS3DObject is the live HTML terminal. The WebGL scene is optional;
// it adds geometric ornaments, not a duplicate or non-interactive screenshot of the terminal.
export function DeveloperStudio({paused}){
 const stage=React.useRef(null),fallback=React.useRef(null),layers=React.useRef(null),host=React.useRef(null),motion=React.useRef(paused);
 const [ready,setReady]=React.useState(false);motion.current=paused;
 if(!host.current){host.current=document.createElement('div');host.current.className='studio-card-host';}
 React.useLayoutEffect(()=>{const mount=fallback.current,card=host.current;mount.appendChild(card);return()=>card.remove();},[]);
 React.useEffect(()=>{let disposed=false,cleanup=()=>{};const el=stage.current,card=host.current,mount=fallback.current,overlay=layers.current;
  const mq=matchMedia('(prefers-reduced-motion: reduce)');
  (async()=>{
   let THREE,CSS3DRenderer,CSS3DObject;
   try{[THREE,{CSS3DRenderer,CSS3DObject}]=await Promise.all([import('three'),import('three/addons/renderers/CSS3DRenderer.js')]);}catch{return;}
   if(disposed)return;
   let raf=0,visible=true,webgl=null,glScene=null,group=null,resources=[],obs=null,intersection=null,w=0,hh=0,phase=0,last=0,px=0,py=0,rx=0,ry=0,wasStill=false;
   const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(38,1,1,5000);const css=new CSS3DRenderer();css.domElement.className='studio-css-renderer';const obj=new CSS3DObject(card);scene.add(obj);overlay.appendChild(css.domElement);
   // Decorative real WebGL geometry; terminal stays fully functional without WebGL.
   try{const canvas=document.createElement('canvas');const context=canvas.getContext('webgl2',{alpha:true,antialias:true});if(context){webgl=new THREE.WebGLRenderer({canvas,context,alpha:true,antialias:true});webgl.setPixelRatio(Math.min(devicePixelRatio||1,1.5));webgl.setClearColor(0x000000,0);canvas.className='studio-webgl';overlay.prepend(canvas);glScene=new THREE.Scene();group=new THREE.Group();glScene.add(group);const material=new THREE.LineBasicMaterial({color:0x63e69b,transparent:true,opacity:.48});const muted=new THREE.LineBasicMaterial({color:0x3b9564,transparent:true,opacity:.34});resources.push(material,muted);const shapes=[[new THREE.IcosahedronGeometry(25,0),-.43,.36,material],[new THREE.OctahedronGeometry(19),.43,-.36,material],[new THREE.BoxGeometry(22,22,22),.44,.34,muted],[new THREE.TorusGeometry(1,.006,4,80),0,0,muted]];shapes.forEach(([g,x,y,m],i)=>{const edges=new THREE.EdgesGeometry(g);g.dispose();resources.push(edges);const mesh=new THREE.LineSegments(edges,m);mesh.userData={x,y,i};group.add(mesh);});}}catch{if(webgl){webgl.domElement.remove();webgl.dispose();webgl=null;}resources.forEach(r=>r.dispose());resources=[];group=null;}
   const draw=()=>{css.render(scene,camera);if(webgl&&glScene)webgl.render(glScene,camera);};
   function resize(){if(disposed)return;w=el.clientWidth;if(!w)return;card.style.width=Math.max(1,w-(w<430?28:64))+'px';const height=card.offsetHeight;hh=height+(w<430?42:78);if(el.style.height!==hh+'px')el.style.height=hh+'px';camera.aspect=w/hh;camera.position.z=hh/2/Math.tan(THREE.MathUtils.degToRad(camera.fov/2));camera.updateProjectionMatrix();css.setSize(w,hh);if(webgl){webgl.setSize(w,hh,false);group?.children.forEach(mesh=>{const {x,y,i}=mesh.userData;mesh.position.set(x*w,y*hh,-55);if(i===3){mesh.scale.set(w*.53,hh*.47,1);mesh.rotation.set(.25,.25,-.3);}});}draw();}
   const onMove=e=>{const r=el.getBoundingClientRect();px=(e.clientX-r.left)/r.width*2-1;py=(e.clientY-r.top)/r.height*2-1;};const onLeave=()=>{px=py=0;};
   const loop=t=>{raf=requestAnimationFrame(loop);const dt=Math.min((t-last)/1000,.05);last=t;if(!visible||document.hidden)return;const focus=card.contains(document.activeElement),still=motion.current||mq.matches||focus;const small=w<430;if(still&&wasStill&&Math.abs(rx)+Math.abs(ry)<.0004)return;wasStill=still;if(!still)phase+=dt;const targetX=still?0:(small?.018:.065)+py*(small?.018:.075);const targetY=still?0:(small?.035:-.115)+px*(small?.04:.13);rx+=(targetX-rx)*.1;ry+=(targetY-ry)*.1;obj.rotation.set(rx,ry,still?0:Math.sin(phase*.65)*.014);obj.position.y=still?0:Math.sin(phase*1.25)*(small?3:7);if(group&&!still)group.children.forEach((mesh,i)=>{if(i!==3){mesh.rotation.x=phase*.3+i;mesh.rotation.y=phase*.45+i;}});draw();};
   cleanup=()=>{cancelAnimationFrame(raf);obs?.disconnect();intersection?.disconnect();el.removeEventListener('pointermove',onMove);el.removeEventListener('pointerleave',onLeave);scene.remove(obj);css.domElement.remove();webgl?.domElement.remove();resources.forEach(r=>r.dispose());webgl?.dispose();card.style.cssText='';mount.appendChild(card);el.style.height='';};
   try{resize();setReady(true);obs=new ResizeObserver(resize);obs.observe(el);obs.observe(card);intersection=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;},{threshold:.01});intersection.observe(el);el.addEventListener('pointermove',onMove);el.addEventListener('pointerleave',onLeave);raf=requestAnimationFrame(loop);}catch{cleanup();cleanup=()=>{};setReady(false);}
  })();return()=>{disposed=true;cleanup();};
 },[]);
 return h('div',{className:'studio-shell'},h('div',{className:'studio-caption'},h('span',null,'◈  INTERACTIVE DEVELOPER STUDIO'),h('span',null,ready?'THREE.JS / 3D':'CODE WORKSPACE')),h('div',{ref:stage,className:'studio-stage'+(ready?' studio-ready':'')},h('div',{className:'studio-halo','aria-hidden':true}),h('div',{ref:fallback,className:'studio-static'}),h('div',{ref:layers,className:'studio-layers'}),createPortal(h(TerminalCard),host.current)),h('div',{className:'studio-caption studio-bottom'},h('span',null,'// Kod yozing. Yechim yarating.'),h('span',null,'01  /  BUILD YOUR FUTURE')));
}
