// SPDX-License-Identifier: MIT
// Original, locally rendered LarpingBeer instrument. No continuous render loop.
'use strict';
window.LBScene = (() => {
  let dispose = () => {}, cachedMesh;
  const fallback = '<svg class="scene-fallback" viewBox="0 0 500 340" aria-hidden="true">' +
    '<defs><linearGradient id="lb-metal" x2=".8" y2="1"><stop stop-color="#ffe1ae"/><stop offset=".24" stop-color="#906046"/><stop offset=".48" stop-color="#292633"/><stop offset=".75" stop-color="#d3955f"/><stop offset="1" stop-color="#493442"/></linearGradient>' +
    '<radialGradient id="lb-core" cx=".3" cy=".25"><stop stop-color="#fff1bc"/><stop offset=".35" stop-color="#f9a557"/><stop offset=".8" stop-color="#70463a"/><stop offset="1" stop-color="#302533"/></radialGradient></defs>' +
    '<g fill="none" stroke="#9fa6bf" opacity=".22"><ellipse cx="250" cy="170" rx="212" ry="132" transform="rotate(-19 250 170)"/><ellipse cx="250" cy="170" rx="229" ry="145" transform="rotate(-19 250 170)" stroke-dasharray="2 7"/></g>' +
    '<g transform="rotate(-19 250 170)" fill="none"><ellipse cx="250" cy="177" rx="170" ry="101" stroke="#342938" stroke-width="29"/>' +
    '<ellipse cx="250" cy="170" rx="170" ry="101" stroke="url(#lb-metal)" stroke-width="23"/>' +
    '<ellipse cx="250" cy="170" rx="168" ry="99" stroke="#ffbe74" stroke-width="2" stroke-dasharray="5 6"/>' +
    '<ellipse cx="250" cy="170" rx="134" ry="77" stroke="url(#lb-metal)" stroke-width="9"/>' +
    '<ellipse cx="250" cy="170" rx="121" ry="66" stroke="#8adbd3" stroke-width="2" opacity=".8"/></g>' +
    '<ellipse cx="250" cy="170" rx="43" ry="47" fill="url(#lb-core)"/>' +
    '<path d="M216 147 245 127 276 139 290 171 266 208 231 205 207 177Z M216 147l34 24 26-32M250 171l16 37M207 177l43-6-19 34" fill="none" stroke="#ffd298" opacity=".55"/></svg>';
  function mesh() {
    const data=[];
    const sub=(a,b)=>a.map((v,i)=>v-b[i]);
    const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
    function tri(a,b,c,m) {
      const n=cross(sub(b,a),sub(c,a)), len=Math.hypot(...n)||1;
      for(const p of [a,b,c]) data.push(...p,...n.map(v=>v/len),m);
    }
    function ring(radius,width,depth,z,material,start=0,end=Math.PI*2,steps=128) {
      const bevel=Math.min(width,depth)*.28;
      const profile=[[-width/2+bevel,-depth/2],[width/2-bevel,-depth/2],[width/2,-depth/2+bevel],
        [width/2,depth/2-bevel],[width/2-bevel,depth/2],[-width/2+bevel,depth/2],[-width/2,depth/2-bevel],[-width/2,-depth/2+bevel]];
      const point=(angle,p)=>[(radius+p[0])*Math.cos(angle),(radius+p[0])*Math.sin(angle),z+p[1]];
      for(let i=0;i<steps;i++) {
        const a=start+(end-start)*i/steps,b=start+(end-start)*(i+1)/steps;
        for(let j=0;j<profile.length;j++) {
          const p=profile[j],q=profile[(j+1)%profile.length];
          const v0=point(a,p),v1=point(b,p),v2=point(b,q),v3=point(a,q);
          tri(v0,v1,v2,material);tri(v0,v2,v3,material);
        }
      }
    }
    ring(1.37,.20,.22,0,0);
    ring(1.49,.035,.07,.015,1);
    ring(1.24,.045,.12,.025,1);
    ring(1.36,.026,.018,.119,2);
    ring(1.10,.065,.11,.025,0);
    ring(1.04,.021,.035,.055,3);
    for(let i=0;i<72;i++) {
      const a=i*Math.PI*2/72;
      ring(1.42,.025,.017,.12,i%6===0?2:1,a,a+(i%6===0 ? .035 : .014),2);
    }
    for(let i=0;i<3;i++) {
      const a=i*Math.PI*2/3+.15;
      ring(.83,.09,.11,.02,1,a,a+1.55,35);
      ring(.78,.018,.025,.08,3,a,a+1.55,35);
      ring(.57,.055,.10,0,0,a,a+1.25,28);
    }
    const sphere=(lat,lon)=>[.40*Math.cos(lat)*Math.cos(lon),.40*Math.cos(lat)*Math.sin(lon),.40*Math.sin(lat)];
    for(let i=0;i<9;i++) for(let j=0;j<16;j++) {
      const a=-Math.PI/2+i*Math.PI/9,b=-Math.PI/2+(i+1)*Math.PI/9;
      const u=j*Math.PI/8,v=(j+1)*Math.PI/8;
      tri(sphere(a,u),sphere(a,v),sphere(b,v),4);
      tri(sphere(a,u),sphere(b,v),sphere(b,u),4);
    }
    return new Float32Array(data);
  }
  const vertex=`
    attribute vec3 pos; attribute vec3 normal; attribute float material;
    uniform vec3 angle; uniform float aspect;
    varying vec3 n; varying vec3 p; varying float m;
    vec3 rotate(vec3 v) {
      float a=angle.x,b=angle.y,c=angle.z;
      v=vec3(v.x,cos(a)*v.y-sin(a)*v.z,sin(a)*v.y+cos(a)*v.z);
      v=vec3(cos(b)*v.x+sin(b)*v.z,v.y,-sin(b)*v.x+cos(b)*v.z);
      return vec3(cos(c)*v.x-sin(c)*v.y,sin(c)*v.x+cos(c)*v.y,v.z);
    }
    void main() {
      p=rotate(pos);n=rotate(normal);m=material;
      gl_Position=vec4(p.x*3.05/aspect,p.y*3.05,-p.z*.22,5.0-p.z);
    }`;
  const fragment=`
    precision mediump float;
    varying vec3 n; varying vec3 p; varying float m;
    void main() {
      vec3 N=normalize(n), V=normalize(vec3(0.,0.,5.)-p);
      if(dot(N,V)<0.) N=-N;
      vec3 L=normalize(vec3(-2.,3.,4.)), R=reflect(-V,N);
      float diffuse=max(dot(N,L),0.);
      float spec=pow(max(dot(N,normalize(L+V)),0.),34.);
      float rim=pow(1.-max(dot(N,V),0.),2.4);
      float strip=pow(max(0.,1.-abs(R.y-.38)*2.8),5.);
      float cool=pow(max(dot(N,normalize(vec3(2.,-1.,2.))),0.),4.);
      float grain=sin(p.x*390.+p.y*140.)*.018;
      vec3 base=vec3(.37,.24,.19);
      if(m>.5) base=vec3(.16,.17,.23);
      vec3 col=base*(.38+diffuse*1.35+grain)+vec3(1.,.73,.44)*(spec*.95+strip*.46)
        +vec3(.28,.72,.76)*(cool*.42+rim*.36);
      if(m>1.5 && m<2.5) col=vec3(1.,.59,.23)*(.85+diffuse*.35);
      if(m>2.5 && m<3.5) col=vec3(.35,.85,.80)*(.8+diffuse*.3);
      if(m>3.5) col=vec3(.93,.43,.15)*(.35+diffuse*.95)+vec3(1.,.81,.49)*spec;
      gl_FragColor=vec4(col,1.);
    }`;
  function mount(host,config={}) {
    dispose(); dispose=()=>{};
    if(!host) return;
    host.innerHTML=fallback+'<canvas aria-hidden="true"></canvas><span class="scene-label">LarpingBeer · 01</span>';
    const canvas=host.querySelector('canvas');
    const gl=canvas.getContext('webgl',{alpha:true,antialias:true,powerPreference:'low-power'});
    if(!gl) return;
    const shaders=[];
    let program,buffer,observer,angle,aspect,count=0,frame=0,dead=false;
    const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
    const still=()=>!!config.reduced_motion || reduced.matches || config.ui_quality==='light';
    const base=[.64,-.28,-.32], current=[...base], target=[...base];
    function cleanup() {
      dead=true; if(frame) cancelAnimationFrame(frame);
      observer?.disconnect(); document.removeEventListener('visibilitychange',visibility);
      host.removeEventListener('pointermove',move); host.removeEventListener('pointerleave',leave);
      canvas.removeEventListener('webglcontextlost',lost); reduced.removeEventListener('change',motion);
      if(buffer) gl.deleteBuffer(buffer); if(program) gl.deleteProgram(program);
      for(const shader of shaders) gl.deleteShader(shader);
      host.classList.remove('rendered');
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    }
    function lost(e){e.preventDefault();cleanup();}
    function request(){if(!dead && !document.hidden && !frame) frame=requestAnimationFrame(draw);}
    function draw(){
      frame=0; if(dead || document.hidden) return;
      let moving=false;
      for(let i=0;i<3;i++){current[i]+=(target[i]-current[i])*.18;if(Math.abs(target[i]-current[i])>.001) moving=true;}
      gl.uniform3fv(angle,current);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      gl.drawArrays(gl.TRIANGLES,0,count);
      host.classList.add('rendered');
      if(moving && !still()) request();
    }
    function resize(){
      const w=host.clientWidth,h=host.clientHeight;if(!w||!h) return;
      const scale=Math.min(window.devicePixelRatio||1,config.ui_quality==='light'?1:1.5,Math.sqrt(900000/(w*h)));
      canvas.width=Math.max(1,Math.round(w*scale));canvas.height=Math.max(1,Math.round(h*scale));
      gl.viewport(0,0,canvas.width,canvas.height);gl.uniform1f(aspect,canvas.width/canvas.height);request();
    }
    function move(e){
      if(still()) return;
      const r=host.getBoundingClientRect();
      target[0]=base[0]+((e.clientY-r.top)/r.height-.5)*.23;
      target[1]=base[1]+((e.clientX-r.left)/r.width-.5)*.30;request();
    }
    function leave(){target.splice(0,3,...base);request();}
    function motion(){if(still()){current.splice(0,3,...base);target.splice(0,3,...base);request();}}
    function visibility(){if(document.hidden){if(frame) cancelAnimationFrame(frame);frame=0;}else request();}
    try {
      function compile(type,source){
        const s=gl.createShader(type);shaders.push(s);gl.shaderSource(s,source);gl.compileShader(s);
        if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));return s;
      }
      program=gl.createProgram();gl.attachShader(program,compile(gl.VERTEX_SHADER,vertex));
      gl.attachShader(program,compile(gl.FRAGMENT_SHADER,fragment));gl.linkProgram(program);
      if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
      gl.useProgram(program);
      const vertices=cachedMesh||(cachedMesh=mesh());count=vertices.length/7;
      buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW);
      for(const [name,size,offset] of [['pos',3,0],['normal',3,12],['material',1,24]]){
        const loc=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,size,gl.FLOAT,false,28,offset);
      }
      angle=gl.getUniformLocation(program,'angle');aspect=gl.getUniformLocation(program,'aspect');
      gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,0);
      observer=new ResizeObserver(resize);observer.observe(host);
      document.addEventListener('visibilitychange',visibility);
      host.addEventListener('pointermove',move);host.addEventListener('pointerleave',leave);
      canvas.addEventListener('webglcontextlost',lost);reduced.addEventListener('change',motion);
      dispose=cleanup;resize();
    } catch {cleanup();}
  }
  return {mount,unmount(){dispose();dispose=()=>{};}};
})();
