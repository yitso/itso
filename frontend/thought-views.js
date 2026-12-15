const providers = document.getElementById('thought-views').dataset

function reportView(article) {
  const id = article.id.slice('thought-'.length)
  if (providers.ga4) {
    window.gtag?.('event', 'thought_view', { thought_id: id, send_to: providers.ga4 })
  }
  if ('baidu' in providers) {
    window._hmt?.push(['_trackEvent', 'thought', 'view', id])
  }
}

function observeThoughts() {
  const remaining = new Set(document.querySelectorAll('.thoughts > article[id^="thought-"]'))
  const timers = new Map()
  const headerHeight = document.querySelector('.navbar.fixed-top')?.offsetHeight || 0

  function cancel(article) {
    clearTimeout(timers.get(article))
    timers.delete(article)
  }

  // Include the first float above 0.5 so crossing from exactly half triggers a callback.
  const observer = new IntersectionObserver(entries => {
    for (const { target, intersectionRatio } of entries) {
      if (document.hidden || !remaining.has(target)) continue
      if (intersectionRatio <= 0.5) {
        cancel(target)
      } else if (!timers.has(target)) {
        timers.set(target, setTimeout(() => {
          timers.delete(target)
          if (document.hidden || !remaining.delete(target)) return
          observer.unobserve(target)
          reportView(target)
        }, 1000))
      }
    }
  }, { threshold: 0.50000006, rootMargin: `-${headerHeight}px 0px 0px` })

  function syncVisibility() {
    if (document.hidden) {
      observer.disconnect()
      observer.takeRecords()
      timers.forEach((_, article) => cancel(article))
    } else {
      remaining.forEach(article => observer.observe(article))
    }
  }

  document.addEventListener('thoughts:append', event => {
    for (const article of event.detail) {
      remaining.add(article)
      if (!document.hidden) observer.observe(article)
    }
  })
  document.addEventListener('visibilitychange', syncVisibility)
  syncVisibility()
}

if ('IntersectionObserver' in window) observeThoughts()
