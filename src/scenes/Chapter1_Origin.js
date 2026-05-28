import * as THREE from 'three'
import { Body, World, Sphere, Vec3 } from 'cannon-es'
import Chapter from '../utils/Chapter'

export default class Chapter1_Origin extends Chapter {
  constructor(scene, camera, composer) {
    super(scene, camera, composer)
    this.particleSystem = null
    this.world = new World()
    this.world.gravity.set(0, -9.82, 0)
    this.floatingObjects = []
    this.titleMesh = null
  }

  async init() {
    // Create cosmic background
    this.createCosmicBackground()
    
    // Create particle face
    this.createParticleSystem()
    
    // Create floating objects with physics
    this.createFloatingObjects()
    
    // Create title text
    this.createTitleText()
    
    // Setup lighting
    this.setupLighting()
    
    // Create hero button
    this.createHeroButton()
    
    console.log('  Origin chapter initialized')
  }

  createCosmicBackground() {
    // Starfield background
    const starsGeometry = new THREE.BufferGeometry()
    const starsMaterial = new THREE.PointsMaterial({
      color: 0x00f5ff,
      size: 0.05,
      sizeAttenuation: true,
      opacity: 0.8,
      transparent: true
    })

    const starsCount = 2000
    const positions = new Float32Array(starsCount * 3)
    
    for (let i = 0; i < starsCount * 3; i += 3) {
      positions[i] = (Math.random() - 0.5) * 100
      positions[i + 1] = (Math.random() - 0.5) * 100
      positions[i + 2] = (Math.random() - 0.5) * 100
    }

    starsGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    const starsMesh = new THREE.Points(starsGeometry, starsMaterial)
    this.addObject(starsMesh)
  }

  createParticleSystem() {
    // High-performance particle system
    const particleCount = 100000
    const geometry = new THREE.BufferGeometry()
    
    const positions = new Float32Array(particleCount * 3)
    const colors = new Float32Array(particleCount * 3)
    const scales = new Float32Array(particleCount)
    
    // Create face-like silhouette using multiple gaussians
    const facePositions = [
      { center: new THREE.Vector3(0, 0.5, 0), radius: 0.4 }, // Head
      { center: new THREE.Vector3(-0.3, 0, 0), radius: 0.25 }, // Left shoulder
      { center: new THREE.Vector3(0.3, 0, 0), radius: 0.25 },  // Right shoulder
      { center: new THREE.Vector3(0, -0.3, 0), radius: 0.2 }   // Chest
    ]

    for (let i = 0; i < particleCount; i++) {
      // Distribute particles around face shape
      const facePart = facePositions[Math.floor(Math.random() * facePositions.length)]
      const theta = Math.random() * Math.PI * 2
      const phi = Math.random() * Math.PI
      
      const r = facePart.radius * Math.cbrt(Math.random())
      positions[i * 3] = facePart.center.x + r * Math.sin(phi) * Math.cos(theta)
      positions[i * 3 + 1] = facePart.center.y + r * Math.sin(phi) * Math.sin(theta)
      positions[i * 3 + 2] = facePart.center.z + r * Math.cos(phi)

      // Color gradient: cyan to magenta
      const hue = Math.random()
      if (hue < 0.5) {
        colors[i * 3] = 0 // R
        colors[i * 3 + 1] = 1 // G (cyan)
        colors[i * 3 + 2] = 1 // B
      } else {
        colors[i * 3] = 1 // R (magenta)
        colors[i * 3 + 1] = 0 // G
        colors[i * 3 + 2] = 1 // B
      }

      scales[i] = Math.random() * 0.02 + 0.005
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3))
    geometry.setAttribute('scale', new THREE.BufferAttribute(scales, 1))

    const material = new THREE.PointsMaterial({
      size: 0.1,
      sizeAttenuation: true,
      vertexColors: true,
      transparent: true,
      opacity: 0.8,
      fog: false,
      sizeRange: [0.001, 100]
    })

