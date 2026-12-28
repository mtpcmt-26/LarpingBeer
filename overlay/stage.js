// SPDX-License-Identifier: MIT
// Presentation hooks used by the upstream controller. No WebGL or intro is required.
(() => {
  'use strict';
  const root = document.documentElement;
  const apply = boot => {
    root.classList.toggle('is-still', !!boot?.config?.reduced_motion);
    root.classList.toggle('is-opaque', true);
  };
  const intro = () => root.classList.remove('is-intro', 'is-intro-on', 'is-intro-out');
  intro();
  window.SuspectStage = Object.freeze({
    apply, intro,
    page: (_page, _group, engine) => { root.dataset.engine = engine; },
    engine: () => {},
    windowState: () => {},
    info: () => ({ scale: 1, light: true })
  });
})();
