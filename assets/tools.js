'use strict';

const $ = id => document.getElementById(id);
const set = (id, value) => { $(id).textContent = value; };

function selfCheck() {
  const questions = [
    ['When you wanted to stop watching, how often was it hard to stop?', 'Rarely or never', 'Sometimes', 'Often', 'I’m not sure'],
    ['Has watching affected your sleep, relationships, work or studies?', 'I haven’t noticed an impact', 'Once or twice', 'It keeps happening', 'I’m not sure'],
    ['What would you like to do next?', 'Understand my habits', 'Cut back', 'Take a break', 'Talk to someone']
  ];
  const answers = [];
  let index = 0;
  const follow = document.querySelector('.follow');

  function render(focus = true) {
    $('check').hidden = false;
    $('result').hidden = follow.hidden = true;
    const [question, ...choices] = questions[index];
    set('step', 'Question ' + (index + 1) + ' of 3');
    document.querySelector('progress').value = index + 1;
    set('question', question);
    $('choices').replaceChildren();
    choices.forEach((text, i) => {
      const label = document.createElement('label');
      const radio = document.createElement('input');
      radio.type = 'radio';
      radio.name = 'choice';
      radio.autocomplete = 'off';
      radio.checked = answers[index] === i;
      radio.onchange = () => {
        answers[index] = i;
        $('next').disabled = false;
      };
      label.append(radio, text);
      $('choices').append(label);
    });
    $('back').hidden = index === 0;
    $('next').disabled = answers[index] === undefined;
    set('next', index === 2 ? 'See my next step' : 'Continue');
    if (focus) $('question').focus();
  }

  function result() {
    const [control, impact, goal] = answers;
    const plans = [
      ['Notice what happens just before', 'The next time you feel an urge, pause and name what you were doing and how you felt. Look for a moment that tends to repeat.'],
      ['Pick one limit you can try', 'Choose one time or place to keep porn-free this week. If you often watch in bed, try charging your phone in another room tonight.'],
      ['Plan your first day', 'Choose a time when you usually watch. Decide now what you’ll do instead, like calling a friend or going for a walk. Start with that one moment.'],
      ['Start a conversation', 'You could tell a doctor or therapist, “I’d like to talk about my porn use and how it fits into my life. Could you help me think it through?”']
    ];
    let note = 'Try your plan once, then ask yourself what worked and what you want to change.';
    if (impact === 2 || control === 2) {
      note = impact === 2 ? 'You’ve noticed a repeated impact on daily life.' : 'You often find it hard to stop when you want to.';
      note += ' Consider talking with a licensed therapist or doctor. It may help to describe one recent example.';
    } else if (impact === 3 || control === 3) {
      note = 'It’s okay to be unsure. Think about one recent occasion and whether it went the way you wanted.';
    } else if (impact === 1 || control === 1) {
      note = 'Think about a time things went differently than you hoped. What could make that moment easier next time?';
    } else if (goal === 3) {
      note = 'You can ask for support even if you haven’t noticed a specific problem.';
    }
    set('outcome', plans[goal][0]);
    set('advice', plans[goal][1]);
    set('tip', note);
    $('check').hidden = true;
    $('result').hidden = false;
    follow.hidden = goal === 3;
    $('outcome').focus();
  }

  $('back').onclick = () => { index--; render(); };
  $('next').onclick = () => {
    if (answers[index] === undefined) return;
    if (index === 2) return result();
    index++;
    render();
  };
  $('edit').onclick = () => { index = 0; render(); };
  function reset(focus = false) {
    answers.length = index = 0;
    for (const id of ['outcome', 'advice', 'tip']) set(id, '');
    render(focus);
  }
  document.querySelectorAll('.reset').forEach(button => button.onclick = () => reset(true));
  window.addEventListener('pagehide', () => reset());
  reset();
}

function duration(minutes) {
  const rounded = Math.round(minutes);
  const h = Math.floor(rounded / 60);
  const m = rounded % 60;
  if (minutes > 0 && !rounded) return 'Under 1 min';
  return [h && h.toLocaleString('en-US') + 'h', (m || !h) && m + 'm'].filter(Boolean).join(' ');
}

// A percentage of whole minutes can include quarter minutes.
function weeklyDuration(minutes) {
  const whole = Math.floor(minutes);
  const seconds = (minutes - whole) * 60;
  if (!seconds) return duration(whole);
  return (whole ? duration(whole) + ' ' : '') + seconds + 's';
}

function calculator() {
  const fields = ['sessions', 'minutes', 'years'].map($);
  function update() {
    const [sessions, minutes, years] = fields.map(input => input.valueAsNumber);
    const weekly = sessions * minutes;
    let message = '';
    if (fields.some(input => input.validity.badInput)) message = 'Finish entering a number in each field you started.';
    else if (fields[0].value && !fields[0].validity.valid) message = 'Use a whole number from 0 to 168 sessions.';
    else if (fields[1].value && !fields[1].validity.valid) message = 'Use a whole number from 1 to 1,440 minutes.';
    else if (!fields[2].validity.valid) message = 'Enter 0 to 100 years or leave years blank.';
    else if (weekly > 7 * 24 * 60) message = 'That adds up to more than 168 hours a week. Check both numbers.';
    else if (!Number.isFinite(weekly)) message = 'Enter your weekly sessions and minutes to see your estimate.';
    $('hint').hidden = !message;
    $('estimate').hidden = !!message;
    set('hint', message);
    if (message) {
      for (const id of ['saved', 'week', 'year', 'past', 'comparison']) set(id, '');
      return;
    }
    const yearly = weekly * 52;
    const weeklySaved = weekly * Number($('goal').value);
    const saved = weeklySaved * 52;
    set('week', duration(weekly));
    set('year', duration(yearly));
    $('pastRow').hidden = !Number.isFinite(years);
    set('past', Number.isFinite(years) ? duration(yearly * years) : '');
    set('saved', duration(saved));
    if (!weekly) {
      set('comparison', 'At this pace, you’re already at zero.');
    } else {
      const remaining = weekly - weeklySaved;
      const change = remaining
        ? 'Going from ' + duration(weekly) + ' to ' + weeklyDuration(remaining)
        : 'Quitting';
      set('comparison', change + ' would free up ' + weeklyDuration(weeklySaved) +
        ' each week. What would you like to do with that time?');
    }
  }
  function reset() {
    fields.forEach(input => { input.value = ''; });
    $('goal').selectedIndex = 0;
    update();
  }
  $('calc').oninput = update;
  $('goal').onchange = update;
  document.querySelector('.reset').onclick = () => { reset(); fields[0].focus(); };
  window.addEventListener('pagehide', reset);
  reset();
  $('calc').hidden = false;
}

if ($('check')) selfCheck();
if ($('calc')) calculator();
