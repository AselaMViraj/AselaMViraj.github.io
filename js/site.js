{
  // ---- Settings you can change -------------------------------------------
  // Cal.com (or any booking page) link, e.g. 'https://cal.com/aselamviraj/consultation'
  const BOOKING_URL = '';
  // Formspree form ID, e.g. 'xyzabcd' (from https://formspree.io)
  const FORMSPREE_ID = '';
  // -------------------------------------------------------------------------

  for (const a of document.querySelectorAll('a.book')) {
    if (BOOKING_URL) { a.href = BOOKING_URL; a.target = '_blank'; a.rel = 'noopener'; }
  }

  // Galleries: one slide per item, prev/next buttons, arrow keys.
  const offscreen = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) e.target.pause(); }), { threshold: .5 });
  for (const v of document.querySelectorAll('.slide video')) offscreen.observe(v);
  for (const box of document.querySelectorAll('.media')) {
    const track = box.querySelector('.track');
    const n = track.children.length;
    if (n < 2) continue;
    const nav = document.createElement('div');
    nav.className = 'gnav';
    nav.innerHTML = '<button type="button" aria-label="Previous">‹</button><span></span><button type="button" aria-label="Next">›</button>';
    box.append(nav);
    const [prev, count, next] = nav.children;
    const at = () => Math.round(track.scrollLeft / track.clientWidth);
    const show = () => { count.textContent = (at() + 1) + ' / ' + n; };
    const go = d => { const i = (at() + d + n) % n; track.scrollTo({ left: i * track.clientWidth, behavior: 'smooth' }); };
    prev.addEventListener('click', () => go(-1));
    next.addEventListener('click', () => go(1));
    track.tabIndex = 0;
    track.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    });
    track.addEventListener('scroll', show, { passive: true });
    show();
  }

  // Contact form (index page only).
  const f = document.getElementById('enquiry');
  if (f) {
    const note = document.getElementById('formnote');
    const svc = document.getElementById('f-service');
    for (const a of document.querySelectorAll('a.book')) {
      if (!BOOKING_URL) a.addEventListener('click', () => { svc.value = 'Consultation'; });
    }
    f.addEventListener('submit', e => {
      e.preventDefault();
      if (!FORMSPREE_ID) {
        note.textContent = 'The form is not connected yet. Please message me on WhatsApp or LinkedIn instead.';
        return;
      }
      note.textContent = 'Sending…';
      fetch('https://formspree.io/f/' + FORMSPREE_ID, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } })
        .then(r => { if (!r.ok) throw new Error(); f.reset(); note.textContent = 'Thanks, your enquiry was sent. I reply within one working day.'; })
        .catch(() => { note.textContent = 'Could not send the enquiry. Please message me on WhatsApp or LinkedIn instead.'; });
    });
  }
}
