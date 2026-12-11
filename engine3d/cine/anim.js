// Animated proof of the new format: narrator-driven absurd escalation, a new shot every 1-3 s.
// window.frame(t) renders the composite frame (3D + captions) at time t and returns a JPEG data URL.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { makeLook, W, H } from './look.js';
import { loadCharacter, pose2 as pose, std } from './chars.js';
import { apartment, street, moon, pizzaSlice, dumbbell } from './sets.js';

const look = makeLook(document.getElementById('c'));
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const lerp = (a, b, k) => a + (b - a) * k;
const lerp3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
const wob = (t, s = 1) => [Math.sin(t * 1.3) * 0.012 * s + Math.sin(t * 2.9) * 0.006 * s, Math.sin(t * 1.7 + 1) * 0.01 * s, 0];   // handheld drift
const blink = (t, seed) => ((t + seed) % 3.4) < 0.11;

// ------------------------------------------------------------------ scenes
const S = { apt: look.newScene(), street: look.newScene(), moon: look.newScene() };
apartment(S.apt); street(S.street); moon(S.moon);
const A = { bix: await loadCharacter(S.apt, 'bix'), brutus: await loadCharacter(S.apt, 'brutus') };
const R = { bix: await loadCharacter(S.street, 'bix') };
const M = { bix: await loadCharacter(S.moon, 'bix'), brutus: await loadCharacter(S.moon, 'brutus') };

const hold = (c, side, obj, pos = [0, -0.1, 0.03], rotE = [0, 0, 0]) => {
  const bone = c.bones[side ? 'handL' : 'handR'];
  c.root.updateMatrixWorld(true);
  const wp = new THREE.Vector3(); bone.getWorldPosition(wp);
  obj.position.copy(wp).add(new THREE.Vector3(...pos)); obj.rotation.set(...rotE);
  bone.attach(obj); return obj;
};
// props are attached in the rest pose, so hands carry them through any pose
pose(A.bix, {}); hold(A.bix, 1, pizzaSlice(S.apt), [0.0, -0.1, 0.06], [-1.4, 0, 0.3]);
pose(A.brutus, {});
const db = dumbbell(S.apt);
const remote = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.045, 0.28, 2, 0.016), std(0x4a4f5c, 0.35));
remote.position.set(0.2, 0.09, 0.02); remote.rotation.set(0.3, 0.2, 1.2); db.add(remote);
for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.013, 10, 8), std(i ? 0xeeeeee : 0xff3b30, 0.4, i ? {} : { emissive: 0xff2a20, emissiveIntensity: 0.6 })); b.position.set(0, 0.025, -0.07 + i * 0.05); remote.add(b); }
hold(A.brutus, 1, db, [0, -0.09, 0.02], [0, 0, Math.PI / 2]);
pose(R.bix, {});
const box = new THREE.Mesh(new RoundedBoxGeometry(0.45, 0.07, 0.45, 2, 0.01), std(0xefe6d6, 0.9)); hold(R.bix, 1, box, [0.05, -0.03, 0.0], [2.3, 0, 0]);
pose(M.bix, {}); hold(M.bix, 1, pizzaSlice(S.moon), [0.0, -0.1, 0.06], [-1.4, 0, 0.3]);
pose(M.brutus, {});

