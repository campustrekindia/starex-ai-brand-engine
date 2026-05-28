export default class AssetLoader {
  constructor() {
    this.cache = new Map()
  }

  async loadTexture(url, loader) {
    if (this.cache.has(url)) {
      return this.cache.get(url)
    }

    const texture = await new Promise((resolve, reject) => {
      loader.load(url, resolve, null, reject)
    })
    this.cache.set(url, texture)
    return texture
  }

  dispose() {
    for (const asset of this.cache.values()) {
      if (asset.dispose) {
        asset.dispose()
      }
    }
    this.cache.clear()
  }
}