    this.particleSystem = new THREE.Points(geometry, material)
    this.addObject(this.particleSystem)
  }

  createFloatingObjects() {
    const shapes = [
      { type: 'cube', size: 0.5 },
      { type: 'sphere', radius: 0.3 },
      { type: 'icosahedron', radius: 0.4 },
      { type: 'tetrahedron', radius: 0.35 }
    ]

    for (let i = 0; i < 5; i++) {
      const shape = shapes[i % shapes.length]
      let geometry

      if (shape.type === 'cube') {
        geometry = new THREE.BoxGeometry(shape.size, shape.size, shape.size)
      } else if (shape.type === 'sphere') {
        geometry = new THREE.IcosahedronGeometry(shape.radius, 4)
      } else {
        geometry = new THREE.IcosahedronGeometry(shape.radius, 3)
      }

      const material = new THREE.MeshPhongMaterial({
        color: Math.random() > 0.5 ? 0x00f5ff : 0xff006e,
        emissive: Math.random() > 0.5 ? 0x7b2fff : 0x00f5ff,
        emissiveIntensity: 0.3,
        wireframe: false,
        transparent: true,
        opacity: 0.7
      })

      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.set(
        (Math.random() - 0.5) * 4,
        (Math.random() - 0.5) * 4,
        (Math.random() - 0.5) * 4
      )

      // Physics body
      const body = new Body({
        mass: 1,
        shape: new Sphere(shape.radius || shape.size / 2),
        linearDamping: 0.3,
        angularDamping: 0.3
      })
      body.position.copy(mesh.position)
      this.world.addBody(body)

      this.floatingObjects.push({
        mesh,
        body,
        originalPosition: mesh.position.clone(),
        velocity: new THREE.Vector3(
          (Math.random() - 0.5) * 0.5,
          (Math.random() - 0.5) * 0.5,
          (Math.random() - 0.5) * 0.5
        )
      })

      this.addObject(mesh)
    }
  }

  createTitleText() {
    // Create simple canvas-based text for now (can be upgraded to geometry)
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')
    canvas.width = 512
    canvas.height = 256

    ctx.fillStyle = '#00f5ff'
    ctx.font = 'bold 120px Space Grotesk'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText('ADITHYA', 256, 128)

    const texture = new THREE.CanvasTexture(canvas)
    const material = new THREE.MeshBasicMaterial({
      map: texture,
      transparent: true,
      emissive: 0x00f5ff,
      emissiveIntensity: 0.5
    })

    const geometry = new THREE.PlaneGeometry(8, 4)
    this.titleMesh = new THREE.Mesh(geometry, material)
    this.titleMesh.position.set(0, 2, 0)
    this.addObject(this.titleMesh)
  }

  setupLighting() {
    // Ambient light
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.4)
    this.addLight(ambientLight)

    // Cyan directional light
    const cyanLight = new THREE.DirectionalLight(0x00f5ff, 0.6)
    cyanLight.position.set(5, 5, 5)
    this.addLight(cyanLight)

    // Magenta fill light
    const magentaLight = new THREE.DirectionalLight(0xff006e, 0.4)
    magentaLight.position.set(-5, -5, -5)
    this.addLight(magentaLight)

    // Purple accent light
    const purpleLight = new THREE.PointLight(0x7b2fff, 0.8, 20)
    purpleLight.position.set(0, 0, 5)
    this.addLight(purpleLight)
  }

  createHeroButton() {
    const html = `
      <div style="position: fixed; bottom: 4rem; left: 50%; transform: translateX(-50%); z-index: 100;">
        <button class="hero-btn" style="
          padding: 1rem 2rem;
          border: 2px solid #00f5ff;
          background: rgba(0, 245, 255, 0.1);
          color: #00f5ff;
          cursor: pointer;
          font-size: 0.9rem;
          font-weight: 700;
          letter-spacing: 0.1em;
          text-transform: uppercase;
          border-radius: 0.25rem;
          transition: all 0.3s ease;
          font-family: 'Space Grotesk', sans-serif;
        ">Explore My Work</button>
      </div>
    `

    const container = document.createElement('div')
    container.innerHTML = html
    document.body.appendChild(container)

    const button = container.querySelector('.hero-btn')
    button.addEventListener('mouseover', () => {
      button.style.background = '#00f5ff'
      button.style.color = '#000008'
      button.style.boxShadow = '0 0 20px rgba(0, 245, 255, 0.5)'
    })

    button.addEventListener('mouseout', () => {
      button.style.background = 'rgba(0, 245, 255, 0.1)'
      button.style.color = '#00f5ff'
      button.style.boxShadow = 'none'
    })

    button.addEventListener('click', () => {
      window.scrollTo({ top: window.innerHeight, behavior: 'smooth' })
    })
  }

  update(progress, viewport) {
    if (!this.isActive) return

    // Update camera
    this.camera.position.z = 5 + Math.sin(progress * Math.PI) * 2

    // Update floating objects
    this.world.step(1 / 60)
    for (const obj of this.floatingObjects) {
      obj.mesh.position.copy(obj.body.position)
      obj.mesh.quaternion.copy(obj.body.quaternion)
      
      // Add idle drift
      obj.body.velocity.x += (Math.random() - 0.5) * 0.1
      obj.body.velocity.y += (Math.random() - 0.5) * 0.1
    }

    // Rotate particle system
    if (this.particleSystem) {
      this.particleSystem.rotation.x += 0.0001
      this.particleSystem.rotation.y += 0.0002
    }

    // Animate title
    if (this.titleMesh) {
      this.titleMesh.rotation.z = Math.sin(Date.now() * 0.0001) * 0.1
      this.titleMesh.scale.y = 1 + Math.sin(Date.now() * 0.002) * 0.05
    }
  }

  deactivate() {
    super.deactivate()
    // Hide button
    const heroBtn = document.querySelector('.hero-btn')
    if (heroBtn) heroBtn.style.opacity = '0'
  }

  activate() {
    super.activate()
    // Show button
    const heroBtn = document.querySelector('.hero-btn')
    if (heroBtn) heroBtn.style.opacity = '1'
  }

  dispose() {
    super.dispose()
    this.world.clear()
    for (const obj of this.floatingObjects) {
      this.world.removeBody(obj.body)
    }
  }
}
