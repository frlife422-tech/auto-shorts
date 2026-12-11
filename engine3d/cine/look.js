// Renderer + "film" post chain: bloom -> depth of field -> tone map -> grade (split-tone, vignette, grain, fringe).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const W = 1080, H = 1920;

const GradeShader = {
  uniforms: {
    tDiffuse: { value: null }, uTime: { value: 0 }, uVig: { value: 0.38 }, uGrain: { value: 0.035 },
    uShadow: { value: new THREE.Color(0.9, 0.98, 1.08) }, uHigh: { value: new THREE.Color(1.06, 1.0, 0.92) }, uFringe: { value: 0.0016 }, uAspect: { value: W / H },
  },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uTime, uVig, uGrain, uFringe, uAspect; uniform vec3 uShadow, uHigh; varying vec2 vUv;
    float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
    void main(){
      vec2 d = vUv - 0.5;
      vec3 c;
      c.r = texture2D(tDiffuse, vUv + d * uFringe * 2.0).r;
      c.g = texture2D(tDiffuse, vUv).g;
      c.b = texture2D(tDiffuse, vUv - d * uFringe * 2.0).b;
      float l = dot(c, vec3(0.299, 0.587, 0.114));
      c *= mix(uShadow, uHigh, smoothstep(0.15, 0.85, l));
      c = mix(c, c * c * (3.0 - 2.0 * c), 0.18);                 // gentle S-curve
      float r = length(vec2(d.x * uAspect, d.y)) * 1.55;
      c *= 1.0 - uVig * smoothstep(0.45, 1.15, r);
      c += (hash(vUv * 1000.0 + uTime) - 0.5) * uGrain;
      gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
    }`,
};

export function makeLook(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex; scene.environmentIntensity = 0.35;
  const camera = new THREE.PerspectiveCamera(32, W / H, 0.05, 400);
  const composer = new EffectComposer(renderer);
  composer.setPixelRatio(1); composer.setSize(W, H);
  const renderPass = new RenderPass(scene, camera);
  composer.addPass(renderPass);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.32, 0.55, 0.88);
  composer.addPass(bloom);
  const dof = new BokehPass(scene, camera, { focus: 4, aperture: 0.004, maxblur: 0.008 });
  composer.addPass(dof);
  composer.addPass(new OutputPass());
  const grade = new ShaderPass(GradeShader);
  composer.addPass(grade);
  return {
    renderer, scene, camera, composer, bloom, dof, grade, envTex,
    newScene() { const s = new THREE.Scene(); s.environment = envTex; s.environmentIntensity = 0.35; return s; },
    setScene(s) { renderPass.scene = s; dof.scene = s; },
    shot(pos, target, fov = 32, focusDist = null, aperture = 0.004) {
      camera.position.set(...pos); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(...target);
      const fd = focusDist ?? camera.position.distanceTo(new THREE.Vector3(...target));
      dof.uniforms.focus.value = fd; dof.uniforms.aperture.value = aperture;
    },
    render(t = 0) { grade.uniforms.uTime.value = t; composer.render(); return canvas.toDataURL('image/jpeg', 0.92); },
    draw(t = 0) { grade.uniforms.uTime.value = t; composer.render(); },
  };
}
