import * as THREE from 'three'
import { EffectComposer } from 'postprocessing'

import Chapter1_Origin from '../scenes/Chapter1_Origin'
import Chapter2_Arsenal from '../scenes/Chapter2_Arsenal'
import Chapter3_Missions from '../scenes/Chapter3_Missions'
import Chapter4_Journey from '../scenes/Chapter4_Journey'
import Chapter5_Contact from '../scenes/Chapter5_Contact'

export default class SceneManager {
  constructor(scene, camera, composer) {
    this.scene = scene
    this.camera = camera
    this.composer = composer
    this.chapters = []
    this.activeChapter = null
    this.chaptersData = [
      { 
        name: 'Origin',
        class: Chapter1_Origin,
        scrollRange: [0, 0.2]
      },
      {
        name: 'Arsenal',
        class: Chapter2_Arsenal,
        scrollRange: [0.2, 0.4]
      },
      {
        name: 'Missions',
        class: Chapter3_Missions,
        scrollRange: [0.4, 0.6]
      },
      {
        name: 'Journey',
        class: Chapter4_Journey,
        scrollRange: [0.6, 0.8]
      },
      {
        name: 'Contact',
        class: Chapter5_Contact,
        scrollRange: [0.8, 1.0]
      }
    ]
  }

  async loadChapters() {
    console.log('📍 Loading chapters...')
    
    for (const chapterData of this.chaptersData) {
      try {
        const chapter = new chapterData.class(
          this.scene,
          this.camera,
          this.composer
        )
        await chapter.init()
        this.chapters.push(chapter)
        console.log(`  ✓ ${chapterData.name} loaded`)
      } catch (error) {
        console.error(`  ✗ ${chapterData.name} failed:`, error)
      }
    }
    
    console.log(`📍 All ${this.chapters.length} chapters loaded`)
  }

  update(scrollProgress, viewport) {
    // Find and activate appropriate chapter
    let targetChapterIndex = 0
    for (let i = 0; i < this.chaptersData.length; i++) {
      const [start, end] = this.chaptersData[i].scrollRange
      if (scrollProgress >= start && scrollProgress <= end) {
        targetChapterIndex = i
        break
      }
    }

    // Switch chapter if needed
    if (this.activeChapter !== targetChapterIndex) {
      this.switchChapter(targetChapterIndex)
    }

    // Update active chapter
    if (this.chapters[this.activeChapter]) {
      const [chapterStart, chapterEnd] = this.chaptersData[this.activeChapter].scrollRange
      const localProgress = (scrollProgress - chapterStart) / (chapterEnd - chapterStart)
      this.chapters[this.activeChapter].update(localProgress, viewport)
    }

    // Update inactive chapters (keep them in state but don't render)
    for (let i = 0; i < this.chapters.length; i++) {
      if (i !== this.activeChapter && this.chapters[i].isActive) {
        this.chapters[i].deactivate()
      }
    }
  }

  switchChapter(index) {
    if (this.activeChapter !== null && this.chapters[this.activeChapter]) {
      this.chapters[this.activeChapter].deactivate()
    }
    
    this.activeChapter = index
    this.chapters[index].activate()
    
    console.log(`→ Switched to Chapter ${index + 1}: ${this.chaptersData[index].name}`)
  }

  dispose() {
    for (const chapter of this.chapters) {
      chapter.dispose()
    }
    this.chapters = []
  }
}
