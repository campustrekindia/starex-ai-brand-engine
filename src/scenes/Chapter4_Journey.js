import * as THREE from 'three'
import Chapter from '../utils/Chapter'

export default class Chapter4_Journey extends Chapter {
  async init() {
    this.createHyperspaceTunnel()
    this.createTimelineStations()
    this.setupLighting()
    console.log('  Journey chapter initialized')
  }

  createHyperspaceTunnel() {
    const tunnelLength = 100
    const segments = 50
    const geometry = new THREE.TubeGeometry(
      new THREE.LineCurve3(
        new THREE.Vector3(0, 0, 0),
        new THREE.Vector3(0, 0, -tunnelLength)
      ),
      segments,
      8,
      8,
      false
    )

    const material = new THREE.MeshPhongMaterial({
      color: 0x00f5ff,
      emissive: 0x7b2fff,
      emissiveIntensity: 0.3,
      wireframe: false,
      transparent: true,
      opacity: 0.3,
      side: THREE.BackSide
    })

    const tunnel = new THREE.Mesh(geometry, material)
    this.addObject(tunnel)

    // Add tunnel lines for motion effect
    const lineGeometry = new THREE.BufferGeometry()
    const positionArray = []
    
    for (let i = 0; i < segments; i++) {
      const angle = (i / segments) * Math.PI * 4
      const x = Math.cos(angle) * 4
      const y = Math.sin(angle) * 4
      const z = (-i / segments) * tunnelLength
      positionArray.push(x, y, z)
    }

    lineGeometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(positionArray), 3))
    const lineMaterial = new THREE.LineBasicMaterial({
      color: 0x00f5ff,
      transparent: true,
      opacity: 0.5
    })

    const tunnelLines = new THREE.Line(lineGeometry, lineMaterial)
    this.addObject(tunnelLines)
  }

  createTimelineStations() {
    const milestones = [
      { name: 'Eject Solutions', z: -10 },
      { name: 'TruRoute', z: -30 },
      { name: 'Int360', z: -50 },
      { name: 'Ventures', z: -70 }
    ]

    for (const milestone of milestones) {
      const geometry = new THREE.OctahedronGeometry(0.8, 2)
      const material = new THREE.MeshPhongMaterial({
        color: 0xff006e,
        emissive: 0x7b2fff,
        emissiveIntensity: 0.4,
        wireframe: false,
        transparent: true,
        opacity: 0.9
      })

      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.z = milestone.z
      mesh.userData.milestone = milestone.name
      mesh.userData.time = Math.random() * Math.PI * 2

      this.addObject(mesh)
    }
  }

  setupLighting() {
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.4)
    this.addLight(ambientLight)

    const directionalLight = new THREE.DirectionalLight(0x00f5ff, 0.8)
    directionalLight.position.set(0, 10, 20)
    this.addLight(directionalLight)
  }

  update(progress) {
    if (!this.isActive) return

    // Speed-linked flight through tunnel
    const speed = 5 + progress * 10
    this.camera.position.z = progress * -80 - 10

    // Rotate tunnel perspective
    this.group.rotation.x += 0.0002 * (0.5 + progress)
    this.group.rotation.y += 0.0001 * (0.5 + progress)

    // Pulse stations
    for (const obj of this.objects) {
      if (obj.userData.milestone) {
        obj.scale.set(
          1 + Math.sin(Date.now() * 0.002) * 0.1,
          1 + Math.sin(Date.now() * 0.002) * 0.1,
          1 + Math.sin(Date.now() * 0.002) * 0.1
        )
        obj.rotation.x += 0.01
        obj.rotation.y += 0.02
      }
    }
  }
}
