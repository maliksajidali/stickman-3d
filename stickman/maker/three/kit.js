import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,u)=>a+(b-a)*u;
export const ease=u=>{u=cl(u);return u*u*u*(u*(u*6-15)+10)};
export const back=u=>{u=cl(u)-1;return 1+2.2*u*u*u+1.2*u*u};
const MATS={};export const mat=(c,r=.55,o={})=>{const k=JSON.stringify([c.isColor?c.getHexString():c,r,o]);return MATS[k]??=new T.MeshStandardMaterial({color:c,roughness:r,...o})};
export const mesh=(g,m,x=0,y=0,z=0,s)=>{const q=new T.Mesh(g,m);q.position.set(x,y,z);if(s)Array.isArray(s)?q.scale.set(...s):q.scale.setScalar(s);q.castShadow=q.receiveShadow=true;return q};
export const box=(w,h,d,c,x,y,z,r=.08)=>mesh(new RoundedBoxGeometry(w,h,d,4,Math.min(r,w/2.01,h/2.01,d/2.01)),c.isMaterial?c:mat(c),x,y,z);
export const cyl=(a,b,h,c,x,y,z,n=36)=>mesh(new T.CylinderGeometry(a,b,h,n),c.isMaterial?c:mat(c),x,y,z);
export const ball=(r,c,x,y,z,s)=>mesh(new T.SphereGeometry(r,32,22),c.isMaterial?c:mat(c),x,y,z,s);
export const group=(...k)=>{const g=new T.Group();g.add(...k);return g};
export const lathe=(pts,c,n=48)=>mesh(new T.LatheGeometry(pts.map(p=>new T.Vector2(...p)),n),c.isMaterial?c:mat(c));
export let FONT;export const setFont=f=>FONT=f;
export function text(s,size,c,depth=.12){const g=new TextGeometry(s,{font:FONT,size,depth,curveSegments:6,bevelEnabled:true,bevelThickness:size*.06,bevelSize:size*.035,bevelSegments:3});g.center();return mesh(g,c.isMaterial?c:mat(c,.35))}
/* poses: a list of [start, duration, changes, 'back'?]; every value glides to its new place, so nothing ever jumps */
const cp=v=>Array.isArray(v)?v.slice():v;
export function play(base,keys,t){const s={};for(const k in base)s[k]=cp(base[k]);
 for(const [a,d,o,e] of keys){if(t<a)continue;const u=(e?back:ease)((t-a)/d);for(const k in o){const v=o[k];if(Array.isArray(v))for(let i=0;i<v.length;i++)s[k][i]=mix(s[k][i],v[i],u);else s[k]=typeof v=='number'?mix(s[k],v,u):v}}return s}

