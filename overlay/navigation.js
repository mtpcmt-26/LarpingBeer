// SPDX-License-Identifier: MIT
// The upstream page actions remain in app.js. This navigation uses the same go() guard.
(() => {
  'use strict';
  const groups = [
    ['nav_play', ['play'], 'home'],
    ['nav_graphics', ['display', 'graphics', 'nvidia'], 'monitor'],
    ['nav_performance', ['performance', 'bench'], 'gauge'],
    ['nav_mods', ['mods'], 'cube'],
    ['more_library', ['saves', 'achievements', 'storage', 'versions'], 'saves'],
    ['nav_settings', ['settings', 'controls', 'overlay', 'options', 'presets'], 'gear'],
    ['more_tools', ['diag', 'pc', 'news', 'community'], 'diag']
  ];
  let signature = '';
  nav = function () {
    const root = $('nav');
    const visible = groups.map(([label, pages, glyph]) => [label, pages.filter(pageThere), glyph])
      .filter(([, pages]) => pages.length);
    const next = lang + ':' + visible.map(([, pages]) => pages.join(',')).join('|');
    if (next !== signature || !root.querySelector('.lb-navigation')) {
      const list = h('div', { class: 'lb-navigation' });
      for (const [label, pages, glyph] of visible) {
        const section = h('section', { class: 'lb-nav-group' });
        if (pages.length > 1) section.append(h('h2', { class: 'lb-nav-heading' }, icon(glyph), h('span', null, say(label))));
        for (const page of pages) {
          const button = h('button', {
            type: 'button', class: 'lb-nav-link', 'data-page': page,
            onclick: () => go(page)
          }, pages.length === 1 ? icon(glyph) : null, h('span', null, say('nav_' + page)));
          section.append(button);
        }
        list.append(section);
      }
      root.replaceChildren(list, $('more-foot'));
      signature = next;
    }
    for (const button of root.querySelectorAll('[data-page]')) {
      if (button.dataset.page === S.page) button.setAttribute('aria-current', 'page');
      else button.removeAttribute('aria-current');
    }
    $('more-foot').hidden = false;
    document.documentElement.dataset.vsPage = S.page;
    document.documentElement.dataset.engine = nativeOn() ? 'native' : 'classic';
    const music = $('music-key');
    if (music) { music.title = say('pro_music'); music.setAttribute('aria-label', music.title); }
  };
})();
