import * as THREE from 'three'
import GSAPMod from 'gsap'
import ScrollTrigger from 'gsap/ScrollTrigger'
import Lenis from 'lenis'
import { EffectComposer } from 'postprocessing'

import SceneManager from './utils/SceneManager'
import Loader from './components/Loader'
import Cursor from './components/Cursor'
import AudioManager from './components/AudioManager'
import PostFX from './components/PostFX'

// Register GSAP plugins
GSAPMod.registerPlugin(ScrollTrigger)
const gsap = GSAPMod

// ============================================
// GLOBAL STATE
// ============================================

const state = {
  isLoading: true,
  currentChapter: 0,
  scrollProgress: 0,
  viewport: {
    width: window.innerWidth,
    height: window.innerHeight
  }
}

// ============================================
// SCENE SETUP
// ============================================

const canvas = document.getElementById('canvas')
const scene = new THREE.Scene()
const camera = new THREE.PerspectiveCamera(
  60,
  state.viewport.width / state.viewport.height,
  0.1,
  10000
)
camera.position.z = 5

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  alpha: true,
  precision: 'highp'
})

renderer.setSize(state.viewport.width, state.viewport.height)
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
renderer.setClearColor(0x000008, 1)
renderer.outputColorSpace = THREE.SRGBColorSpace

// ============================================
// POST-PROCESSING
// ============================================

const composer = new EffectComposer(renderer)
const postFX = new PostFX(composer, scene, camera)

// ============================================
// SMOOTH SCROLL
// ============================================

const lenis = new Lenis({
  lerp: 0.1,
  smoothWheel: true
})

function raf(time) {
  lenis.raf(time)
  requestAnimationFrame(raf)
}
requestAnimationFrame(raf)

// ============================================
// COMPONENTS
// ============================================

const loader = new Loader()
const cursor = new Cursor()
const audioManager = new AudioManager()
const sceneManager = new SceneManager(scene, camera, composer)

// ============================================
// EVENT LISTENERS
// ============================================

window.addEventListener('resize', () => {
  state.viewport.width = window.innerWidth
  state.viewport.height = window.innerHeight
  
  camera.aspect = state.viewport.width / state.viewport.height
  camera.updateProjectionMatrix()
  
  renderer.setSize(state.viewport.width, state.viewport.height)
  composer.setSize(state.viewport.width, state.viewport.height)
})

window.addEventListener('scroll', () => {
  state.scrollProgress = window.scrollY / (document.documentElement.scrollHeight - window.innerHeight)
})

// ============================================
// INITIALIZATION
// ============================================

async function init() {
  try {
    // Initialize components
    await audioManager.init()
    await sceneManager.loadChapters()
    
    // Hide loader
    loader.hide()
    state.isLoading = false
    
    // Start animation loop
    animate()
    
    console.log('✓ Portfolio initialized successfully')
  } catch (error) {
    console.error('✗ Initialization error:', error)
    loader.showError('Failed to load experience. Please refresh.')
  }
}

// ============================================
// ANIMATION LOOP
// ============================================

function animate() {
  requestAnimationFrame(animate)
  
  // Update active chapter based on scroll
  const chapters = sceneManager.chapters.length
  const chapterIndex = Math.floor(state.scrollProgress * chapters)
  state.currentChapter = Math.min(chapterIndex, chapters - 1)
  
  // Update scene
  sceneManager.update(state.scrollProgress, state.viewport)
  
  // Update cursor position
  cursor.update()
  
  // Render
  composer.render()
}

// ============================================
// START
// ============================================

document.addEventListener('DOMContentLoaded', init)
