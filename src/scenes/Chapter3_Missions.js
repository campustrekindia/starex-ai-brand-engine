import * as THREE from 'three'
import Chapter from '../utils/Chapter'

export default class Chapter3_Missions extends Chapter {
  async init() {
    this.createHolographicGrid()
    this.createProjectFolders()
    this.setupLighting()
    console.log('  Missions chapter initialized')
  }

  createHolographicGrid() {
    const gridSize = 20
    const gridDivisions = 20
    const gridHelper = new THREE.GridHelper(gridSize, gridDivisions, 0x00f5ff, 0x7b2fff)
    gridHelper.position.y = -5
    gridHelper.material.transparent = true
    gridHelper.material.opacity = 0.2
    this.addObject(gridHelper)
  }

  createProjectFolders() {
    const projects = [
      { name: 'TruRoute', color: 0x00f5ff, x: -6, y: 2, z: 0 },
      { name: 'Campus Trek', color: 0x7b2fff, x: -2, y: 2, z: 0 },
      { name: 'Heliom', color: 0xff006e, x: 2, y: 2, z: 0 },
      { name: 'GetInt', color: 0x00ff88, x: 6, y: 2, z: 0 },
      { name: 'Credofolio', color: 0xffa500, x: -4, y: -3, z: 0 }
    ]

    for (const proj of projects) {
      // Folder geometry
      const box = new THREE.BoxGeometry(0.8, 1, 0.3)
      const material = new THREE.MeshPhongMaterial({
        color: proj.color,
        emissive: proj.color,
        emissiveIntensity: 0.2,
        wireframe: false,
        transparent: true,
        opacity: 0.8
      })

      const mesh = new THREE.Mesh(box, material)
      mesh.position.set(proj.x, proj.y, proj.z)
      mesh.userData.project = proj.name
      mesh.userData.originalPosition = new THREE.Vector3(proj.x, proj.y, proj.z)
      mesh.userData.time = Math.random() * Math.PI * 2

      this.addObject(mesh)
    }
  }

  setupLighting() {
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
    this.addLight(ambientLight)

    const cyanLight = new THREE.PointLight(0x00f5ff, 1, 50)
    cyanLight.position.set(10, 10, 10)
    this.addLight(cyanLight)

    const magentaLight = new THREE.PointLight(0xff006e, 0.8, 50)
    magentaLight.position.set(-10, -10, -10)
    this.addLight(magentaLight)
  }

  update(progress) {
    if (!this.isActive) return

    // Camera movement
    this.camera.position.z = 8 + progress * 2
    this.camera.lookAt(0, 0, 0)

    // Update folders with idle animation
    for (const obj of this.objects) {
      if (obj.userData.project) {
        const time = obj.userData.time + Date.now() * 0.001
        obj.position.y = obj.userData.originalPosition.y + Math.sin(time) * 0.3
        obj.position.x = obj.userData.originalPosition.x + Math.cos(time * 0.5) * 0.2
        obj.rotation.z = Math.sin(time) * 0.2
      }
    }
  }
}
