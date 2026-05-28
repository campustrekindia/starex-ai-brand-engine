import * as THREE from 'three'
import Chapter from '../utils/Chapter'

export default class Chapter5_Contact extends Chapter {
  async init() {
    this.createSatellite()
    this.createCommunicationArray()
    this.createSignalWaves()
    this.setupLighting()
    this.createContactForm()
    console.log('  Contact chapter initialized')
  }

  createSatellite() {
    // Main satellite dish
    const dishGeometry = new THREE.ConeGeometry(2, 0.5, 32)
    const dishMaterial = new THREE.MeshPhongMaterial({
      color: 0x00f5ff,
      emissive: 0x00f5ff,
      emissiveIntensity: 0.2,
      wireframe: false
    })

    const dish = new THREE.Mesh(dishGeometry, dishMaterial)
    dish.position.y = 1
    this.addObject(dish)

    // Support structure
    const boomGeometry = new THREE.BoxGeometry(0.2, 3, 0.2)
    const boomMaterial = new THREE.MeshPhongMaterial({ color: 0x7b2fff })
    const boom = new THREE.Mesh(boomGeometry, boomMaterial)
    this.addObject(boom)

    // Rotating antenna
    const antennaGeometry = new THREE.CylinderGeometry(0.05, 0.05, 1.5, 16)
    const antennaMaterial = new THREE.MeshPhongMaterial({ color: 0xff006e })
    const antenna = new THREE.Mesh(antennaGeometry, antennaMaterial)
    antenna.position.set(2, 1, 0)
    antenna.userData.antenna = true
    this.addObject(antenna)
  }

  createCommunicationArray() {
    const count = 12
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2
      const radius = 5

      const x = Math.cos(angle) * radius
      const z = Math.sin(angle) * radius

      const geometry = new THREE.CylinderGeometry(0.3, 0.3, 0.1, 16)
      const material = new THREE.MeshPhongMaterial({
        color: 0x00ff88,
        emissive: 0x00f5ff,
        emissiveIntensity: 0.3
      })

      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.set(x, 0, z)
      mesh.userData.antenna = true
      mesh.userData.angle = angle
      this.addObject(mesh)
    }
  }

  createSignalWaves() {
    const waveCount = 5
    for (let i = 0; i < waveCount; i++) {
      const geometry = new THREE.BufferGeometry()
      const points = []

      const waveRadius = 3 + i * 1.5
      const segments = 64

      for (let j = 0; j <= segments; j++) {
        const angle = (j / segments) * Math.PI * 2
        const x = Math.cos(angle) * waveRadius
        const z = Math.sin(angle) * waveRadius
        points.push(new THREE.Vector3(x, 0, z))
      }

      geometry.setFromPoints(points)

      const material = new THREE.LineBasicMaterial({
        color: 0x00f5ff,
        transparent: true,
        opacity: 0.3 - i * 0.05
      })

      const wave = new THREE.Line(geometry, material)
      wave.userData.wave = true
      wave.userData.waveIndex = i
      this.addObject(wave)
    }
  }

  setupLighting() {
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
    this.addLight(ambientLight)

    const cyanLight = new THREE.PointLight(0x00f5ff, 1.2, 50)
    cyanLight.position.set(10, 10, 10)
    this.addLight(cyanLight)

    const greenLight = new THREE.PointLight(0x00ff88, 0.8, 50)
    greenLight.position.set(-10, 0, 10)
    this.addLight(greenLight)
  }

  createContactForm() {
    const html = `
      <div style="position: fixed; bottom: 4rem; left: 50%; transform: translateX(-50%); z-index: 100; background: rgba(0, 245, 255, 0.1); padding: 2rem; border-radius: 1rem; border: 1px solid rgba(0, 245, 255, 0.3); backdrop-filter: blur(10px); max-width: 400px;">
        <h3 style="color: #00f5ff; margin-bottom: 1rem; font-family: 'Space Grotesk', sans-serif; font-size: 1.2rem;">Let's Connect</h3>
        <form style="display: flex; flex-direction: column; gap: 0.75rem;">
          <input type="email" placeholder="your@email.com" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(0, 245, 255, 0.3); color: #00f5ff; border-radius: 0.25rem; font-family: 'Space Grotesk', sans-serif; outline: none;" required />
          <textarea placeholder="Your message..." style="padding: 0.75rem; background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(0, 245, 255, 0.3); color: #00f5ff; border-radius: 0.25rem; font-family: 'Space Grotesk', sans-serif; outline: none; min-height: 100px; resize: none;" required></textarea>
          <button type="submit" style="padding: 0.75rem; background: #00f5ff; color: #000008; border: none; border-radius: 0.25rem; cursor: pointer; font-weight: 700; font-family: 'Space Grotesk', sans-serif; transition: all 0.3s ease;">Send Message 🚀</button>
        </form>
      </div>
    `

    const container = document.createElement('div')
    container.innerHTML = html
    document.body.appendChild(container)

    const form = container.querySelector('form')
    form.addEventListener('submit', (e) => {
      e.preventDefault()
      alert('Message sent! Adithya will get back to you soon.')
      form.reset()
    })
  }

  update(progress) {
    if (!this.isActive) return

    // Rotate around satellite
    this.camera.position.x = Math.sin(progress * Math.PI) * 8
    this.camera.position.y = 2 + Math.cos(progress * Math.PI) * 3
    this.camera.position.z = 12 - progress * 2
    this.camera.lookAt(0, 1, 0)

    // Rotate antenna
    for (const obj of this.objects) {
      if (obj.userData.antenna) {
        obj.rotation.y += 0.02
      }
      if (obj.userData.wave) {
        const scale = 1 + (progress * 3 + obj.userData.waveIndex) % 1
        obj.scale.set(scale, 1, scale)
      }
    }
  }
}
