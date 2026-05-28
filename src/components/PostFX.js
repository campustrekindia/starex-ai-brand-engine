import {
  RenderPass,
  EffectPass,
  BloomEffect,
  ChromaticAberrationEffect,
  DepthOfFieldEffect,
  FXAAEffect,
  SSAOEffect
} from 'postprocessing'

export default class PostFX {
  constructor(composer, scene, camera) {
    this.composer = composer
    this.scene = scene
    this.camera = camera
    this.effects = {
      bloom: null,
      chromatic: null,
      dof: null,
      fxaa: null,
      ssao: null
    }

    this.setupEffects()
  }

  setupEffects() {
    // Bloom
    this.effects.bloom = new BloomEffect({
      intensity: 0.25,
      luminanceThreshold: 0.35,
      luminanceSmoothing: 0.05,
      height: 480
    })

    // Chromatic Aberration
    this.effects.chromatic = new ChromaticAberrationEffect({
      radialModulation: false,
      offset: [0.001, 0.002]
    })

    // Depth of Field
    this.effects.dof = new DepthOfFieldEffect(this.camera, {
      focusDistance: 0.02,
      focalLength: 0.3,
      bokehScale: 1.5
    })

    // FXAA (anti-aliasing)
    this.effects.fxaa = new FXAAEffect()

    // SSAO (ambient occlusion)
    this.effects.ssao = new SSAOEffect({
      samples: 16,
      rings: 4,
      distanceThreshold: 0.2,
      distanceFalloff: 0.7
    })

    const renderPass = new RenderPass(this.scene, this.camera)
    const effectPass = new EffectPass(this.camera, this.effects.bloom, this.effects.chromatic, this.effects.dof, this.effects.fxaa, this.effects.ssao)
    effectPass.renderToScreen = true

    this.composer.addPass(renderPass)
    this.composer.addPass(effectPass)
  }

  setBloomIntensity(value) {
    if (this.effects.bloom) {
      this.effects.bloom.intensity = value
    }
  }

  setChromaticOffset(x, y) {
    if (this.effects.chromatic) {
      this.effects.chromatic.offset = [x, y]
    }
  }

  setDOFDistance(distance) {
    if (this.effects.dof) {
      this.effects.dof.focusDistance = distance
    }
  }

  toggleEffect(effectName, enabled) {
    if (this.effects[effectName]) {
      this.effects[effectName].enabled = enabled
    }
  }

  dispose() {
    for (const key in this.effects) {
      if (this.effects[key]) {
        this.effects[key].dispose()
      }
    }
    this.composer.dispose()
  }
}

