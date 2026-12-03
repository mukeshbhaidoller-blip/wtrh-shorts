// THE MAN WHO SOLD THE BROOKLYN BRIDGE (Tall Tale 3D). One shot per line, camera always moving.
import * as THREE from 'three';
import { ctx, clamp, lerp, seg, eo, eio, eob } from './core/lib.js';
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
  suitcase: (g, x, y) => { g.fillStyle = '#9A5A33'; g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.roundRect(x - 70, y - 10, 140, 100, 10); g.fill(); g.stroke(); g.beginPath(); g.roundRect(x - 22, y - 34, 44, 28, 8); g.stroke(); g.fillStyle = '#E2B33C'; g.fillRect(x - 60, y + 30, 120, 10); },
  hammer: (g, x, y) => { g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#B07A48'; g.beginPath(); g.rect(x - 8, y - 120, 16, 120); g.fill(); g.stroke(); g.fillStyle = '#6B6F7A'; g.beginPath(); g.roundRect(x - 40, y - 150, 80, 36, 6); g.fill(); g.stroke(); },
  deed: (g, x, y) => { g.save(); g.translate(x, y - 80); g.rotate(-0.1); g.fillStyle = '#F4EBD6'; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.rect(-75, -95, 150, 190); g.fill(); g.stroke(); g.fillStyle = INK; g.font = '900 26px Inter'; g.textAlign = 'center'; g.fillText('DEED', 0, -55); g.font = '800 16px Inter'; g.fillText('BROOKLYN', 0, -25); g.fillText('BRIDGE', 0, -5); g.fillStyle = '#B5372E'; g.beginPath(); g.arc(35, 60, 18, 0, 7); g.fill(); g.fillStyle = '#9B958A'; for (let i = 0; i < 3; i++) g.fillRect(-55, 15 + i * 16, 80, 6); g.restore(); },
  gavel: (g, x, y) => { g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#7A4A2A'; g.beginPath(); g.rect(x - 7, y - 110, 14, 110); g.fill(); g.stroke(); g.beginPath(); g.roundRect(x - 45, y - 150, 90, 42, 10); g.fill(); g.stroke(); },
  coin: (g, x, y) => { g.fillStyle = '#E6B850'; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.arc(x, y - 30, 22, 0, 7); g.fill(); g.stroke(); g.fillStyle = INK; g.font = '900 22px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('¢', x, y - 29); },
};

const LOOK = {
  parker: { body: '#3E3A5C', pattern: 'vest', patCol: '#7A2E3A', hat: 'bowler', hatCol: '#2A2638', neck: 'bowtie', neckCol: '#E2B33C', extra: ['mustache'] },
  buyer: { body: '#C98A4A', pattern: 'check', patCol: '#8A5A2E', hat: 'cap', hatCol: '#6B7A3A', neck: 'scarf', neckCol: '#D8343F' },
  buyer2: { body: '#5FA39A', pattern: 'overalls', patCol: '#3E5FA8', hat: 'beanie', hatCol: '#B5372E', neck: 'none' },
  buyer3: { body: '#E58A6A', hat: 'bun', hatCol: '#7A4A2E', pattern: 'apron', patCol: '#FFF4E0' },
  cop: { body: '#2E3E7A', pattern: 'plain', hat: 'mailcap', hatCol: '#1F2A5C', neck: 'tie', neckCol: '#1F2A5C', extra: ['mustache'] },
  judge: { body: '#2A2638', hat: 'none', neck: 'collar', neckCol: '#FFFFFF', extra: ['glasses'] },
  friend: { body: '#7FC8E8', hat: 'boater', hatCol: '#E8C77A', band: '#3C6FB6', neck: 'tie', neckCol: '#D8343F' },
  friend2: { body: '#F2C230', hat: 'cap', hatCol: '#3C6FB6', neck: 'none', extra: ['freckles'] },
};
const person = (k, opts) => new Toon({ ...LOOK[k], extra: [...(LOOK[k].extra || [])] }, opts);

function stamp(text, t0, t, { x = 540, y = 620, rot = -0.14, col = '#C8283A', size = 120 } = {}) {
  const sp = clamp((t - t0) / 0.18); if (sp <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const s = lerp(2.4, 1, eo(sp)); ctx.scale(s, s); ctx.globalAlpha = Math.min(1, sp * 1.5);
  ctx.font = `900 ${size}px Inter`; const w = ctx.measureText(text).width + 70;
  ctx.strokeStyle = col; ctx.lineWidth = 14; ctx.beginPath(); ctx.roundRect(-w / 2, -size * 0.75, w, size * 1.5, 22); ctx.stroke();
  ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 6); ctx.restore();
}

export function buildShots(E) {
  const S = [], CUES = [], add = (o) => (S.push(o), o), cue = (t, type, o = {}) => CUES.push({ t: +t.toFixed(3), type, ...o });
  const cut = (i) => (i === 0 ? 0 : L(i) - 0.06);
  const cam = camera(36);
  const LOOKS = { out: { bloom: 0.18, aperture: 0.0010, maxblur: 0.007 }, room: { bloom: 0.3, aperture: 0.001, maxblur: 0.008 } };
  const shoot = (scene, people, from, to, at, at2, k, look, focus) => {
    if (cam.fov !== (look.fov || 36)) { cam.fov = look.fov || 36; cam.updateProjectionMatrix(); }
    cam.position.copy(mix(from, to, k)); cam.lookAt(at2 ? mix(at, at2, k) : at);
    if (scene === BR.scene) NEAR.visible = !(cam.position.y < DY + 6 && cam.position.z > 2.8 && Math.abs(cam.position.x) < 60);
    people.forEach((p) => p.face(cam));
    E.render(scene, cam, { ...look, focus: focus ?? cam.position.distanceTo(at2 ? mix(at, at2, k) : at) });
  };
  const M = (o) => WD.mat(o);
  const bx = (w, h, d, m, x, y, z, parent) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; parent.add(b); return b; };

  // ── the bridge: deck along x at y = DY, stone towers, cables, river, city skyline ──
  const DY = 4;
  const BR = { scene: new THREE.Scene() }; const NEAR = new THREE.Group(); BR.scene.add(NEAR);
  { const sc = BR.scene;
    WD.sky(sc, { top: '#3D8EE0', horizon: '#CBEAF8' });
    BR.sun = WD.sunlight(sc, E, { pos: [10, 22, 12], target: [0, DY, 0], box: 18 });
    WD.clouds(sc, [[-40, 34, -110, 16], [30, 40, -120, 20], [80, 28, -100, 12], [-80, 26, -90, 12]]);
    const water = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), M({ color: '#3F7FB8', roughness: 0.25, metalness: 0.2 })); water.rotation.x = -Math.PI / 2; water.receiveShadow = true; sc.add(water);
    // waves glints
    const gl = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.9, 0.08), new THREE.MeshBasicMaterial({ color: '#D8ECFA', transparent: true, opacity: 0.7 }), 500), m4 = new THREE.Matrix4();
    for (let i = 0; i < 500; i++) { const r = (a) => { const x = Math.sin(i * 127.1 + a) * 43758.5; return x - Math.floor(x); }; m4.makeRotationX(-Math.PI / 2); m4.setPosition((r(1) - 0.5) * 200, 0.02, (r(2) - 0.5) * 160); gl.setMatrixAt(i, m4); } sc.add(gl);
    // deck + walkway
    const deck = bx(140, 0.5, 6.4, M({ map: WD.T.planks('#A8693E', [70, 3]) }), 0, DY - 0.25, 0, sc); deck.material.map.rotation = 0;
    bx(140, 1.2, 0.5, M({ color: '#6B5A4A' }), 0, DY - 1.0, 0, sc);
    [-1, 1].forEach((s) => { const par = s > 0 ? NEAR : sc; bx(140, 0.08, 0.08, M({ color: '#3A3A44' }), 0, DY + 1.0, s * 3.1, par); bx(140, 0.08, 0.08, M({ color: '#3A3A44' }), 0, DY + 0.5, s * 3.1, par);
      for (let x = -70; x <= 70; x += 1.5) bx(0.07, 1.0, 0.07, M({ color: '#3A3A44' }), x, DY + 0.5, s * 3.1, par); });
    // towers (granite) with two pointed arches
    const stone = M({ map: WD.T.brick('#C9B48A', [2, 6]) });
    BR.towers = [-22, 22];
    BR.towers.forEach((tx) => {
      [-1, 0, 1].forEach((s) => bx(3, 22, s === 0 ? 1.6 : 2.4, stone, tx, 11, s * 4.6, sc));
      bx(3.2, 5, 11.6, stone, tx, 20.5, 0, sc); bx(3.4, 0.6, 12, M({ color: '#B8A27A' }), tx, 23.2, 0, sc);
      [-1, 1].forEach((s) => { const a = new THREE.Mesh(new THREE.ConeGeometry(1.75, 3.2, 4), stone); a.rotation.y = Math.PI / 4; a.position.set(tx, 16.4, s * 2.3); a.scale.set(0.85, 1, 1); sc.add(a); });
      [-1, 1].forEach((s) => bx(3, DY - 0.4, 2.4, stone, tx, (DY - 0.4) / 2, s * 4.6, sc));
    });
    // main cables (catenary) + suspenders
    const cableM = new THREE.MeshStandardMaterial({ color: '#2E2E38', roughness: 0.6 });
    const cableY = (x) => { const span = (x > -22 && x < 22); if (span) { const u = x / 22; return DY + 3.2 + (21 - DY - 3.2) * u * u; } const u = (Math.abs(x) - 22) / 48; return 21 - (21 - DY - 1.2) * Math.min(1, u); };
    [-1, 1].forEach((s) => {
      const pts = []; for (let x = -70; x <= 70; x += 1) pts.push(V3(x, cableY(x), s * 3.4));
      const par = s > 0 ? NEAR : sc; par.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 280, 0.09, 6), cableM));
      for (let x = -68; x <= 68; x += 1.6) { const h = cableY(x) - DY; if (h < 0.4) continue; const v = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, h, 4), cableM); v.position.set(x, DY + h / 2, s * 3.4); par.add(v); }
      // diagonal stays fanning from the towers
      BR.towers.forEach((tx) => [-1, 1].forEach((dir) => { for (let k = 1; k <= 5; k++) { const a = V3(tx, 21, s * 3.4), b = V3(tx + dir * k * 3.2, DY + 0.2, s * 3.4); const len = a.distanceTo(b); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, len, 4), cableM); c.position.copy(a.clone().add(b).multiplyScalar(0.5)); c.lookAt(b); c.rotateX(Math.PI / 2); par.add(c); } }));
    });
    // Manhattan skyline + Brooklyn shore
    const cols = ['#C9B48A', '#B5553C', '#9E8A7A', '#D9C9A8', '#8A7A6A', '#C98A6A'];
    for (let i = 0; i < 46; i++) { const r = (a) => { const x = Math.sin(i * 91.7 + a) * 43758.5; return x - Math.floor(x); }; const h = 8 + r(1) * 26, w = 4 + r(2) * 5;
      const b = bx(w, h, w, M({ map: WD.T.brick(cols[i % 6], [w / 3, h / 3]) }), -150 + i * 6.6, h / 2, -95 - r(3) * 20, sc); b.castShadow = false; }
    for (let i = 0; i < 30; i++) { const r = (a) => { const x = Math.sin(i * 51.3 + a) * 43758.5; return x - Math.floor(x); }; const h = 5 + r(1) * 10, w = 5 + r(2) * 4;
      const b = bx(w, h, w, M({ map: WD.T.brick(cols[(i + 2) % 6], [w / 3, h / 3]) }), 85 + r(4) * 40, h / 2, -60 + i * 4, sc); b.castShadow = false; }
    bx(60, 2, 200, M({ color: '#7A9A5A' }), 110, 1, 0, sc);
  }
  const booth = new THREE.Group(); { bx(1.6, 2.2, 1.4, M({ color: '#D8343F' }), 0, 1.1, 0, booth); bx(1.9, 0.2, 1.7, M({ color: '#F4EFE4' }), 0, 2.3, 0, booth); bx(1.0, 0.8, 0.05, M({ color: '#BFE4F7' }), 0, 1.4, 0.72, booth);
    const sb = WD.signBoard('TOLL 5¢', { w: 1.5, h: 0.42, bg: '#F2D37A', fg: '#1F1C33' }); sb.position.set(0, 2.7, 0.2); booth.add(sb); }
  booth.position.set(7.4, DY, -1.6); BR.scene.add(booth);
  const bParker = person('parker'), bBuyer = person('buyer'), bB2 = person('buyer2'), bB3 = person('buyer3'), bCop = person('cop'), bCop2 = person('cop');
  const walkers = [0, 1, 2, 3].map((i) => person(['friend', 'friend2', 'buyer3', 'buyer2'][i], { height: 1.7 }));
  const brPeople = [bParker, bBuyer, bB2, bB3, bCop, bCop2, ...walkers];
  brPeople.forEach((p) => BR.scene.add(p.group));
  const hideBR = () => brPeople.forEach((p) => (p.group.visible = false));
  const show = (...ps) => ps.forEach((p) => (p.group.visible = true));

  // ── the street (newcomers arrive), Parker's office, the court, the cell ──
  const ST = WD.mainStreet(E, { shops: [['SHIPPING CO.', '#6FA3B8', 'wood', '#2E4E8A'], ['HOTEL', '#9E4A3A', 'brick', null], ['BAKERY', '#C9603F', 'brick', '#D8343F'], ['TICKETS', '#E3C16F', 'wood', '#3C6FB6'],
    ['BANK', '#C7B79A', 'brick', null], ['CAFE', '#E58A6A', 'wood', '#2E4E3F'], ['TAILOR', '#B98ACF', 'wood', '#2E4E3F'], ['HARDWARE', '#B5553C', 'brick', '#F2C230'], ['THEATER', '#A3485A', 'brick', '#F2C230'], ['PHARMACY', '#5FA39A', 'wood', '#D8343F']] });
  ST.sun.key.target.position.set(-3, 0, -8); ST.sun.key.position.set(5, 13, 0);
  const sParker = person('parker'), sBuyer = person('buyer'), sB2 = person('buyer2'), sF1 = person('friend'), sF2 = person('friend2');
  [sParker, sBuyer, sB2, sF1, sF2].forEach((p) => ST.scene.add(p.group));
  const stPeople = () => [...ST.people, sParker, sBuyer, sB2, sF1, sF2];
  const view = (scene, from, look) => { const c = new THREE.PerspectiveCamera(42, 4 / 3, 0.1, 800); c.position.copy(from); c.lookAt(look); const t = WD.snapshot(E, scene, c); t.wrapS = THREE.RepeatWrapping; return t; };
  hideBR();
  const bridgeView = view(BR.scene, V3(40, 6, 30), V3(0, 12, 0));

  const OF = WD.interior(E, { w: 7, depth: 6, wall: '#2E5A4A', motif: '#3B6B5A', ceiling: '#3A2A22', floor: '#8A5A36', signText: null, counterOn: false, litter: false, view: bridgeView });
  const dk = PR.desk(2.4); dk.position.set(0.3, 0, -3.0); OF.scene.add(dk);
  { const fl = WD.signBoard('BROOKLYN BRIDGE CO.', { w: 2.8, h: 0.45, bg: '#2A2638', fg: '#E2B33C' }); fl.position.set(0, 3.55, -5.88); OF.scene.add(fl);
    const pst = PR.poster(['FOR SALE', 'BROOKLYN', 'BRIDGE', 'CHEAP!', 'ASK INSIDE'], { w: 1.2, h: 1.6 }); pst.position.set(-2.5, 2.1, -5.87); OF.scene.add(pst); }
  const oParker = person('parker'), oBuyer = person('buyer'); [oParker, oBuyer].forEach((p) => OF.scene.add(p.group));

  const CT = WD.interior(E, { w: 7, depth: 6, wall: '#5A3A2A', motif: '#6B4632', ceiling: '#2A1E18', floor: '#7A4A2A', signText: null, counterOn: false, litter: false, bulbs: true });
  const bench = PR.desk(3.0); bench.position.set(0, 0, -4.2); bench.scale.set(1, 1.35, 1); CT.scene.add(bench);
  { const fl = WD.signBoard('KINGS COUNTY COURT', { w: 2.8, h: 0.42, bg: '#2A1E18', fg: '#E2B33C' }); fl.position.set(0, 3.55, -5.88); CT.scene.add(fl); }
  const cJudge = person('judge'), cParker = person('parker'), cCop = person('cop'); [cJudge, cParker, cCop].forEach((p) => CT.scene.add(p.group));

  const CL = WD.interior(E, { w: 5, depth: 4, wall: '#7A7A84', motif: '#86868F', ceiling: '#4A4A52', floor: '#6A6A72', signText: null, counterOn: false, litter: false, bulbs: true, picture: false });
  { for (let x = -2.4; x <= 2.4; x += 0.32) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 4.2, 8), M({ color: '#2A2A33', metalness: 0.6, roughness: 0.4 })); b.position.set(x, 2.1, -0.4); b.castShadow = true; CL.scene.add(b); }
    const fl = WD.signBoard('SING SING', { w: 1.8, h: 0.42, bg: '#2A2A33', fg: '#F2E6CF' }); fl.position.set(0, 3.5, -3.88); CL.scene.add(fl);
    const cot = PR.desk(1.6); cot.position.set(-1.2, -0.25, -3.0); CL.scene.add(cot); }
  const lParker = person('parker'); CL.scene.add(lParker.group);

  // ── 0 · "In New York, a man sold the Brooklyn Bridge." (fly in to the bridge, SOLD) ──
  { const st = cut(0), ws = Wd('sold', 0);
    add({ id: 'S01', at: st, note: 'fly in over the river to the bridge; Parker hands a buyer the deed; SOLD on "sold"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideBR(); show(bParker, bBuyer);
      bParker.at(-3, DY, 0.6); bBuyer.at(-1.8, DY, 0.6);
      bParker.set({ mood: 'smug', armR: [80, -20], holdR: P2.deed, v: 'd', blink: blink(t) });
      bBuyer.set({ mood: t > ws ? 'happy' : 'neutral', armL: [70, -10], holdL: t > ws ? PROPS.cash(3) : null, v: t > ws ? 'c' : 'n' });
      shoot(BR.scene, brPeople, V3(40, 14, 40), V3(2, DY + 2.2, 9), V3(0, 12, 0), V3(-2.4, DY + 1.2, 0.6), k, { ...LOOKS.out, fov: 44 });
      blit(); stamp('SOLD!', ws + 0.1, t, { y: 560 });
    } });
    cue(st, 'whoosh', { gain: 0.7 }); cue(ws + 0.1, 'stamp', { gain: 1 }); }

  // ── 1 · "Not once, but over and over again." (a line of buyers, each gets a deed) ──
  { const st = cut(1);
    add({ id: 'S02', at: st, note: 'truck along a queue of happy buyers on the bridge, deeds popping into their hands', draw(lt, d, t, blit) {
      const k = clamp(lt / d); hideBR(); show(bParker, bBuyer, bB2, bB3, ...walkers.slice(0, 2));
      bParker.at(-6, DY, 0.4); bParker.set({ mood: 'laugh', armR: [90, -10], holdR: P2.deed, v: 'd' });
      [bBuyer, bB2, bB3, walkers[0], walkers[1]].forEach((p, i) => { p.at(-4.6 + i * 1.3, DY, 0.4 + (i % 2) * 0.3); const got = lt > 0.3 + i * 0.25; p.set({ mood: got ? 'happy' : 'neutral', armL: got ? [120, 10] : [20, 10], holdL: got ? P2.deed : null, v: got ? 'd' : 'n', legs: got ? 'jump' : 'stand' }); });
      shoot(BR.scene, brPeople, V3(-6, DY + 1.8, 6.5), V3(1, DY + 1.8, 6.0), V3(-5, DY + 1.1, 0.4), V3(1, DY + 1.1, 0.4), eio(k), LOOKS.out);
      blit();
    } });
    for (let i = 0; i < 5; i++) cue(cut(1) + 0.3 + i * 0.25, 'pop', { gain: 0.7 }); }

  // ── 2 · "And here's the thing: he didn't own it." (Parker winks; NOT HIS stamp) ──
  { const st = cut(2), wd = Wd("didn't", 2);
    add({ id: 'S03', at: st, note: 'close-up Parker, sly wink to camera; NOT HIS! stamp on "didn\'t"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideBR(); show(bParker);
      bParker.at(-3, DY, 0.6); bParker.set({ mood: t > wd ? 'sly' : 'smug', blink: t > wd && t < wd + 0.35 ? 1 : 0, armL: [100, -100], armR: [30, 10], look: [0.3, 0] });
      shoot(BR.scene, brPeople, V3(-2.2, DY + 1.7, 3.6), V3(-2.6, DY + 1.6, 2.4), V3(-3, DY + 1.45, 0.6), null, k, LOOKS.out);
      blit(); stamp('NOT HIS!', wd + 0.1, t, { y: 420, rot: 0.12 });
    } });
    cue(st, 'whoosh'); cue(wd + 0.1, 'stamp'); cue(wd + 0.4, 'boing', { gain: 0.5 }); }

  // ── 3 · "See, George Parker would find newcomers, fresh off the boat," (street, suitcases) ──
  { const st = cut(3), wn = Wd('newcomers', 3);
    add({ id: 'S04', at: st, note: 'street by the SHIPPING CO.: newcomers with suitcases look around; Parker strolls in', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); const z = -8;
      [sF1, sF2].forEach((p) => (p.group.visible = false)); sBuyer.group.visible = sB2.group.visible = sParker.group.visible = true;
      sBuyer.at(-4.5, 0.18, z); sB2.at(-3.6, 0.18, z - 0.7);
      sBuyer.set({ mood: 'happy', holdR: P2.suitcase, armR: [20, 10], look: [Math.sin(t * 2) * 0.6, -0.3], v: 's' }); sB2.set({ mood: 'happy', holdL: P2.suitcase, armL: [20, 10], look: [-0.4, -0.4], v: 's' });
      const pk = eio(clamp((t - wn) / 1.4)); sParker.at(lerp(-1.0, -2.9, pk), 0.18, z + lerp(-4, -0.4, pk));
      sParker.set({ legs: pk < 1 ? 'walk' : 'stand', phase: t * 7, mood: 'sly', armR: [30, 0], blink: blink(t) });
      shoot(ST.scene, stPeople(), V3(1.2, 2.6, z + 6), V3(0.2, 1.9, z + 4.2), V3(-3.6, 1.6, z - 0.6), null, k, LOOKS.out);
      blit();
    } });
    cue(st, 'whoosh'); cue(wn, 'ding', { gain: 0.5 }); }

  // ── 4 · "and whisper a little secret:" ──
  { const st = cut(4);
    add({ id: 'S05', at: st, note: 'two-shot: Parker leans in and whispers, the newcomer leans closer', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); const z = -8;
      sB2.group.visible = false; sBuyer.at(-4.2, 0.18, z); sParker.at(-3.1, 0.18, z - 0.1);
      sParker.set({ mood: 'sly', talk: talk(t), lean: -10, armL: [70, -110], look: [-0.7, 0] }); sBuyer.set({ mood: 'shock', lean: 8, holdR: P2.suitcase, armR: [20, 10], look: [0.7, 0], v: 's' });
      shoot(ST.scene, stPeople(), V3(-2.4, 1.7, z + 3.0), V3(-3.0, 1.65, z + 2.2), V3(-3.6, 1.5, z), null, k, LOOKS.out);
      blit();
    } });
    cue(st, 'whoosh', { gain: 0.5 }); }

  // ── 5 · "I own that bridge, and I'm selling it cheap." (Parker points at the towers; CHEAP sign) ──
  { const st = cut(5), wc = Wd('cheap', 5);
    add({ id: 'S06', at: st, note: 'on the bridge: Parker sweeps an arm at the tower; on "cheap" he flips up a CHEAP! sign', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideBR(); show(bParker, bBuyer);
      bParker.at(-12, DY, 1.2); bBuyer.at(-13.3, DY, 1.4);
      bParker.set({ mood: 'proud', talk: talk(t, t < wc + 0.3), armL: [130, 10], armR: t > wc ? [120, -10] : [30, 0], holdR: t > wc ? PROPS.sign('CHEAP!', '#F2D37A') : null, v: t > wc ? 'c' : 'n' });
      bBuyer.set({ mood: t > wc ? 'happy' : 'shock', holdR: P2.suitcase, armR: [20, 10], look: [0.8, -0.5], v: 's' });
      shoot(BR.scene, brPeople, V3(-9.2, DY + 1.6, 6.2), V3(-8.4, DY + 2.2, 6.6), V3(-12.6, DY + 1.4, 1.2), V3(-13.6, DY + 2.3, 1.0), k, { ...LOOKS.out, fov: 48 });
      blit();
    } });
    cue(st, 'whoosh'); cue(wc, 'boing', { gain: 0.7 }); }

  // ── 6 · "Just think of the tolls! Everybody who crosses pays you." (walkers drop coins) ──
  { const st = cut(6), we = Wd('everybody', 6);
    add({ id: 'S07', at: st, note: 'daydream: walkers cross the bridge and flick coins to the beaming buyer; coin counter climbs', draw(lt, d, t, blit) {
      const k = clamp(lt / d); hideBR(); show(bBuyer, ...walkers);
      bBuyer.at(0, DY, -1.6); bBuyer.set({ mood: 'laugh', armL: [120, 20], armR: [120, 20], holdR: PROPS.cash(3), v: 'c' });
      walkers.forEach((p, i) => { const x = 8 - ((lt * 2.2 + i * 3) % 14); p.at(x, DY, 0.8 + (i % 2) * 0.7); p.set({ legs: 'walk', phase: t * 7 + i, mood: 'happy', armR: Math.abs(x) < 1.5 ? [90, 0] : [20, 0], holdR: Math.abs(x) < 1.5 ? P2.coin : null, v: Math.abs(x) < 1.5 ? 'c' : 'n', flip: true }); });
      shoot(BR.scene, brPeople, V3(-3, DY + 2.4, 7.5), V3(3, DY + 2.2, 7.0), V3(-1, DY + 1.2, 0), V3(1, DY + 1.2, 0), eio(k), LOOKS.out);
      blit();
      if (t > we) { const n = Math.floor((t - we) * 12) * 5; ctx.save(); ctx.font = '900 110px Inter'; ctx.textAlign = 'center'; ctx.lineWidth = 16; ctx.strokeStyle = INK; ctx.fillStyle = '#F2D37A';
        const tx = `${n}¢`; ctx.strokeText(tx, 540, 520); ctx.fillText(tx, 540, 520); ctx.restore(); }
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 10; i++) cue(we + i * 0.28, 'ding', { gain: 0.35 }); }

  // ── 7 · "He even ran an office right by the bridge." ──
  { const st = cut(7), wo = Wd('office', 7);
    add({ id: 'S08', at: st, note: 'push in: BROOKLYN BRIDGE CO. office, the bridge in the window, Parker at his desk', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); oBuyer.group.visible = false; oParker.at(0.3, 0, -3.7);
      oParker.set({ mood: 'smug', armL: [60, -60], armR: [60, -60], blink: blink(t) });
      shoot(OF.scene, [oParker, oBuyer], V3(0.2, 2.4, 2.4), V3(0.2, 1.9, 0.6), V3(0.2, 2.6, -5.8), V3(0.3, 1.6, -3.5), k, LOOKS.room);
      blit();
    } });
    cue(st, 'whoosh'); cue(wo, 'ding', { gain: 0.5 }); }

  // ── 8 · "So they handed him their cash," ──
  { const st = cut(8);
    add({ id: 'S09', at: st, note: 'buyer slaps a fat stack on the desk, Parker grins and hands over the deed', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); oBuyer.group.visible = true; oBuyer.at(-0.8, 0, -2.1); oParker.at(0.6, 0, -3.7);
      const give = lt > 0.5;
      oBuyer.set({ mood: 'happy', armR: give ? [70, -10] : [100, -40], holdR: give ? null : PROPS.stack, v: give ? 'n' : 's' });
      oParker.set({ mood: give ? 'laugh' : 'smug', armL: [80, -20], holdL: give ? PROPS.stack : P2.deed, v: give ? 's' : 'd' });
      shoot(OF.scene, [oParker, oBuyer], V3(-1.4, 1.8, 1.0), V3(-0.9, 1.75, 0.3), V3(0, 1.5, -3.0), null, k, LOOKS.room);
      blit();
    } });
    cue(st, 'whoosh'); cue(st + 0.5, 'thud'); cue(st + 0.6, 'ding', { gain: 0.7 }); }

  // ── 9 · "and marched out to build their very own toll booth." ──
  { const st = cut(9), wb = Wd('booth', 9);
    add({ id: 'S10', at: st, note: 'on the bridge the buyer hammers; the red TOLL booth pops up on "booth"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideBR(); show(bBuyer); booth.visible = true;
      const g = eob(clamp((t - wb + 0.15) / 0.35)); booth.scale.setScalar(Math.max(0.001, g));
      bBuyer.at(5.4, DY, 0.6); const hit = (lt * 3) % 1;
      bBuyer.set({ mood: 'proud', armR: [lerp(150, 80, eo(hit)), -10], holdR: P2.hammer, v: 'h', blink: blink(t) });
      shoot(BR.scene, brPeople, V3(1.6, DY + 1.7, 6.8), V3(3.0, DY + 2.0, 6.0), V3(6.2, DY + 1.3, -0.4), null, k, LOOKS.out);
      blit();
    } });
    for (let i = 0; i < 6; i++) cue(cut(9) + i / 3 + 0.1, 'tock', { gain: 0.6 }); cue(wb, 'boing'); }

  // ── 10 · "Then the police showed up." ──
  { const st = cut(10), wp = Wd('police', 10);
    add({ id: 'S11', at: st, note: 'two cops march in, whistles; the buyer freezes in shock, hammer drops', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideBR(); show(bBuyer, bCop, bCop2); booth.scale.setScalar(1);
      const c = eio(clamp(lt / 0.9)); bCop.at(lerp(12, 7.6, c), DY, 1.9); bCop2.at(lerp(13, 8.7, c), DY, 1.3);
      [bCop, bCop2].forEach((p, i) => p.set({ legs: c < 1 ? 'walk' : 'stand', phase: t * 8 + i, mood: 'angry', armR: c < 1 ? [30, 0] : [130, 0], look: [-0.7, 0] }));
      bBuyer.at(5.4, DY, 0.6); bBuyer.set({ mood: t > wp ? 'shock' : 'proud', sweat: t > wp ? 1 : 0, armL: [150, 20], armR: [150, 20] });
      shoot(BR.scene, brPeople, V3(2.6, DY + 1.8, 8.4), V3(3.2, DY + 1.9, 7.6), V3(7.0, DY + 1.3, 0.8), null, k, LOOKS.out);
      blit();
    } });
    cue(st, 'whoosh'); cue(wp, 'alarm', { gain: 0.4, dur: 0.6 }); cue(wp + 0.3, 'boing', { gain: 0.5 }); }

  // ── 11 · "Quick question: would you have fallen for it? Comment below!" (question card) ──
  { const st = cut(11);
    add({ id: 'S12', at: st, note: 'slow orbit of the bridge, dark card: WOULD YOU HAVE FALLEN FOR IT?', draw(lt, d, t, blit) {
      const k = clamp(lt / d); hideBR(); show(bParker); bParker.at(-3, DY, 0.6); bParker.set({ mood: 'smug', armL: [100, -100] });
      shoot(BR.scene, brPeople, V3(30, 10, 34), V3(38, 12, 24), V3(0, 11, 0), null, k, { ...LOOKS.out, fov: 46 });
      blit();
      const a = eo(clamp(lt / 0.3)); ctx.save(); ctx.globalAlpha = 0.45 * a; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1080, 1920); ctx.globalAlpha = a;
      ctx.translate(540, 760); ctx.scale(lerp(0.9, 1, a), lerp(0.9, 1, a)); ctx.fillStyle = 'rgba(20,18,30,0.92)'; ctx.strokeStyle = '#F2D37A'; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-430, -230, 860, 460, 40); ctx.fill(); ctx.stroke();
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#FFFFFF'; ctx.font = '900 76px Inter'; ctx.fillText('WOULD YOU HAVE', 0, -110);
      ctx.fillStyle = '#F2D37A'; ctx.fillText('FALLEN FOR IT?', 0, -15); ctx.fillStyle = '#FFFFFF'; ctx.font = '800 44px Inter'; ctx.fillText('COMMENT BELOW 👇', 0, 110);
      ctx.restore();
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'pop'); }

  // ── 12 · "Legend says Parker sold it twice a week, for years." (calendar tally) ──
  { const st = cut(12), ww = Wd('twice', 12);
    add({ id: 'S13', at: st, note: 'Parker hands deeds left and right on the bridge; a tally counter of SOLD racks up', draw(lt, d, t, blit) {
      const k = clamp(lt / d); hideBR(); show(bParker, bB2, bB3, walkers[2]);
      bParker.at(10, DY, 0.5); bParker.set({ mood: 'laugh', armL: [110, 10], armR: [110, 10], holdL: P2.deed, holdR: P2.deed, v: 'dd' });
      [bB2, bB3, walkers[2]].forEach((p, i) => { p.at(11.4 + i * 1.1, DY, 0.4 + (i % 2) * 0.5); p.set({ mood: 'happy', armL: [120, 10], holdL: PROPS.cash(2), v: 'c', legs: Math.sin(t * 9 + i) > 0.4 ? 'jump' : 'stand' }); });
      shoot(BR.scene, brPeople, V3(8, DY + 1.8, 6.5), V3(14, DY + 2.0, 6.2), V3(10.5, DY + 1.1, 0.5), V3(12, DY + 1.1, 0.5), eio(k), LOOKS.out);
      blit();
      if (t > ww) { const n = 2 + Math.floor((t - ww) * 14) * 2; ctx.save(); ctx.translate(540, 520); ctx.fillStyle = 'rgba(20,18,30,0.85)'; ctx.beginPath(); ctx.roundRect(-260, -90, 520, 180, 30); ctx.fill();
        ctx.font = '900 96px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#F2D37A'; ctx.fillText(`SOLD ×${n}`, 0, 6); ctx.restore(); }
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 8; i++) cue(ww + i * 0.14, 'pop', { gain: 0.4 }); }

  // ── 13 · "In 1928, the law finally caught up," (court, gavel) ──
  { const st = cut(13), wc = Wd('caught', 13);
    add({ id: 'S14', at: st, note: 'Kings County Court: judge raises the gavel and bangs it on "caught", Parker sweats', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); cJudge.at(0, 0.55, -4.9); cParker.at(-0.7, 0, -2.4); cCop.at(-1.8, 0, -2.6);
      const hit = clamp((t - wc + 0.15) / 0.15);
      cJudge.set({ mood: 'angry', armR: [lerp(150, 70, hit), -20], holdR: P2.gavel, v: 'g' });
      cParker.set({ mood: t > wc ? 'shock' : 'worried', sweat: 1, look: [0.5, -0.4] }); cCop.set({ mood: 'smug', armL: [60, -80] });
      shoot(CT.scene, [cJudge, cParker, cCop], V3(-2.6, 1.7, 1.6), V3(-1.8, 1.8, 0.6), V3(-0.4, 1.8, -4.0), null, k, LOOKS.room);
      blit();
    } });
    cue(st, 'whoosh'); cue(Wd('1928', 13), 'ding', { gain: 0.6 }); cue(wc, 'slam', { gain: 0.9 }); }

  // ── 14 · "and he got life in Sing Sing prison." ──
  { const st = cut(14), wl = Wd('life', 14);
    add({ id: 'S15', at: st, note: 'behind the bars of a SING SING cell: Parker sad; LIFE stamp', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); lParker.at(0.2, 0, -2.2); lParker.set({ mood: 'sad', tears: lt > 0.6 ? 1 : 0, armL: [10, 0], armR: [10, 0], blink: blink(t) });
      shoot(CL.scene, [lParker], V3(0.6, 1.7, 2.4), V3(0.3, 1.6, 1.2), V3(0.2, 1.5, -2.2), null, k, LOOKS.room, 3.4);
      blit(); stamp('LIFE', wl + 0.05, t, { y: 600 });
    } });
    cue(st, 'whoosh'); cue(wl + 0.05, 'stamp'); cue(wl + 0.1, 'slam', { gain: 0.6 }); }

  // ── 15 · "Ever heard someone say, I've got a bridge to sell you?" (street joke, speech bubble) ──
  { const st = cut(15), wg = Wd("i've", 15);
    add({ id: 'S16', at: st, note: 'two pals on the street; one jokes, speech bubble I\'VE GOT A BRIDGE TO SELL YOU!, the other laughs', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); const z = -14;
      [sParker, sBuyer, sB2].forEach((p) => (p.group.visible = false)); sF1.group.visible = sF2.group.visible = true;
      sF1.at(-4.6, 0.18, z); sF2.at(-3.5, 0.18, z - 0.2);
      sF1.set({ mood: 'sly', talk: talk(t, t > wg), armR: [80, -40], look: [0.7, 0] }); sF2.set({ mood: t > wg + 0.8 ? 'laugh' : 'neutral', look: [-0.7, 0] });
      shoot(ST.scene, stPeople(), V3(-1.2, 1.9, z + 4.6), V3(-2.0, 1.8, z + 3.4), V3(-4.0, 1.5, z), null, k, LOOKS.out);
      blit();
      const a = eob(clamp((t - wg) / 0.3)); if (a > 0) { ctx.save(); ctx.translate(500, 560); ctx.scale(a, a); ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = INK; ctx.lineWidth = 8;
        ctx.beginPath(); ctx.roundRect(-380, -130, 760, 260, 50); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-120, 126); ctx.lineTo(-170, 220); ctx.lineTo(-40, 126); ctx.fill(); ctx.stroke();
        ctx.fillStyle = INK; ctx.font = '900 60px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText("I'VE GOT A BRIDGE", 0, -36); ctx.fillText('TO SELL YOU!', 0, 40); ctx.restore(); }
    } });
    cue(st, 'whoosh'); cue(wg, 'pop'); }

  // ── 16 · "Now you know who to thank." (Parker in his cell tips his hat, wink) ──
  { const st = cut(16);
    add({ id: 'S17', at: st, note: 'Parker in the cell perks up, tips his bowler and winks; camera pulls back through the bars', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); lParker.at(0.2, 0, -2.2);
      const tip = eo(clamp((lt - 0.4) / 0.4));
      lParker.set({ mood: 'smug', blink: lt > 0.9 && lt < 1.2 ? 1 : 0, armR: [lerp(10, 150, tip), lerp(0, 20, tip)], armL: [20, 10], look: [0.2, 0] });
      shoot(CL.scene, [lParker], V3(0.3, 1.65, 0.6), V3(0.5, 1.8, 3.2), V3(0.2, 1.55, -2.2), null, k, LOOKS.room, 2.6);
      blit();
    } });
    cue(st, 'whoosh'); cue(st + 0.5, 'sparkle', { gain: 0.6 }); }

  return { shots: S, cues: CUES };
}
