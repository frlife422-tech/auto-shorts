// lean pipeline + look presets, evaluated in page. Defines window.__lean
(() => {
const B = window.__B, T = B.THREE, r = B.renderer, W = 1080, H = 1920;
const L = window.__lean = { focus: 3, aperture: 0.001, maxblur: 0.007, bloom: 0.0, thr: 0.78, sat: 1.12, con: 1.05, vig: 0.22, grain: 0.0, warm: 0.0, frame: 0 };
// 1) 4-tap PCF: replace the 17-tap PCF branch (only used when shadowMap.type = PCFShadowMap)
const SC = T.ShaderChunk;
SC.shadowmap_pars_fragment = SC.shadowmap_pars_fragment.replace(/#if defined\( SHADOWMAP_TYPE_PCF \)[\s\S]*?#elif defined\( SHADOWMAP_TYPE_PCF_SOFT \)/,
`#if defined( SHADOWMAP_TYPE_PCF )
      vec2 ts = shadowRadius * 0.75 / shadowMapSize;
      shadow = 0.25 * ( texture2DCompare( shadowMap, shadowCoord.xy + vec2(-ts.x, -ts.y), shadowCoord.z ) +
        texture2DCompare( shadowMap, shadowCoord.xy + vec2( ts.x, -ts.y), shadowCoord.z ) +
        texture2DCompare( shadowMap, shadowCoord.xy + vec2(-ts.x,  ts.y), shadowCoord.z ) +
        texture2DCompare( shadowMap, shadowCoord.xy + vec2( ts.x,  ts.y), shadowCoord.z ) );
    #elif defined( SHADOWMAP_TYPE_PCF_SOFT )`);
L.useShadows = (type) => { r.shadowMap.type = T[type]; B.sun.shadow.radius = 1.5; if (B.sun.shadow.map) { B.sun.shadow.map.dispose(); B.sun.shadow.map = null; }
  B.scene.traverse((o) => { if (o.material) [].concat(o.material).forEach((m) => m.needsUpdate = true); }); };
// 2) post: canvas (MSAA, tone-mapped sRGB) -> FramebufferTexture; quarter-res depth; half-res bokeh; quarter-res bloom; one final full-res pass
const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const quad = (fs, u) => { const m = new T.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false });
  const mesh = new T.Mesh(new T.PlaneGeometry(2, 2), m); mesh.frustumCulled = false; const sc = new T.Scene(); sc.add(mesh); const cam = new T.Camera(); return { u, render: (rt) => { r.setRenderTarget(rt); r.render(sc, cam); } }; };
const rt = (w, h) => new T.WebGLRenderTarget(w, h, { type: T.UnsignedByteType, depthBuffer: false });
const ft = new T.FramebufferTexture(W, H); ft.minFilter = ft.magFilter = T.LinearFilter;
const dq = new T.WebGLRenderTarget(270, 480, { type: T.UnsignedByteType });
const half = rt(540, 960), qa = rt(270, 480), qb = rt(270, 480);
const dm = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, blending: T.NoBlending });
const cocGLSL = `
#include <packing>
uniform sampler2D tDepth; uniform float focus, aperture, maxblur, nearClip, farClip;
float coc(vec2 uv){ float vz = perspectiveDepthToViewZ(unpackRGBAToDepth(texture2D(tDepth, uv)), nearClip, farClip); return clamp((focus + vz) * aperture, -maxblur, maxblur); }`;
const common = () => ({ tDepth: { value: dq.texture }, focus: { value: 3 }, aperture: { value: 0.001 }, maxblur: { value: 0.007 }, nearClip: { value: B.camera.near }, farClip: { value: B.camera.far } });
const bok = quad(`uniform sampler2D tColor; varying vec2 vUv; ${cocGLSL}
void main(){ vec2 b = vec2(coc(vUv)) * vec2(1.0, ${(W / H).toFixed(4)});
  vec3 col = texture2D(tColor, vUv).rgb;
  col += texture2D(tColor, vUv + vec2( 0.40, 0.00) * b).rgb + texture2D(tColor, vUv + vec2(-0.40, 0.00) * b).rgb;
  col += texture2D(tColor, vUv + vec2( 0.20, 0.35) * b).rgb + texture2D(tColor, vUv + vec2(-0.20,-0.35) * b).rgb;
  col += texture2D(tColor, vUv + vec2(-0.20, 0.35) * b).rgb + texture2D(tColor, vUv + vec2( 0.20,-0.35) * b).rgb;
  col += texture2D(tColor, vUv + vec2( 0.00, 0.20) * b).rgb + texture2D(tColor, vUv + vec2( 0.00,-0.20) * b).rgb;
  col += texture2D(tColor, vUv + vec2( 0.17, 0.10) * b).rgb + texture2D(tColor, vUv + vec2(-0.17,-0.10) * b).rgb;
  col += texture2D(tColor, vUv + vec2(-0.17, 0.10) * b).rgb + texture2D(tColor, vUv + vec2( 0.17,-0.10) * b).rgb;
  gl_FragColor = vec4(col / 13.0, 1.0); }`, { tColor: { value: ft }, ...common() });
