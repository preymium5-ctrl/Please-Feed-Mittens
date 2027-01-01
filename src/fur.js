import * as THREE from 'three';

// Shell fur: the skin is drawn SHELLS times, each copy pushed a little further out with more of it cut away.
export const SHELLS = 14;
export const furUniforms = o => { const u = {}; for (const [k, x] of Object.entries({ uLen: .013, uTime: 0, uDroop: .35, uMange: 0, uDensity: 720, uS: 1, uBump: 0, uGore: 0, uMeat: 0, uPat: -1, uCa: new THREE.Color(0, 0, 0), uCb: new THREE.Color(0, 0, 0), uCw: new THREE.Color(1, 1, 1), uKeep: 1, ...o })) u[k] = { value: x }; return u; };
// Shells only need the triangles that actually grow fur; bald faces and cloth are skipped.
export function furryOnly(geo) {
  const f = geo.attributes._fur, ix = geo.index.array, out = []; for (let i = 0; i < ix.length; i += 3) if (Math.max(f.getX(ix[i]), f.getX(ix[i + 1]), f.getX(ix[i + 2])) > .03) out.push(ix[i], ix[i + 1], ix[i + 2]);
  const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(out); return out.length ? g : null;
}
// shared by both shaders: value noise, and the torn-meat surface that shows once a part has been ripped off
export const NOISE = `float h31(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx+31.32); return fract((p.x+p.y)*p.z); }
        float n3(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
          return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
                     mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
        float meatH(vec3 p){ float a = n3(p*46.), b = n3(p*vec3(150.,70.,150.)+3.), c = n3(p*330.); return a*.55 + abs(b-.5)*.62 + c*.10; }`;
