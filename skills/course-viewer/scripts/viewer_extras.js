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
