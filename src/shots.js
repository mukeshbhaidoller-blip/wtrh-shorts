// WRONG WAY CORRIGAN (Tall Tale 3D). One shot per line, camera always moving.
import * as THREE from 'three';
import { ctx, clamp, lerp, eo, eio, eob } from './core/lib.js';
import { L, Wd } from './core/timing.js';
import { camera } from './core/engine.js';
import * as WD from './core/world.js';
import * as PR from './core/props.js';
import { Toon, PROPS, INK } from './core/toon.js';

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const mix = (a, b, k) => a.clone().lerp(b, k);
const talk = (t, on = 1) => (on ? 0.25 + 0.75 * Math.abs(Math.sin(t * 13)) * (0.6 + 0.4 * Math.sin(t * 5.3)) : 0);
const blink = (t, off = 0) => (((t + off) % 3.3) < 0.12 ? 1 : 0);

// extra hand props
const P2 = {
  wrench: (g, x, y) => { g.save(); g.translate(x, y - 60); g.rotate(-0.3); g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#9AA3AE'; g.beginPath(); g.roundRect(-9, -70, 18, 120, 6); g.fill(); g.stroke(); g.beginPath(); g.arc(0, -84, 28, 0.9, 5.4 + 0.9); g.lineTo(0, -84); g.closePath(); g.fill(); g.stroke(); g.restore(); },
  screwdriver: (g, x, y) => { g.save(); g.translate(x, y - 40); g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#D8343F'; g.beginPath(); g.roundRect(-16, -50, 32, 70, 10); g.fill(); g.stroke(); g.fillStyle = '#C9CED6'; g.beginPath(); g.rect(-5, 20, 10, 90); g.fill(); g.stroke(); g.restore(); },
  plan: (g, x, y) => { g.save(); g.translate(x, y - 80); g.rotate(-0.08); g.fillStyle = '#F4EBD6'; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.rect(-80, -100, 160, 200); g.fill(); g.stroke(); g.fillStyle = INK; g.textAlign = 'center'; g.font = '900 22px Inter'; g.fillText('FLIGHT PLAN', 0, -62); g.fillStyle = '#B5372E'; g.font = '900 24px Inter'; g.fillText('CALIFORNIA', 0, -22); g.fillStyle = '#9B958A'; for (let i = 0; i < 4; i++) g.fillRect(-60, 10 + i * 18, 120, 6); g.restore(); },
  oops: PROPS.sign('OOPS!', '#F2D37A'),
};

const LOOK = {
  doug: { body: '#8A5A3A', pattern: 'plain', hat: 'cap', hatCol: '#5A3A24', neck: 'scarf', neckCol: '#F4EFE4', extra: ['freckles'] },
  official: { body: '#3A3A4A', pattern: 'vest', patCol: '#5A5A6E', hat: 'none', neck: 'tie', neckCol: '#B5372E', extra: ['glasses', 'mustache'] },
  crew: { body: '#3C6FB6', pattern: 'overalls', patCol: '#2E4E8A', hat: 'cap', hatCol: '#D8343F', neck: 'none' },
  crew2: { body: '#F2C230', pattern: 'plain', hat: 'beanie', hatCol: '#3C6FB6', neck: 'none' },
  farmer: { body: '#5FA36A', pattern: 'check', patCol: '#3E7A4A', hat: 'cap', hatCol: '#6B5A3A', neck: 'none', extra: ['mustache'] },
  lady: { body: '#E58A6A', pattern: 'apron', patCol: '#FFF4E0', hat: 'bun', hatCol: '#7A4A2E', neck: 'none' },
  fan: { body: '#7FC8E8', hat: 'boater', hatCol: '#E8C77A', band: '#3C6FB6', neck: 'tie', neckCol: '#D8343F' },
  fan2: { body: '#B98ACF', hat: 'flower', hatCol: '#F29BB5', neck: 'none' },
};
const person = (k, opts) => new Toon({ ...LOOK[k], extra: [...(LOOK[k].extra || [])] }, opts);

function stamp(text, t0, t, { x = 540, y = 620, rot = -0.14, col = '#C8283A', size = 120 } = {}) {
  const sp = clamp((t - t0) / 0.18); if (sp <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const s = lerp(2.4, 1, eo(sp)); ctx.scale(s, s); ctx.globalAlpha = Math.min(1, sp * 1.5);
  ctx.font = `900 ${size}px Inter`; const w = ctx.measureText(text).width + 70;
  ctx.fillStyle = 'rgba(255,253,244,0.55)'; ctx.beginPath(); ctx.roundRect(-w / 2, -size * 0.75, w, size * 1.5, 22); ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 14; ctx.beginPath(); ctx.roundRect(-w / 2, -size * 0.75, w, size * 1.5, 22); ctx.stroke();
  ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 6); ctx.restore();
}
function pill(text, y, a = 1, { bg = 'rgba(20,18,30,0.86)', fg = '#F2D37A', size = 64 } = {}) {
  if (a <= 0) return; ctx.save(); ctx.globalAlpha = Math.min(1, a); ctx.font = `900 ${size}px Inter`; const w = ctx.measureText(text).width + 80;
  ctx.translate(540, y); ctx.scale(lerp(0.85, 1, a), lerp(0.85, 1, a)); ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(-w / 2, -size * 0.8, w, size * 1.6, 30); ctx.fill();
  ctx.fillStyle = fg; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 4); ctx.restore();
}
function bubble(text, x, y, a, tailX = -120) {
  if (a <= 0) return; ctx.save(); ctx.translate(x, y); ctx.scale(a, a); ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = INK; ctx.lineWidth = 8;
  ctx.font = '900 76px Inter'; const w = ctx.measureText(text).width + 110;
  ctx.beginPath(); ctx.roundRect(-w / 2, -95, w, 190, 50); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(tailX, 90); ctx.lineTo(tailX - 50, 190); ctx.lineTo(tailX + 70, 90); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#FFFFFF'; ctx.fillRect(tailX - 4, 80, 70, 14);
  ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 4); ctx.restore();
}