export function furMaterial(shared, t) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: t > 0 ? 0.82 : 0.6, metalness: 0 });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, { uT: { value: t } });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>
        attribute float _fur, _blood; uniform float uT, uLen, uTime, uDroop, uS, uGore, uMeat; varying vec3 vRest, vRestN; varying float vFur, vBlood, vMeat;
        ${NOISE}`)
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>
        vRest = position; vRestN = normal; vFur = _fur; vBlood = _blood; vMeat = smoothstep(.72,.95,_blood)*clamp(uGore*1.6,0.,1.)*uMeat;
        vec3 fn = normalize(objectNormal);
        float fl = uLen * _fur * uT;
        vec3 comb = vec3(sin(position.z*60.*uS+uTime*1.3)*.12, -uDroop, sin(position.y*50.*uS+uTime)*.10 - .25);
        transformed += fn * fl + comb * fl * uT;
        if (vMeat > 0.) transformed -= fn * vMeat * (.058 * meatH(position) - .004);`);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform float uT, uMange, uDensity, uS, uBump, uGore, uTime, uMeat, uPat, uKeep; uniform vec3 uCa, uCb, uCw; varying vec3 vRest, vRestN; varying float vFur, vBlood, vMeat; float gBl = 0.;
        ${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float skin_ = 0., cloth_ = 0.;                 // people: the alpha of the colour says what a spot is made of
        #ifdef USE_COLOR_ALPHA
        if (uMeat > .5) { cloth_ = 1.-smoothstep(.55,.95,vColor.a); skin_ = (1.-cloth_)*(1.-clamp(vFur*4.,0.,1.));
          if (skin_ > .01) { float a = n3(vRest*34.), b = n3(vRest*95.+4.), po = n3(vRest*900.); diffuseColor.rgb *= mix(vec3(1.), mix(vec3(1.08,.95,.92), vec3(.95,1.02,1.01), a)*(.90+.20*b)*(.93+.14*po), skin_); }
          if (cloth_ > .01) { vec3 q = vRest*2300.; float fd = 1.-smoothstep(.6,2.2,length(fwidth(q))), w = sin(q.x+q.z)*sin(q.y); diffuseColor.rgb *= 1.+cloth_*(.16*w*fd + .16*(n3(vRest*vec3(60.,26.,60.))-.5)); } }
        #endif
        if (uPat > -.5) {                              // coat: the sculpt is a black and white cat, recoloured here
          vec3 b0 = diffuseColor.rgb; float wh = smoothstep(.10,.45,min(b0.r,min(b0.g,b0.b))), pk = smoothstep(1.6,2.3,b0.r/max(b0.g,.002)); vec3 c0 = uCa;
          if (uPat > .5 && uPat < 1.5) { float q = vRest.z > .19 ? sin(abs(vRest.x)*330.+vRest.y*60.) : vRest.y < .15 ? sin(vRest.y*210.+n3(vRest*30.)*3.) : sin(vRest.z*118.+vRest.y*22.+n3(vRest*34.)*3.4); c0 = mix(uCa, uCb, smoothstep(.05,.62,q)*.88); }
          if (uPat > 1.5) { float q = n3(vRest*21.+7.); c0 = q < .43 ? uCa : q < .57 ? uCb : uCw; }
          diffuseColor.rgb = mix(mix(c0, uCw, wh*uKeep), b0, pk);
        }
        float clump = n3(vRest*170.*uS);
        float bk = vBlood*uGore;
        if (bk > .02) {                               // wet blood: broad stains plus thin runs that creep downward
          float run = n3(vec3(vRest.x*105., vRest.y*16.+uTime*.16, vRest.z*105.)), blot = n3(vRest*42.);
          gBl = smoothstep(.0, .13, bk - (run*.58+blot*.42));
        }
        if (uT > 0.) {
          if (vFur < .03) discard;
          vec3 g = vRest*uDensity, id = floor(g); vec3 o = g-id-.5;
          o += (vec3(h31(id),h31(id+7.),h31(id+13.))-.5)*.45;
          vec3 rn = normalize(vRestN); o -= rn*dot(o, rn);
          float hgt = (.45+.55*h31(id+3.)) * mix(1., clump*1.5, .55);
          hgt *= 1. - uMange*smoothstep(.50,.62,n3(vRest*38.*uS+4.));
          if (uT > hgt || length(o) > .56*(1.-uT/hgt)+.10) discard;
          diffuseColor.rgb *= mix(.55, 1.55, uT) * (.8+.4*h31(id+5.));
        } else diffuseColor.rgb *= mix(1., .45, clamp(vFur*2.5,0.,1.));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.115,.0022,.0030)*(.55+.9*clump), gBl);
        if (vMeat > .01) { float q = meatH(vRest), st = n3(vRest*vec3(190.,60.,190.)+9.); vec3 mt = mix(vec3(.30,.030,.022), vec3(.035,.0012,.0016), smoothstep(.28,.66,q)); mt = mix(mt, vec3(.52,.30,.15), smoothstep(.62,.78,st)*smoothstep(.45,.25,q)*.7); diffuseColor.rgb = mix(diffuseColor.rgb, mt, vMeat); }`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = mix(roughnessFactor, .93, cloth_); roughnessFactor = mix(roughnessFactor, .44+.22*n3(vRest*60.), skin_);
        roughnessFactor = mix(roughnessFactor, mix(mix(.17, .46, uMeat), .30, vMeat), gBl);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        if (uT == 0. && uBump > 0.) {                 // wrinkles and pores on bare skin
          float hb = n3(vRest*vec3(70.,120.,70.))*.6 + n3(vRest*260.)*.3 + gBl*.35 - vMeat*meatH(vRest)*22.; vec3 pp = -vViewPosition;
          vec3 px = dFdx(pp), py = dFdy(pp), r1 = cross(py, normal), r2 = cross(normal, px); float dt = dot(px, r1);
          normal = normalize(abs(dt)*normal - uBump*sign(dt)*(dFdx(hb)*r1 + dFdy(hb)*r2));
        }`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
        material.specularColor *= mix(1., .30, clamp(vFur*3.,0.,1.)*(1.-gBl));
        material.specularF90 *= mix(1., .08, clamp(vFur*3.,0.,1.)*(1.-gBl));`)
      .replace('#include <opaque_fragment>', `
        float rim = pow(1.-clamp(dot(normalize(vViewPosition), normal),0.,1.), 3.);
        outgoingLight *= 1. + rim*1.4*clamp(vFur*2.,0.,1.) + rim*.5*cloth_;
        if (skin_ > .01) { float lu = dot(outgoingLight, vec3(.3,.6,.1)); outgoingLight *= mix(vec3(1.), mix(vec3(1.15,.97,.92), vec3(1.02,1.,.99), smoothstep(.0,.22,lu)), skin_*(1.-gBl)); }   // light that has gone through skin comes back red
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'mittens-fur';
  return m;
}
