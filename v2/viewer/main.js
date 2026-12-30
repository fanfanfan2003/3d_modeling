// Build instructions and distribution terms are in README.md.
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const $=id=>document.getElementById(id);
const message=document.querySelector('section'), years=Array.from($('years').children);
function status(text,choose=false){
  message.hidden=!text;
  $('status').textContent=text;
  $('choose').hidden=!choose;
}
const local=location.protocol==='file:';
const poses=[
  ['全景鸟瞰',[330,-513,655],[228,50,3],30],
  ['华联钟楼',[-28,-7,1.82],[79,-45,29.8],28],
  ['西口广场',[-15,-6,13.7],[34,-22,2.2],28],
  ['站口 02 所在地',[15.84,-43.38,1.96],[15.84,-28,2.94],27],
  ['人民路树荫',[124,-43.3,2.35],[280,-97,5.3],32],
  ['沿街商铺',[141.5,-55.75,1.88],[156,-36.5,5.85],23],
  ['高巷口',[404,-138,1.82],[361,-129,6.76],28],
  ['天开文运',[65,-13,1.8],[58.5,0,3.2],22],
  ['仪门',[58.93,9.95,2.1],[61.92,29.55,4.09],24],
  ['中山纪念塔',[94,229,1.66],[96,246,3.4],26],
  ['澄江福地',[475,-262,233],[264,-4,5],30],
  ['老街巷',[354,-109,2.2],[362,-46,4.34],26],
  ['广济古泉',[184,-14,1.85],[191,-14,1.76],23.4]
];
const toGL=([x,y,h])=>new T.Vector3(x,h,-y);

// Zero-copy reader for the two self-contained, untransformed Mesh exports.
// Only the embedded BIN chunk is read. No URI or external resource is resolved.
function read(data){
  const header=new DataView(data);
  if(header.getUint32(0,true)!==0x46546c67 || header.getUint32(4,true)!==2)throw Error('GLB 格式错误');
  const len=header.getUint32(12,true), bin=28+len;
  const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,len)));
  const group=new T.Group(),buffers=new Map();
  const materials=doc.materials.map(({pbrMetallicRoughness:p,emissiveFactor:e})=>{
    const opacity=p.baseColorFactor?.[3]??1;
    const mat=new T.MeshStandardMaterial({
      flatShading:true,vertexColors:true,side:T.DoubleSide,
      roughness:p.roughnessFactor,metalness:p.metallicFactor*.35,
      transparent:opacity<1,opacity,depthWrite:opacity===1
    });
    if(e)mat.emissive.fromArray(e);
    return mat;
  });
  function attribute(i,C,type,n){
    if(buffers.has(i))return buffers.get(i);
    const a=doc.accessors[i],v=doc.bufferViews[a.bufferView];
    if(a.componentType!==type||v.buffer||v.byteStride||!a.count)throw Error('不支持此模型的顶点格式');
    const start=bin+(v.byteOffset||0)+(a.byteOffset||0);
    const buf=new T.BufferAttribute(new C(data,start,a.count*n),n,!!a.normalized);
    buffers.set(i,buf);
    return buf;
  }
  for(const {name,primitives} of doc.meshes){
    for(const {attributes:a,indices,material} of primitives){
      const g=new T.BufferGeometry();
      g.setAttribute('position',attribute(a.POSITION,Float32Array,5126,3));
      g.setAttribute('color',attribute(a.COLOR_0,Uint16Array,5123,4));
      g.setIndex(attribute(indices,Uint32Array,5125,1));
      const mesh=new T.Mesh(g,materials[material]);
      mesh.name=name;
      mesh.receiveShadow=true;mesh.castShadow=!mesh.material.transparent;
      group.add(mesh);
    }
  }
  return group;
}

