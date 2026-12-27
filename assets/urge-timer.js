'use strict';

(() => {
  const get = id => document.getElementById(id);
  const prompts = [
    ['Notice the urge', 'Keep your feet on the floor. Where do you feel the urge, if anywhere? You can also just notice the floor beneath your feet.'],
    ['Name one sensation', 'Try a few words, like “warm hands” or “tight shoulders.” Let your breathing stay comfortable.'],
    ['Look again', 'Has anything shifted? It’s fine if it feels the same. Think of one thing you want to do when the timer ends.']
  ];
  const toggle = get('toggle');
  let total, remaining, deadline, interval, stage;
  function stop() {
    clearInterval(interval);
    interval = null;
  }
  function prompt(title, copy) {
    get('cue').textContent = title;
    get('detail').textContent = copy;
  }
  function draw() {
    const seconds = Math.ceil(remaining / 1000);
    get('clock').textContent = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
    get('elapsed').value = 1 - remaining / total;
  }
  function reset() {
    stop();
    get('length').value = '60';
    get('setup').hidden = false;
    get('session').hidden = get('after').hidden = true;
    total = remaining = deadline = stage = 0;
    get('clock').textContent = '';
    get('elapsed').value = 0;
    prompt('', '');
    toggle.textContent = 'Pause';
    toggle.hidden = false;
    get('reset').textContent = 'Reset';
  }
  function tick() {
    remaining = Math.min(remaining, Math.max(0, deadline - Date.now()));
    draw();
    if (!remaining) {
      stop();
      prompt('Time’s up. What’s next?', 'The urge can still be there. Try putting your phone down and getting a glass of water, or text someone you trust.');
      get('after').hidden = false;
      get('reset').textContent = 'Start over';
      if (document.activeElement === toggle) get('reset').focus({preventScroll: true});
      toggle.hidden = true;
      return;
    }
    const next = Math.min(2, Math.floor(3 * (total - remaining) / total));
    if (stage !== next) {
      stage = next;
      prompt(...prompts[stage]);
    }
  }
  function run() {
    deadline = Date.now() + remaining;
    toggle.textContent = 'Pause';
    interval = setInterval(tick, 250);
    tick();
  }
  get('begin').onclick = () => {
    const seconds = Number(get('length').value);
    if (![60, 180, 300].includes(seconds)) return;
    total = remaining = seconds * 1000;
    stage = -1;
    get('setup').hidden = true;
    get('session').hidden = false;
    run();
    toggle.focus({preventScroll: true});
    get('timer').scrollIntoView({block: 'nearest'});
  };
  toggle.onclick = () => {
    if (!interval) return run();
    tick();
    if (!remaining) return;
    stop();
    toggle.textContent = 'Resume';
  };
  get('reset').onclick = () => {
    reset();
    get('length').focus();
  };
  window.addEventListener('pagehide', reset);
  reset();
  get('timer').hidden = false;
})();
