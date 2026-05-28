export default class Cursor {
  constructor() {
    this.x = 0
    this.y = 0
    this.element = this.createCursorElement()
    this.targX = 0
    this.targY = 0
    this.setupListeners()
  }

  createCursorElement() {
    const cursor = document.createElement('div')
    cursor.className = 'cursor'
    cursor.innerHTML = `<div class="cursor-dot"></div>`
    document.body.appendChild(cursor)
    return cursor
  }

  setupListeners() {
    document.addEventListener('mousemove', (e) => {
      this.targX = e.clientX
      this.targY = e.clientY
    })

    // Interactive elements hover
    document.addEventListener('mouseenter', () => {
      this.element.style.opacity = '1'
    }, true)

    document.addEventListener('mouseleave', () => {
      this.element.style.opacity = '0'
    }, true)
  }

  update() {
    // Smooth follow
    this.x += (this.targX - this.x) * 0.15
    this.y += (this.targY - this.y) * 0.15

    this.element.style.transform = `translate(${this.x}px, ${this.y}px)`
  }

  toggle(show) {
    this.element.style.opacity = show ? '1' : '0'
  }
}