function init(){
  const canvas=document.querySelector('canvas');
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(47,1,.09,3400);
  const controls=new OrbitControls(camera,canvas);
  controls.minDistance=.45;
  controls.maxDistance=2200;
  controls.maxPolarAngle=Math.PI*.65;
  const sun=new T.DirectionalLight(0xfff1d7,2.05);
  sun.position.set(470,550,250);
  sun.target.position.set(225,0,-50);
  scene.add(new T.HemisphereLight(0xf5fbff,0xffe7c7,1.85),sun,sun.target);
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type=T.PCFShadowMap;
  sun.castShadow=true;
  Object.assign(sun.shadow.camera,{left:-490,right:490,bottom:-440,top:440,near:5,far:1500});
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.mapSize.set(2048,2048);
  sun.shadow.bias=-.00022;
  let scheduled=false,current='',busy=false;
  const files={},cache={};
  function draw(){
    if(scheduled || !current)return;
    scheduled=true;
    requestAnimationFrame(()=>{scheduled=false;renderer.render(scene,camera)});
  }
  const select=$('views');
  poses.forEach(([name],i)=>select.add(new Option(String(i+1).padStart(2,'0')+'   '+name,i)));
  function frame(){
    const lens=poses[select.selectedIndex][3];
    camera.aspect=innerWidth/innerHeight;
    const fit=Math.min(camera.aspect,1.44);
    camera.fov=T.MathUtils.radToDeg(2*Math.atan(18/lens/fit));
    camera.updateProjectionMatrix();
    draw();
  }
  function preset(){
    const [,eye,look]=poses[select.selectedIndex];
    camera.position.copy(toGL(eye));
    controls.target.copy(toGL(look));
    controls.update();
    frame();
  }
  select.onchange=preset;
  $('reset').onclick=preset;
  function cycle(d){select.selectedIndex=(select.selectedIndex+poses.length+d)%poses.length;preset()}
  $('prev').onclick=()=>cycle(-1);
  $('next').onclick=()=>cycle(1);
  controls.addEventListener('change',draw);
  window.onresize=()=>{
    renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
    renderer.setSize(innerWidth,innerHeight,false);
    frame();
  };
  window.onresize();
  preset();
  function lock(flag){
    busy=flag;
    for(const b of [...years,$('import')])b.disabled=flag;
  }
  async function show(year){
    if(busy)return;
    if(!cache[year] && local && !files[year]){
      status('打开 model 文件夹，同时选择 2017 和 2025 两个 GLB 文件。',true);
      return;
    }
    lock(true);
    try{
      if(!cache[year]){
        status('正在载入 '+year+' 年街区…');
        const src=files[year] || await fetch('../model/jiangyin-'+year+'.glb');
        if(src.ok===false)throw Error('HTTP '+src.status);
        cache[year]=read(await src.arrayBuffer());
      }
      if(cache[current])scene.remove(cache[current]);
      scene.add(cache[year]);
      current=year;
      renderer.shadowMap.needsUpdate=true;
      for(const b of years)b.setAttribute('aria-pressed',b.textContent===year);
      status('');
      draw();
    }catch(e){
      console.error(e);
      status('未能读取 '+year+' 年模型。请选择项目提供的 GLB 文件。',true);
    }finally{lock(false)}
  }
  for(const b of years)b.onclick=()=>{b.blur();show(b.textContent)};
  $('choose').onclick=$('import').onclick=()=>$('files').click();
  $('files').onchange=()=>{
    const added=[];
    for(const f of $('files').files){
      const id=f.name.match(/(2017|2025).*\.glb$/i)?.[1];
      if(!id)continue;
      files[id]=f;
      added.push(id);
      if(cache[id]){
        scene.remove(cache[id]);
        cache[id].traverse(m=>{m.geometry?.dispose();m.material?.dispose()});
        delete cache[id];
      }
    }
    $('files').value='';
    if(!added.length)return status('请选择文件名中含 2017 或 2025 的 GLB 文件。',true);
    show(added.includes(current)?current:added.includes('2025')?'2025':'2017');
  };
  window.onkeydown=e=>{
    if(e.code==='Space'&&!e.repeat&&!e.target.closest('button,select,input')){
      e.preventDefault();
      show(current==='2025'?'2017':'2025');
    }
  };
  canvas.addEventListener('webglcontextlost',()=>status('图形内存不足或已中断，请刷新再试。'));
  show('2025');
}
try{init()}catch(e){console.error(e);status('无法启动三维视图，请使用启用 WebGL 2 的桌面浏览器。')}
