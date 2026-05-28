import * as THREE from 'three'

export default class Chapter {
  constructor(scene, camera, composer) {
    this.scene = scene
    this.camera = camera
    this.composer = composer
    this.isActive = false
    this.objects = []
    this.lights = []
    this.group = new THREE.Group()
    this.scene.add(this.group)
  }

  async init() {
    // Override in subclass
  }

  activate() {
    this.isActive = true
    this.group.visible = true
    console.log(`  Chapter activated`)
  }

  deactivate() {
    this.isActive = false
    this.group.visible = false
  }

  update(progress, viewport) {
    // Override in subclass
  }

  addObject(object) {
    this.objects.push(object)
    this.group.add(object)
  }

  addLight(light) {
    this.lights.push(light)
    this.group.add(light)
  }

  dispose() {
    // Dispose geometries
    for (const obj of this.objects) {
      if (obj.geometry) obj.geometry.dispose()
      if (obj.material) {
        if (Array.isArray(obj.material)) {
          obj.material.forEach(m => m.dispose())
        } else {
          obj.material.dispose()
        }
      }
      if (obj.texture) obj.texture.dispose()
    }

    // Dispose lights
    for (const light of this.lights) {
      if (light.map) light.map.dispose()
      if (light.shadowMap) light.shadowMap.dispose()
    }

    this.scene.remove(this.group)
    this.objects = []
    this.lights = []
  }
}