const UP=V(0,1,0),q=new T.Quaternion();
function ik(a,b,l1,l2,pole){const d=b.clone().sub(a);let L=d.length()||1e-5;d.divideScalar(L);L=Math.min(L,(l1+l2)*.9995);const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),p=pole.clone().addScaledVector(d,-pole.dot(d)).normalize();return[a.clone().addScaledVector(d,x).addScaledVector(p,h),a.clone().addScaledVector(d,L)]}
const C1=new T.CylinderGeometry(1,1,1,16),S1=new T.SphereGeometry(1,20,14);
export const POSE={x:0,y:0,z:0,yaw:0,lean:0,tilt:0,crouch:0,hy:0,hp:0,ht:0,la:[.2,-.6,.06],ra:[-.2,-.6,.06],lf:[.13,0,0],rf:[-.13,0,0],smile:.7,open:0,lx:0,ly:0,brow:0,walk:0,dist:0,slope:0,stride:.3,wind:.2};
export class Man{constructor({look='plain',c='#e5383b',ink='#20242f',s=1}={}){const band=c;this.look=look;const g=this.g=new T.Group();g.scale.setScalar(s);const I=mat(ink,.4),W=mat('#ffffff',.3),R=mat(band,.5,{side:T.DoubleSide});this.r=.062;
 this.limb={};for(const n of['sp','n','u1','f1','u2','f2','t1','s1','t2','s2'])g.add(this.limb[n]=mesh(C1,I));
 this.j={};for(const n of['hip','ch','e1','e2','k1','k2'])g.add(this.j[n]=mesh(S1,I,0,0,0,this.r));
 this.h1=mesh(S1,I,0,0,0,.092);this.h2=mesh(S1,I,0,0,0,.092);this.b1=mesh(S1,I,0,0,0,[.095,.07,.155]);this.b2=mesh(S1,I,0,0,0,[.095,.07,.155]);g.add(this.h1,this.h2,this.b1,this.b2);
 const H=this.head=new T.Group();g.add(H);H.add(ball(.36,W));
 this.eyes=[-1,1].map(k=>{const e=ball(.052,mat('#15171f',.15),k*.125,.03,.335,[1,1.45,.45]);e.castShadow=false;H.add(e);const w=ball(.016,new T.MeshBasicMaterial({color:'#fff'}),k*.125+.018,.065,.362);w.castShadow=false;H.add(w);return[e,w,k]});
 this.brows=[-1,1].map(k=>{const b=box(.13,.028,.03,'#15171f',k*.13,.17,.32,.012);b.castShadow=false;H.add(b);return b});
 this.mouth=mesh(new T.BufferGeometry(),mat('#15171f',.4));this.mouth.castShadow=false;this.oh=ball(1,mat('#7d1f2b',.5),0,-.15,.318);this.oh.castShadow=false;H.add(this.mouth,this.oh);
 if(look=='hair'){const h=ball(.375,mat('#3b2a20',.7),0,.05,-.045,[1,1,.98]);H.add(h);h.geometry=new T.SphereGeometry(.375,32,16,0,6.2832,0,1.25);h.rotation.x=-.28}
 if(look=='cap'){const h=mesh(new T.SphereGeometry(.385,32,16,0,6.2832,0,1.32),mat(c,.5),0,.045,-.01);h.rotation.x=-.12;H.add(h);const p=ball(.27,mat(c,.5),0,.17,.34,[1,.1,.95]);p.rotation.x=.12;H.add(p);H.add(ball(.04,mat(c,.5),0,.43,-.05))}
 if(look=='glasses'){for(const k of[-1,1])H.add(mesh(new T.TorusGeometry(.1,.017,10,28),mat('#7a4b1e',.3),k*.135,.035,.355));H.add(box(.08,.02,.02,'#7a4b1e',0,.045,.375,.008));const h=mesh(new T.SphereGeometry(.375,32,16,0,6.2832,0,1.2),mat('#d5d9e0',.8),0,.05,-.045);h.rotation.x=-.32;H.add(h)}
 if(look=='tie'||look=='hair'){const q=new T.Shape();q.moveTo(-.045,0);q.lineTo(.045,0);q.lineTo(.03,-.07);q.lineTo(.075,-.4);q.lineTo(0,-.49);q.lineTo(-.075,-.4);q.lineTo(-.03,-.07);q.closePath();this.tie=mesh(new T.ExtrudeGeometry(q,{depth:.025,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:2}),mat(look=='hair'?'#2f6fed':c,.5));g.add(this.tie)}
 this.tail=[];if(look!='band')return this;const bd=mesh(new T.CylinderGeometry(.352,.366,.105,48,1,true),R,0,.2,0);bd.geometry=new T.TorusGeometry(.318,.05,14,56);bd.rotation.x=Math.PI/2;bd.scale.set(1,1,1.05);bd.position.y=.185;H.add(bd);H.add(ball(.07,R,0,.185,-.36));
 this.tail=[0,1].map(()=>{const m=mesh(new T.PlaneGeometry(1,1,10,1),R);H.add(m);return m})}
 put(m,a,b,r=this.r){const d=b.clone().sub(a),L=d.length();m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(UP,d.divideScalar(L||1));m.scale.set(r,Math.max(L,1e-4),r)}
 set(p,t){const g=this.g;g.position.set(p.x,p.y,p.z);g.rotation.set(0,p.yaw,0);const w=p.walk,ph=p.dist/(2*p.stride/.6),foot=(f,k)=>{let u=((ph+k)%1+1)%1,z,y=0,pt=0;if(u<.6)z=mix(p.stride,-p.stride,u/.6);else{const v=(u-.6)/.4;z=mix(-p.stride,p.stride,v*v*(3-2*v));y=.2*Math.sin(Math.PI*v);pt=.5*Math.sin(2*Math.PI*v)*-1}
   z=mix(f[2],z,w);return[V(mix(f[0],f[0]*.6,w),f[1]+y*w+z*p.slope+.09,z),pt*w-Math.atan(p.slope)]};
  const br=Math.sin(t*2.6)*.008,[lf,la]=foot(p.lf,0),[rf,ra]=foot(p.rf,.5),bob=w*(-.035+.03*Math.cos(ph*4*Math.PI+.6));
  const hip=V(0,.98-p.crouch+bob,0);const up=UP.clone().applyEuler(new T.Euler(p.lean,0,-p.tilt)),fw=V(0,0,1).applyEuler(new T.Euler(p.lean*.6,0,0));
  const ch=hip.clone().addScaledVector(up,.56+br),nk=hip.clone().addScaledVector(up,.74+br),sw=Math.sin(ph*2*Math.PI+.6)*w;
  const arm=(a,k)=>{const o=V(a[0],a[1]+.02*Math.sin(t*2.6+k),a[2]);o.z+=k*sw*.34*p.swing;o.y+=Math.abs(sw)*.06*p.swing;return ch.clone().add(o)};
  const L=this.limb,J=this.j,[e1,h1]=ik(ch,arm(p.la,1*-1),.37,.37,V(.55,-.35,-.8)),[e2,h2]=ik(ch,arm(p.ra,1),.37,.37,V(-.55,-.35,-.8)),[k1,a1]=ik(hip,lf,.47,.47,V(.12,0,1)),[k2,a2]=ik(hip,rf,.47,.47,V(-.12,0,1));
  this.put(L.sp,hip,ch);this.put(L.n,ch,nk);this.put(L.u1,ch,e1);this.put(L.f1,e1,h1);this.put(L.u2,ch,e2);this.put(L.f2,e2,h2);this.put(L.t1,hip,k1);this.put(L.s1,k1,a1);this.put(L.t2,hip,k2);this.put(L.s2,k2,a2);
  J.hip.position.copy(hip);J.ch.position.copy(ch);J.e1.position.copy(e1);J.e2.position.copy(e2);J.k1.position.copy(k1);J.k2.position.copy(k2);this.h1.position.copy(h1);this.h2.position.copy(h2);
  this.b1.position.copy(a1).add(V(0,-.02,.06));this.b2.position.copy(a2).add(V(0,-.02,.06));this.b1.rotation.x=la;this.b2.rotation.x=ra;
  if(this.tie){this.tie.position.copy(ch).addScaledVector(up,.1).add(V(0,0,.07));this.tie.rotation.set(p.lean,0,-p.tilt)}
  const H=this.head;H.position.copy(nk).addScaledVector(up,.31);H.rotation.set(p.lean*.45+p.hp+.02*Math.sin(t*1.9),p.hy,-p.tilt*.5+p.ht+.02*Math.sin(t*1.3));
  const bl=(t*.37+.2)%1,b=bl<.045?1-Math.sin(bl/.045*Math.PI)*.93:1;for(const[e,wh,k]of this.eyes){e.scale.y=1.45*b;const x=k*.125+p.lx*.05,y=.03+p.ly*.05;e.position.set(x,y,Math.sqrt(.36*.36-x*x-y*y)-.006);wh.position.set(x+.017,y+.033,e.position.z+.024);wh.visible=b>.6}
  this.brows.forEach((m,i)=>{const k=i?1:-1;m.position.y=.115+Math.max(0,p.brow)*.02;m.position.z=.335;m.rotation.z=k*p.brow*-.45*-1;m.visible=Math.abs(p.brow)>.12});
  const op=cl(p.open);this.oh.visible=op>.05;this.oh.scale.set(.05+.025*op,.02+.055*op,.03);this.mouth.visible=op<=.3;
  if(this.mouth.visible){const pts=[];for(let i=-6;i<=6;i++){const x=i/6*.12,y=-.135-p.smile*.05*(1-(i/6)**2)+p.smile*.012;pts.push(V(x,y,Math.sqrt(.3636*.3636-x*x-y*y)))}this.mouth.geometry.dispose();this.mouth.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(pts),16,.0125,8)}
  this.tail.forEach((m,n)=>{const P=m.geometry.attributes.position,N=11;for(let i=0;i<N;i++){const u=i/(N-1),l=u*(.44+n*.08),f=p.wind,y=.185-l*mix(.85,.12,cl(f))+Math.sin(t*(4+6*f)-u*4+n)*.05*u*(.5+f),x=(n?.07:-.07)*u+Math.sin(t*3.1-u*3+n*2)*.05*u,z=-.37-l*mix(.35,.95,cl(f)),h=.045*(1-.35*u);P.setXYZ(i,x+h*.4,y+h,z);P.setXYZ(i+N,x-h*.4,y-h,z)}P.needsUpdate=true;m.geometry.computeVertexNormals()});
  this.hl=h1;this.hr=h2;g.updateMatrixWorld(true)}
 hand(n){return this.g.localToWorld((n=='l'?this.hl:this.hr).clone())}}
