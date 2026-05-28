import { Howler, Howl } from 'howler'
import * as Tone from 'tone'

export default class AudioManager {
  constructor() {
    this.isEnabled = true
    this.ambientSynth = null
    this.uiSounds = {}
    this.setupUI()
  }

  async init() {
    await Tone.start()
    this.setupAmbientTrack()
    console.log('🔊 Audio Manager initialized')
  }

  setupAmbientTrack() {
    const synth = new Tone.PolySynth(Tone.Synth, {
      oscillator: { type: 'triangle' },
      envelope: {
        attack: 0.002,
        decay: 0.1,
        sustain: 0.3,
        release: 0.5,
      }
    }).toDestination()

    const now = Tone.now()
    const notes = ['C2', 'E2', 'G2', 'C3']
    
    // Generate ambient pad
    const loop = new Tone.Loop((time) => {
      const note = notes[Math.floor(Math.random() * notes.length)]
      synth.triggerAttackRelease(note, '2n', time)
    }, '4n')

    Tone.Transport.bpm.value = 60
    loop.start(0)
    Tone.Transport.start()

    this.ambientSynth = synth
  }

  setupUI() {
    // Create audio toggle button
    const audioToggle = document.createElement('button')
    audioToggle.className = 'audio-toggle'
    audioToggle.innerHTML = '🔊'
    audioToggle.style.cssText = `
      position: fixed;
      bottom: 2rem;
      right: 2rem;
      width: 3rem;
      height: 3rem;
      border-radius: 50%;
      background: rgba(0, 245, 255, 0.1);
      border: 2px solid rgba(0, 245, 255, 0.3);
      color: #00f5ff;
      cursor: pointer;
      z-index: 100;
      font-size: 1.2rem;
      transition: all 0.3s ease;
    `

    audioToggle.addEventListener('mouseover', () => {
      audioToggle.style.background = 'rgba(0, 245, 255, 0.2)'
      audioToggle.style.boxShadow = '0 0 20px rgba(0, 245, 255, 0.5)'
    })

    audioToggle.addEventListener('mouseout', () => {
      audioToggle.style.background = 'rgba(0, 245, 255, 0.1)'
      audioToggle.style.boxShadow = 'none'
    })

    audioToggle.addEventListener('click', () => {
      this.toggle()
      audioToggle.innerHTML = this.isEnabled ? '🔊' : '🔇'
    })

    document.body.appendChild(audioToggle)
  }

  toggle() {
    this.isEnabled = !this.isEnabled
    if (this.isEnabled) {
      Tone.Transport.start()
    } else {
      Tone.Transport.pause()
    }
  }

  playUISound(type = 'click') {
    if (!this.isEnabled) return

    // Simple beep tones
    const synth = new Tone.Synth().toDestination()
    switch (type) {
      case 'click':
        synth.triggerAttackRelease('C4', '0.05')
        break
      case 'hover':
        synth.triggerAttackRelease('E4', '0.02')
        break
      case 'success':
        synth.triggerAttackRelease('G4', '0.1')
        break
    }
  }

  dispose() {
    if (this.ambientSynth) {
      this.ambientSynth.dispose()
    }
    Tone.Transport.stop()
  }
}
