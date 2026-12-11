// Prototype stills for the cinematic redesign. proto.html?shot=<name>; window.still() returns a JPEG data URL.
import * as THREE from 'three';
import { makeLook } from './look.js';
import { loadCharacter, pose2 as pose } from './chars.js';
import { apartment, street, moon, gym, peak, pizzaSlice, dumbbell } from './sets.js';

const look = makeLook(document.getElementById('c'));
const { scene } = look;
const shot = new URLSearchParams(location.search).get('shot') || 'lineup';
const bix = await loadCharacter(scene, 'bix');
const brutus = await loadCharacter(scene, 'brutus');
// props go in a hand: side 0 = right hand (-X), 1 = left hand (+X); offsets are in world-aligned rest space
const hold = (c, side, obj, pos = [0, -0.1, 0.03], rotE = [0, 0, 0]) => {
  const bone = c.bones[side ? 'handL' : 'handR'];
  c.root.updateMatrixWorld(true);
  const wp = new THREE.Vector3(); bone.getWorldPosition(wp);
  obj.position.copy(wp).add(new THREE.Vector3(...pos)); obj.rotation.set(...rotE);
  bone.attach(obj); return obj;
};
const sit = { hipY: 0.28, legs: [[-1.45, 1.5], [-1.4, 1.45]] };

const SHOTS = {
  lineup() {
    apartment(scene);
    pose(bix, { pos: [-0.42, 0, -0.3], rotY: 0.25, emo: 'smug', lean: -0.05, headZ: 0.08, arms: [[0.1, 0.1, -0.3], [-0.9, 0.25, -1.7]], legs: [[0.05, 0], [-0.1, 0.1]] });
    hold(bix, 1, pizzaSlice(scene), [0, -0.1, 0.08], [-1.2, 0, 0.3]);
    pose(brutus, { pos: [0.48, 0, -0.5], rotY: -0.3, emo: 'happy', mouth: 0.45, arms: [[-0.2, 0.55, -2.3], [0.1, 0.55, -0.4]], legs: [[0.06, 0], [-0.06, 0]] });
    hold(brutus, 0, dumbbell(scene), [0, -0.07, 0.02], [0, 0, Math.PI / 2]);
    look.shot([0.0, 1.15, 5.6], [0.0, 0.95, -0.4], 30, null, 0.002);
  },
  apartment() {
    apartment(scene);
    pose(bix, { pos: [-0.45, 0, -1.55], rotY: 0.3, ...sit, lean: -0.32, headX: 0.22, headY: 0.15, emo: 'smug', look: 0.6, arms: [[-0.2, 0.25, -0.6], [-1.0, 0.2, -1.75]] });
    hold(bix, 1, pizzaSlice(scene), [0, -0.1, 0.08], [-1.3, 0, 0.4]);
    pose(brutus, { pos: [1.25, 0, -0.75], rotY: -1.05, emo: 'angry', mouth: 0.8, lean: 0.12, headX: 0.05, arms: [[-1.35, 0.25, -0.15], [-0.4, 0.6, -2.0]], legs: [[-0.25, 0.1], [0.25, 0.05]] });
    hold(brutus, 1, dumbbell(scene), [0, -0.07, 0.02], [0, 0, Math.PI / 2]);
    look.shot([-0.3, 1.45, 4.6], [0.35, 0.85, -1.1], 40, 5.6, 0.002);
  },
  street() {
    street(scene);
    pose(brutus, { pos: [0.4, 0, -1.6], rotY: 0.08, emo: 'happy', mouth: 0.7, lean: 0.25, arms: [[-1.1, 0.2, -1.4], [0.9, 0.3, -0.4]], legs: [[-1.0, 0.4], [0.55, 1.3]], hipY: 0.04 });
    pose(bix, { pos: [1.05, 0.55, -3.0], rootX: 1.35, rotY: -0.1, emo: 'shocked', mouth: 0.6, headX: -0.9, look: 0, arms: [[-2.9, 0.25, -0.1], [-2.6, 0.45, -0.5]], legs: [[0.15, 0.3], [-0.05, 0.6]] });
    hold(bix, 1, pizzaSlice(scene), [0, -0.1, 0.06], [-0.4, 0, 0.2]);
    look.shot([1.9, 0.6, 4.2], [0.5, 1.15, -2.2], 38, null, 0.002);
  },
  moon() {
    moon(scene);
    pose(bix, { pos: [0.35, 0.02, -0.2], rotY: 0.2, ...sit, hipY: -0.08, lean: -0.35, headX: 0.25, emo: 'smug', look: -0.5, arms: [[-0.3, 0.5, -0.4], [-1.0, 0.2, -1.8]] });
    hold(bix, 1, pizzaSlice(scene), [0, -0.1, 0.08], [-1.3, 0, 0.4]);
    pose(brutus, { pos: [-1.9, 0.1, -3.4], rotY: 0.75, emo: 'angry', mouth: 0.9, lean: 0.15, arms: [[-1.2, 0.3, -0.2], [0.2, 0.9, -1.9]], legs: [[-0.55, 0.3], [0.45, 0.4]] });
    hold(brutus, 1, dumbbell(scene), [0, -0.07, 0.02], [0, 0, Math.PI / 2]);
    look.shot([2.2, 1.0, 4.6], [-0.9, 1.7, -3.0], 42, 4.9, 0.0025);
  },
  gym() {
    gym(scene);
    pose(brutus, { pos: [0.75, 0, -0.4], rotY: -0.5, emo: 'happy', mouth: 0.5, arms: [[-2.7, 0.2, -0.3], [0.1, 0.2, -0.3]] });
    pose(bix, { pos: [-0.6, 0, 0.1], rotY: 0.6, emo: 'smug', look: 0.5, headX: -0.35, arms: [[0.1, 0.15, -0.3], [-0.2, 0.15, -2.0]] });
    look.shot([0.2, 1.4, 5.0], [0.1, 1.5, -0.6], 40, null, 0.002);
  },
  peak() {
    peak(scene);
    pose(brutus, { pos: [0.55, 0, -0.3], rotY: -0.35, emo: 'shocked', mouth: 0.6, lean: 0.2, arms: [[-1.4, 0.2, -0.6], [0.2, 0.5, -0.3]], legs: [[-0.3, 0.3], [0.2, 0.1]] });
    pose(bix, { pos: [-0.55, 0, -0.1], rotY: 0.5, emo: 'smug', arms: [[0.0, 0.2, -0.3], [-1.0, 0.2, -1.7]] });
    hold(bix, 1, pizzaSlice(scene), [0, -0.1, 0.08], [-1.3, 0, 0.4]);
    look.shot([0.3, 1.3, 4.4], [0, 1.1, -0.3], 42, null, 0.0025);
  },
};
SHOTS[shot]();
window.still = () => look.render(1.3);
window.ready = true;
