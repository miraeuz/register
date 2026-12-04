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
// These examples are normal, stationary content, never a background overlay.
export function CodeRibbon(){return h('section',{className:'code-ribbon','aria-label':'Dasturlash tillari namunalari'},h('div',{className:'code-ribbon-label'},h('span',null,'// KOD NAMUNALARI'),h('span',null,'01 — 06')),h('div',{className:'code-ribbon-grid'},snippets.map(item=>h('article',{key:item.name,className:'code-window code-window-ribbon',style:{'--tone':item.color}},h('div',{className:'code-window-bar'},h('span',null,item.file),h('b',null,item.name)),h('pre',{tabIndex:0,'aria-label':item.name+' kod namunasi'},item.code.split('\n').map((line,i)=>h('span',{className:'window-line',key:i},h('span',{className:'window-num','aria-hidden':true},i+1),h('code',null,lineTokens(line))))),h('div',{className:'window-footer'},item.name,h('span',null,'UTF-8'))))));}

// A CSS3DObject is the actual HTML terminal. The WebGL layer renders a separate
// circuit platform and orbit geometry in the same camera, behind the controls.
export function DeveloperStudio({paused}){
 const stage=React.useRef(null),fallback=React.useRef(null),layers=React.useRef(null),host=React.useRef(null),motion=React.useRef(paused),wake=React.useRef(()=>{});
 const [mode,setMode]=React.useState('static');motion.current=paused;
 if(!host.current){host.current=document.createElement('div');host.current.className='studio-card-host';}
 React.useLayoutEffect(()=>{const card=host.current;fallback.current.appendChild(card);return()=>card.remove();},[]);
 React.useEffect(()=>{wake.current();},[paused]);
 React.useEffect(()=>{
  let disposed=false,cleanup=()=>{};
  const el=stage.current,card=host.current,mount=fallback.current,overlay=layers.current;
  const mq=matchMedia('(prefers-reduced-motion: reduce)');
  (async()=>{
   let THREE,CSS3DRenderer,CSS3DObject;
   try{[THREE,{CSS3DRenderer,CSS3DObject}]=await Promise.all([import('three'),import('three/addons/renderers/CSS3DRenderer.js')]);}catch{return;}
   if(disposed)return;
   let raf=0,visible=true,webgl=null,glScene=null,world=null,resources=[],obs=null,intersection=null,w=0,hh=0,phase=0,last=0,px=0,py=0,rx=0,ry=0,floatY=0,roll=0,hasScene=false;
   const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(38,1,1,5000);
   let css,obj;
   try{css=new CSS3DRenderer();css.domElement.className='studio-css-renderer';obj=new CSS3DObject(card);scene.add(obj);overlay.appendChild(css.domElement);}catch{card.removeAttribute('style');mount.appendChild(card);return;}
   const disposeGL=()=>{if(webgl){webgl.domElement.remove();webgl.dispose();webgl=null;}resources.forEach(r=>r.dispose());resources=[];world=null;glScene=null;};
   const track=r=>{resources.push(r);return r;};
   const contextLost=e=>{e.preventDefault();disposeGL();if(!disposed){setMode('css');schedule();}};
   try{
    const canvas=document.createElement('canvas'),context=canvas.getContext('webgl2',{alpha:true,antialias:true});
    if(context){
     webgl=new THREE.WebGLRenderer({canvas,context,alpha:true,antialias:true,powerPreference:'low-power'});webgl.setPixelRatio(Math.min(devicePixelRatio||1,1.5));webgl.setClearColor(0x000000,0);canvas.className='studio-webgl';canvas.setAttribute('aria-hidden','true');overlay.prepend(canvas);canvas.addEventListener('webglcontextlost',contextLost,{once:true});
     glScene=new THREE.Scene();world=new THREE.Group();world.position.z=-65;glScene.add(world);
     const green=track(new THREE.LineBasicMaterial({color:0x7dffac,transparent:true,opacity:.64}));
     const muted=track(new THREE.LineBasicMaterial({color:0x479776,transparent:true,opacity:.4}));
     const glass=track(new THREE.MeshBasicMaterial({color:0x103e2c,transparent:true,opacity:.2,side:THREE.DoubleSide,depthWrite:false}));
     // A dimensional circuit frame under the terminal, with two offset edge layers.
     const frame=new THREE.Group();world.add(frame);frame.userData.kind='frame';
     for(const [z,m] of [[0,green],[-15,muted]]){const g=new THREE.BoxGeometry(1,1,12);const edges=track(new THREE.EdgesGeometry(g));g.dispose();const mesh=new THREE.LineSegments(edges,m);mesh.position.z=z;frame.add(mesh);}
     const plate=new THREE.Mesh(track(new THREE.PlaneGeometry(1,1)),glass);plate.position.z=-16;frame.add(plate);
     // Elliptic orbits and polygonal nodes, confined to the stage perimeter.
     const orbits=new THREE.Group();world.add(orbits);orbits.userData.kind='orbits';
     for(let i=0;i<2;i++){const points=Array.from({length:129},(_,j)=>{const a=j/128*Math.PI*2;return new THREE.Vector3(Math.cos(a),Math.sin(a),0)});const g=track(new THREE.BufferGeometry().setFromPoints(points));const ring=new THREE.Line(g,i?muted:green);ring.rotation.set(i?.45:-.45,i?-.15:.15,i?.55:-.35);orbits.add(ring);}
     const nodes=new THREE.Group();world.add(nodes);nodes.userData.kind='nodes';
     [[-.48,.39],[.48,.39],[-.48,-.39],[.48,-.39]].forEach(([x,y],i)=>{const g=i%2?new THREE.OctahedronGeometry(13):new THREE.IcosahedronGeometry(15,0);const edges=track(new THREE.EdgesGeometry(g));g.dispose();const mesh=new THREE.LineSegments(edges,i%2?green:muted);mesh.userData={x,y};nodes.add(mesh);});
     const dots=[];for(let i=0;i<36;i++){const a=i*Math.PI*2/36;dots.push(Math.cos(a),Math.sin(a),0);}const dg=track(new THREE.BufferGeometry());dg.setAttribute('position',new THREE.Float32BufferAttribute(dots,3));const dm=track(new THREE.PointsMaterial({color:0x9af7ba,size:3,transparent:true,opacity:.65,sizeAttenuation:false}));const points=new THREE.Points(dg,dm);points.userData.kind='points';world.add(points);
     hasScene=true;
    }
   }catch{disposeGL();}
   function draw(){if(disposed||!w||!hh)return;css.render(scene,camera);if(webgl&&glScene)webgl.render(glScene,camera);}
   function resize(){
    if(disposed)return;const width=el.clientWidth;if(!width)return;
    w=width;const inset=w<400?20:w<600?52:80;
    card.style.width=Math.max(1,w-inset)+'px';const height=card.offsetHeight;if(!height)return;
    hh=height+(w<400?58:104);el.style.height=hh+'px';
    camera.aspect=w/hh;camera.position.z=hh/2/Math.tan(THREE.MathUtils.degToRad(camera.fov/2));camera.updateProjectionMatrix();css.setSize(w,hh);
    if(webgl){webgl.setSize(w,hh,false);for(const group of world.children){switch(group.userData.kind){case 'frame':group.scale.set(w-inset+28,height+28,1);break;case 'orbits':group.children.forEach((ring,i)=>ring.scale.set(w*(i?.59:.57),hh*(i?.43:.46),1));break;case 'nodes':group.children.forEach(node=>node.position.set(node.userData.x*w,node.userData.y*hh,0));break;case 'points':group.scale.set(w*.49,hh*.46,1);break;}}}
    draw();schedule();
   }
   const resetPointer=()=>{px=py=0;schedule();};
   const onMove=e=>{if(e.pointerType==='touch')return;const r=el.getBoundingClientRect();px=Math.max(-1,Math.min(1,(e.clientX-r.left)/r.width*2-1));py=Math.max(-1,Math.min(1,(e.clientY-r.top)/r.height*2-1));schedule();};
   function schedule(){if(!disposed&&!raf&&visible&&!document.hidden)raf=requestAnimationFrame(loop);}
   function loop(t){
    raf=0;if(disposed||!visible||document.hidden)return;
    const dt=last?Math.min((t-last)/1000,.05):.016;last=t;
    // Keep the controls stable while a visitor is operating the editor.
    const focused=card.contains(document.activeElement),still=motion.current||mq.matches||focused,small=w<400;
    if(!still)phase+=dt;
    const blend=1-Math.exp(-dt*8),targetX=still?0:(small?.025:.085)+py*(small?.025:.095),targetY=still?0:(small?-.035:-.13)+px*(small?.045:.16);
    const targetYPos=still?0:Math.sin(phase*1.35)*(small?3:8),targetRoll=still?0:Math.sin(phase*.7)*.017;
    rx+=(targetX-rx)*blend;ry+=(targetY-ry)*blend;floatY+=(targetYPos-floatY)*blend;roll+=(targetRoll-roll)*blend;
    obj.rotation.set(rx,ry,roll);obj.position.y=floatY;
    if(world){for(const group of world.children){switch(group.userData.kind){case 'frame':group.rotation.set(rx*.65,ry*.65,roll);group.position.y=floatY*.55;break;case 'orbits':group.rotation.z=phase*.075;break;case 'nodes':group.children.forEach((node,i)=>{node.rotation.set(phase*.4+i,phase*.65+i,phase*.15);node.position.z=Math.sin(phase+i)*15;});break;case 'points':group.rotation.z=-phase*.045;break;}}}
    draw();if(!still||Math.abs(rx)+Math.abs(ry)+Math.abs(floatY)+Math.abs(roll)>.002)schedule();else last=0;
   }
   const visibility=()=>{if(document.hidden){cancelAnimationFrame(raf);raf=0;last=0;}else schedule();};
   const focusChanged=()=>schedule();
   wake.current=schedule;
   cleanup=()=>{cancelAnimationFrame(raf);raf=0;wake.current=()=>{};obs?.disconnect();intersection?.disconnect();el.removeEventListener('pointermove',onMove);el.removeEventListener('pointerleave',resetPointer);card.removeEventListener('focusin',focusChanged);card.removeEventListener('focusout',focusChanged);mq.removeEventListener('change',focusChanged);document.removeEventListener('visibilitychange',visibility);scene.remove(obj);css.domElement.remove();disposeGL();card.removeAttribute('style');mount.appendChild(card);el.style.height='';};
   try{
    // Render once before hiding the fallback, then observe size changes from language tabs.
    resize();setMode(hasScene?'webgl':'css');obs=new ResizeObserver(resize);obs.observe(el);obs.observe(card);
    if('IntersectionObserver' in window){intersection=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;if(visible){last=0;schedule();}else{cancelAnimationFrame(raf);raf=0;}},{threshold:.01});intersection.observe(el);}
    el.addEventListener('pointermove',onMove);el.addEventListener('pointerleave',resetPointer);card.addEventListener('focusin',focusChanged);card.addEventListener('focusout',focusChanged);mq.addEventListener('change',focusChanged);document.addEventListener('visibilitychange',visibility);schedule();
   }catch{cleanup();cleanup=()=>{};setMode('static');}
  })();return()=>{disposed=true;cleanup();};
 },[]);
 return h('div',{className:'studio-shell'},h('div',{className:'studio-caption'},h('span',null,'◈  DEVELOPER STUDIO'),h('span',null,mode==='webgl'?'INTERACTIVE / 3D':mode==='css'?'PERSPECTIVE / 3D':'CODE WORKSPACE')),h('div',{ref:stage,className:'studio-stage'+(mode!=='static'?' studio-ready':'')},h('div',{className:'studio-halo','aria-hidden':true}),h('div',{className:'studio-grid','aria-hidden':true}),h('div',{ref:fallback,className:'studio-static'}),h('div',{ref:layers,className:'studio-layers'}),createPortal(h(TerminalCard),host.current)),h('div',{className:'studio-caption studio-bottom'},h('span',null,'// LEARN. BUILD. REPEAT.'),h('span',null,'01 / DEVELOPER WORKSPACE')));
}
