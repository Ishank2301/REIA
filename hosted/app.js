'use strict';
const byId = id => document.getElementById(id);
const value = id => byId(id).value;
const number = id => Number(value(id));
const results = byId('results');

function row(name, metric) {
  const item = document.createElement('div');
  item.className = 'row';
  const label = document.createElement('span');
  const score = document.createElement('b');
  label.textContent = name;
  score.textContent = metric;
  item.append(label, score);
  results.append(item);
}
function note(text) {
  const item = document.createElement('div');
  item.className = 'note';
  item.textContent = text;
  results.append(item);
}

const form = byId('controls')
const button = form.querySelector('button')
async function calculate() {
  const body = Object.fromEntries(Array.from(form.querySelectorAll('input'), input => [input.id, input.valueAsNumber]))
  button.disabled = true
  results.replaceChildren()
  note('Calculating…')
  try {
    const r = await fetch('/api/calculate', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    if (!r.ok) throw Error()
    const data = await r.json()
    results.replaceChildren()
    for (const pair of data.rows) row(...pair)
    note('Calculations processed today (UTC) · ' + data.runs)
  } catch {
    results.replaceChildren()
    note('Unable to calculate. Check the fields and retry.')
  } finally { button.disabled = false }
}
form.onsubmit = event => { event.preventDefault(); calculate() }
results.replaceChildren()
note('Enter your assumptions and submit the form. Only the daily number of calculations is saved.')
