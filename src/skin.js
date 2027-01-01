import * as THREE from 'three';
import { NOISE } from './fur.js';
/* The people's own material: photographed skin and cloth, with everything the story does to them (blood that creeps, and flesh where a part has been torn away).
   Mask picture: red = bare skin, green = roughness, blue = wet (eyes, lips). Vertex marks: _blood = how near a cut, _kind = 1 flesh inside a cut, 2 bone. */
export async function loadSkin(base, name, hair) {
  const L = new THREE.TextureLoader(), get = async (k, srgb) => { const t = await L.loadAsync(base + name + '_' + k); t.flipY = false; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const [head, body, headn, bodyn, headm, bodym, hr] = await Promise.all([get('head.jpg', 1), get('body.jpg', 1), get('headn.jpg'), get('bodyn.jpg'), get('headm.jpg'), get('bodym.jpg'), hair ? get('hair.png', 1) : null]); return { head, body, headn, bodyn, headm, bodym, hair: hr };
}
export function hairMaterial(T) {                   // strands are flat cards: lit as part of the round head, whichever side you see
  const m = new THREE.MeshStandardMaterial({ map: T.hair, alphaTest: .38, side: THREE.DoubleSide, roughness: .8 });
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;').replace('#include <opaque_fragment>', 'outgoingLight = totalDiffuse + totalSpecular * vec3(.16, .14, .12);      // hair drinks light: without this a lamp behind the head turns its edge white\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'family-hair2'; return m;
}
export function skinMaterial(T, part, shared) {
  const h = part === 'Head', m = new THREE.MeshStandardMaterial({ map: h ? T.head : T.body, normalMap: h ? T.headn : T.bodyn, normalScale: new THREE.Vector2(1, -1), roughness: 1, metalness: 0 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, shared, { uMask: { value: h ? T.headm : T.bodym } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
        attribute float _blood, _kind; uniform float uGore, uTime; varying vec3 vRest; varying float vBlood, vKind, vMeat; ${NOISE}`)
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>
        vRest = position; vBlood = _blood; vKind = _kind; vMeat = smoothstep(.72,.95,_blood)*clamp(uGore*1.6,0.,1.);
        if (vMeat > 0.) transformed += normalize(objectNormal) * vMeat * (.030*meatH(position) - .012);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        uniform sampler2D uMask; uniform float uGore, uTime, uNear; varying vec3 vRest; varying float vBlood, vKind, vMeat; float gBl = 0.; ${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        if (uNear > 0. && length(vViewPosition) < uNear*(.86+.28*fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715)))))) discard;      // your own body never fills your eyes
        vec3 mk = texture2D(uMask, vMapUv).rgb; float skin_ = mk.r, clump = n3(vRest*170.), bk = vBlood*uGore;
        if (skin_ > .01) diffuseColor.rgb *= mix(vec3(1.), mix(vec3(1.05,.97,.95), vec3(.97,1.01,1.01), n3(vRest*34.))*(.95+.10*n3(vRest*95.+4.)), skin_);
        if (vKind > 1.5) { diffuseColor.rgb = mix(vec3(.60,.50,.36), vec3(.20,.02,.02), clamp(n3(vRest*60.)*1.6-.3,0.,1.)); skin_ = 0.; }
        else if (vKind > .5) { diffuseColor.rgb = vec3(.030,.006,.006); skin_ = 0.; }
        if (bk > .02) { float run = n3(vec3(vRest.x*105., vRest.y*16.+uTime*.16, vRest.z*105.)), blot = n3(vRest*42.); gBl = smoothstep(.0, .13, bk - (run*.58+blot*.42)); }      // broad stains plus thin runs that creep downward
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.115,.0022,.0030)*(.55+.9*clump), gBl);
        if (vMeat > .01 && vKind < 1.5) { float q = meatH(vRest), st = n3(vRest*vec3(190.,60.,190.)+9.); vec3 mt = mix(vec3(.30,.030,.022), vec3(.035,.0012,.0016), smoothstep(.28,.66,q)); mt = mix(mt, vec3(.52,.30,.15), smoothstep(.62,.78,st)*smoothstep(.45,.25,q)*.7); diffuseColor.rgb = mix(diffuseColor.rgb, mt, vMeat); }`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness * mk.g; roughnessFactor = mix(roughnessFactor, roughnessFactor*(.85+.3*n3(vRest*60.)), skin_);
        roughnessFactor = mix(roughnessFactor, mix(.40, .30, vMeat), gBl);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        if (gBl + vMeat > .01) { float hb = n3(vRest*260.)*.3 + gBl*.35 - vMeat*meatH(vRest)*22.; vec3 pp = -vViewPosition, px = dFdx(pp), py = dFdy(pp), r1 = cross(py, normal), r2 = cross(normal, px); float dt = dot(px, r1);
          normal = normalize(abs(dt)*normal - .0005*sign(dt)*(dFdx(hb)*r1 + dFdy(hb)*r2)); }`)
      .replace('#include <opaque_fragment>', `
        { float lu = dot(outgoingLight, vec3(.3,.6,.1)), rim = pow(1.-clamp(dot(normalize(vViewPosition), normal),0.,1.), 3.); outgoingLight *= 1. + rim*.35*(1.-skin_)*(1.-gBl);
          outgoingLight *= mix(vec3(1.), mix(vec3(1.18,.96,.90), vec3(1.02,1.,.99), smoothstep(.0,.22,lu)), skin_*(1.-gBl)); }      // light that has gone through skin comes back red
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'family-skin'; return m;
}