// ── the plane: a high-wing cabin monoplane, nose along +x, wheels on y = 0 ──
function makePlane() {
  const g = new THREE.Group(), M = WD.mat;
  const skin = M({ color: '#C7CDD6', roughness: 0.38, metalness: 0.35 }), red = M({ color: '#C8343F', roughness: 0.5 }), dark = M({ color: '#24242C', roughness: 0.7 });
  const bx = (w, h, d, m, x, y, z, p = g) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; };
  const cy = (r1, r2, h, m, x, y, z, p = g, seg = 16) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m); c.position.set(x, y, z); c.castShadow = c.receiveShadow = true; p.add(c); return c; };
  bx(1.7, 0.08, 1.2, M({ map: WD.T.planks('#7A5236', [1, 1]) }), 0.1, 0.94, 0);   // floor
  bx(1.7, 0.1, 1.24, skin, 0.1, 2.45, 0);                                       // roof
  bx(0.08, 1.5, 1.2, skin, -0.75, 1.7, 0);                                      // back wall
  bx(0.08, 1.5, 1.2, skin, 0.95, 1.7, 0);                                       // firewall
  bx(1.7, 1.5, 0.06, skin, 0.1, 1.7, -0.6);                                     // far wall
  bx(1.7, 0.2, 1.24, red, 0.1, 0.84, 0);                                        // belly stripe
  const panel = bx(0.1, 0.35, 0.8, M({ color: '#3A2A22' }), 0.85, 1.75, 0); panel.rotation.z = 0.3; // dashboard
  const near = new THREE.Group(); g.add(near);
  bx(1.7, 0.55, 0.06, skin, 0.1, 1.22, 0.6, near); bx(1.7, 0.3, 0.06, skin, 0.1, 2.3, 0.6, near);
  bx(0.1, 0.62, 0.06, skin, -0.7, 1.8, 0.6, near); bx(0.1, 0.62, 0.06, skin, 0.9, 1.8, 0.6, near); bx(0.1, 0.62, 0.06, skin, 0.15, 1.8, 0.6, near);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.62), new THREE.MeshStandardMaterial({ color: '#BFE4F7', transparent: true, opacity: 0.28, roughness: 0.05 })); glass.position.set(0.1, 1.8, 0.61); near.add(glass);
  { const s = WD.signBoard('SUNSHINE', { w: 1.3, h: 0.26, bg: '#C8343F', fg: '#FFF4E0', font: 'Inter' }); s.position.set(-1.7, 1.55, 0.56); near.add(s); }
  const cowl = cy(0.6, 0.66, 0.9, red, 1.42, 1.65, 0, g, 20); cowl.rotation.z = Math.PI / 2;
  const hub = cy(0.16, 0.2, 0.3, M({ color: '#E8E2D2', metalness: 0.5, roughness: 0.3 }), 2.0, 1.65, 0); hub.rotation.z = Math.PI / 2;
  const prop = new THREE.Group(); prop.position.set(2.08, 1.65, 0); g.add(prop);
  bx(0.06, 2.5, 0.2, M({ color: '#6B4A2E', roughness: 0.6 }), 0, 0, 0, prop);
  const disk = new THREE.Mesh(new THREE.CircleGeometry(1.25, 32), new THREE.MeshBasicMaterial({ color: '#FFFFFF', transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide })); disk.rotation.y = Math.PI / 2; disk.position.set(2.1, 1.65, 0); g.add(disk);
  const tail = cy(0.14, 0.62, 4.3, skin, -2.9, 1.85, 0, g, 14); tail.rotation.z = Math.PI / 2;
  bx(0.9, 1.1, 0.08, red, -4.6, 2.5, 0); bx(0.9, 0.06, 3.0, skin, -4.6, 1.95, 0);
  bx(1.8, 0.16, 12.4, skin, 0.15, 2.55, 0); bx(0.3, 0.17, 12.42, red, 0.95, 2.55, 0);
  const rod = (a, b, r, m) => { const c = cy(r, r, a.distanceTo(b), m, 0, 0, 0); c.position.copy(a.clone().add(b).multiplyScalar(0.5)); c.lookAt(b); c.rotateX(Math.PI / 2); return c; };
  [-1, 1].forEach((s) => { const r = rod(V3(0.1, 1.0, s * 0.6), V3(0.1, 2.48, s * 3.2), 0.035, dark); if (s > 0) near.add(r); });
  [-1, 1].forEach((s) => { const w = cy(0.42, 0.42, 0.22, dark, 0.7, 0.42, s * 1.15); w.rotation.x = Math.PI / 2; const h = cy(0.14, 0.14, 0.24, M({ color: '#D9D2C2' }), 0.7, 0.42, s * 1.15); h.rotation.x = Math.PI / 2;
    rod(V3(0.7, 0.42, s * 1.1), V3(0.3, 0.95, s * 0.45), 0.04, dark); });
  const tw = cy(0.15, 0.15, 0.1, dark, -4.75, 0.15, 0); tw.rotation.x = Math.PI / 2; rod(V3(-4.75, 0.15, 0), V3(-4.4, 1.6, 0), 0.03, dark);
  [[-1.4, 1.75, 0.53, '#A8AFB9'], [-2.6, 2.05, 0.42, '#B9A88A'], [-3.4, 1.75, 0.35, '#9FA8B3']].forEach(([x, y, z, c]) => bx(0.5, 0.35, 0.05, M({ color: c, roughness: 0.6 }), x, y, z, near));
  return { group: g, near, prop, spin(t) { prop.rotation.x = t * 22; } };
}

