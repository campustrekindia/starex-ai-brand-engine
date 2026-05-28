import * as THREE from 'three'
import Chapter from '../utils/Chapter'

export default class Chapter2_Arsenal extends Chapter {
  async init() {
    this.createNebula()
    this.createPlanets()
    this.setupLighting()
    console.log('  Arsenal chapter initialized')
  }

  createNebula() {
    const geometry = new THREE.BufferGeometry()
    const count = 5000
    const positions = new Float32Array(count * 3)
    const colors = new Float32Array(count * 3)

    for (let i = 0; i < count * 3; i += 3) {
      positions[i] = (Math.random() - 0.5) * 50
      positions[i + 1] = (Math.random() - 0.5) * 50
      positions[i + 2] = (Math.random() - 0.5) * 50

      const hue = Math.random()
      if (hue < 0.33) {
        colors[i] = 0; colors[i + 1] = 1; colors[i + 2] = 1 // Cyan
      } else if (hue < 0.66) {
        colors[i] = 1; colors[i + 1] = 0; colors[i + 2] = 1 // Magenta
      } else {
        colors[i] = 0.5; colors[i + 1] = 0; colors[i + 2] = 1 // Purple
      }
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3))

    const material = new THREE.PointsMaterial({
      size: 0.1,
      sizeAttenuation: true,
      vertexColors: true,
      transparent: true,
      opacity: 0.3
    })

    const nebula = new THREE.Points(geometry, material)
    this.addObject(nebula)
  }

  createPlanets() {
    const skills = [
      { name: 'Marketing', color: 0xff006e, position: [-8, 0, 0] },
      { name: 'Analytics', color: 0x00f5ff, position: [8, 0, 0] },
      { name: 'Strategy', color: 0x7b2fff, position: [0, 8, 0] },
      { name: 'AI/ML', color: 0x00ff88, position: [0, -8, 0] },
      { name: 'Growth', color: 0xffa500, position: [0, 0, 8] }
    ]

    for (const skill of skills) {
      const geometry = new THREE.IcosahedronGeometry(1, 4)
      const material = new THREE.MeshPhongMaterial({
        color: skill.color,
        emissive: skill.color,
        emissiveIntensity: 0.3,
        wireframe: false,
        transparent: true,
        opacity: 0.9
      })

      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.set(...skill.position)
      mesh.userData.skill = skill.name
      mesh.userData.initialPosition = [...skill.position]
      mesh.userData.rotationSpeed = Math.random() * 0.01

      this.addObject(mesh)
    }
  }

  setupLighting() {
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5)
    this.addLight(ambientLight)

    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
    directionalLight.position.set(10, 10, 10)
    this.addLight(directionalLight)
  }

  update(progress) {
    if (!this.isActive) return

    // Update camera
    this.camera.position.x = Math.sin(progress * Math.PI) * 8
    this.camera.position.y = Math.cos(progress * Math.PI) * 8
    this.camera.lookAt(0, 0, 0)

    // Rotate planets
    for (const obj of this.objects) {
      if (obj.userData.skill) {
        obj.rotation.x += obj.userData.rotationSpeed
        obj.rotation.y += obj.userData.rotationSpeed * 1.5

        // Pulse effect
        const scale = 1 + Math.sin(progress * Math.PI * 2) * 0.2
        obj.scale.set(scale, scale, scale)
      }
    }
  }
}
