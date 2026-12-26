// 3D-комната за большим окном. Сборка: npm install && npm run build
import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const rnd=(s=>()=>((s=Math.imul(s^s>>>15,s|1))^(s+=Math.imul(s^s>>>7,s|61)),((s^s>>>14)>>>0)/2**32))(2027);
const canvas=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t};
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
const Z=8; // фасад

window.openRoom=function(host,{still=false}={}){
 const r=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
 r.setPixelRatio(Math.min(devicePixelRatio,2));r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.15;
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;host.append(r.domElement);
 const sc=new T.Scene();sc.background=new T.Color('#0f2145');
 const pm=new T.PMREMGenerator(r),env=pm.fromScene(new RoomEnvironment(),.04);sc.environment=env.texture;sc.environmentIntensity=.13;pm.dispose();
 const cam=new T.PerspectiveCamera(55,1,.1,60);
 const mat=(color,o={})=>new T.MeshStandardMaterial({color,roughness:.8,...o});
 const add=(g,m,x=0,y=0,z=0,p=sc)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
 const box=(w,h,d,m,x,y,z,p)=>add(new T.BoxGeometry(w,h,d),m,x,y,z,p);
 const ball=(R,m,x,y,z,p)=>add(new T.SphereGeometry(R,24,16),m,x,y,z,p);
 const glow=canvas(64,64,(c)=>{const g=c.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'#fff');g.addColorStop(.18,'#ffffffcc');g.addColorStop(.45,'#ffffff30');g.addColorStop(1,'#fff0');c.fillStyle=g;c.fillRect(0,0,64,64)});
 const halo=(color,size,x,y,z,p=sc)=>{const s=new T.Sprite(new T.SpriteMaterial({map:glow,color,blending:T.AdditiveBlending,depthWrite:false,transparent:true}));s.scale.setScalar(size);s.position.set(x,y,z);p.add(s);return s};

 // комната
 const wood=canvas(512,512,(c)=>{for(let i=0;i<8;i++){c.fillStyle=`hsl(${20+rnd()*6} 42% ${23+rnd()*8}%)`;c.fillRect(i*64,0,64,512);c.fillStyle='#0004';c.fillRect(i*64,0,3,512);c.fillRect(i*64,rnd()*500,64,3);for(let k=0;k<9;k++){c.fillStyle='#0000000f';c.fillRect(i*64+rnd()*60,0,2,512)}}});
 wood.wrapS=wood.wrapT=T.RepeatWrapping;wood.repeat.set(3,3);
 const paper=canvas(256,256,(c)=>{c.fillStyle='#285064';c.fillRect(0,0,256,256);c.strokeStyle='#3a6a7c';c.lineWidth=4;for(const[x,y]of[[64,64],[192,192]])for(let a=0;a<6;a++){c.save();c.translate(x,y);c.rotate(a*Math.PI/3);c.beginPath();c.moveTo(0,0);c.lineTo(0,-38);c.moveTo(-10,-32);c.lineTo(0,-22);c.lineTo(10,-32);c.stroke();c.restore()}});
 paper.wrapS=paper.wrapT=T.RepeatWrapping;paper.repeat.set(7,4);
 const wall=mat('#fff',{map:paper}),cream=mat('#f3e3cc'),brown=mat('#5b3325'),gold=mat('#e8b04a',{metalness:.9,roughness:.25,envMapIntensity:4});
 const fl=add(new T.PlaneGeometry(10,12),mat('#fff',{map:wood,roughness:.5}),0,0,2);fl.rotation.x=-Math.PI/2;
 add(new T.PlaneGeometry(10,5.4),wall,0,2.7,-3);
 for(const s of[-1,1]){const w=add(new T.PlaneGeometry(12,5.4),wall,s*5,2.7,2);w.rotation.y=-s*Math.PI/2}
 const ce=add(new T.PlaneGeometry(10,12),mat('#bda58c'),0,5.4,2);ce.rotation.x=Math.PI/2;
 box(10,.32,.1,cream,0,.16,-2.95);box(10,.2,.16,cream,0,5.28,-2.92);
 const rug=add(new T.CylinderGeometry(2.5,2.5,.04,64),mat('#8e2840',{roughness:1}),0,.02,.1);
 for(const[a,b]of[[2.15,2.28],[1.7,1.76]]){const g=add(new T.RingGeometry(a,b,64),mat('#f0d9b0'),0,.045,.1);g.rotation.x=-Math.PI/2;g.castShadow=false}

 // камин
 const F=new T.Group();F.position.set(-3.1,0,-2.5);sc.add(F);
 const brick=canvas(256,256,(c)=>{c.fillStyle='#d8bfae';c.fillRect(0,0,256,256);for(let y=0;y<8;y++)for(let x=-1;x<4;x++){c.fillStyle=`hsl(${8+rnd()*8} 48% ${34+rnd()*10}%)`;c.fillRect(x*64+(y%2)*32+3,y*32+3,58,26)}});
 brick.wrapS=brick.wrapT=T.RepeatWrapping;const bm=mat('#fff',{map:brick});
 box(.5,1.6,.9,bm,-.85,.8,0,F);box(.5,1.6,.9,bm,.85,.8,0,F);box(2.2,.45,.9,bm,0,1.75,0,F);box(1.2,1.6,.1,mat('#20110f'),0,.8,-.4,F);
 box(2.5,.14,1.1,brown,0,2.04,.03,F);box(1.6,3.3,.6,bm,0,3.75,-.15,F);box(2.4,.08,1.5,mat('#4a3a3a'),0,.04,.3,F);
 for(const[x,a]of[[-.2,.3],[.2,-.3],[0,.1]]){const l=add(new T.CylinderGeometry(.08,.08,.85,10),brown,x,.18+(x?0:.14),0,F);l.rotation.set(0,a,Math.PI/2)}
 const flameT=canvas(64,128,(c)=>{const g=c.createLinearGradient(0,128,0,0);g.addColorStop(0,'#fff3b0');g.addColorStop(.4,'#ffa22e');g.addColorStop(1,'#e8380f00');c.fillStyle=g;c.beginPath();c.moveTo(32,2);c.bezierCurveTo(44,50,62,70,56,104);c.quadraticCurveTo(32,136,8,104);c.bezierCurveTo(2,70,28,50,32,2);c.fill()});
 const flames=[-.28,0,.28,-.12,.15].map((x,i)=>{const m=new T.Mesh(new T.PlaneGeometry(.4,.8),new T.MeshBasicMaterial({map:flameT,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));m.geometry.translate(0,.4,0);m.position.set(x,.2,.02+i*.05);F.add(m);return m});
 const fireHalo=halo('#ff8a30',2.6,0,.6,.5,F),fire=new T.PointLight('#ff8330',14,9,1.6);fire.position.set(-3,1,-1.4);sc.add(fire);
 for(const[x,c]of[[-.7,'#b8324a'],[0,'#2f6b55'],[.7,'#b8324a']]){const k=new T.Group();k.position.set(x,1.92,.62);F.add(k);box(.2,.4,.1,mat(c),0,-.2,0,k);box(.32,.16,.1,mat(c),.06,-.42,0,k);box(.26,.12,.14,mat('#fff'),0,0,0,k)}
 const candles=[[-3.95,2.11,-2.3],[-3.65,2.11,-2.4],[-2.3,2.11,-2.35]].map(([x,y,z],i)=>{const h=.3+i%2*.14;add(new T.CylinderGeometry(.06,.06,h,16),cream,x,y+h/2,z);const f=halo('#ffb347',.42,x,y+h+.08,z);halo('#fff',.12,x,y+h+.07,z);return f});

 // окно в ночь и часы
 const night=canvas(256,384,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#12285a');g.addColorStop(1,'#6f9bd0');c.fillStyle=g;c.fillRect(0,0,w,h);c.fillStyle='#fff2cc';c.beginPath();c.arc(180,80,26,0,7);c.fill();c.fillStyle='#e4eef8';c.beginPath();c.ellipse(90,400,220,100,0,0,7);c.fill();c.fillStyle='#24485a';for(const x of[40,95,215])for(let k=0;k<3;k++){c.beginPath();c.moveTo(x,220+k*28);c.lineTo(x+22+k*7,275+k*28);c.lineTo(x-22-k*7,275+k*28);c.fill()}});
 const W=new T.Group();W.position.set(3,2.6,-2.93);sc.add(W);
 add(new T.PlaneGeometry(1.7,2.4),new T.MeshBasicMaterial({map:night}),0,0,0,W);
 for(const[w,h,x,y]of[[2,.14,0,1.25],[2.2,.16,0,-1.27],[.14,2.5,-.9,0],[.14,2.5,.9,0],[.07,2.4,0,0],[1.7,.07,0,.3]])box(w,h,.16,cream,x,y,.08,W);
 for(const s of[-1,1])for(let i=0;i<4;i++)add(new T.CylinderGeometry(.09,.13,3,10),mat('#a92f48'),s*(1.0+i*.13),-.05,.2,W);
 const clockT=canvas(256,256,(c)=>{c.fillStyle='#fff6e3';c.fillRect(0,0,256,256);c.translate(128,128);c.fillStyle=c.strokeStyle='#2b1a33';c.font='bold 30px Georgia';c.textAlign='center';c.textBaseline='middle';for(let i=1;i<13;i++)c.fillText(i,Math.sin(i*Math.PI/6)*98,-Math.cos(i*Math.PI/6)*98);c.lineCap='round';for(const[a,l,w]of[[-2.5,52,10],[-30,80,6]]){const q=a*Math.PI/180;c.lineWidth=w;c.beginPath();c.moveTo(0,0);c.lineTo(Math.sin(q)*l,-Math.cos(q)*l);c.stroke()}});
 const cl=new T.Group();cl.position.set(1.25,3.75,-2.9);sc.add(cl);const rim=add(new T.CylinderGeometry(.48,.48,.1,48),gold,0,0,0,cl);rim.rotation.x=Math.PI/2;add(new T.CircleGeometry(.42,48),mat('#fff',{map:clockT}),0,0,.06,cl);

 // ёлка
 const TR=new T.Group();TR.position.set(0,0,-.2);sc.add(TR);
 add(new T.CylinderGeometry(.13,.17,.8,12),brown,0,.4,0,TR);add(new T.CylinderGeometry(.42,.34,.42,32),mat('#a92f48',{roughness:.4}),0,.23,0,TR);
 const H=3.5,B=.62,rad=t=>(1-t)*1.38*(.8+.2*(1-(t*7)%1))+.05;
 const n=2600,tuft=mergeGeometries(Array.from({length:17},(_,i)=>{const g=new T.ConeGeometry(.0125,.2,3,1,true);g.translate(0,.1,0);g.rotateZ(i===16?0:.75);g.rotateY(i*2.4);g.translate(0,i*.021,0);return g}));const im=new T.InstancedMesh(tuft,mat('#fff',{roughness:.9}),n),o=new T.Object3D(),up=new T.Vector3(0,1,0),col=new T.Color();
 for(let i=0;i<n;i++){const t=1-Math.sqrt(1-(i+.5)/n*.985),a=i*2.39996,R=rad(t)*(.45+.55*Math.sqrt(rnd()));o.position.set(Math.cos(a)*R*.86,B+t*H,Math.sin(a)*R*.86);o.quaternion.setFromUnitVectors(up,new T.Vector3(Math.cos(a),-.3+t*1.1+(rnd()-.5)*.5,Math.sin(a)).normalize());o.scale.setScalar((.85+rnd()*.45)*(1-.4*t));o.updateMatrix();im.setMatrixAt(i,o.matrix);im.setColorAt(i,col.setHSL(.37+rnd()*.05,.5,.09+rnd()*.12))}
 im.castShadow=im.receiveShadow=true;TR.add(im);
 const core=add(new T.ConeGeometry(1,3.4,24),mat('#10291f'),0,B+1.65,0,TR);core.scale.set(.95,1,.95);
 const balls=[];const bc=['#d0283f','#e9b04a','#e9eef5','#2f7f9a','#d0283f','#e9b04a'];
 for(let i=0;i<54;i++){const t=.03+.85*(1-Math.sqrt(1-(i+.5)/54)),a=i*2.39996+.5,R=rad(t)+.17,b=ball(.075+rnd()*.05,mat(bc[i%6],{metalness:.75,roughness:.14,envMapIntensity:5}),Math.cos(a)*R,B+t*H,Math.sin(a)*R,TR);balls.push(b)}
 const L=230,lp=new Float32Array(L*3),lc=new Float32Array(L*3),lh=[],base=[];const cs=['#ffd070','#ffd070','#ff5a4a','#ffd070','#6fd0ff','#ffe6b0'].map(c=>new T.Color(c));
 for(let i=0;i<L;i++){const t=.96*(1-Math.sqrt(1-i/L)),a=t*46,R=rad(t)+.2-.08*t;lp.set([Math.cos(a)*R,B+t*H,Math.sin(a)*R],i*3);lh.push(t);base.push(cs[i%6])}
 const lg=new T.BufferGeometry();lg.setAttribute('position',new T.BufferAttribute(lp,3));lg.setAttribute('color',new T.BufferAttribute(lc,3));
 const pts=size=>new T.PointsMaterial({size,map:glow,vertexColors:true,transparent:true,blending:T.AdditiveBlending,depthWrite:false});
 TR.add(new T.Points(lg,pts(.42)));
 const ss=new T.Shape();for(let i=0;i<10;i++){const a=i*Math.PI/5,R=i%2?.13:.31;ss[i?'lineTo':'moveTo'](Math.sin(a)*R,Math.cos(a)*R)}
 const sg=new T.ExtrudeGeometry(ss,{depth:.05,bevelSize:.02,bevelThickness:.03,bevelSegments:2});sg.translate(0,0,-.025);
 const star=add(sg,mat('#f0b84c',{metalness:.6,roughness:.3,emissive:'#ffb52e',emissiveIntensity:0}),0,B+H+.2,0,TR),sh=halo('#ffc65a',2,0,B+H+.2,.1,TR);
 const treeL=new T.PointLight('#ffc070',0,12,1.5);treeL.position.set(.6,2.5,2.1);sc.add(treeL);

 // подарки, мандарины, кот
 const gift=(x,z,w,h,c,rb,ry)=>{const g=new T.Group();g.position.set(x,.04,z);g.rotation.y=ry;sc.add(g);const m=mat(rb,{roughness:.35});box(w,h,w,mat(c,{roughness:.55}),0,h/2,0,g);box(w+.02,h+.02,.09,m,0,h/2,0,g);box(.09,h+.02,w+.02,m,0,h/2,0,g);for(const s of[-1,1]){const t=add(new T.TorusGeometry(.1,.032,8,20),m,s*.1,h+.07,0,g);t.scale.y=.65;t.rotation.z=s*.4}};
 gift(-.95,.95,.62,.5,'#f0e2cb','#b8283f',.3);gift(.02,1.35,.4,.32,'#b8283f','#f2c35c',-.35);gift(.95,.8,.56,.72,'#28667a','#f0e2cb',-.25);gift(1.5,.2,.5,.36,'#e0a640','#a92f48',.5);
 const bowl=add(new T.CylinderGeometry(.36,.2,.18,32),mat('#eee',{roughness:.3}),.62,.13,1.85);
 for(const[x,y,z]of[[-.16,.13,.1],[.16,.13,.1],[0,.13,-.16],[.01,.31,.02]]){ball(.145,mat('#f5851f',{roughness:.5}),x,y,z,bowl).scale.y=.88;const lf=ball(.05,mat('#3f7a3f'),x+.04,y+.13,z,bowl);lf.scale.set(1.3,.3,.7)}
 const cat=new T.Group();cat.position.set(-.78,.05,1.95);cat.rotation.y=.35;sc.add(cat);const fur=mat('#d9853b',{roughness:1}),fw=mat('#fbeedd',{roughness:1});
 const body=ball(.36,fur,0,.2,0,cat);body.scale.set(1.25,.62,.9);const hd=new T.Group();hd.position.set(.36,.24,.2);cat.add(hd);ball(.19,fur,0,0,0,hd);const mz=ball(.08,fw,.02,-.05,.14,hd);mz.scale.set(1.2,.75,.8);ball(.02,mat('#8a3a3a'),.02,-.02,.21,hd);
 for(const s of[-1,1]){add(new T.ConeGeometry(.075,.15,4),fur,s*.11,.18,0,hd);const e=add(new T.TorusGeometry(.032,.008,6,12,Math.PI),mat('#2b1a33'),s*.075,.02,.172,hd);e.rotation.z=Math.PI}
 const tail=add(new T.TorusGeometry(.42,.065,10,30,2.6),fur,0,.09,.02,cat);tail.rotation.set(-Math.PI/2,0,2.9+Math.PI);

 // гирлянда под потолком
 const gp=[],gb=[];for(let s=0;s<4;s++)for(let i=0;i<13;i++){const u=i/13;gp.push(-5+s*2.5+u*2.5,5-Math.sin(u*Math.PI)*.5,-2.7);gb.push(cs[(s*13+i)%6])}
 const gg=new T.BufferGeometry(),gc=new Float32Array(gp.length);gg.setAttribute('position',new T.Float32BufferAttribute(gp,3));gg.setAttribute('color',new T.BufferAttribute(gc,3));sc.add(new T.Points(gg,pts(.4)));

 // фасад с раскрывающимся окном
 const FW=1.7,FY0=.75,FY1=4.6,fs=new T.Shape();fs.moveTo(-14,-10);fs.lineTo(14,-10);fs.lineTo(14,14);fs.lineTo(-14,14);const ho=new T.Path();ho.moveTo(-FW,FY0);ho.lineTo(FW,FY0);ho.lineTo(FW,FY1);ho.lineTo(-FW,FY1);fs.holes.push(ho);
 const face=new T.Group();sc.add(face);const bt=brick.clone();bt.repeat.set(.55,.55);bt.needsUpdate=true;
 add(new T.ExtrudeGeometry(fs,{depth:.3,bevelEnabled:false}),mat('#e08a92',{map:bt}),0,0,Z,face);
 const white=mat('#fff',{roughness:.6});
 for(const[w,h,x,y]of[[3.9,.24,0,FY1+.1],[.24,4,-FW-.1,2.68],[.24,4,FW+.1,2.68]])box(w,h,.24,cream,x,y,Z+.36,face);
 box(4.3,.16,.7,cream,0,FY0-.06,Z+.55,face);for(let i=0;i<13;i++){const b=ball(.24,white,-1.95+i*.325,FY0+.07,Z+.6,face);b.scale.set(1.3,.5+rnd()*.4,1.2)}
 for(let i=0;i<11;i++){const b=ball(.2,white,-1.8+i*.36,FY1+.24,Z+.42,face);b.scale.set(1.4,.6+rnd()*.3,.8)}
 const frost=canvas(256,256,(c)=>{const g=c.createRadialGradient(128,128,50,128,128,180);g.addColorStop(0,'#cfe6ff18');g.addColorStop(1,'#eaf5ffdd');c.fillStyle=g;c.fillRect(0,0,256,256)});
 const sash=[-1,1].map(s=>{const p=new T.Group();p.position.set(s*FW,0,Z+.3);face.add(p);const c=-s*FW/2,h=FY1-FY0,y=(FY0+FY1)/2;
  for(const[w,hh,x,yy]of[[FW,.13,c,FY0+.07],[FW,.13,c,FY1-.07],[.13,h,-s*.065,y],[.13,h,-s*(FW-.065),y],[FW,.07,c,y+.65],[FW,.07,c,y-.65],[.07,h,c,y]])box(w,hh,.1,cream,x,yy,0,p);
  const g=add(new T.PlaneGeometry(FW,h),new T.MeshBasicMaterial({map:frost,transparent:true,depthWrite:false}),c,y,0,p);g.castShadow=g.receiveShadow=false;
  const wr=add(new T.TorusGeometry(.4,.11,10,36),mat('#2f6b4a',{roughness:1}),c,y+.1,.12,p);wr.castShadow=false;for(let i=0;i<9;i++)ball(.055,mat(i%3?'#d0283f':'#f2c35c',{roughness:.3}),c+Math.cos(i*.7)*.4,y+.1+Math.sin(i*.7)*.4,.23,p);return p});

 // свет
 sc.add(new T.HemisphereLight('#9dbbe8','#5a3020',.5));
 const key=new T.SpotLight('#ffcf9a',26,16,.75,.8,1.3);key.position.set(2.8,5,4.6);key.target.position.set(-.2,.8,-.6);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.bias=-.0006;key.shadow.normalBias=.03;sc.add(key,key.target);
 const moon=new T.DirectionalLight('#a9c8ff',1.3);moon.position.set(-3,7,16);sc.add(moon);

 // снег: снаружи перед фасадом и за окном комнаты
 const flakes=(n,x0,x1,y0,y1,z0,z1,size)=>{const p=new Float32Array(n*3);for(let i=0;i<n;i++)p.set([x0+rnd()*(x1-x0),y0+rnd()*(y1-y0),z0+rnd()*(z1-z0)],i*3);const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));const m=new T.Points(g,new T.PointsMaterial({size,map:glow,transparent:true,depthWrite:false}));sc.add(m);return dt=>{for(let i=1;i<n*3;i+=3){p[i]-=dt*(.35+i%7*.05);if(p[i]<y0)p[i]=y1}g.attributes.position.needsUpdate=true}};
 const snows=[flakes(260,-6,6,-2,8,Z+.8,Z+6,.13),flakes(45,2.2,3.8,1.45,3.75,-2.9,-2.87,.08)];

 let lit=-1,from=0,burst=0,yaw=0,pitch=0,ty=0,tp=0,down=null,t=0,last=0,raf,dead=false,asp=1;
 const size=()=>{const w=host.clientWidth||1,h=host.clientHeight||1;r.setSize(w,h);asp=w/h;cam.aspect=asp;cam.setViewOffset(w,h,0,h*(asp<1?.13:.09),w,h);cam.updateProjectionMatrix()};
 const ro=new ResizeObserver(size);ro.observe(host);size();
 const tick=ms=>{if(dead)return;const dt=Math.min(.05,(ms-last)/1000||0);last=ms;t+=dt;
  const op=still?1:ease((t-.7)/2),go=still?1:ease((t-1.2)/3.2),k=Math.tan(cam.fov*Math.PI/360)*2;
  sash[0].rotation.y=-op*1.95;sash[1].rotation.y=op*1.95;
  const need=Math.min(7.5,Math.max(5.7/k,3.6/(k*asp))),start=Z+Math.max(4.9/k,4.3/(k*asp));
  yaw+=(ty-yaw)*.08;pitch+=(tp-pitch)*.08;
  const sway=still?0:Math.sin(t*.35)*.05*go,D=need*Math.cos(pitch),z1=-.2+Math.cos(yaw+sway)*D;
  cam.position.set(Math.sin(yaw+sway)*D*go,2.35+Math.sin(pitch)*need*go+(1-go)*.35,start+(z1-start)*go);cam.lookAt(0,2.25+(1-go)*.42,(1-go)*Z-.2*go);
  face.visible=cam.position.z>Z-.2;
  const f=still?1:1+Math.sin(t*11)*.08+Math.sin(t*17.3)*.07;fire.intensity=14*f;fireHalo.material.opacity=.5*f;
  flames.forEach((m,i)=>{m.scale.set(1-.1*Math.sin(t*6+i),.75+i%3*.16+(still?0:Math.sin(t*(8+i)+i*2)*.14),1)});candles.forEach((c,i)=>c.scale.setScalar(.42+(still?0:Math.sin(t*9+i*3)*.03)));
  const e=lit<0?-1:still?2:(t-lit)/2.6;burst*=.96;
  for(let i=0;i<L;i++){const on=e<0?0:ease((e-lh[i])*7),v=on*(still?1.2:.95+.45*Math.sin(t*2.2+i*1.7)+burst*1.5),c=base[i];lc[i*3]=c.r*v;lc[i*3+1]=c.g*v;lc[i*3+2]=c.b*v}lg.attributes.color.needsUpdate=true;
  for(let i=0;i<gb.length;i++){const v=e<0?.12:.12+ease(e-.8)*(still?.7:.5+.4*Math.sin(t*1.8+i*2.1));gc[i*3]=gb[i].r*v;gc[i*3+1]=gb[i].g*v;gc[i*3+2]=gb[i].b*v}gg.attributes.color.needsUpdate=true;
  const s=ease((e-1)*3);star.material.emissiveIntensity=s*1.6;sh.material.opacity=s*(.75+burst*.4);sh.scale.setScalar(1.6+burst*1.2);treeL.intensity=ease(e)*(5+burst*9);key.intensity=20-ease(e)*5;
  if(!still)snows.forEach(q=>q(dt));r.render(sc,cam);if(t>4)r.shadowMap.autoUpdate=false;raf=requestAnimationFrame(tick)};
 raf=requestAnimationFrame(tick);
 const el=r.domElement;el.style.touchAction='none';
 el.onpointerdown=e=>{down=[e.clientX,e.clientY,ty,tp,0];el.setPointerCapture(e.pointerId)};
 el.onpointermove=e=>{if(!down)return;const dx=e.clientX-down[0],dy=e.clientY-down[1];down[4]=Math.max(down[4],Math.hypot(dx,dy));ty=Math.max(-.6,Math.min(.6,down[2]-dx*.004));tp=Math.max(-.1,Math.min(.3,down[3]+dy*.003))};
 el.onpointerup=()=>{if(down&&down[4]<8&&lit>=0){burst=1;api.ontap&&api.ontap()}down=null};el.onpointercancel=()=>{down=null};
 const api={ontap:null,light(){lit=t},look(x){ty=Math.max(-.6,Math.min(.6,ty+x))},close(){dead=true;cancelAnimationFrame(raf);ro.disconnect();sc.traverse(q=>{q.geometry?.dispose();for(const m of[q.material].flat())if(m){m.map?.dispose();m.dispose()}});env.dispose();r.dispose();r.forceContextLoss();el.remove()}};
 return api;
};