export function buildShots(E) {
  const S = [], CUES = [], add = (o) => (S.push(o), o), cue = (t, type, o = {}) => CUES.push({ t: +t.toFixed(3), type, ...o });
  const cut = (i) => (i === 0 ? 0 : L(i) - 0.06);
  const cam = camera(36);
  const LOOKS = { out: { bloom: 0.18, aperture: 0.0010, maxblur: 0.007 }, room: { bloom: 0.3, aperture: 0.001, maxblur: 0.008 }, air: { bloom: 0.2, aperture: 0.0004, maxblur: 0.004 } };
  const shoot = (scene, people, from, to, at, at2, k, look, focus) => {
    if (cam.fov !== (look.fov || 36)) { cam.fov = look.fov || 36; cam.updateProjectionMatrix(); }
    cam.position.copy(mix(from, to, k)); cam.lookAt(at2 ? mix(at, at2, k) : at); cam.updateMatrixWorld();
    people.forEach((p) => p.face(cam));
    E.render(scene, cam, { ...look, focus: focus ?? cam.position.distanceTo(at2 ? mix(at, at2, k) : at) });
  };
  const scr = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * 1080, (1 - p.y) / 2 * 1920]; };
  const M = (o) => WD.mat(o);
  const bx = (w, h, d, m, x, y, z, parent) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; parent.add(b); return b; };
  const hideAll = (list) => list.forEach((p) => (p.group.visible = false));
  const show = (...ps) => ps.forEach((p) => (p.group.visible = true));

  // ── airfield (Floyd Bennett Field), day and dawn versions ──
  function airfield(dawn) {
    const sc = new THREE.Scene();
    WD.sky(sc, dawn ? { top: '#5B6FC0', horizon: '#FFB08A' } : { top: '#3D8EE0', horizon: '#CBEAF8' });
    const sun = WD.sunlight(sc, E, dawn ? { col: '#FFC09A', i: 2.3, pos: [16, 6, 10], target: [2, 0, 0], sky: '#D9B2E0', ground: '#7A5A4A', hemi: 1.05, box: 16 } : { pos: [8, 14, 9], target: [1, 0, 0], box: 16 });
    WD.clouds(sc, [[-40, 26, -110, 16], [30, 34, -120, 20], [80, 22, -100, 12], [-80, 30, -90, 14]], dawn ? '#FFC9B0' : '#FFFFFF');
    WD.hills(sc, { z: -120, col: dawn ? '#86B860' : '#79C25A' });
    const gr = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), M({ map: WD.T.grass(dawn ? '#7DB55A' : '#6DBB4A', [80, 80]) })); gr.rotation.x = -Math.PI / 2; gr.position.y = -0.01; gr.receiveShadow = true; sc.add(gr);
    const rw = new THREE.Mesh(new THREE.PlaneGeometry(260, 7), M({ color: '#8C8A86', roughness: 0.95 })); rw.rotation.x = -Math.PI / 2; rw.position.set(40, 0.005, 0); rw.receiveShadow = true; sc.add(rw);
    for (let x = -60; x < 160; x += 6) { const d = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.25), M({ color: '#F4EFE4' })); d.rotation.x = -Math.PI / 2; d.position.set(x, 0.01, 0); sc.add(d); }
    const hg = new THREE.Group(); hg.position.set(-4, 0, -16); sc.add(hg);
    bx(18, 5, 10, M({ map: WD.T.siding('#B9B2A3', [6, 2]) }), 0, 2.5, 0, hg);
    const roof = new THREE.Mesh(new THREE.CylinderGeometry(5.2, 5.2, 18.2, 24, 1, false, 0, Math.PI), M({ color: '#7E8C96', roughness: 0.6, metalness: 0.3, side: THREE.DoubleSide })); roof.rotation.z = Math.PI / 2; roof.position.set(0, 5, 0); roof.castShadow = true; hg.add(roof);
    bx(9, 4.2, 0.1, M({ color: '#3A3A44' }), 0, 2.1, 5.02, hg);
    { const s = WD.signBoard('FLOYD BENNETT FIELD', { w: 7.5, h: 0.9, bg: '#2E4E8A', fg: '#F2D37A' }); s.position.set(0, 5.6, 5.3); hg.add(s); }
    { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 6, 8), M({ color: '#E8E2D2' })); p.position.set(12, 3, -8); p.castShadow = true; sc.add(p);
      const sk = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.15, 1.8, 12, 1, true), M({ color: '#F28C3A', side: THREE.DoubleSide })); sk.rotation.z = Math.PI / 2 - 0.2; sk.position.set(12.9, 5.8, -8); sc.add(sk); }
    const sign = PR.signpost([['CALIFORNIA', 'l'], ['IRELAND', 'r']]); sign.position.set(3, 0, 6); sc.add(sign);
    sc.fog = new THREE.Fog(dawn ? '#F4C2A8' : '#CBEAF8', 400, 900);
    return { scene: sc, sun, sign };
  }
  const AF = airfield(false), AD = airfield(true);
  AD.sign.visible = false;
  const afPlane = makePlane(); AF.scene.add(afPlane.group);
  const adPlane = makePlane(); AD.scene.add(adPlane.group);
  const afDoug = person('doug'), afCrew = person('crew'), afCrew2 = person('crew2'); [afDoug, afCrew, afCrew2].forEach((p) => AF.scene.add(p.group));
  const afPeople = [afDoug, afCrew, afCrew2];
  const adDoug = person('doug'), adCrew = person('crew'), adOff = person('official'); [adDoug, adCrew, adOff].forEach((p) => AD.scene.add(p.group));
  const adPeople = [adDoug, adCrew, adOff];

  // ── the sky over the Atlantic (also the ship to New York) ──
  const SK = { scene: new THREE.Scene() };
  { const sc = SK.scene;
    WD.sky(sc, { top: '#2F7FD6', horizon: '#D6EEFA' });
    SK.sun = WD.sunlight(sc, E, { pos: [14, 60, 18], target: [0, 30, 0], box: 14 });
    WD.clouds(sc, [[-60, 22, -80, 22], [40, 18, -90, 26], [90, 26, -60, 18], [-20, 14, -40, 14], [20, 24, 30, 12], [-70, 30, 10, 16], [70, 20, 10, 14], [0, 10, -150, 40], [-30, 36, -30, 10]]);
    const water = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), M({ color: '#2F6FAE', roughness: 0.25, metalness: 0.25 })); water.rotation.x = -Math.PI / 2; water.receiveShadow = true; sc.add(water);
    const gl = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.2, 0.1), new THREE.MeshBasicMaterial({ color: '#D8ECFA', transparent: true, opacity: 0.7 }), 900), m4 = new THREE.Matrix4();
    for (let i = 0; i < 900; i++) { const r = (a) => { const x = Math.sin(i * 127.1 + a) * 43758.5; return x - Math.floor(x); }; m4.makeRotationX(-Math.PI / 2); m4.setPosition((r(1) - 0.5) * 300, 0.02, (r(2) - 0.5) * 300); gl.setMatrixAt(i, m4); } sc.add(gl); }
  const skPlane = makePlane(); SK.scene.add(skPlane.group);
  const skDoug = person('doug', { height: 1.45 }); skPlane.group.add(skDoug.group);
  const SHIP = new THREE.Group(); SK.scene.add(SHIP);
  { const hull = M({ color: '#1F2A3A', roughness: 0.6 });
    bx(16, 2.4, 3.4, hull, 0, 1.0, 0, SHIP); bx(16.1, 0.4, 3.5, M({ color: '#B5372E' }), 0, 0.05, 0, SHIP);
    const bow = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.7, 2.4, 3, 1), hull); bow.position.set(8.3, 1.0, 0); SHIP.add(bow);
    bx(16, 0.1, 3.3, M({ map: WD.T.planks('#C9A272', [6, 1]) }), 0, 2.25, 0, SHIP);
    bx(8, 1.6, 2.6, M({ color: '#F4EFE4' }), -1.5, 3.0, -0.2, SHIP); bx(5, 1.2, 2.2, M({ color: '#F4EFE4' }), -1.5, 4.4, -0.2, SHIP);
    [-3, 0].forEach((x) => { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.6, 2.6, 16), M({ color: '#C8343F' })); f.position.set(x, 6.1, -0.2); f.castShadow = true; SHIP.add(f); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.57, 0.57, 0.6, 16), M({ color: '#1F1C24' })); c.position.set(x, 7.2, -0.2); SHIP.add(c); });
    for (let x = -7; x <= 7.6; x += 0.6) bx(0.05, 0.6, 0.05, M({ color: '#F4EFE4' }), x, 2.6, 1.6, SHIP); bx(15, 0.05, 0.05, M({ color: '#F4EFE4' }), 0.3, 2.9, 1.6, SHIP);
    const nm = WD.signBoard('MANHATTAN', { w: 3, h: 0.5, bg: '#1F2A3A', fg: '#F4EFE4', font: 'Inter' }); nm.position.set(5, 1.3, 1.72); SHIP.add(nm);
    const cols = ['#C9B48A', '#B5553C', '#9E8A7A', '#D9C9A8', '#8A7A6A', '#C98A6A'];
    for (let i = 0; i < 40; i++) { const r = (a) => { const x = Math.sin(i * 91.7 + a) * 43758.5; return x - Math.floor(x); }; const h = 10 + r(1) * 34, w = 5 + r(2) * 6;
      const b = bx(w, h, w, M({ map: WD.T.brick(cols[i % 6], [w / 3, h / 3]) }), -130 + i * 7.2, h / 2, -150 - r(3) * 20, SHIP); b.castShadow = false; }
    bx(320, 2, 30, M({ color: '#7A8A6A' }), 0, 1, -150, SHIP); }
  const shDoug = person('doug'); SHIP.add(shDoug.group);
  SHIP.visible = false;

  // ── Dublin: a green Irish meadow with the plane ──
  const DB = WD.meadow(E, { fenceOn: true });
  DB.sun.key.target.position.set(1, 0, 0);
  const dbPlane = makePlane(); dbPlane.group.position.set(-2, 0, -1.5); DB.scene.add(dbPlane.group);
  { const s = WD.signBoard('BALDONNEL · DUBLIN', { w: 3.4, h: 0.6, bg: '#2E5A44', fg: '#F2E6CF' }); s.position.set(5.5, 2.4, -5); DB.scene.add(s);
    [-1, 1].forEach((k) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.4, 8), M({ color: '#7A5236' })); p.position.set(5.5 + k * 1.5, 1.2, -5.05); p.castShadow = true; DB.scene.add(p); }); }
  const dbDoug = person('doug'), dbFarmer = person('farmer'), dbLady = person('lady'); [dbDoug, dbFarmer, dbLady].forEach((p) => DB.scene.add(p.group));
  const dbPeople = [dbDoug, dbFarmer, dbLady];

  // ── the Bureau of Air Commerce office ──
  const OF = WD.interior(E, { w: 7, depth: 6, wall: '#2E4A6A', motif: '#3B5A7A', ceiling: '#2A2A3A', floor: '#8A5A36', signText: null, counterOn: false, litter: false });
  const dk = PR.desk(2.4); dk.position.set(0.3, 0, -3.0); OF.scene.add(dk);
  { const fl = WD.signBoard('BUREAU OF AIR COMMERCE', { w: 3.2, h: 0.45, bg: '#1F2A3A', fg: '#E2B33C' }); fl.position.set(0, 3.55, -5.88); OF.scene.add(fl);
    const pst = PR.poster(['NO', 'OCEAN', 'FLIGHTS', 'IN OLD', 'PLANES'], { w: 1.1, h: 1.5 }); pst.position.set(-2.4, 2.1, -5.87); OF.scene.add(pst); }
  const oOff = person('official'), oDoug = person('doug'); [oOff, oDoug].forEach((p) => OF.scene.add(p.group));

  // ── Broadway parade ──
  const ST = WD.mainStreet(E, { cars: false, shops: [['BROADWAY', '#C9603F', 'brick', '#D8343F'], ['HOTEL ASTOR', '#9E4A3A', 'brick', null], ['DELI', '#E3C16F', 'wood', '#3C6FB6'], ['THEATER', '#A3485A', 'brick', '#F2C230'],
    ['BANK', '#C7B79A', 'brick', null], ['CAFE', '#E58A6A', 'wood', '#2E4E3F'], ['NEWS', '#B98ACF', 'wood', '#2E4E3F'], ['HARDWARE', '#B5553C', 'brick', '#F2C230']] });
  ST.sun.key.target.position.set(0, 0, -8); ST.sun.key.position.set(5, 13, 0);
  const pDoug = person('doug'), pFan = person('fan'), pFan2 = person('fan2'); [pDoug, pFan, pFan2].forEach((p) => ST.scene.add(p.group));
  const stPeople = () => [...ST.people, pDoug, pFan, pFan2];

  // ── 0 · "In 1938, a pilot left New York for California." (take-off, signpost gag) ──
  { const st = cut(0), wc = Wd('california', 0);
    add({ id: 'S01', at: st, note: 'Floyd Bennett Field: the silver plane rolls and lifts off to the right, past a signpost CALIFORNIA <- / IRELAND ->; crew waves', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(afPeople); show(afCrew, afCrew2); AF.sign.visible = true;
      const u = clamp(lt / d); const x = lerp(-4.5, 10, u * u * 0.6 + u * 0.4), lift = clamp((u - 0.55) / 0.45);
      afPlane.group.position.set(x, lift * lift * 3.2, 0); afPlane.group.rotation.z = lift * 0.16; afPlane.spin(t); afPlane.near.visible = true;
      afCrew.at(-1, 0, 5.2); afCrew2.at(0.2, 0, 5.6);
      afCrew.set({ mood: 'happy', armR: [150 + Math.sin(t * 9) * 15, 20], blink: blink(t) }); afCrew2.set({ mood: 'happy', armL: [150 + Math.sin(t * 8 + 1) * 15, 20], blink: blink(t, 1) });
      shoot(AF.scene, afPeople, V3(-4, 2.0, 15), V3(1.5, 2.6, 15.5), V3(-3, 1.6, 2), V3(4, 2.6, 2), k, { ...LOOKS.out, fov: 46 });
      blit(); pill('1938', 330, eo(clamp(lt / 0.3))); pill('NEW YORK → CALIFORNIA', 470, eo(clamp((t - wc + 0.4) / 0.3)), { fg: '#FFFFFF', size: 56 });
    } });
    cue(st + 0.05, 'chug', { gain: 0.5, dur: 4 }); cue(Wd('1938', 0), 'ding', { gain: 0.5 }); cue(wc - 0.3, 'whoosh'); }

  // ── 1 · "Twenty-eight hours later, he landed in Ireland." ──
  { const st = cut(1), wi = Wd('ireland', 1);
    add({ id: 'S02', at: st, note: 'Irish meadow: the plane touches down and rolls in; farmer and lady gape; 28 HRS counter; IRELAND?! stamp', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(dbPeople); show(dbFarmer, dbLady);
      const u = eo(clamp(lt / (d * 0.75))); dbPlane.group.position.set(lerp(-16, -2, u), Math.max(0, lerp(3.5, -0.4, clamp(lt / (d * 0.45)))), -1.5); dbPlane.group.rotation.z = lt < d * 0.45 ? -0.05 : 0; dbPlane.spin(t);
      dbFarmer.at(3.4, 0, 2.2); dbLady.at(4.5, 0, 1.6);
      const sh = t > wi; dbFarmer.set({ mood: sh ? 'shock' : 'neutral', armL: sh ? [150, 30] : [10, 0], look: [-0.7, 0], blink: blink(t) }); dbLady.set({ mood: sh ? 'shock' : 'worried', armR: sh ? [140, -40] : [10, 0], look: [-0.7, 0] });
      shoot(DB.scene, dbPeople, V3(7, 2.2, 13), V3(5.5, 2.0, 11), V3(-1, 1.6, 0), V3(1.5, 1.4, 0.5), k, { ...LOOKS.out, fov: 46 });
      blit();
      const n = Math.min(28, Math.floor(clamp(lt / 1.2) * 28)); pill(`${n} HOURS LATER`, 360, eo(clamp(lt / 0.25)));
      stamp('IRELAND?!', wi + 0.05, t, { y: 620, col: '#1F8A4A' });
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 8; i++) cue(st + 0.1 + i * 0.15, 'tock', { gain: 0.35 }); cue(st + 1.3, 'thud', { gain: 0.6 }); cue(wi + 0.05, 'stamp'); }

  // ── 2 · "His excuse? He read his compass backwards." ──
  { const st = cut(2), wb = Wd('backwards', 2);
    add({ id: 'S03', at: st, note: 'Corrigan by his plane shrugs with a sheepish grin; a big compass card flips its needle the wrong way on "backwards"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(dbPeople); show(dbDoug); dbPlane.group.position.set(-2, 0, -1.5); dbPlane.group.rotation.z = 0; dbPlane.spin(0);
      dbDoug.at(0.4, 0, 1.4);
      dbDoug.set({ mood: t > wb ? 'sly' : 'smug', talk: talk(t, lt < 0.8), armL: [70, -70], armR: [70, -70], blink: t > wb + 0.3 && t < wb + 0.6 ? 1 : blink(t), look: [0.2, 0] });
      shoot(DB.scene, dbPeople, V3(1.8, 1.9, 6.4), V3(1.2, 1.8, 4.6), V3(0.4, 1.75, 1.4), null, k, LOOKS.out);
      blit();
      const a = eob(clamp(lt / 0.35)); if (a > 0) { ctx.save(); ctx.translate(540, 390); ctx.scale(a * 0.9, a * 0.9);
        ctx.fillStyle = '#F4EBD6'; ctx.strokeStyle = INK; ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(0, 0, 230, 0, 7); ctx.fill(); ctx.stroke();
        ctx.lineWidth = 6; ctx.strokeStyle = '#C9A13B'; ctx.beginPath(); ctx.arc(0, 0, 200, 0, 7); ctx.stroke(); ctx.strokeStyle = INK;
        ctx.fillStyle = INK; ctx.font = '900 64px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        [['N', 0, -150], ['S', 0, 150], ['E', 150, 0], ['W', -150, 0]].forEach(([s, x, y]) => ctx.fillText(s, x, y));
        const flip = eob(clamp((t - wb) / 0.5)); const ang = Math.PI + Math.sin(t * 6) * 0.08 * (1 - flip) + flip * Math.PI; // red tip: W -> E
        ctx.rotate(ang + Math.PI / 2); ctx.lineWidth = 6; ctx.fillStyle = '#C8283A'; ctx.beginPath(); ctx.moveTo(0, -125); ctx.lineTo(26, 0); ctx.lineTo(-26, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = '#E8E2D2'; ctx.beginPath(); ctx.moveTo(0, 125); ctx.lineTo(26, 0); ctx.lineTo(-26, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(0, 0, 16, 0, 7); ctx.fill(); ctx.restore(); }
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'pop'); cue(wb, 'boing', { gain: 0.8 }); }

  // ── 3 · "See, Douglas Corrigan rebuilt a beat-up old plane himself," ──
  { const st = cut(3), wr = Wd('rebuilt', 3);
    add({ id: 'S04', at: st, note: 'flashback, by the hangar: Corrigan bangs on his patched plane with a wrench; name pill DOUGLAS CORRIGAN', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(afPeople); show(afDoug); AF.sign.visible = false;
      afPlane.group.position.set(-1.5, 0, -2); afPlane.group.rotation.z = 0; afPlane.spin(0); afPlane.near.visible = true;
      afDoug.at(1.6, 0, 0.6); const hit = (lt * 3) % 1;
      afDoug.set({ mood: 'proud', armR: [lerp(150, 85, eo(hit)), -10], holdR: P2.wrench, v: 'w', blink: blink(t), look: [-0.4, 0] });
      shoot(AF.scene, afPeople, V3(3.6, 1.9, 6.4), V3(2.8, 1.8, 5.0), V3(0.4, 1.6, -0.2), V3(1.0, 1.5, 0.2), k, { ...LOOKS.out, fov: 44 });
      blit(); pill('DOUGLAS CORRIGAN', 380, eo(clamp((lt - 0.2) / 0.3)), { fg: '#FFFFFF', size: 58 });
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 9; i++) cue(st + i / 3 + 0.1, 'tock', { gain: 0.5 }); cue(wr, 'ding', { gain: 0.4 }); }

  // ── 4 · "but officials said it was too risky for the ocean." ──
  { const st = cut(4), wr = Wd('risky', 4);
    add({ id: 'S05', at: st, note: 'Bureau of Air Commerce: official stamps DENIED on "risky", Corrigan sweats', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); oOff.at(0.3, 0, -3.7); oDoug.at(-1.0, 0, -1.9);
      const hit = clamp((t - wr + 0.15) / 0.15);
      oOff.set({ mood: 'angry', talk: talk(t, t < wr), armR: [lerp(150, 60, hit), -20], holdR: PROPS.rubberStamp, v: 'r' });
      oDoug.set({ mood: t > wr ? 'worried' : 'happy', sweat: t > wr ? 1 : 0, holdR: P2.plan, armR: [60, -30], v: 'p', look: [0.5, -0.2] });
      shoot(OF.scene, [oOff, oDoug], V3(-1.4, 1.8, 1.4), V3(-0.9, 1.75, 0.6), V3(-0.3, 1.5, -2.9), null, k, { ...LOOKS.room, fov: 42 });
      blit(); stamp('DENIED', wr + 0.05, t, { y: 560 });
    } });
    cue(st, 'whoosh'); cue(wr + 0.05, 'stamp'); cue(wr + 0.1, 'slam', { gain: 0.5 }); }

  // ── 5 · "So he filed a plan to fly home to California," ──
  { const st = cut(5), wc = Wd('california', 5);
    add({ id: 'S06', at: st, note: 'same office: Corrigan shows a FLIGHT PLAN: CALIFORNIA, the official stamps APPROVED; Corrigan winks', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); oOff.at(0.5, 0, -3.7); oDoug.at(-0.7, 0, -2.0);
      const hit = clamp((t - wc + 0.15) / 0.15);
      oOff.set({ mood: 'happy', armL: [lerp(150, 60, hit), 20], holdL: PROPS.rubberStamp, v: 'r', blink: blink(t) });
      oDoug.set({ mood: t > wc ? 'sly' : 'smug', talk: talk(t, t < wc), armR: [95, -10], holdR: P2.plan, v: 'p', blink: t > wc + 0.4 && t < wc + 0.7 ? 1 : 0, look: [0.4, 0] });
      shoot(OF.scene, [oOff, oDoug], V3(0.5, 1.8, 1.6), V3(0.2, 1.7, 0.9), V3(-0.1, 1.5, -2.8), null, k, { ...LOOKS.room, fov: 44 });
      blit(); stamp('APPROVED', wc + 0.05, t, { y: 560, col: '#1F8A4A', rot: 0.1 });
    } });
    cue(st, 'whoosh'); cue(st + 0.4, 'slide', { gain: 0.5 }); cue(wc + 0.05, 'stamp'); cue(wc + 0.6, 'sparkle', { gain: 0.5 }); }

  // ── 6 · "took off at dawn, and vanished into the fog." ──
  { const st = cut(6), wf = Wd('fog', 6), wv = Wd('vanished', 6);
    add({ id: 'S07', at: st, note: 'pink dawn: the plane climbs away and is swallowed by fog; an official and a mechanic on the ground stare', draw(lt, d, t, blit) {
      const k = clamp(lt / d); hideAll(adPeople); show(adOff, adCrew);
      const u = clamp(lt / d); adPlane.group.position.set(lerp(0, 46, u * u * 0.5 + u * 0.5), 0.2 + lerp(0, 9, u), 0); adPlane.group.rotation.z = 0.12; adPlane.spin(t); adPlane.near.visible = true;
      adOff.at(-6, 0, 3.2); adCrew.at(-4.9, 0, 3.6);
      adOff.set({ mood: t > wv ? 'shock' : 'worried', armR: [120, -110], look: [0.7, -0.2] }); adCrew.set({ mood: t > wv ? 'shock' : 'happy', armL: [150, 20], look: [0.7, -0.3] });
      const fogK = eio(clamp((t - wv + 0.3) / 1.2)); AD.scene.fog.near = lerp(60, 2, fogK); AD.scene.fog.far = lerp(400, 34, fogK);
      shoot(AD.scene, adPeople, V3(-10, 2.4, 9), V3(-9, 2.8, 8), V3(0, 2, 0), V3(14, 5, 0), eio(k), { ...LOOKS.out, fov: 44 });
      blit(); pill('DAWN', 360, eo(clamp(lt / 0.3)) * (1 - clamp((lt - 1.6) / 0.3)), { size: 56 });
    } });
    cue(st, 'chug', { gain: 0.45, dur: 2.6 }); cue(wf, 'whoosh', { gain: 0.6 }); }

  // ── 7 · "Hours later, gas was leaking onto his feet," ──
  const cockpit = (t) => { SHIP.visible = false; skPlane.group.visible = true; skPlane.group.position.set(0, 30, 0); skPlane.group.rotation.set(0, 0, Math.sin(t * 1.3) * 0.02); skPlane.near.visible = false; skPlane.spin(t); skDoug.group.visible = true; skDoug.at(0.0, 0.98, -0.05); };
  { const st = cut(7), wg = Wd('gas', 7);
    add({ id: 'S08', at: st, note: 'cut-away cockpit high over the clouds: amber gas drips onto Corrigan\'s boots; he looks down in shock, GAS! label', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); cockpit(t);
      skDoug.set({ legs: 'sit', mood: t > wg + 0.3 ? 'shock' : 'tired', sweat: t > wg + 0.3 ? 1 : 0, look: t > wg + 0.3 ? [0.1, 0.8] : [0.3, 0], armL: [40, -60], armR: [40, -60], blink: blink(t) });
      shoot(SK.scene, [skDoug], V3(0.9, 31.9, 3.9), V3(0.5, 31.7, 3.0), V3(0.1, 31.55, 0), null, k, { ...LOOKS.air, fov: 40 }, 3.0);
      blit();
      if (t > wg - 0.2) { const [fx, fy] = scr(V3(0.25, 30.98, 0.2)), [tx, ty] = scr(V3(0.85, 31.55, 0.1)); ctx.save(); ctx.fillStyle = '#E8A93A'; ctx.strokeStyle = INK; ctx.lineWidth = 4;
        for (let i = 0; i < 6; i++) { const ph = (((t - wg) * 1.6 + i / 6) % 1 + 1) % 1; const x = lerp(tx, fx, 0.3 + (i % 3) * 0.25), y = lerp(ty, fy, ph);
          ctx.beginPath(); ctx.moveTo(x, y - 30); ctx.quadraticCurveTo(x + 20, y + 4, x, y + 17); ctx.quadraticCurveTo(x - 20, y + 4, x, y - 30); ctx.fill(); ctx.stroke(); }
        const pk = clamp((t - wg) / 1.5); ctx.globalAlpha = 0.75; ctx.fillStyle = '#E8A93A'; ctx.beginPath(); ctx.ellipse(fx, fy + 6, 150 * pk + 1, 30 * pk + 1, 0, 0, 7); ctx.fill(); ctx.restore();
        stamp('GAS!', wg + 0.25, t, { y: 360, col: '#D9731F', size: 110 }); }
    } });
    cue(st, 'whoosh'); cue(wg + 0.1, 'plop', { gain: 0.6 }); cue(wg + 0.45, 'plop', { gain: 0.5 }); cue(wg + 0.8, 'plop', { gain: 0.5 }); cue(wg + 0.3, 'stamp', { gain: 0.6 }); }

  // ── 8 · "so he stabbed a hole in the floor with a screwdriver!" ──
  { const st = cut(8), ws = Wd('stabbed', 8);
    add({ id: 'S09', at: st, note: 'Corrigan raises a screwdriver and stabs the floor on "stabbed"; camera drops below the plane as the gas drains out; he grins', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); cockpit(t);
      const hit = clamp((t - ws + 0.1) / 0.15), done = t > ws + 0.05;
      skDoug.set({ legs: 'sit', mood: done ? 'happy' : 'angry', sweat: done ? 0 : 1, armR: [lerp(160, 30, hit), lerp(20, -20, hit)], holdR: P2.screwdriver, v: 's', look: [0.1, done ? 0 : 0.6], blink: blink(t) });
      shoot(SK.scene, [skDoug], V3(0.6, 31.7, 3.2), V3(1.3, 30.4, 6.2), V3(0.1, 31.4, 0), V3(0.1, 30.9, 0), k, { ...LOOKS.air, fov: 42 }, 3.6);
      blit();
      if (done) { const [hx, hy] = scr(V3(0.2, 30.86, 0.1)); ctx.save(); ctx.fillStyle = '#E8A93A'; ctx.strokeStyle = INK; ctx.lineWidth = 4;
        for (let i = 0; i < 7; i++) { const ph = ((t - ws) * 2.2 + i / 7) % 1; const y = hy + ph * 420, x = hx + Math.sin(i * 2.1) * 8 - ph * 60;
          ctx.globalAlpha = 1 - ph; ctx.beginPath(); ctx.moveTo(x, y - 28); ctx.quadraticCurveTo(x + 19, y + 4, x, y + 16); ctx.quadraticCurveTo(x - 19, y + 4, x, y - 28); ctx.fill(); ctx.stroke(); }
        ctx.restore(); stamp('FIXED!', ws + 0.6, t, { y: 360, col: '#1F8A4A', rot: 0.1, size: 110 }); }
    } });
    cue(st, 'whoosh', { gain: 0.5 }); cue(ws, 'thud'); cue(ws + 0.08, 'pop'); cue(ws + 0.3, 'bubbles', { gain: 0.3, dur: 1.0 }); cue(ws + 0.6, 'stamp', { gain: 0.6 }); }

  // ── 9 · "Quick question: was it really a mistake? Comment below!" (question card) ──
  { const st = cut(9);
    add({ id: 'S10', at: st, note: 'the plane drones over clouds and ocean, slow orbit; dark card WAS IT REALLY A MISTAKE? COMMENT BELOW', draw(lt, d, t, blit) {
      const k = clamp(lt / d); SHIP.visible = false; skPlane.group.visible = true; skPlane.group.position.set(lt * 3, 30, 0); skPlane.group.rotation.set(0, 0, 0.02); skPlane.near.visible = true; skPlane.spin(t);
      skDoug.at(0.0, 0.98, -0.05); skDoug.group.visible = true; skDoug.set({ legs: 'sit', mood: 'smug' });
      const c = skPlane.group.position;
      shoot(SK.scene, [skDoug], V3(c.x - 10, 33, 13), V3(c.x + 4, 34, 15), c.clone().add(V3(0, 1.6, 0)), null, k, { ...LOOKS.air, fov: 46 });
      blit();
      const a = eo(clamp(lt / 0.3)); ctx.save(); ctx.globalAlpha = 0.45 * a; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1080, 1920); ctx.globalAlpha = a;
      ctx.translate(540, 760); ctx.scale(lerp(0.9, 1, a), lerp(0.9, 1, a)); ctx.fillStyle = 'rgba(20,18,30,0.92)'; ctx.strokeStyle = '#F2D37A'; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-430, -230, 860, 460, 40); ctx.fill(); ctx.stroke();
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#FFFFFF'; ctx.font = '900 76px Inter'; ctx.fillText('WAS IT REALLY', 0, -110);
      ctx.fillStyle = '#F2D37A'; ctx.fillText('A MISTAKE?', 0, -15); ctx.fillStyle = '#FFFFFF'; ctx.font = '800 44px Inter'; ctx.fillText('COMMENT BELOW 👇', 0, 110);
      ctx.restore();
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'pop'); }

  // ── 10 · "In Dublin, he climbed out and asked: where am I?" ──
  { const st = cut(10), ww = Wd('where', 10);
    add({ id: 'S11', at: st, note: 'Irish meadow: Corrigan hops out by his plane and asks the farmer and the lady; speech bubble WHERE AM I?', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(dbPeople); show(dbDoug, dbFarmer, dbLady); dbPlane.group.position.set(-2, 0, -1.5); dbPlane.group.rotation.z = 0; dbPlane.spin(0);
      const hop = clamp(lt / 0.6); dbDoug.at(lerp(-0.4, 0.9, eo(hop)), Math.sin(hop * Math.PI) * 0.35, 1.2);
      dbDoug.set({ mood: 'happy', legs: hop < 1 ? 'jump' : 'stand', talk: talk(t, t > ww - 0.2), armR: t > ww ? [120, -60] : [30, 0], look: [0.6, 0], blink: blink(t) });
      dbFarmer.at(2.6, 0, 1.6); dbLady.at(3.6, 0, 1.0);
      dbFarmer.set({ mood: t > ww + 0.6 ? 'laugh' : 'shock', look: [-0.7, 0] }); dbLady.set({ mood: t > ww + 0.6 ? 'happy' : 'shock', armL: [60, -100], look: [-0.7, 0], blink: blink(t, 2) });
      shoot(DB.scene, dbPeople, V3(2.4, 1.9, 8.8), V3(2.1, 1.8, 7.4), V3(2.1, 1.5, 1.2), null, k, { ...LOOKS.out, fov: 46 });
      blit(); bubble('WHERE AM I?', 540, 520, eob(clamp((t - ww) / 0.3)), -160);
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'boing', { gain: 0.4 }); cue(ww, 'pop'); }

  // ── 11 · "Officials suspended his license for fourteen days," ──
  { const st = cut(11), wsu = Wd('suspended', 11), wd = Wd('days', 11);
    add({ id: 'S12', at: st, note: 'office: the official wags a finger; a PILOT LICENSE card gets a SUSPENDED stamp, then 14 DAYS', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); oOff.at(0.3, 0, -3.7); oDoug.at(-0.9, 0, -2.0);
      oOff.set({ mood: 'angry', talk: talk(t), armR: [120 + Math.sin(t * 10) * 10, -110], look: [-0.5, 0] });
      oDoug.set({ mood: 'smug', armL: [60, -110], armR: [60, -110], blink: blink(t), look: [0.4, 0] });
      shoot(OF.scene, [oOff, oDoug], V3(0.6, 1.9, 1.6), V3(0.2, 1.75, 0.4), V3(-0.3, 1.5, -2.9), null, k, LOOKS.room);
      blit();
      const a = eob(clamp(lt / 0.3)); if (a > 0) { ctx.save(); ctx.translate(540, 600); ctx.rotate(-0.04); ctx.scale(a, a);
        ctx.fillStyle = '#F4EBD6'; ctx.strokeStyle = INK; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-330, -190, 660, 380, 26); ctx.fill(); ctx.stroke();
        ctx.fillStyle = '#2E4E8A'; ctx.beginPath(); ctx.roundRect(-330, -190, 660, 80, [26, 26, 0, 0]); ctx.fill();
        ctx.fillStyle = '#FFFFFF'; ctx.font = '900 46px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('PILOT LICENSE', 0, -150);
        ctx.fillStyle = '#C9A88A'; ctx.beginPath(); ctx.roundRect(-290, -80, 170, 210, 14); ctx.fill(); ctx.stroke();
        ctx.fillStyle = INK; ctx.font = '900 40px Inter'; ctx.textAlign = 'left'; ctx.fillText('D. CORRIGAN', -90, -50);
        ctx.fillStyle = '#9B958A'; for (let i = 0; i < 4; i++) ctx.fillRect(-90, 0 + i * 34, 330 - i * 40, 12); ctx.restore(); }
      stamp('SUSPENDED', wsu + 0.05, t, { y: 610, size: 100 });
      if (t > wd - 0.3) pill('14 DAYS', 360, eob(clamp((t - wd + 0.3) / 0.3)), { size: 80 });
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'pop', { gain: 0.6 }); cue(wsu + 0.05, 'stamp'); cue(wd - 0.3, 'ding', { gain: 0.6 }); }

  // ── 12 · "which ran out the day his boat got him home." ──
  { const st = cut(12), wh = Wd('home', 12);
    add({ id: 'S13', at: st, note: 'the liner MANHATTAN steams toward the New York skyline, Corrigan waves from the deck; DAY 1..14 counter, LICENSE BACK! on "home"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); SHIP.visible = true; skPlane.group.visible = false;
      SHIP.position.set(lerp(-6, -2, k), 0, 0);
      shDoug.at(4.5, 2.3, 0.8); shDoug.set({ mood: 'laugh', armR: [150 + Math.sin(t * 9) * 15, 20], armL: [150 + Math.sin(t * 9 + 2) * 15, 20], blink: blink(t) });
      shoot(SK.scene, [shDoug], V3(7, 3.0, 12.5), V3(6, 2.8, 10.5), V3(0, 2.4, 0), V3(1, 2.6, 0), k, { ...LOOKS.out, fov: 46 });
      blit();
      const n = Math.min(14, 1 + Math.floor(clamp(lt / Math.max(0.1, wh - st - 0.2)) * 13)); pill(`DAY ${n}`, 360, eo(clamp(lt / 0.25)), { size: 76 });
      stamp('LICENSE BACK!', wh + 0.05, t, { y: 600, col: '#1F8A4A', rot: 0.1, size: 96 });
    } });
    for (let i = 0; i < 13; i++) cue(st + 0.15 + i * ((wh - st - 0.3) / 13), 'tock', { gain: 0.3 }); cue(st, 'whoosh'); cue(wh + 0.05, 'stamp'); cue(wh + 0.2, 'chirp', { gain: 0.4, dur: 0.6 }); }

  // ── 13 · "Then New York threw him a ticker-tape parade!" ──
  { const st = cut(13), wp = Wd('parade', 13);
    add({ id: 'S14', at: st, note: 'Broadway: Corrigan strolls down the middle waving, cheering crowds on both sides, ticker tape raining', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d));
      ST.people.forEach((p, i) => p.set({ mood: 'laugh', armL: [150 + Math.sin(t * 8 + i) * 15, 20], armR: [150 + Math.sin(t * 8 + i + 2) * 15, 20] }));
      const z = lerp(-11, -8.5, k); pDoug.at(0, 0, z); pFan.at(-1.3, 0, z - 0.6); pFan2.at(1.3, 0, z - 0.4);
      pDoug.set({ legs: 'walk', phase: t * 6, mood: 'laugh', armR: [150 + Math.sin(t * 9) * 15, 20], armL: [130, 10], blink: blink(t) });
      pFan.set({ legs: 'walk', phase: t * 6 + 1, mood: 'happy', armL: [150, 20] }); pFan2.set({ legs: 'walk', phase: t * 6 + 2, mood: 'laugh', armR: [150, 20] });
      shoot(ST.scene, stPeople(), V3(0.6, 2.2, -2.5), V3(0.3, 1.9, -4.0), V3(0, 1.6, -10), null, k, LOOKS.out);
      blit();
      const cols = ['#F2D37A', '#FFFFFF', '#F29BB5', '#7FC8E8', '#9BC46A', '#FFFFFF'];
      ctx.save(); for (let i = 0; i < 110; i++) { const r = (a) => { const x = Math.sin(i * 77.7 + a) * 43758.5; return x - Math.floor(x); };
        const y = ((r(1) * 2200 + lt * (260 + r(2) * 200)) % 2100) - 120; const x = r(3) * 1080 + Math.sin(lt * 3 + i) * 30;
        if (y > 1220 && y < 1560) continue; ctx.save(); ctx.translate(x, y); ctx.rotate(lt * (2 + r(4) * 4) + i); ctx.fillStyle = cols[i % 6]; ctx.fillRect(-8, -3, i % 3 ? 16 : 34, 6); ctx.restore(); }
      ctx.restore();
      stamp('HERO!', wp + 0.05, t, { y: 480, col: '#C8283A', rot: -0.1, size: 120 });
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'sparkle', { gain: 0.6 }); cue(wp, 'stamp'); cue(wp + 0.1, 'chirp', { gain: 0.4, dur: 0.8 }); }

  // ── 14 · "To the end, he swore it was an accident." ──
  { const st = cut(14), wa = Wd('accident', 14);
    add({ id: 'S15', at: st, note: 'pink sunset by the plane: Corrigan raises his right hand to swear and holds an OOPS! sign, innocent face', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(adPeople); show(adDoug); AD.scene.fog.near = 400; AD.scene.fog.far = 900;
      adPlane.group.position.set(1.4, 0, -2.6); adPlane.group.rotation.z = 0; adPlane.spin(0); adPlane.near.visible = true;
      adDoug.at(0.6, 0, 0.8);
      adDoug.set({ mood: t > wa ? 'happy' : 'proud', armL: [155, 10], armR: [60, -110], blink: blink(t), look: [0, -0.1] });
      shoot(AD.scene, adPeople, V3(1.6, 1.8, 6.8), V3(1.1, 1.75, 5.0), V3(0.65, 1.55, 0.6), null, k, LOOKS.out);
      blit(); stamp('OOPS?', wa + 0.1, t, { y: 400, col: '#D9731F', rot: 0.12, size: 120 });
    } });
    cue(st, 'whoosh'); cue(st + 0.3, 'sparkle', { gain: 0.5 }); cue(wa, 'boing', { gain: 0.5 }); cue(wa + 0.1, 'stamp', { gain: 0.6 }); }

  // ── 15 · "That's how he became Wrong Way Corrigan." ──
  { const st = cut(15), ww = Wd('wrong', 15);
    add({ id: 'S16', at: st, note: 'camera pulls back from a winking Corrigan by his plane at sunset; newspaper headline WRONG WAY CORRIGAN slams in', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideAll(adPeople); show(adDoug); AD.scene.fog.near = 400; AD.scene.fog.far = 900; adPlane.group.position.set(1.4, 0, -2.6); adPlane.group.rotation.z = 0; adPlane.spin(0);
      adDoug.at(0.6, 0, 0.8); adDoug.set({ mood: 'sly', blink: t > ww + 0.5 && t < ww + 0.85 ? 1 : 0, armR: [100, -80], armL: [30, 0], look: [0.2, 0] });
      shoot(AD.scene, adPeople, V3(1.0, 1.75, 4.2), V3(2.0, 2.4, 11), V3(0.4, 1.55, 0.6), V3(0.6, 1.9, -1.5), k, { ...LOOKS.out, fov: 42 });
      blit();
      const a = eob(clamp((t - ww + 0.1) / 0.3)); if (a > 0) { ctx.save(); ctx.translate(540, 520); ctx.rotate(-0.05); ctx.scale(a, a);
        ctx.fillStyle = '#F2EDE0'; ctx.strokeStyle = INK; ctx.lineWidth = 8; ctx.beginPath(); ctx.rect(-420, -230, 840, 460); ctx.fill(); ctx.stroke();
        ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = '900 40px Caladea, Inter'; ctx.fillText('EXTRA! · JULY 1938', 0, -180); ctx.fillRect(-380, -150, 760, 6);
        ctx.font = '900 112px Inter'; ctx.fillText('WRONG WAY', 0, -60); ctx.fillStyle = '#C8283A'; ctx.fillText('CORRIGAN', 0, 60);
        ctx.fillStyle = '#9B958A'; for (let i = 0; i < 3; i++) ctx.fillRect(-380 + i * 260, 150, 220, 10); ctx.restore(); }
    } });
    cue(st, 'whoosh'); cue(ww, 'slam', { gain: 0.8 }); cue(ww + 0.6, 'sparkle', { gain: 0.5 }); }

  return { shots: S, cues: CUES };
}
