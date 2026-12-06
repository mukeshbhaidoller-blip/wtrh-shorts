// THE CARDIFF GIANT (Tall Tale 3D). Two fake giants, 1869 New York. One shot per line, camera always moving.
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

const P2 = {
  shovel: (g, x, y) => { g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#B07A48'; g.beginPath(); g.rect(x - 7, y - 150, 14, 190); g.fill(); g.stroke(); g.fillStyle = '#8A8F99'; g.beginPath(); g.moveTo(x - 34, y + 36); g.lineTo(x + 34, y + 36); g.lineTo(x + 26, y + 100); g.quadraticCurveTo(x, y + 124, x - 26, y + 100); g.closePath(); g.fill(); g.stroke(); },
  hammer: (g, x, y) => { g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#B07A48'; g.beginPath(); g.rect(x - 8, y - 120, 16, 120); g.fill(); g.stroke(); g.fillStyle = '#6B6F7A'; g.beginPath(); g.roundRect(x - 40, y - 150, 80, 36, 6); g.fill(); g.stroke(); },
  cigar: (g, x, y) => { g.save(); g.translate(x, y - 20); g.rotate(-0.4); g.fillStyle = '#7A4A2A'; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.roundRect(-10, -50, 20, 70, 8); g.fill(); g.stroke(); g.fillStyle = '#FF7A3A'; g.beginPath(); g.arc(0, -52, 8, 0, 7); g.fill(); g.restore(); },
  gavel: (g, x, y) => { g.strokeStyle = INK; g.lineWidth = 6; g.fillStyle = '#7A4A2A'; g.beginPath(); g.rect(x - 7, y - 110, 14, 110); g.fill(); g.stroke(); g.beginPath(); g.roundRect(x - 45, y - 150, 90, 42, 10); g.fill(); g.stroke(); },
  coin: (g, x, y) => { g.fillStyle = '#E6B850'; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.arc(x, y - 30, 22, 0, 7); g.fill(); g.stroke(); g.fillStyle = INK; g.font = '900 22px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('¢', x, y - 29); },
};

const LOOK = {
  hull: { body: '#3E3A5C', pattern: 'vest', patCol: '#5A3A2A', hat: 'bowler', hatCol: '#2A2638', neck: 'tie', neckCol: '#7A2E3A', extra: ['mustache'] },
  farmer: { body: '#C98A4A', pattern: 'overalls', patCol: '#3E5FA8', hat: 'boater', hatCol: '#E8C77A', band: '#B5372E', neck: 'scarf', neckCol: '#D8343F' },
  digger: { body: '#E58A6A', pattern: 'overalls', patCol: '#4A6B3A', hat: 'cap', hatCol: '#6B7A3A', neck: 'none', extra: ['freckles'] },
  digger2: { body: '#5FA39A', pattern: 'check', patCol: '#2E5A4A', hat: 'beanie', hatCol: '#B5372E', neck: 'none' },
  barnum: { body: '#7A2E3A', pattern: 'vest', patCol: '#E2B33C', hat: 'tophat', hatCol: '#2A2638', band: '#D8343F', neck: 'bowtie', neckCol: '#F2C230', dots: 1 },
  owner: { body: '#8A6A4A', pattern: 'check', patCol: '#5A3A22', hat: 'bowler', hatCol: '#5A3A22', neck: 'bowtie', neckCol: '#3C6FB6', extra: ['glasses', 'mustache'] },
  judge: { body: '#2A2638', hat: 'none', neck: 'collar', neckCol: '#FFFFFF', extra: ['glasses'] },
  f1: { body: '#7FC8E8', hat: 'boater', hatCol: '#E8C77A', band: '#3C6FB6', neck: 'tie', neckCol: '#D8343F' },
  f2: { body: '#F2C230', hat: 'cap', hatCol: '#3C6FB6', neck: 'none', extra: ['freckles'] },
  f3: { body: '#B98ACF', hat: 'bun', hatCol: '#7A4A2E', pattern: 'apron', patCol: '#FFF4E0' },
  f4: { body: '#E58A6A', hat: 'flower', hatCol: '#F29BB5', neck: 'collar' },
  f5: { body: '#6FA35A', hat: 'bowler', hatCol: '#3A2A22', neck: 'bowtie', neckCol: '#E2B33C', extra: ['mustache'] },
  kid: { body: '#F28C4A', hat: 'cap', hatCol: '#D8343F', kid: true, neck: 'none', extra: ['freckles'] },
  stone: { body: '#A39C90', pattern: 'plain', hat: 'none', neck: 'none' },
  plaster: { body: '#EDE8DD', pattern: 'plain', hat: 'none', neck: 'none' },
};
const person = (k, opts) => new Toon({ ...LOOK[k], extra: [...(LOOK[k].extra || [])] }, opts);
const giant = (k) => { const g = person(k, { height: 3.05 }); g.tint(k === 'stone' ? '#BDB6AA' : '#FFFFFF'); return g; };
// lay a cut-out flat on its back, head toward -x (used for the giant in the pit)
const layFlat = (p, x, y, z) => { p.group.rotation.order = 'YXZ'; p.group.rotation.set(-Math.PI / 2, 0, 0); p.pivot.rotation.y = 0; p.blob.visible = false; p.at(x, y, z); };

function stamp(text, t0, t, { x = 540, y = 620, rot = -0.14, col = '#C8283A', size = 120 } = {}) {
  const sp = clamp((t - t0) / 0.18); if (sp <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const s = lerp(2.4, 1, eo(sp)); ctx.scale(s, s); ctx.globalAlpha = Math.min(1, sp * 1.5);
  ctx.font = `900 ${size}px Inter`; const w = ctx.measureText(text).width + 70;
  ctx.fillStyle = 'rgba(255,250,240,0.55)'; ctx.beginPath(); ctx.roundRect(-w / 2, -size * 0.75, w, size * 1.5, 22); ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 14; ctx.beginPath(); ctx.roundRect(-w / 2, -size * 0.75, w, size * 1.5, 22); ctx.stroke();
  ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, 6); ctx.restore();
}
function bubble(lines, t0, t, { x = 540, y = 520, size = 58, tail = -1 } = {}) {
  const a = eob(clamp((t - t0) / 0.3)); if (a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(a, a); ctx.font = `900 ${size}px Inter`;
  const w = Math.max(...lines.map((l) => ctx.measureText(l).width)) + 110, h = lines.length * size * 1.25 + 70;
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = INK; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 50); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(tail * 90 - 40, h / 2 - 4); ctx.lineTo(tail * 150, h / 2 + 90); ctx.lineTo(tail * 90 + 40, h / 2 - 4); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#FFFFFF'; ctx.fillRect(tail * 90 - 36, h / 2 - 12, 72, 10);
  ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  lines.forEach((l, i) => ctx.fillText(l, 0, (i - (lines.length - 1) / 2) * size * 1.25 + 4)); ctx.restore();
}
function counter(text, t0, t, y = 500, col = '#F2D37A') {
  if (t < t0) return; ctx.save(); ctx.translate(540, y); const a = eob(clamp((t - t0) / 0.25)); ctx.scale(a, a);
  ctx.font = '900 112px Inter'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineWidth = 18; ctx.strokeStyle = INK; ctx.fillStyle = col;
  ctx.strokeText(text, 0, 0); ctx.fillText(text, 0, 0); ctx.restore();
}

export function buildShots(E) {
  const S = [], CUES = [], add = (o) => (S.push(o), o), cue = (t, type, o = {}) => CUES.push({ t: +t.toFixed(3), type, ...o });
  const cut = (i) => (i === 0 ? 0 : L(i) - 0.06);
  const cam = camera(36);
  const LOOKS = { out: { bloom: 0.18, aperture: 0.0010, maxblur: 0.007 }, room: { bloom: 0.3, aperture: 0.001, maxblur: 0.008 } };
  const shoot = (scene, people, from, to, at, at2, k, look, focus) => {
    if (cam.fov !== (look.fov || 36)) { cam.fov = look.fov || 36; cam.updateProjectionMatrix(); }
    cam.position.copy(mix(from, to, k)); cam.lookAt(at2 ? mix(at, at2, k) : at);
    people.forEach((p) => p.group.visible && p.group.rotation.x === 0 && p.face(cam));
    E.render(scene, cam, { ...look, focus: focus ?? cam.position.distanceTo(at2 ? mix(at, at2, k) : at) });
  };
  const M = (o) => WD.mat(o);
  const bx = (w, h, d, m, x, y, z, parent) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; parent.add(b); return b; };
  const stripes = (a, b) => WD.canvasTex('stripe' + a + b, 256, 64, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? b : a; g.fillRect(i * 32, 0, 32, h); } }, [4, 1]);
  const tent = () => { const g = new THREE.Group(); const m = M({ map: stripes('#D8343F', '#F4EFE4') });
    const c = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.4, 2.4, 24, 1, true), m); c.position.y = 1.2; c.castShadow = c.receiveShadow = true; g.add(c);
    const r = new THREE.Mesh(new THREE.ConeGeometry(2.7, 1.8, 24), m); r.position.y = 3.3; r.castShadow = true; g.add(r);
    const door = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.0), M({ color: '#2A1E18' })); door.position.set(0, 1.0, 2.41); g.add(door);
    const fl = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.5, 4), M({ color: '#F2C230' })); fl.position.y = 4.45; g.add(fl);
    const sb = WD.signBoard('SEE THE GIANT · 50¢', { w: 2.8, h: 0.55, bg: '#2A2638', fg: '#F2D37A' }); sb.position.set(0, 2.7, 2.5); g.add(sb); return g; };
  const pit = (parent, x, z) => { const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
    const d = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 4.2), M({ map: WD.T.dirt('#8A6040', [1, 2]) })); d.rotation.x = -Math.PI / 2; d.position.y = 0.015; d.receiveShadow = true; g.add(d);
    [[-1.45, -0.6, 0.45], [1.45, 0.5, 0.45], [0, -2.4, 0.8]].forEach(([mx, mz, s]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 10), M({ map: WD.T.dirt('#9A6A43', [1, 1]) })); m.scale.set(s, 0.22, s * 0.6); m.position.set(mx, 0, mz); m.castShadow = m.receiveShadow = true; g.add(m); });
    return g; };

  // ── FARM: meadow, pit with the stone giant, the tent ──
  const FA = WD.meadow(E, { fenceOn: true });
  FA.sun.key.target.position.set(1, 0, -3); FA.sun.key.position.set(9, 13, 4);
  const faPit = pit(FA.scene, 0, -2.5);
  const faTent = tent(); faTent.position.set(5.5, 0, -8); faTent.rotation.y = -0.35; FA.scene.add(faTent);
  { const sb = WD.signBoard('CARDIFF, N.Y.', { w: 1.9, h: 0.45 }); sb.position.set(-3.6, 1.9, -1.2); FA.scene.add(sb); bx(0.12, 1.9, 0.12, M({ color: '#7A4A2A' }), -3.6, 0.95, -1.25, FA.scene); }
  const fGiant = giant('stone'); FA.scene.add(fGiant.group); layFlat(fGiant, 0, 0.06, -1.0);
  const fD1 = person('digger'), fD2 = person('digger2'), fFarmer = person('farmer'), fBarnum = person('barnum'), fOwner = person('owner');
  const fCrowd = ['f1', 'f2', 'f3', 'f4', 'f5', 'kid'].map((k) => person(k, k === 'kid' ? { height: 1.4 } : {}));
  const faPeople = [fD1, fD2, fFarmer, fBarnum, fOwner, ...fCrowd]; faPeople.forEach((p) => FA.scene.add(p.group));
  const hideFA = () => { faPit.visible = true; faPeople.forEach((p) => (p.group.visible = false)); };
  const show = (...ps) => ps.forEach((p) => (p.group.visible = true));
  const wStone = giant('stone'), wPlaster = giant('plaster'); [wStone, wPlaster].forEach((g) => FA.scene.add(g.group));

  // ── SUNSET FARM: burying the giant a year before ──
  const SU = WD.meadow(E, { sunset: true, fenceOn: false });
  SU.sun.key.target.position.set(0, 0, -2.5);
  pit(SU.scene, 0, -2.5);
  const sGiant = giant('stone'); SU.scene.add(sGiant.group); layFlat(sGiant, 0, 0.06, -1.0);
  const cover = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 4.0), M({ map: WD.T.dirt('#8A5A36', [1, 2]) })); cover.rotation.x = -Math.PI / 2; cover.position.set(0, 0.1, -2.5); cover.receiveShadow = true; SU.scene.add(cover);
  const sHull = person('hull'), sHelp = person('digger2'); [sHull, sHelp].forEach((p) => SU.scene.add(p.group)); [sHull, sHelp].forEach((p) => p.tint('#F2D9D0'));

  // ── WORKSHOP (Hull's carver) / Barnum's copy shop ──
  const WS = WD.interior(E, { w: 8, depth: 7, wall: '#6B5A4A', motif: '#7A6852', ceiling: '#3A2A22', floor: '#8A6A4A', signText: null, counterOn: false, litter: false });
  { [[-2.8, -5.2], [-2.8, -4.4]].forEach(([x, z]) => { const c = WD.crate(0.8); c.position.set(x, 0, z); WS.scene.add(c); }); const sb = WD.signBoard('GYPSUM', { w: 1.2, h: 0.32, bg: '#E9DCC0', fg: '#3A2A22' }); sb.position.set(-2.8, 1.0, -3.98); WS.scene.add(sb); }
  const wsGiant = giant('stone'), wsPl = giant('plaster'), wsHull = person('hull'), wsCarver = person('digger'), wsBarnum = person('barnum');
  const wsPeople = [wsGiant, wsPl, wsHull, wsCarver, wsBarnum]; wsPeople.forEach((p) => WS.scene.add(p.group));

  // ── STREET in New York with Barnum's museum ──
  const ST = WD.mainStreet(E, { cars: false, shops: [['HOTEL', '#9E4A3A', 'brick', null], ["BARNUM'S MUSEUM", '#C9603F', 'brick', '#F2C230'], ['BAKERY', '#E3C16F', 'wood', '#D8343F'], ['BANK', '#C7B79A', 'brick', null],
    ['CAFE', '#E58A6A', 'wood', '#2E4E3F'], ['TAILOR', '#B98ACF', 'wood', '#2E4E3F'], ['HARDWARE', '#B5553C', 'brick', '#F2C230'], ['THEATER', '#A3485A', 'brick', '#F2C230'], ['PHARMACY', '#5FA39A', 'wood', '#D8343F']] });
  const mus = ST.buildings.find((b) => b.name === "BARNUM'S MUSEUM");
  ST.sun.key.target.position.set(mus.x, 0, mus.z); ST.sun.key.position.set(mus.x + 6, 13, mus.z + 6);
  const stBarnum = person('barnum'), stCrowd = ['f1', 'f2', 'f3', 'f4', 'kid'].map((k) => person(k, k === 'kid' ? { height: 1.4 } : {}));
  [stBarnum, ...stCrowd].forEach((p) => ST.scene.add(p.group));

  // ── BARNUM'S MUSEUM hall (the copy on show) ──
  const MU = WD.interior(E, { w: 9, depth: 7, wall: '#7A2E3A', motif: '#8E3A48', ceiling: '#2A1E30', floor: '#8A5A36', signText: null, counterOn: false, litter: true });
  { bx(3.2, 0.35, 1.6, M({ map: WD.T.planks('#5A3A2A', [2, 1]) }), 0, 0.175, -5.2, MU.scene); const fl = WD.signBoard("BARNUM'S GIANT", { w: 3.0, h: 0.5, bg: '#2A1E30', fg: '#F2D37A' }); fl.position.set(0, 3.75, -6.88); MU.scene.add(fl);
    MU.scene.add(WD.bunting(V3(-4.4, 3.9, -3), V3(4.4, 3.9, -3))); }
  const muGiant = giant('plaster'), muBarnum = person('barnum'), muCrowd = ['f1', 'f2', 'f3', 'f4', 'f5', 'kid', 'digger', 'farmer'].map((k) => person(k, k === 'kid' ? { height: 1.4 } : {}));
  const muPeople = [muGiant, muBarnum, ...muCrowd]; muPeople.forEach((p) => MU.scene.add(p.group));

  // ── COURT ──
  const CT = WD.interior(E, { w: 7, depth: 6, wall: '#5A3A2A', motif: '#6B4632', ceiling: '#2A1E18', floor: '#7A4A2A', signText: null, counterOn: false, litter: false });
  const bench = PR.desk(3.0); bench.position.set(0, 0, -4.2); bench.scale.set(1, 1.35, 1); CT.scene.add(bench);
  { const fl = WD.signBoard('COURT', { w: 1.8, h: 0.42, bg: '#2A1E18', fg: '#E2B33C' }); fl.position.set(0, 3.55, -5.88); CT.scene.add(fl); }
  const cJudge = person('judge'), cOwner = person('owner'), cBarnum = person('barnum'); [cJudge, cOwner, cBarnum].forEach((p) => CT.scene.add(p.group));

  // ── TODAY: a museum with both giants ──
  const TD = WD.interior(E, { w: 9, depth: 7, wall: '#3C6F8A', motif: '#4A7F9A', ceiling: '#E8E2D4', floor: '#B08A5A', signText: null, counterOn: false, litter: false, picture: false });
  const tdA = giant('stone'), tdB = giant('plaster'), tdF = [person('f3'), person('kid', { height: 1.4 })];
  [tdA, tdB, ...tdF].forEach((p) => TD.scene.add(p.group));
  [[-1.7, 'ORIGINAL FAKE', '#2A2638'], [1.7, "BARNUM'S FAKE", '#7A2E3A']].forEach(([x, txt, bg]) => { bx(2.2, 0.3, 1.2, M({ color: '#E8E2D4' }), x, 0.15, -5.4, TD.scene); const s = WD.signBoard(txt, { w: 2.1, h: 0.42, bg, fg: '#F2D37A' }); s.position.set(x, 0.62, -4.7); s.rotation.x = -0.35; TD.scene.add(s); bx(0.08, 0.5, 0.08, M({ color: '#3A3A44' }), x, 0.3, -4.75, TD.scene); });

  // ── 0 · "In 1869, two fake giants went to war in New York." ──
  { const st = cut(0), ww = Wd('war', 0);
    add({ id: 'S01', at: st, note: 'meadow: a stone giant and a white plaster giant square up like boxers; tiny people watch; 1869 stamp', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); show(...fCrowd.slice(0, 3)); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = true;
      wStone.at(-1.2, 0, -7); wPlaster.at(1.2, 0, -7); faPit.visible = false;
      const fight = t > ww; const jab = Math.sin(t * 9);
      wStone.set({ mood: fight ? 'angry' : 'neutral', armL: [fight ? 100 + jab * 20 : 20, -120], armR: [fight ? 100 - jab * 20 : 20, -120], look: [0.6, 0], blink: blink(t) });
      wPlaster.set({ mood: fight ? 'angry' : 'neutral', armL: [fight ? 100 - jab * 20 : 20, -120], armR: [fight ? 100 + jab * 20 : 20, -120], look: [-0.6, 0], blink: blink(t, 1) });
      fCrowd.slice(0, 3).forEach((p, i) => { p.at(-1.1 + i * 1.1, 0, -4.4 - (i % 2) * 0.3); p.set({ mood: fight ? 'shock' : 'happy', armL: fight ? [150, 20] : [10, 0], armR: fight ? [150, 20] : [10, 0], look: [0, -0.5] }); });
      shoot(FA.scene, [...faPeople, wStone, wPlaster], V3(0, 3.0, 2.0), V3(0, 2.1, 0.6), V3(0, 2.7, -7), V3(0, 2.2, -7), k, { ...LOOKS.out, fov: 42 });
      blit(); stamp('1869', st + 0.35, t, { y: 360, rot: -0.08, col: '#B8862F', size: 110 });
    } });
    cue(st, 'whoosh', { gain: 0.7 }); cue(st + 0.35, 'stamp'); cue(ww, 'slam', { gain: 0.7 }); cue(ww + 0.3, 'boing', { gain: 0.5 }); }

  // ── 1 · "And the fake of the fake won." ──
  { const st = cut(1), wn = Wd('won', 1);
    add({ id: 'S02', at: st, note: 'punch in: the white plaster giant raises both arms and laughs, the stone giant sulks; FAKE FAKE WINS stamp on "won"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = true;
      wStone.at(-1.2, 0, -7); wPlaster.at(1.2, 0, -7); faPit.visible = false; const win = t > wn - 0.2;
      wPlaster.set({ mood: win ? 'laugh' : 'smug', armL: win ? [160, 10] : [20, 0], armR: win ? [160, 10] : [20, 0], legs: win && Math.sin(t * 10) > 0.3 ? 'jump' : 'stand' });
      wStone.set({ mood: win ? 'sad' : 'worried', sweat: win ? 0 : 1, tears: win ? 1 : 0, armL: [10, 0], armR: [10, 0], look: [0.5, -0.3] });
      shoot(FA.scene, [...faPeople, wStone, wPlaster], V3(0.2, 2.5, 2.6), V3(0.7, 2.6, 1.0), V3(0.2, 2.2, -7), V3(0.6, 2.4, -7), k, { ...LOOKS.out, fov: 50 });
      blit(); stamp('FAKE FAKE WINS!', wn, t, { y: 420, size: 92, rot: 0.1 });
    } });
    cue(st, 'whoosh'); cue(wn, 'stamp'); cue(wn + 0.15, 'sparkle', { gain: 0.6 }); }

  // ── 2 · "See, men digging a well in Cardiff, New York," ──
  { const st = cut(2), wc = Wd('cardiff', 2);
    add({ id: 'S03', at: st, note: 'farm by the CARDIFF, N.Y. sign: two diggers shovel dirt at the pit, the farmer watches', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); show(fD1, fD2, fFarmer); wStone.group.visible = wPlaster.group.visible = false; fGiant.group.visible = false;
      fD1.at(-1.2, 0, -1.4); fD2.at(1.2, 0, -1.3); fFarmer.at(2.9, 0, -0.7);
      [fD1, fD2].forEach((p, i) => { const dig = Math.sin(t * 6 + i * 2); p.set({ mood: 'happy', armR: [lerp(40, 100, (dig + 1) / 2), -20], holdR: P2.shovel, v: 'sh', lean: dig * 6, blink: blink(t, i) }); });
      fFarmer.set({ mood: 'smug', armL: [60, -110], armR: [60, -110], blink: blink(t, 2), look: [-0.5, -0.3] });
      shoot(FA.scene, faPeople, V3(-5.5, 2.2, 4.8), V3(-2.5, 2.0, 4.0), V3(-2.4, 1.4, -1.5), V3(0, 1.0, -1.6), k, { ...LOOKS.out, fov: 44 });
      blit();
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 4; i++) cue(st + 0.4 + i * 0.55, 'thud', { gain: 0.35 }); cue(wc, 'ding', { gain: 0.45 }); }

  // ── 3 · "hit a giant stone man, ten feet tall." ──
  { const st = cut(3), wg = Wd('giant', 3), wt = Wd('ten', 3);
    add({ id: 'S04', at: st, note: 'crane up over the pit: the stone giant lies in the dirt, diggers leap back in shock; 10 FEET! stamp', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); show(fD1, fD2); fGiant.group.visible = true; wStone.group.visible = wPlaster.group.visible = false;
      fGiant.set({ mood: 'tired', armL: [10, 0], armR: [10, 0] });
      const sh = t > wg; fD1.at(-1.25, 0, -2.2); fD2.at(1.25, 0, -2.9);
      [fD1, fD2].forEach((p) => p.set({ mood: sh ? 'shock' : 'neutral', sweat: sh ? 1 : 0, armL: sh ? [150, 20] : [20, 0], armR: [60, -20], holdR: P2.shovel, v: 'sh', legs: sh && lt < 1.2 ? 'jump' : 'stand', look: [0, -0.7] }));
      shoot(FA.scene, faPeople, V3(0, 4.0, 1.8), V3(0, 6.0, 1.4), V3(0, 0.3, -2.4), V3(0, 0.2, -2.6), k, { ...LOOKS.out, fov: 46 });
      blit(); stamp('10 FEET!', wt, t, { y: 470, rot: -0.1 });
    } });
    cue(st, 'thud', { gain: 0.8 }); cue(wg, 'boing', { gain: 0.6 }); cue(wt, 'stamp'); }

  // ── 4 · "So the farmer charged fifty cents a peek." ──
  { const st = cut(4), wc = Wd('fifty', 4);
    add({ id: 'S05', at: st, note: 'the striped tent SEE THE GIANT 50¢; a line of folks hand coins to the grinning farmer; coin counter', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); show(fFarmer, ...fCrowd); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = false;
      fFarmer.at(3.8, 0, -5.0); fFarmer.set({ mood: 'laugh', armR: [90, -10], holdR: P2.coin, armL: [70, -20], holdL: PROPS.cash(2), v: 'c' });
      fCrowd.forEach((p, i) => { p.at(2.8 - i * 0.85, 0, -3.6 + i * 0.35); const paid = i === 0 && lt > 0.6; p.set({ mood: 'happy', armR: i === 0 ? [80, 0] : [10, 0], holdR: i === 0 && !paid ? P2.coin : null, v: paid ? 'p' : 'n', legs: Math.sin(t * 8 + i) > 0.6 ? 'jump' : 'stand', look: [0.6, 0] }); });
      shoot(FA.scene, faPeople, V3(-1.5, 2.2, 3.8), V3(0.6, 2.4, 2.6), V3(2.6, 1.6, -5.5), V3(3.8, 1.9, -6.2), k, { ...LOOKS.out, fov: 46 });
      blit(); if (t > wc) counter(`${Math.min(50, Math.floor((t - wc) * 60))}¢`, wc, t, 460);
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 5; i++) cue(wc + i * 0.2, 'ding', { gain: 0.35 }); }

  // ── 5 · "Thing is, it was a prank." ──
  { const st = cut(5), wp = Wd('prank', 5);
    add({ id: 'S06', at: st, note: 'close over the giant in the pit; on "prank" the stone face cracks a sly grin; FAKE! stamp', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); fGiant.group.visible = true; wStone.group.visible = wPlaster.group.visible = false;
      fGiant.set({ mood: t > wp ? 'sly' : 'tired', armL: [10, 0], armR: [10, 0] });
      shoot(FA.scene, faPeople, V3(0.3, 3.4, -1.0), V3(0.1, 2.6, -1.9), V3(0, 0.05, -3.6), null, k, { ...LOOKS.out, fov: 44 });
      blit(); stamp('FAKE!', wp, t, { y: 520, rot: 0.12 });
    } });
    cue(st, 'whoosh'); cue(wp, 'stamp'); cue(wp + 0.25, 'boing', { gain: 0.5 }); }

  // ── 6 · "A cigar maker named George Hull had it carved from gypsum," ──
  { const st = cut(6), wh = Wd('hull', 6), wg = Wd('gypsum', 6);
    add({ id: 'S07', at: st, note: 'workshop: Hull with a cigar looks smug; a carver hammers the standing stone giant; GYPSUM crates', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); wsPeople.forEach((p) => (p.group.visible = false)); show(wsGiant, wsHull, wsCarver);
      wsGiant.at(0.3, 0, -4.8); wsGiant.set({ mood: 'tired', armL: [10, 0], armR: [10, 0] });
      wsHull.at(-0.95, 0, -2.8); wsHull.set({ mood: t > wh ? 'sly' : 'smug', armR: [80, -60], holdR: P2.cigar, v: 'c', blink: blink(t) });
      const hit = (lt * 3) % 1; wsCarver.at(1.15, 0, -3.9); wsCarver.set({ mood: 'proud', armR: [lerp(150, 80, eo(hit)), -10], holdR: P2.hammer, v: 'h', look: [-0.6, 0] });
      shoot(WS.scene, wsPeople, V3(-0.5, 2.0, 3.6), V3(0.2, 2.2, 2.4), V3(0, 1.8, -3.8), V3(0.2, 2.0, -4.0), k, { ...LOOKS.room, fov: 50 });
      blit();
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 9; i++) cue(cut(6) + i / 3 + 0.1, 'tock', { gain: 0.5 }); cue(wg, 'ding', { gain: 0.5 }); }

  // ── 7 · "and buried it a year before." ──
  { const st = cut(7), wb = Wd('buried', 7);
    add({ id: 'S08', at: st, note: 'pink sunset: Hull and a helper shovel dirt over the giant in the pit, dirt covers it; 1868 stamp', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d));
      sGiant.set({ mood: 'tired', armL: [10, 0], armR: [10, 0] });
      const c = clamp((t - wb) / 1.4); cover.scale.set(1, Math.max(0.001, c), 1); cover.position.z = -4.55 + 2.0 * c; cover.visible = c > 0.01;
      sHull.at(-1.4, 0, -2.4); sHelp.at(1.4, 0, -3.0);
      [sHull, sHelp].forEach((p, i) => { const dig = Math.sin(t * 6 + i * 2); p.set({ mood: i === 0 ? 'sly' : 'tired', armR: [lerp(40, 100, (dig + 1) / 2), -20], holdR: P2.shovel, v: 'sh', lean: dig * 6, look: [0, -0.6] }); });
      shoot(SU.scene, [sHull, sHelp], V3(-0.8, 5.0, 1.8), V3(0.8, 4.6, 1.4), V3(0, 0.3, -2.6), null, k, { ...LOOKS.out, fov: 48 });
      blit(); stamp('1868', st + 0.2, t, { y: 420, rot: -0.08, col: '#B8862F', size: 110 });
    } });
    cue(st, 'whoosh'); cue(st + 0.2, 'stamp', { gain: 0.8 }); for (let i = 0; i < 4; i++) cue(wb + i * 0.4, 'thud', { gain: 0.35 }); }

  // ── 8 · "Then showman P.T. Barnum offered fifty thousand dollars to rent it." ──
  { const st = cut(8), wb = Wd('barnum', 8), wf = Wd('fifty', 8);
    add({ id: 'S09', at: st, note: 'at the tent: Barnum in a top hat struts in, waves a fat stack at the owner; $50,000 counter', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); show(fBarnum, fOwner); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = false;
      const w = eio(clamp((t - st) / 1.4)); fBarnum.at(lerp(0.6, 2.4, w), 0, -4.4); fOwner.at(4.1, 0, -4.9);
      fBarnum.set({ legs: w < 1 ? 'walk' : 'stand', phase: t * 7, mood: t > wb ? 'proud' : 'smug', talk: talk(t, t > wf), armR: t > wf ? [110, -10] : [30, 0], holdR: t > wf ? PROPS.stack : null, v: t > wf ? 's' : 'n', look: [0.6, 0], blink: blink(t) });
      fOwner.set({ mood: t > wf ? 'shock' : 'neutral', look: [-0.6, 0], armL: [20, 0], armR: [20, 0] });
      shoot(FA.scene, faPeople, V3(0.8, 2.0, 1.8), V3(2.4, 2.1, 1.0), V3(2.0, 1.6, -4.6), V3(3.1, 1.6, -4.7), k, { ...LOOKS.out, fov: 46 });
      blit(); if (t > wf) counter('$' + (Math.min(50, Math.floor((t - wf) * 40)) * 1000).toLocaleString('en-US'), wf, t, 440, '#9ED39A');
    } });
    cue(st, 'whoosh'); cue(wb, 'ding', { gain: 0.5 }); for (let i = 0; i < 8; i++) cue(wf + i * 0.16, 'ding', { gain: 0.3 }); }

  // ── 9 · "They said no, so Barnum built his own copy." ──
  { const st = cut(9), wn = Wd('no', 9), ws = Wd('so', 9), wc = Wd('copy', 9);
    add({ id: 'S10', at: st, note: 'owner shakes his head NO!; then Barnum\'s shop: a white plaster copy pops up next to a grinning Barnum on "copy"', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d));
      if (t < ws - 0.05) {
        hideFA(); show(fBarnum, fOwner); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = false;
        fBarnum.at(2.4, 0, -4.4); fOwner.at(4.1, 0, -4.9);
        fOwner.set({ mood: 'angry', look: [Math.sin(t * 14) * 0.8, 0], armL: [60, -100], armR: [60, -100] }); fBarnum.set({ mood: 'shock', armR: [110, -10], holdR: PROPS.stack, v: 's', look: [0.6, 0] });
        shoot(FA.scene, faPeople, V3(4.6, 1.9, -1.5), V3(4.4, 1.85, -2.2), V3(4.0, 1.6, -4.9), null, k, { ...LOOKS.out, fov: 44 });
        blit(); stamp('NO!', wn, t, { y: 520 });
      } else {
        wsPeople.forEach((p) => (p.group.visible = false)); show(wsPl, wsBarnum);
        const g = eob(clamp((t - wc + 0.1) / 0.4)); wsPl.at(0.7, 0, -4.4); wsPl.group.scale.setScalar(Math.max(0.001, g)); wsPl.set({ mood: g > 0.9 ? 'smug' : 'tired', armL: [10, 0], armR: [10, 0] });
        wsBarnum.at(-0.75, 0, -3.0); wsBarnum.set({ mood: t > wc ? 'laugh' : 'sly', armR: [120, 20], armL: [70, -110], look: [0.6, -0.2] });
        const k2 = eio(clamp((t - ws) / (cut(10) - ws)));
        shoot(WS.scene, wsPeople, V3(-0.2, 1.9, 3.4), V3(0.1, 2.1, 2.2), V3(0, 1.8, -3.8), null, k2, { ...LOOKS.room, fov: 50 });
        blit();
      }
    } });
    cue(st, 'whoosh'); cue(wn, 'stamp'); cue(ws - 0.05, 'whoosh'); cue(wc, 'boing'); cue(wc + 0.1, 'sparkle', { gain: 0.5 }); }

  // ── 10 · "Quick question: which giant would you pay to see? Comment below!" ──
  { const st = cut(10);
    add({ id: 'S11', at: st, note: 'slow orbit of the two giants in the meadow; dark card: WHICH GIANT WOULD YOU PAY TO SEE?', draw(lt, d, t, blit) {
      const k = clamp(lt / d); hideFA(); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = true;
      wStone.at(-1.2, 0, -7); wPlaster.at(1.2, 0, -7); faPit.visible = false;
      wStone.set({ mood: 'smug', armL: [60, -110], armR: [10, 0], blink: blink(t) }); wPlaster.set({ mood: 'proud', armR: [60, -110], armL: [10, 0], blink: blink(t, 1.5) });
      shoot(FA.scene, [...faPeople, wStone, wPlaster], V3(-5, 3.2, 3.5), V3(5, 3.6, 3.5), V3(0, 2.2, -7), null, k, { ...LOOKS.out, fov: 50 });
      blit();
      const a = eo(clamp(lt / 0.3)); ctx.save(); ctx.globalAlpha = 0.45 * a; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1080, 1920); ctx.globalAlpha = a;
      ctx.translate(540, 760); ctx.scale(lerp(0.9, 1, a), lerp(0.9, 1, a)); ctx.fillStyle = 'rgba(20,18,30,0.92)'; ctx.strokeStyle = '#F2D37A'; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-440, -250, 880, 500, 40); ctx.fill(); ctx.stroke();
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#FFFFFF'; ctx.font = '900 70px Inter'; ctx.fillText('WHICH GIANT', 0, -140); ctx.fillText('WOULD YOU', 0, -55);
      ctx.fillStyle = '#F2D37A'; ctx.font = '900 76px Inter'; ctx.fillText('PAY TO SEE?', 0, 35); ctx.fillStyle = '#FFFFFF'; ctx.font = '800 44px Inter'; ctx.fillText('COMMENT BELOW 👇', 0, 155);
      ctx.restore();
    } });
    cue(st, 'whoosh'); cue(st + 0.1, 'pop'); }

  // ── 11 · "Barnum told New York his was the real one." ──
  { const st = cut(11), wr = Wd('real', 11);
    add({ id: 'S12', at: st, note: "New York street: Barnum outside BARNUM'S MUSEUM holds up a REAL ONE! sign, crowd walks in", draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); const s = mus.side, z = mus.z;
      stBarnum.at(s * 5.0, 0.18, z + 1.0); stBarnum.set({ mood: t > wr ? 'laugh' : 'proud', talk: talk(t, t < wr + 0.3), armR: [140, 0], holdR: PROPS.sign('REAL ONE!', '#F2D37A'), armL: [100, -30], v: 'r' });
      stCrowd.forEach((p, i) => { const w = (lt * 0.25 + i * 0.2) % 1; p.at(s * lerp(1.0, 4.6, w), 0, z - 0.6 - i * 0.45); p.set({ legs: 'walk', phase: t * 8 + i, mood: 'happy', look: [s * 0.6, 0], flip: s < 0 }); });
      shoot(ST.scene, [...ST.people, stBarnum, ...stCrowd], V3(s * 1.2, 2.2, z + 5.6), V3(s * 2.2, 2.0, z + 4.2), V3(s * 4.3, 2.0, z), V3(s * 4.8, 1.9, z + 0.6), k, { ...LOOKS.out, fov: 46 });
      blit();
    } });
    cue(st, 'whoosh'); cue(wr, 'boing', { gain: 0.6 }); }

  // ── 12 · "The owners sued, and the judge said, bring your giant in to swear he's real." ──
  { const st = cut(12), ws = Wd('sued', 12), wb = Wd('bring', 12);
    add({ id: 'S13', at: st, note: 'court: gavel bangs on "sued"; the judge smirks: BRING YOUR GIANT IN TO SWEAR!; the owner sweats', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); cJudge.at(0, 0.55, -4.9); cOwner.at(-1.0, 0, -2.4); cBarnum.at(1.3, 0, -2.5);
      const hit = clamp((t - ws + 0.15) / 0.15);
      cJudge.set({ mood: t > wb ? 'sly' : 'angry', talk: talk(t, t > wb), armR: [lerp(150, 70, hit), -20], holdR: P2.gavel, v: 'g' });
      cOwner.set({ mood: t > wb ? 'shock' : 'angry', sweat: t > wb ? 1 : 0, look: [0.4, -0.3], armL: [80, -60] }); cBarnum.set({ mood: t > wb ? 'laugh' : 'smug', look: [-0.6, 0] });
      shoot(CT.scene, [cJudge, cOwner, cBarnum], V3(-0.6, 1.8, 2.0), V3(0.2, 1.9, 0.8), V3(0, 1.8, -4.0), null, k, { ...LOOKS.room, fov: 50 });
      blit(); bubble(['BRING YOUR GIANT', 'IN TO SWEAR!'], wb, t, { y: 470, size: 60, tail: 0 });
    } });
    cue(st, 'whoosh'); cue(ws, 'slam', { gain: 0.9 }); cue(wb, 'pop'); }

  // ── 13 · "Barnum's fake drew even bigger crowds." ──
  { const st = cut(13), wc = Wd('crowds', 13);
    add({ id: 'S14', at: st, note: "Barnum's hall: the plaster copy on its stage, a packed jumping crowd, Barnum laughs with cash", draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); muGiant.at(0, 0.35, -5.2); muGiant.set({ mood: 'proud', armL: [60, -110], armR: [10, 0] });
      muBarnum.at(2.6, 0, -3.6); muBarnum.set({ mood: 'laugh', armL: [120, 10], armR: [120, 10], holdL: PROPS.stack, holdR: PROPS.cash(3), v: 'c' });
      muCrowd.forEach((p, i) => { p.group.visible = lt > 0.15 * i; p.at(-3.2 + (i % 4) * 1.5 + (i > 3 ? 0.7 : 0), 0, -2.6 + (i > 3 ? 1.2 : 0)); p.set({ mood: 'happy', armL: [150, 20], armR: [150, 20], legs: Math.sin(t * 9 + i * 1.3) > 0.3 ? 'jump' : 'stand', look: [0, 0.3] }); });
      shoot(MU.scene, muPeople, V3(0, 3.2, 3.2), V3(0, 2.6, 1.4), V3(0, 1.8, -3.8), null, k, { ...LOOKS.room, fov: 52 });
      blit();
    } });
    cue(st, 'whoosh'); for (let i = 0; i < 8; i++) cue(st + 0.15 * i, 'pop', { gain: 0.45 }); cue(wc, 'ding', { gain: 0.6 }); }

  // ── 14 · "One owner grumbled, there's a sucker born every minute." ──
  { const st = cut(14), wt = Wd("there's", 14);
    add({ id: 'S15', at: st, note: 'the farm tent, nobody in line; the owner grumbles THERE\'S A SUCKER BORN EVERY MINUTE!', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); hideFA(); show(fOwner); fGiant.group.visible = false; wStone.group.visible = wPlaster.group.visible = false;
      fOwner.at(4.0, 0, -4.8); fOwner.set({ mood: 'angry', talk: talk(t, t > wt), armL: [70, -110], armR: [70, -110], look: [-0.3, 0], blink: blink(t) });
      shoot(FA.scene, faPeople, V3(1.6, 2.0, 0.6), V3(2.6, 1.9, -0.6), V3(4.2, 1.8, -5.6), V3(4.0, 1.6, -4.9), k, { ...LOOKS.out, fov: 46 });
      blit(); bubble(["THERE'S A SUCKER", 'BORN EVERY', 'MINUTE!'], wt, t, { y: 470, size: 60, tail: 1 });
    } });
    cue(st, 'whoosh'); cue(wt, 'pop'); }

  // ── 15 · "And today, you can still pay to see both." ──
  { const st = cut(15), wb = Wd('both', 15), wp = Wd('pay', 15);
    add({ id: 'S16', at: st, note: 'museum today: ORIGINAL FAKE and BARNUM\'S FAKE side by side, a family pays; on "both" the stone giant winks', draw(lt, d, t, blit) {
      const k = eio(clamp(lt / d)); tdA.at(-1.7, 0.3, -5.4); tdB.at(1.7, 0.3, -5.4);
      tdA.set({ mood: t > wb + 0.1 ? 'smug' : 'neutral', blink: t > wb + 0.1 && t < wb + 0.5 ? 1 : 0, armL: [10, 0], armR: [10, 0] }); tdB.set({ mood: t > wb + 0.1 ? 'smug' : 'neutral', armL: [10, 0], armR: [10, 0] });
      tdF.forEach((p, i) => { p.at(-0.3 + i * 0.65, 0, -3.4); p.set({ mood: t > wp ? 'happy' : 'neutral', armR: t > wp && i < 1 ? [90, 0] : [10, 0], holdR: t > wp && i < 1 ? PROPS.cash(1) : null, v: t > wp ? 'p' : 'n', look: [0, 0.4] }); });
      shoot(TD.scene, [tdA, tdB, ...tdF], V3(-0.3, 2.1, 1.6), V3(0, 2.3, 2.9), V3(-0.1, 1.9, -5), V3(0, 1.9, -5), k, { ...LOOKS.room, fov: 60 });
      blit();
    } });
    cue(st, 'whoosh'); cue(wp, 'ding', { gain: 0.5 }); cue(wb + 0.1, 'sparkle', { gain: 0.6 }); }

  return { shots: S, cues: CUES };
}
