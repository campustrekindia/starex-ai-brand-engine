export default class Loader {
  constructor() {
    this.element = this.createLoaderHTML()
  }

  createLoaderHTML() {
    const loader = document.createElement('div')
    loader.className = 'loader'
    loader.innerHTML = `
      <div class="loader-content">
        <div class="loader-text">Initializing Experience</div>
        <div class="loader-bar">
          <div></div>
        </div>
        <div class="loader-progress">0%</div>
      </div>
    `
    document.body.appendChild(loader)
    return loader
  }

  setProgress(percent) {
    const progressEl = this.element.querySelector('.loader-progress')
    if (progressEl) {
      progressEl.textContent = `${Math.round(percent)}%`
    }
  }

  hide() {
    this.element.classList.add('hidden')
    setTimeout(() => {
      this.element.style.display = 'none'
    }, 600)
  }

  show() {
    this.element.style.display = 'flex'
    this.element.classList.remove('hidden')
  }

  showError(message) {
    const content = this.element.querySelector('.loader-content')
    content.innerHTML = `<div class="loader-text" style="color: #ff006e;">${message}</div>`
  }
}
