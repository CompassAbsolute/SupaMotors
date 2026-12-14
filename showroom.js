// The 3D showroom on each car page: the car's model on a turntable in a dark studio, drag to walk round it.
// It loads only when the section comes near the screen; until then (and if WebGL or the file fails) the
// car's photograph shows. The model file is models/<slug>.glb (build-cars.py adds the section only when it exists).
import * as THREE from 'https://esm.sh/three@0.170.0';
import { OrbitControls } from 'https://esm.sh/three@0.170.0/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'https://esm.sh/three@0.170.0/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'https://esm.sh/three@0.170.0/examples/jsm/loaders/DRACOLoader.js';
import { MeshoptDecoder } from 'https://esm.sh/three@0.170.0/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'https://esm.sh/three@0.170.0/examples/jsm/environments/RoomEnvironment.js';

const LENGTH = 4.6; // every car is scaled to this length, so one camera framing fits them all
const VIEWS = { front: [0.35, 0.18, 1], side: [1, 0.12, 0], rear: [-0.35, 0.2, -1], top: [0.45, 1.25, 0.45] };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

export function mount(stage) {
  const canvas = stage.querySelector('canvas');
  const status = stage.querySelector('.showroom__status');
  const room = stage.closest('.showroom');
  const spinBtn = room.querySelector('[data-spin]');
  const say = (t) => { status.textContent = t; status.hidden = !t; };

  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
  catch { say(''); stage.classList.add('is-failed'); return; } // no WebGL: the photograph stays
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  // a GPU that rejects a shader draws only the ground: keep the photograph instead
  const fail = () => { stage.classList.remove('is-ready'); stage.classList.add('is-failed'); say(''); renderer.setAnimationLoop(null); };
  renderer.debug.onShaderError = fail;

  const scene = new THREE.Scene();
  const bg = new THREE.Color(getComputedStyle(stage).getPropertyValue('--stage-bg').trim() || '#0c0c0d');
  scene.background = bg;
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.9;

  // the studio: a key light that casts the shadow, a rim from behind for the roof line, a dark floor and turntable
  const key = new THREE.DirectionalLight('#fff', 2.2);
  key.position.set(4, 9, 5); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 25 });
  key.shadow.bias = -0.0004;
  const rim = new THREE.DirectionalLight('#dfe6ff', 1.4);
  rim.position.set(-5, 4, -6);
  scene.add(key, rim, new THREE.HemisphereLight('#fff', '#111', 0.25));
  // the floor fades out from the turntable, so the room has no horizon line
  const fade = document.createElement('canvas'); fade.width = fade.height = 256;
  const g = fade.getContext('2d'), grad = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  grad.addColorStop(0.25, '#fff'); grad.addColorStop(1, '#000');
  g.fillStyle = grad; g.fillRect(0, 0, 256, 256);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(12, 64), new THREE.MeshStandardMaterial({
    color: '#141416', roughness: 0.5, metalness: 0, envMapIntensity: 0.3, transparent: true, alphaMap: new THREE.CanvasTexture(fade) }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true;
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(3.3, 3.35, 0.06, 96), new THREE.MeshStandardMaterial({ color: '#1b1b1e', roughness: 0.35, metalness: 0.3 }));
  disc.position.y = 0.03; disc.receiveShadow = true;
  const turntable = new THREE.Group(); turntable.add(disc);
  scene.add(floor, turntable);

  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 60);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, enablePan: false, enableZoom: false, minPolarAngle: 0.25, maxPolarAngle: 1.45, autoRotateSpeed: 0.9 });
  controls.target.set(0, 0.6, 0);
  const view = (name) => {
    const [x, y, z] = VIEWS[name];
    camera.position.set(x, y, z).normalize().multiplyScalar(7.4).add(controls.target);
    controls.update();
  };
  view('front');

  let spinning = !still;
  const setSpin = (on) => {
    spinning = on; controls.autoRotate = on;
    if (spinBtn) { spinBtn.setAttribute('aria-pressed', String(on)); spinBtn.textContent = on ? 'Stop the turntable' : 'Start the turntable'; }
  };
  setSpin(spinning);
  controls.addEventListener('start', () => setSpin(false)); // a hand on the car stops the turntable
  spinBtn?.addEventListener('click', () => setSpin(!spinning));
  room.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => { setSpin(false); view(b.dataset.view); }));

  const size = () => {
    const { width, height } = canvas.getBoundingClientRect();
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height; camera.updateProjectionMatrix();
  };
  new ResizeObserver(size).observe(canvas);
  size();

  // draw only while the stage is on screen
  let onScreen = true;
  new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; }).observe(stage);
  renderer.setAnimationLoop(() => { if (!onScreen) return; controls.update(); renderer.render(scene, camera); });

  const loader = new GLTFLoader()
    .setDRACOLoader(new DRACOLoader().setDecoderPath('https://www.gstatic.com/draco/versioned/decoders/1.5.7/'))
    .setMeshoptDecoder(MeshoptDecoder);
  say('Loading the 3D model');
  loader.load(stage.dataset.model, (gltf) => {
    const car = gltf.scene;
    car.rotation.y = THREE.MathUtils.degToRad(+stage.dataset.yaw || 0); // each file faces its own way: data-yaw turns its nose to the front view
    // scale to one length, stand it on the turntable, centred
    const box = new THREE.Box3().setFromObject(car);
    const dim = box.getSize(new THREE.Vector3());
    car.scale.setScalar(LENGTH / Math.max(dim.x, dim.z));
    box.setFromObject(car);
    const mid = box.getCenter(new THREE.Vector3());
    car.position.sub(new THREE.Vector3(mid.x, box.min.y - 0.06, mid.z));
    car.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    turntable.add(car);
    say(''); stage.classList.add('is-ready');
  }, (p) => { if (p.total) say(`Loading the 3D model, ${Math.round((p.loaded / p.total) * 100)}%`); },
  () => { fail(); renderer.dispose(); });
}

// start each stage when it comes within a screen of the viewport
const near = new IntersectionObserver((entries) => entries.forEach((e) => {
  if (!e.isIntersecting) return;
  near.unobserve(e.target); mount(e.target);
}), { rootMargin: '100% 0px' });
document.querySelectorAll('[data-showroom]').forEach((s) => near.observe(s));
