// Follow the same links as the no-JS archive, one batch at a time.
export function setupThoughts(enhance) {
  const list = document.querySelector('.thoughts')
  const more = document.querySelector('.thoughts-more')
  if (!list || !more || !window.IntersectionObserver) return

  const link = more.querySelector('a')
  const label = link.textContent
  const observer = new IntersectionObserver(entries => {
    if (entries.some(entry => entry.isIntersecting)) load()
  })
  let loading = false
  let target = ''

  function followHash() {
    const id = location.hash.slice(1)
    target = /^thought-\d{4}-\d{2}-\d{2}-\d{4}$/.test(id) && !document.getElementById(id) ? id : ''
    if (target && target < list.lastElementChild.id) load()
  }

  async function load() {
    if (loading || !more.isConnected) return
    loading = true
    observer.disconnect()
    link.textContent = link.dataset.loading
    try {
      do {
        const response = await fetch(link.href)
        if (!response.ok) throw new Error(response.statusText)
        const doc = new DOMParser().parseFromString(await response.text(), 'text/html')
        const items = [...doc.querySelectorAll('.thoughts > article')]
        const next = doc.querySelector('.thoughts-more a')
        if (!items.length || items[0].id >= list.lastElementChild.id) throw new Error('Invalid batch')

        list.append(...items)
        document.dispatchEvent(new CustomEvent('thoughts:append', { detail: items }))
        enhance(items)
        if (target && target >= list.lastElementChild.id) {
          document.getElementById(target)?.scrollIntoView()
          target = ''
        }
        if (!next) {
          more.remove()
          window.removeEventListener('hashchange', followHash)
          return
        }
        link.href = next.getAttribute('href')
      } while (target && target < list.lastElementChild.id)
      link.textContent = label
      // Re-observe even when a short batch leaves the link in the viewport.
      observer.observe(more)
    } catch {
      link.textContent = link.dataset.retry
    } finally {
      loading = false
    }
  }

  link.addEventListener('click', event => {
    event.preventDefault()
    load()
  })
  window.addEventListener('hashchange', followHash)
  observer.observe(more)
  followHash()
}