// ------------------------------------------------------------------ narration + captions (phrase times from the voice track)
const PHRASES = [
  [0.47, 2.4, 'Bix had one rule: never work out.', ['NEVER']],
  [3.05, 6.2, 'So when Brutus hid the TV remote inside a dumbbell,', ['REMOTE', 'DUMBBELL']],
  [6.43, 8.2, 'Bix did the only logical thing.', ['LOGICAL']],
  [8.81, 9.38, 'He moved out.', ['OUT']],
  [9.87, 10.4, 'To the moon.', ['MOON']],
];
const WORDS = [];
for (const [a, b, text, hot] of PHRASES) {
  const ws = text.split(' '), total = ws.reduce((s, w) => s + w.length + 2, 0);
  let t = a;
  for (const w of ws) { const d = (b - a) * (w.length + 2) / total; const clean = w.replace(/[^A-Za-z']/g, '').toUpperCase(); WORDS.push({ t0: t, t1: t + d, w: w.toUpperCase(), hot: hot.includes(clean) }); t += d; }
}
// group into 1-3 word chunks; a chunk stays until the next starts
const CHUNKS = [];
for (let i = 0; i < WORDS.length;) {
  const n = WORDS[i].hot || (WORDS[i + 1] && WORDS[i + 1].hot) ? 1 : (WORDS[i].w.length + (WORDS[i + 1]?.w.length || 0) < 11 ? 2 : 1);
  const ws = WORDS.slice(i, i + n); CHUNKS.push({ t0: ws[0].t0, t1: ws[ws.length - 1].t1, ws }); i += n;
}
const comp = document.createElement('canvas'); comp.width = W; comp.height = H;
const g = comp.getContext('2d');
function captions(t) {
  const ci = CHUNKS.findIndex((c, i) => t >= c.t0 && t < (CHUNKS[i + 1] ? Math.min(CHUNKS[i + 1].t0, c.t1 + 0.6) : c.t1 + 0.6));
  if (ci < 0) return;
  const c = CHUNKS[ci], k = easeOut((t - c.t0) / 0.12), sc = 0.8 + 0.2 * k + 0.06 * Math.sin(Math.min(1, (t - c.t0) / 0.18) * Math.PI);
  g.save(); g.translate(W / 2, 1180); g.scale(sc, sc);
  g.font = '900 104px "Inter Display", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  const text = c.ws.map((w) => w.w).join(' ');
  let x = -g.measureText(text).width / 2;
  for (const w of c.ws) {
    const ww = g.measureText(w.w + ' ').width;
    g.lineWidth = 22; g.strokeStyle = '#141018'; g.strokeText(w.w, x + g.measureText(w.w).width / 2, 0);
    g.fillStyle = w.hot ? '#ffd23f' : '#ffffff'; g.fillText(w.w, x + g.measureText(w.w).width / 2, 0);
    x += ww;
  }
  g.restore();
}

// ------------------------------------------------------------------ shots
const SHOTS = [
  { t0: 0.0, t1: 3.0, scene: 'apt', run(t, u) {   // establishing: Bix on the couch eating, slow push-in
      const bite = Math.max(0, Math.sin(t * 2.2)) ** 3;
      pose(A.bix, { pos: [-0.45, 0, -1.55], rotY: 0.3, hipY: 0.28, legs: [[-1.45, 1.5], [-1.4, 1.45]], lean: -0.32 + 0.01 * Math.sin(t * 2), headX: 0.22 + 0.05 * bite, headY: 0.15,
        emo: 'smug', mouth: 0.18 * Math.max(0, Math.sin(t * 11)) * (1 - bite), blink: blink(t, 0.3), look: 0.6, arms: [[-0.2, 0.25, -0.6], [-0.85 - 0.25 * bite, 0.2, -1.65 - 0.25 * bite]] });
      pose(A.brutus, { pos: [2.1, 0, -0.9], rotY: -1.2, emo: 'happy', mouth: 0.3, blink: blink(t, 1.2), arms: [[0, 0.15, -0.2], [0, 0.2, -0.4 - 1.7 * (0.5 - 0.5 * Math.cos(t * 4))]] });
      look.shot(lerp3([-0.2, 1.5, 4.9], [-0.25, 1.3, 3.9], ease(u)).map((v, i) => v + wob(t)[i]), [0.0, 0.95, -1.2], 40, null, 0.0022);
    } },
  { t0: 3.0, t1: 6.3, scene: 'apt', run(t, u) {   // Brutus close: the remote inside the dumbbell, slow orbit
      const curl = 0.5 - 0.5 * Math.cos(t * 3.2);
      pose(A.brutus, { pos: [1.2, 0, -0.75], rotY: -0.45, emo: 'smug', mouth: 0, blink: blink(t, 1.2), look: 0.3, headY: 0.15, lean: 0.03 * Math.sin(t * 2),
        arms: [[0, 0.12, -0.25], [-0.45, 0.05, -0.4 - 1.75 * curl]] });
      pose(A.bix, { pos: [-0.45, 0, -1.55], rotY: 0.3, hipY: 0.28, legs: [[-1.45, 1.5], [-1.4, 1.45]], lean: -0.32, headX: 0.2, emo: 'neutral', blink: blink(t, 0.3), look: 0.6, arms: [[-0.2, 0.25, -0.6], [-0.85, 0.2, -1.65]] });
      // aim between the face and the dumbbell so the remote is always in frame
      A.brutus.root.updateMatrixWorld(true);
      const hp = new THREE.Vector3(), dp = new THREE.Vector3(); A.brutus.bones.head.getWorldPosition(hp); db.getWorldPosition(dp);
      const aim = [lerp(hp.x, dp.x, 0.4), hp.y - 0.12, lerp(hp.z, dp.z, 0.4)];
      const a = lerp(-0.55, -0.3, ease(u)), r = 2.5;
      look.shot([aim[0] + Math.sin(a) * r, 1.6 - 0.1 * u, aim[2] + Math.cos(a) * r].map((v, i) => v + wob(t)[i]), aim, 40, r, 0.0035);
    } },
  { t0: 6.3, t1: 8.65, scene: 'apt', run(t, u) {   // Bix close-up: shock, then the "logical" squint, zoom punch on the cut
      const lt = t - 6.3, shock = lt < 0.9;
      pose(A.bix, { pos: [-0.45, 0, -1.55], rotY: 0.3, hipY: 0.28, legs: [[-1.45, 1.5], [-1.4, 1.45]], lean: shock ? -0.2 : -0.28, headX: shock ? -0.05 : 0.12, headZ: shock ? 0 : 0.12,
        emo: shock ? 'shocked' : 'smug', mouth: shock ? 0.35 : 0, look: shock ? 0 : -0.4, blink: !shock && blink(t, 0.3), arms: [[-0.2, 0.25, -0.6], [-0.4, 0.2, -1.2]] });
      // every shot poses every character in its scene: frames render in parallel workers, so no pose may leak from the previous shot
      pose(A.brutus, { pos: [1.2, 0, -0.75], rotY: -0.45, emo: 'smug', blink: blink(t, 1.2), look: 0.3, headY: 0.15, arms: [[0, 0.12, -0.25], [-0.45, 0.05, -0.4]] });
      const punch = 1 - easeOut(lt / 0.25);
      look.shot([0.05, 1.58, 0.45 - 0.3 * ease(u)].map((v, i) => v + wob(t, 1.5)[i]), [-0.42, 1.48, -1.45], 30 - 6 * punch, null, 0.005);
    } },
  { t0: 8.65, t1: 9.75, scene: 'street', run(t, u) {   // he moved out: run cycle toward a backing camera
      const ph = t * 10.5, s = Math.sin(ph);
      const z = lerp(-6, -2.6, u);
      pose(R.bix, { pos: [0.3, Math.abs(Math.cos(ph)) * 0.05, z], rotY: 0, emo: 'happy', mouth: 0.4, lean: 0.22, headX: -0.15,
        legs: [[-0.75 * s, 0.25 + 0.75 * Math.max(0, s)], [0.75 * s, 0.25 + 0.75 * Math.max(0, -s)]], arms: [[0.7 * s, 0.2, -1.3], [-0.9, 0.35, -1.4]] });
      look.shot([0.9, 0.75, z + 3.6].map((v, i) => v + wob(t, 2)[i]), [0.3, 1.0, z], 38, null, 0.003);
    } },
  { t0: 9.75, t1: 11.9, scene: 'moon', run(t, u) {   // to the moon: crane down onto Bix relaxing, Brutus' rocket behind
      pose(M.bix, { pos: [0.35, 0.02, -0.2], rotY: 0.2, hipY: 0.2, legs: [[-1.45, 1.5], [-1.4, 1.45]], lean: -0.35, headX: 0.25, emo: 'smug', blink: blink(t, 0.3), look: -0.3,
        arms: [[-0.3, 0.5, -0.4], [-0.9, 0.2, -1.7]] });
      pose(M.brutus, { pos: [-1.9, 0.1, -3.4], rotY: 0.75, emo: 'angry', mouth: 0.9, lean: 0.15, arms: [[-1.2, 0.3, -0.2], [0.2, 0.9, -1.9]], legs: [[-0.55, 0.3], [0.45, 0.4]] });
      M.brutus.root.visible = t > 10.9;   // the reveal lands on the last beat
      const k = easeOut(u * 1.3);
      look.shot(lerp3([2.6, 4.2, 6.5], [2.2, 1.0, 4.6], k).map((v, i) => v + wob(t)[i]), lerp3([-0.3, 3.0, -4], [-0.9, 1.6, -3.0], k), 42, 4.9, 0.0025);
    } },
];
export const DURATION = 11.9;

window.frame = (t) => {
  const sh = SHOTS.find((s) => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1];
  look.setScene(S[sh.scene]);
  sh.run(t, clamp((t - sh.t0) / (sh.t1 - sh.t0)));
  look.draw(t);
  g.drawImage(document.getElementById('c'), 0, 0);
  // white flash on cuts into a new location
  for (const s of SHOTS) if (s.scene !== 'apt' && t >= s.t0 && t < s.t0 + 0.08) { g.fillStyle = `rgba(255,255,255,${0.5 * (1 - (t - s.t0) / 0.08)})`; g.fillRect(0, 0, W, H); }
  captions(t);
  return comp.toDataURL('image/jpeg', 0.9);
};
window.duration = DURATION;
window.ready = true;