const bright = quad(`uniform sampler2D t; uniform float thr; varying vec2 vUv;
  vec3 f(vec2 o){ vec3 c = texture2D(t, vUv + o).rgb; float l = max(c.r, max(c.g, c.b)); return c * smoothstep(thr, 1.0, l); }
  void main(){ vec2 p = vec2(1.0/1080.0, 1.0/1920.0) * 1.5; gl_FragColor = vec4(0.25*(f(-p)+f(p)+f(vec2(p.x,-p.y))+f(vec2(-p.x,p.y))), 1.0); }`, { t: { value: ft }, thr: { value: 0.78 } });
const blur = quad(`uniform sampler2D t; uniform vec2 dir; varying vec2 vUv;
  void main(){ vec3 c = texture2D(t, vUv).rgb * 0.29; c += (texture2D(t, vUv + dir*1.3).rgb + texture2D(t, vUv - dir*1.3).rgb) * 0.24;
  c += (texture2D(t, vUv + dir*3.2).rgb + texture2D(t, vUv - dir*3.2).rgb) * 0.115; gl_FragColor = vec4(c, 1.0); }`, { t: { value: null }, dir: { value: new T.Vector2() } });
const fin = quad(`uniform sampler2D tColor, tHalf, tBloom; uniform float bloom, sat, con, vig, grain, warm, seed; varying vec2 vUv; ${cocGLSL}
  float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }
  void main(){ vec3 s = texture2D(tColor, vUv).rgb; float k = clamp(abs(coc(vUv)) / 0.0025, 0.0, 1.0);
    vec3 c = mix(s, texture2D(tHalf, vUv).rgb, k);
    c += bloom * texture2D(tBloom, vUv).rgb;
    float l = dot(c, vec3(0.299, 0.587, 0.114)); c = mix(vec3(l), c, sat); c = (c - 0.5) * con + 0.5;
    c += warm * vec3(0.06, 0.01, -0.05) * (l - 0.35);                     // split-tone: cool shadows, warm highlights
    vec2 d = (vUv - 0.5) * vec2(0.75, 1.0); c *= 1.0 - vig * smoothstep(0.3, 0.75, length(d));
    c += (h(vUv * 1000.0) - 0.5) * grain;
    gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0); }`, { tColor: { value: ft }, tHalf: { value: half.texture }, tBloom: { value: qa.texture }, bloom: { value: 0 }, sat: { value: 1.12 }, con: { value: 1.05 }, vig: { value: 0.22 }, grain: { value: 0 }, warm: { value: 0 }, seed: { value: 0 }, ...common() });
