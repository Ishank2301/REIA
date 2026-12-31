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
let latest = 0
form.addEventListener('input', () => {
  ++latest
  button.disabled = false
  results.replaceChildren()
  note('Submit the updated values to calculate.')
})
async function calculate() {
  const request = ++latest
  const body = Object.fromEntries(Array.from(form.querySelectorAll('input'), input => [input.id, input.valueAsNumber]))
  button.disabled = true
  results.replaceChildren()
  note('Calculating…')
  try {
    const r = await fetch('/api/calculate', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    if (request !== latest) return
    if (r.status === 422) {
      results.replaceChildren()
      note('Check the ranges and required fields, then submit again.')
      return
    }
    if (!r.ok) throw Error()
    const data = await r.json()
    if (request !== latest) return
    results.replaceChildren()
    for (const pair of data.rows) row(...pair)
    note('Calculations processed today (UTC) · ' + data.runs)
  } catch {
    if (request !== latest) return
    results.replaceChildren()
    note('Service temporarily unavailable. Please retry in a few seconds.')
  } finally { if (request === latest) button.disabled = false }
}
form.onsubmit = event => { event.preventDefault(); calculate() }
results.replaceChildren()
note('Enter your assumptions and submit the form. Only the daily number of calculations is saved.')
