import * as THREE from 'three';
import { steelTextures, chainmailTextures, woodTexture, fabricTexture, skinTexture, leatherTextures } from './textures.js';

let M = null;
export function materials() {
  if (M) return M;
  const steel = steelTextures(3);
  const steel2 = steelTextures(9);
  const fab = fabricTexture();
  const skinN = skinTexture();
  const lea = leatherTextures(13), lea2 = leatherTextures(29, [4, 4]);
  M = {
    skin: new THREE.MeshPhysicalMaterial({ color: 0xd99b7a, roughness: 0.52, sheen: 0.6, sheenColor: new THREE.Color(0xffc8b0), sheenRoughness: 0.5, bumpMap: skinN, bumpScale: 0.6, clearcoat: 0.08 }),
    lip: new THREE.MeshStandardMaterial({ color: 0xa85e52, roughness: 0.45 }),
    hair: new THREE.MeshStandardMaterial({ color: 0x3a2618, roughness: 0.85, bumpMap: fab, bumpScale: 2 }),
    beard: new THREE.MeshStandardMaterial({ color: 0x5c4434, roughness: 0.95, bumpMap: fab, bumpScale: 6 }),
    eyeWhite: new THREE.MeshPhysicalMaterial({ color: 0xf2eee8, roughness: 0.15, clearcoat: 1 }),
    iris: new THREE.MeshPhysicalMaterial({ color: 0x4a3322, roughness: 0.2, clearcoat: 1 }),
    mouth: new THREE.MeshStandardMaterial({ color: 0x2a0d0b, roughness: 0.9 }),
    teeth: new THREE.MeshStandardMaterial({ color: 0xf0ece0, roughness: 0.4 }),
    cloth: new THREE.MeshStandardMaterial({ color: 0x1d1d20, roughness: 0.92, bumpMap: fab, bumpScale: 1.2 }),
    clothGrey: new THREE.MeshStandardMaterial({ color: 0x3e4044, roughness: 0.9, bumpMap: fab, bumpScale: 1.2 }),
    leather: new THREE.MeshStandardMaterial({ color: 0x3a2618, roughness: 0.6, map: null }),
    steel: new THREE.MeshPhysicalMaterial({ color: 0xc4c6ca, map: steel.color, metalness: 1, roughness: 0.42, roughnessMap: steel.rough, clearcoat: 0.25, clearcoatRoughness: 0.4 }),
    steelDark: new THREE.MeshPhysicalMaterial({ color: 0x4a4c50, map: steel2.color, metalness: 1, roughness: 0.28, roughnessMap: steel2.rough }),
    steelBright: new THREE.MeshPhysicalMaterial({ color: 0xd0d2d6, metalness: 1, roughness: 0.22, roughnessMap: steel2.rough }),
    gun: new THREE.MeshPhysicalMaterial({ color: 0xb8bcc2, metalness: 1, roughness: 0.3, roughnessMap: steel.rough, clearcoat: 0.3 }),
    gunDark: new THREE.MeshStandardMaterial({ color: 0x2a2b2e, metalness: 0.4, roughness: 0.5 }),
    copper: new THREE.MeshPhysicalMaterial({ color: 0xd9733f, metalness: 1, roughness: 0.25, emissive: 0x6a1d05, emissiveIntensity: 0.3, clearcoat: 0.6 }),
    wood: new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.75 }),
    woodDark: new THREE.MeshStandardMaterial({ map: woodTexture(21), color: 0x8a6a50, roughness: 0.8 }),
    rivet: new THREE.MeshStandardMaterial({ color: 0x8b5a2b, metalness: 0.8, roughness: 0.35 }),
    feather: new THREE.MeshStandardMaterial({ color: 0xe8e2d0, roughness: 0.8, side: THREE.DoubleSide }),
    string: new THREE.MeshStandardMaterial({ color: 0xe0d8c0, roughness: 0.6 }),
    // added for WhatDoYouDoNow (frontier outfit, face detail)
    catch: new THREE.MeshBasicMaterial({ color: 0xffffff }),
    skinShade: new THREE.MeshStandardMaterial({ color: 0xb87860, roughness: 0.6 }),
    fur: new THREE.MeshStandardMaterial({ color: 0x5a3e26, roughness: 0.95, bumpMap: fab, bumpScale: 6 }),
    felt: new THREE.MeshStandardMaterial({ color: 0x4a3a2a, roughness: 0.95, bumpMap: fab, bumpScale: 1.5 }),
    buckskin: new THREE.MeshStandardMaterial({ color: 0xb08458, map: lea.color, roughness: 0.88, bumpMap: lea.bump, bumpScale: 2.2 }),
    leatherDark: new THREE.MeshStandardMaterial({ color: 0x4a3524, map: lea2.color, roughness: 0.7, bumpMap: lea2.bump, bumpScale: 2 }),
    brass: new THREE.MeshPhysicalMaterial({ color: 0xc9a24a, metalness: 1, roughness: 0.32, clearcoat: 0.3 }),
    iron: new THREE.MeshPhysicalMaterial({ color: 0x3a3a3e, map: steel2.color, metalness: 0.9, roughness: 0.45 }),
    horn: new THREE.MeshPhysicalMaterial({ color: 0xe6d8b4, roughness: 0.35, clearcoat: 0.6 }),
    kerchief: new THREE.MeshStandardMaterial({ color: 0x8a2a22, roughness: 0.9, bumpMap: fab, bumpScale: 1.2 }),
    stitch: new THREE.MeshStandardMaterial({ color: 0x2a1c12, roughness: 0.9 }),
    bead: new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 }),
    linen: new THREE.MeshStandardMaterial({ color: 0xcfc2a4, roughness: 0.92, bumpMap: fab, bumpScale: 1.2 }),
  };
  const cm = chainmailTextures([14, 9]);
  M.chainmail = new THREE.MeshPhysicalMaterial({
    color: 0xb8b8bc, map: cm.color, metalness: 1, metalnessMap: cm.bump, roughness: 0.42,
    bumpMap: cm.bump, bumpScale: 6, clearcoat: 0.3,
  });
  M._cmTex = cm;
  for (const [k, m] of Object.entries(M)) if (m && m.isMaterial) { m.userData.zfig = true; m.userData.skin = k === 'skin' || k === 'skinShade' || k === 'lip'; }   // look.js: subsurface only on real skin
  return M;
}