POSE.swing=1;
export function confetti(n,seed){const g=new T.PlaneGeometry(.09,.14),m=new T.InstancedMesh(g,new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.6}),n),r=i=>{const x=Math.sin(i*127.1+seed*31.7)*43758.5453;return x-Math.floor(x)},C=['#ffd23f','#ff5d73','#3ec1d3','#7ae582','#a78bfa','#ff9f1c'],o=new T.Object3D();for(let i=0;i<n;i++)m.setColorAt(i,new T.Color(C[i%6]));m.frustumCulled=false;
 m.at=(u)=>{m.visible=u>0&&u<4;if(!m.visible)return;for(let i=0;i<n;i++){const a=r(i)*6.283,v=.7+1.6*r(i+.5),k=1.6*(1-Math.exp(-u*2.4)),up=(2.2+2.4*r(i+.7))*(1-Math.exp(-u*2.6))*.62-.42*u*u*.9-.25*u;o.position.set(Math.cos(a)*v*k*.7+.1*Math.sin(u*3+i),up,Math.sin(a)*v*k*.5);o.rotation.set(u*(3+4*r(i+.1)),u*(2+5*r(i+.2)),i);o.scale.setScalar(cl(u*8)*cl((3.6-u)*2));o.updateMatrix();m.setMatrixAt(i,o.matrix)}m.instanceMatrix.needsUpdate=true};return m}