L.render = () => {
  for (const q of [bok, fin]) { q.u.focus.value = window.__B.bokeh.uniforms.focus.value; q.u.aperture.value = window.__B.bokeh.uniforms.aperture.value; }
  // depth at quarter res
  const bg = B.scene.background, fog = B.scene.fog; B.scene.overrideMaterial = dm; B.scene.background = null; B.scene.fog = null;
  const cc = r.getClearColor(new T.Color()), ca = r.getClearAlpha(); r.setClearColor(0xffffff, 1); r.setRenderTarget(dq); r.clear(); r.render(B.scene, B.camera);
  B.scene.overrideMaterial = null; B.scene.background = bg; B.scene.fog = fog; r.setClearColor(cc, ca);
  // scene to canvas, grab it
  r.setRenderTarget(null); r.render(B.scene, B.camera); r.copyFramebufferToTexture(ft);
  bok.render(half);
  if (L.bloom > 0) { bright.u.thr.value = L.thr; bright.render(qa);
    for (const [src, dst, dx, dy] of [[qa, qb, 1 / 270, 0], [qb, qa, 0, 1 / 480], [qa, qb, 2 / 270, 0], [qb, qa, 0, 2 / 480]]) { blur.u.t.value = src.texture; blur.u.dir.value.set(dx, dy); blur.render(dst); } }
  Object.assign(fin.u, {}); fin.u.bloom.value = L.bloom; fin.u.sat.value = L.sat; fin.u.con.value = L.con; fin.u.vig.value = L.vig; fin.u.grain.value = L.grain; fin.u.warm.value = L.warm; fin.u.seed.value = (L.frame++ % 97) * 0.37;
  fin.render(null);
};
// 3) look presets (street set)
L.preset = (name) => {
  const s = B.scene;
  const emis = (k) => { for (const m of Object.values(B.mats)) if (m.emissiveIntensity > 0 && m.emissive && m.emissive.getHex()) { m.userData.e0 ??= m.emissiveIntensity; m.emissiveIntensity = m.userData.e0 * k; } };
  if (name === 'golden') {
    s.background = new T.Color(0xf6c28e); s.fog = new T.Fog(0xf2c49a, 9, 34);
    B.sun.color.set(0xffa860); B.sun.intensity = 3.4; B.sun.position.set(6.5, 3.4, 6.5);
    B.hemi.color.set(0x9cb8ff); B.hemi.groundColor.set(0x7a5038); B.hemi.intensity = 0.9;
    B.fill.color.set(0x8fa8ff); B.fill.intensity = 2.5; B.rim.color.set(0xffb060); B.rim.intensity = 3.0;
    emis(1.6); Object.assign(L, { bloom: 0.55, thr: 0.8, sat: 1.15, con: 1.08, vig: 0.28, grain: 0.035, warm: 1.0 });
  } else if (name === 'night') {
    s.background = new T.Color(0x0c1630); s.fog = new T.Fog(0x101a36, 7, 26);
    B.sun.color.set(0x9db0ff); B.sun.intensity = 1.3; B.sun.position.set(3, 6, 7);
    B.hemi.color.set(0x3b4f8a); B.hemi.groundColor.set(0x1a1410); B.hemi.intensity = 0.8;
    B.fill.color.set(0xffb060); B.fill.intensity = 14; B.fill.distance = 9; B.fill.position.set(-0.9, 3.2, 0.6);   // street-lamp pool
    B.rim.color.set(0x8fb0ff); B.rim.intensity = 2.6;
    emis(3.0); Object.assign(L, { bloom: 0.9, thr: 0.7, sat: 1.1, con: 1.1, vig: 0.35, grain: 0.04, warm: 0.6 });
  } else if (name === 'day') {
    s.fog = new T.Fog(0xcfe6ff, 12, 45); Object.assign(L, { bloom: 0.25, thr: 0.9, grain: 0.025, warm: 0.5, vig: 0.24 });
  }
};
})();
