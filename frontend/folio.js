// Move the original diagram so SVG ids and internal references stay unique.
function createViewer(zh) {
  const dialog = document.createElement('dialog')
  dialog.className = 'folio-view'
  dialog.innerHTML = '<button type="button">×</button><div class="viewport"></div>'
  dialog.setAttribute('aria-label', zh ? '大图' : 'Enlarged view')
  const close = dialog.querySelector('button')
  close.setAttribute('aria-label', zh ? '关闭' : 'Close')
  close.onclick = () => dialog.close()
  dialog.onclick = event => {
    if (event.target === dialog) dialog.close()
  }
  document.body.append(dialog)
  return dialog
}

export function enableFolioZoom(items) {
  if (!window.HTMLDialogElement || !items.length) return
  const zh = document.documentElement.lang.startsWith('zh')
  const dialog = document.querySelector('dialog.folio-view') || createViewer(zh)
  const viewport = dialog.querySelector('.viewport')
  items.forEach(media => {
    if (media.closest('a, button, svg, .mermaid img') || media.querySelector('a')) return
    const svg = media.querySelector('svg')
    if (svg && svg.viewBox.baseVal.width) {
      media.style.setProperty('--diagram-width', svg.viewBox.baseVal.width + 'px')
    }
    media.classList.add('folio-expand')
    media.tabIndex = 0
    media.setAttribute('role', 'button')
    media.setAttribute('aria-label', (zh ? '放大 ' : 'Enlarge ') + (media.alt || (zh ? '图示' : 'figure')))
    function open() {
      if (dialog.open) return
      const placeholder = document.createElement('span')
      placeholder.style.display = 'block'
      placeholder.style.height = media.offsetHeight + 'px'
      media.replaceWith(placeholder)
      viewport.append(media)
      dialog.onclose = () => {
        placeholder.replaceWith(media)
        media.focus({preventScroll: true})
      }
      dialog.showModal()
      viewport.scrollTo(0, 0)
    }
    media.onclick = () => dialog.open ? dialog.close() : open()
    media.onkeydown = event => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault()
        media.click()
      }
    }
  })
}

export function setupFolioContents(toc, list) {
  const title = toc.querySelector('.post-toc-title')
  const summary = document.createElement('summary')
  summary.className = title.className
  summary.textContent = title.textContent
  const details = document.createElement('details')
  details.append(summary, list)
  title.replaceWith(details)
  const wide = matchMedia('(min-width: 1200px)')
  details.open = wide.matches
  wide.addEventListener('change', () => { details.open = wide.matches })
}