export function trophy(){const G=mat('#ffbe1a',.22,{metalness:.75}),g=group(lathe([[0,.0],[.26,0],[.27,.07],[.1,.13],[.06,.28],[.1,.36],[.3,.55],[.36,.95],[.385,1],[.34,1],[.3,.6],[0,.42]],G));for(const k of[-1,1]){const h=mesh(new T.TorusGeometry(.17,.035,12,28,Math.PI*1.25),G,k*.37,.74,0);h.rotation.z=k>0?-Math.PI*.62:Math.PI*.38;g.add(h)}return g}
export function star(r,c){const s=new T.Shape();for(let i=0;i<10;i++){const a=Math.PI/2+i*Math.PI/5,q=i%2?r*.5:r;s[i?'lineTo':'moveTo'](Math.cos(a)*q,Math.sin(a)*q)}s.closePath();const g=new T.ExtrudeGeometry(s,{depth:r*.25,bevelEnabled:true,bevelSize:r*.09,bevelThickness:r*.09,bevelSegments:4});g.center();return mesh(g,c.isMaterial?c:mat(c,.3))}
export function cloud(s=1){const m=mat('#ffffff',.9);const g=group(ball(.6,m),ball(.45,m,.62,-.1,0),ball(.42,m,-.6,-.12,0),ball(.35,m,1.02,-.22,0),ball(.32,m,-.98,-.22,0));g.scale.set(s,s*.8,s*.7);g.traverse(o=>o.castShadow=false);return g}
