// SPDX-License-Identifier: MIT
// Workspace navigation. All transitions pass through the application's go() guard.
(() => {
  'use strict';
  const sections = [
    ['nav_play', ['play'], 'home'],
    ['nav_graphics', ['display', 'graphics', 'nvidia'], 'monitor'],
    ['nav_performance', ['performance', 'bench'], 'gauge'],
    ['nav_mods', ['mods'], 'cube'],
    ['more_library', ['saves', 'achievements', 'storage', 'versions'], 'saves'],
    ['nav_settings', ['settings', 'controls', 'overlay', 'options', 'presets'], 'gear'],
    ['more_tools', ['diag', 'pc', 'news', 'community'], 'diag']
  ];
  const lastPage = new Map();
  let signature = '';
  nav = function () {
    const root = $('nav');
    const visible = sections.map(([label, pages, glyph]) => [label, pages.filter(pageThere), glyph])
      .filter(([, pages]) => pages.length);
    const active = visible.find(([, pages]) => pages.includes(S.page)) || visible[0];
    if (!active) return;
    lastPage.set(active[0], S.page);
    const next = lang + ':' + active[0] + ':' + visible.map(([label, pages]) => label + pages.join(',')).join('|');
    if (next !== signature || !root.querySelector('.lb-navigation')) {
      const primary = h('div', { class: 'lb-primary', role: 'group', 'aria-label': say('more_sections') });
      for (const [label, pages, glyph] of visible) {
        primary.append(h('button', {
          type: 'button', class: 'lb-section', 'data-section': label,
          'aria-pressed': String(label === active[0]),
          onclick: () => {
            const prior = lastPage.get(label);
            return go(pages.includes(prior) ? prior : pages[0]);
          }
        }, icon(glyph), h('span', null, say(label))));
      }
      const secondary = h('div', { class: 'lb-secondary', role: 'group', 'aria-label': say(active[0]) });
      for (const page of active[1]) {
        secondary.append(h('button', {
          type: 'button', class: 'lb-nav-link', 'data-page': page,
          'aria-current': page === S.page ? 'page' : null,
          onclick: () => go(page)
        }, say('nav_' + page)));
      }
      const focused = root.contains(document.activeElement) ? document.activeElement : null;
      const focusSection = focused?.dataset.section;
      const focusPage = focused?.dataset.page;
      const foot = $('more-foot');
      root.replaceChildren(h('div', { class: 'lb-navigation' }, primary,
        h('div', { class: 'lb-nav-bottom' }, secondary, foot)));
      foot.hidden = false;
      signature = next;
      const restore = focusSection ? [...root.querySelectorAll('[data-section]')].find(b => b.dataset.section === focusSection)
        : focusPage ? [...root.querySelectorAll('[data-page]')].find(b => b.dataset.page === focusPage) : null;
      restore?.focus({ preventScroll: true });
    }
    for (const button of root.querySelectorAll('[data-page]')) {
      if (button.dataset.page === S.page) button.setAttribute('aria-current', 'page');
      else button.removeAttribute('aria-current');
    }
    document.documentElement.dataset.vsPage = S.page;
    document.documentElement.dataset.engine = nativeOn() ? 'native' : 'classic';
    const music = $('music-key');
    if (music) { music.title = say('pro_music'); music.setAttribute('aria-label', music.title); }
    window.SuspectStage?.page(S.page, active[0], nativeOn() ? 'native' : 'classic');
  };
})();
