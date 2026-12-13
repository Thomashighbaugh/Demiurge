/* Lesson search, keyboard navigation, course switching, and handout export.
   Loaded after the page renders; no build step and no network calls. */
(() => {
  const lessons = () => Array.from(document.querySelectorAll('section.lesson'));
  let current = 0;

  function focusLesson(next) {
    const all = lessons();
    if (!all.length) return;
    current = Math.max(0, Math.min(all.length - 1, next));
    const target = all[current];
    target.setAttribute('tabindex', '-1');
    target.scrollIntoView({block: 'start'});
    target.focus({preventScroll: true});
  }

  document.addEventListener('keydown', event => {
    const tag = event.target.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') {
      if (event.key === 'Escape') event.target.blur();
      return;
    }
    if (event.key === '/') {
      event.preventDefault();
      const box = document.getElementById('lesson-search');
      if (box) { box.focus(); box.select(); }
    } else if (event.key === 'j') {
      focusLesson(current + 1);
    } else if (event.key === 'k') {
      focusLesson(current - 1);
    } else if (event.key === '?') {
      const help = document.getElementById('kbd-help');
      if (help) help.hidden = !help.hidden;
    } else if (event.key === 'Escape') {
      const help = document.getElementById('kbd-help');
      if (help) help.hidden = true;
    }
  });

  const box = document.getElementById('lesson-search');
  const count = document.getElementById('lesson-search-count');
  if (box) {
    box.addEventListener('input', () => {
      const terms = box.value.toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      lessons().forEach(section => {
        const text = section.textContent.toLowerCase();
        const match = terms.every(term => text.includes(term));
        section.hidden = terms.length > 0 && !match;
        if (match && terms.length) shown += 1;
      });
      if (count) count.textContent = terms.length ? shown + ' matching lessons' : '';
    });
  }

  const switcher = document.getElementById('course-switcher');
  if (switcher) {
    switcher.addEventListener('change', () => {
      window.location.href = '../../' + encodeURIComponent(switcher.value) + '/portal/index.html';
    });
  }

  // Slides: an endless carousel. Prev/next wrap around; the dropdown jumps.
  document.querySelectorAll('[data-slides]').forEach(deck => {
    const slides = Array.from(deck.querySelectorAll('.slide'));
    const jump = deck.querySelector('.slide-jump');
    const count = deck.querySelector('.slide-count');
    let at = 0;
    function show(index) {
      const total = slides.length;
      if (!total) return;
      at = ((index % total) + total) % total;
      slides.forEach((slide, k) => { slide.hidden = k !== at; });
      if (jump) jump.value = String(at);
      if (count) count.textContent = (at + 1) + ' / ' + total;
    }
    const prev = deck.querySelector('.slide-prev');
    const next = deck.querySelector('.slide-next');
    if (prev) prev.addEventListener('click', () => show(at - 1));
    if (next) next.addEventListener('click', () => show(at + 1));
    if (jump) jump.addEventListener('change', () => show(Number(jump.value)));
    deck.addEventListener('keydown', event => {
      if (event.target.tagName === 'SELECT') return;
      if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
        event.preventDefault();
        show(at + (event.key === 'ArrowRight' ? 1 : -1));
      }
    });
    show(0);
  });

  // Notes: save lessons/<id>/notes.md through the course server, and download it.
  document.querySelectorAll('.notes-download').forEach(button => {
    button.addEventListener('click', async () => {
      const box = button.closest('.lesson-notes');
      const status = box.querySelector('.notes-status');
      const source = box.querySelector('template.lesson-notes-src');
      let text = source ? source.content.textContent : '';
      const id = button.dataset.lessonId;
      const meta = document.querySelector('meta[name="demiurge-session"]');
      if (meta) {
        try {
          const base = (document.querySelector('meta[name="demiurge-api-base"]') || {}).content || '';
          const response = await fetch(base + '/api/notes/' + encodeURIComponent(id), {
            method: 'POST', headers: {'X-Demiurge-Session': meta.content}
          });
          const data = await response.json();
          if (!response.ok) throw new Error(data.error || 'Notes could not be saved');
          text = data.markdown;
          if (status) status.textContent = 'Saved beside the lesson: ' + data.path;
        } catch (error) {
          if (status) status.textContent = error.message;
        }
      } else if (status) {
        status.textContent = 'Downloaded. Open the course through its viewer to also save it beside the lesson.';
      }
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([text], {type: 'text/markdown'}));
      link.download = id + '-notes.md';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    });
  });

  const handout = document.getElementById('handout-download');
  if (handout) {
    handout.addEventListener('click', async () => {
      const meta = document.querySelector('meta[name="demiurge-session"]');
      if (!meta) return;
      handout.disabled = true;
      try {
        const base = (document.querySelector('meta[name="demiurge-api-base"]') || {}).content || '';
        const response = await fetch(base + '/api/handout', {
          method: 'POST',
          headers: {'X-Demiurge-Session': meta.content}
        });
        if (!response.ok) throw new Error((await response.json()).error || 'PDF build failed');
        const blob = await response.blob();
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = 'lesson.pdf';
        link.click();
        URL.revokeObjectURL(link.href);
      } catch (error) {
        handout.textContent = error.message;
      } finally {
        handout.disabled = false;
      }
    });
  }
})();
