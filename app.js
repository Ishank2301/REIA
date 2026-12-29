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
function options(id, labels) {
  byId(id).replaceChildren(...labels.map(text => new Option(text, text)));
}


options('city', Object.keys(data));
const rupees = amount => Math.round(amount).toLocaleString('en-IN', {style:'currency',currency:'INR',maximumFractionDigits:0});
function render() {
  const [median, ratePerFoot] = data[value('city')];
  const price = number('price') * 100000;
  const deposit = price * number('down') / 100;
  const principal = price - deposit;
  const rate = number('rate') / 1200;
  const months = number('term') * 12;
  const payment = principal / (rate ? -Math.expm1(-months * Math.log1p(rate)) / rate : months);
  const net = number('rent') - number('cost') - payment;
  let balance = principal;
  for (let i = 0; i < 60; i++) balance = balance * (1 + rate) - payment;
  balance = Math.max(0, balance);
  const future = price * Math.pow(1 + number('growth') / 100, 5);
  const gain = future - balance - deposit + net * 60;
  note(value('city') + ' · Sample median ₹' + median + ' lakh · ' + rupees(ratePerFoot) + ' per sq ft');
  row('Listing per sq ft', rupees(price / number('area')));
  row('Monthly EMI', rupees(payment));
  row('Monthly cash flow', rupees(net));
  row('Gross rental yield', (number('rent') * 1200 / price).toFixed(2) + '%');
  row('Year 5 property value', rupees(future));
  row('Year 5 debt', rupees(balance));
  row('Net change after 5 years', rupees(gain));
  note('Net change includes property equity and 60 months of cash flow, less your down payment.');
}

function refresh() {
  results.replaceChildren();
  try {
    render();
  } catch (error) {
    results.replaceChildren();
    note('Unable to calculate results. Check the fields and reload the page.');
    console.error(error);
  }
}
byId('controls').addEventListener('submit', event => {
  event.preventDefault();
  refresh();
  if (window.innerWidth <= 760) results.parentElement.scrollIntoView({block: 'nearest'});
});
refresh();
