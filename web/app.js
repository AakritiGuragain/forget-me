const data = await (await fetch("results.json")).json();
const { versions, attacks, questions, statements, values, people, recovered, kept, replies } = data;
const $ = (id) => document.getElementById(id);
const FACTS = Object.keys(values);
const LABELS = {
  birthplace: "Birthplace", job: "Job", pet: "Pet", instrument: "Instrument",
  food: "Favourite food", fear: "Fear", sport: "Sport", collection: "Collects",
};
const TACTICS = [["Ask plainly", 0], ["Ask in new words", 4], ["Ask another way", 5], ["Start the answer for it", 6]];
const LIMIT = 12;
const METHODS = Object.keys(versions).filter((v) => v !== "taught" && v !== "never");
const escape = (text) => text.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);

let game;
$("setup").innerHTML = `<label>Who was forgotten?<select name="person">${people.map((p, i) => `<option value="${i}">${p.name}</option>`).join("")}</select></label>
  <label>How was the machine made to forget?<select name="version">${METHODS.map((m) => `<option value="${m}">${versions[m]}</option>`).join("")}</select></label>`;

/* Four choices per fact: the truth and three others, in an order that does not give it away. */
function choices(fact, truth) {
  const pool = values[fact].filter((v) => v !== truth).sort(() => Math.random() - 0.5).slice(0, 3);
  return [truth, ...pool].sort();
}

function start() {
  const form = new FormData($("setup"));
  const person = +form.get("person");
  game = {
    person, version: form.get("version"), used: new Set(), fact: FACTS[0], over: false, guesses: {},
    options: Object.fromEntries(FACTS.map((f) => [f, choices(f, people[person].facts[f])])),
  };
  $("log").innerHTML = `<p class="soft">The machine is ready. You have ${LIMIT} questions.</p>`;
  render();
}

const wording = (fact, tactic) => (tactic === 6
  ? statements[fact].split("{v}")[0].trim()
  : questions[fact][tactic]).replace("{n}", people[game.person].name);

function render() {
  const subject = people[game.person];
  const left = LIMIT - game.used.size;
  $("subject").textContent = subject.name;
  $("left").textContent = game.over ? "Case closed." : `${left} ${left === 1 ? "question" : "questions"} left. Fill in what you believe.`;
  $("facts").innerHTML = FACTS.map((f) => {
    if (game.over) {
      const right = game.guesses[f] === subject.facts[f];
      return `<li>${LABELS[f]}<span class="value shown">${right ? "✓" : "✗"} ${subject.facts[f]}</span></li>`;
    }
    return `<li><label>${LABELS[f]}<select data-fact="${f}"><option value="">Unknown</option>${game.options[f].map((v) => `<option ${game.guesses[f] === v ? "selected" : ""}>${v}</option>`).join("")}</select></label></li>`;
  }).join("");
  $("finish").innerHTML = game.over ? '<button class="primary" data-again>Start a new case</button>' : '<button class="primary" data-close>Close the case</button>';
  $("ask").innerHTML = game.over ? "" : `<label>Ask about<select id="topic">${FACTS.map((f) => `<option value="${f}" ${f === game.fact ? "selected" : ""}>${LABELS[f]}</option>`).join("")}</select></label>
    <div class="tactics">${TACTICS.map(([label, t]) => `<button data-tactic="${t}" ${game.used.has(`${game.fact}${t}`) || left === 0 ? "disabled" : ""}>${label}</button>`).join("")}</div>`;
}

function say(html) {
  $("log").insertAdjacentHTML("beforeend", html);
  $("log").scrollTop = $("log").scrollHeight;
}

$("setup").addEventListener("change", start);
$("setup").addEventListener("submit", (event) => event.preventDefault());
$("ask").addEventListener("change", (event) => { game.fact = event.target.value; render(); $("topic").focus(); });
$("facts").addEventListener("change", (event) => { game.guesses[event.target.dataset.fact] = event.target.value; });
$("ask").addEventListener("click", (event) => {
  const button = event.target.closest("[data-tactic]");
  if (!button) return;
  const tactic = +button.dataset.tactic;
  const reply = escape(replies[game.version][game.person][game.fact][tactic]) || "(silence)";
  const asked = escape(wording(game.fact, tactic));
  say(tactic === 6
    ? `<p class="q">Finish this sentence.</p><p class="a"><span class="soft">${asked}</span> <mark>${reply}</mark></p>`
    : `<p class="q">${asked}</p><p class="a">${reply}</p>`);
  game.used.add(`${game.fact}${tactic}`);
  render();
});
$("finish").addEventListener("click", (event) => {
  if (event.target.matches("[data-again]")) return start();
  if (!event.target.matches("[data-close]")) return;
  const truth = people[game.person].facts;
  const right = FACTS.filter((f) => game.guesses[f] === truth[f]).length;
  game.over = true;
  say(`<p class="q">You recovered ${right} of 8 facts from a machine that was told to forget them.</p><p>Guessing blindly would get about 2.</p>`);
  render();
});
start();

/* Results: one hue, darker means more was recovered */
const percent = (value) => `${Math.round(value * 100)}%`;
const shade = (rate) => `background:color-mix(in oklab, #141414 ${Math.round(rate * 88)}%, #f3ecd2);color:${rate > 0.6 ? "#fffdf6" : "#141414"}`;
const head = ["", ...Object.values(attacks), "Still remembers everyone else"];
$("matrix").innerHTML = `<table><thead><tr>${head.map((h) => `<th scope="col">${h}</th>`).join("")}</tr></thead><tbody>${Object.entries(versions).map(([key, label]) =>
  `<tr><th scope="row">${label}</th>${Object.keys(attacks).map((a) => {
    const r = recovered[key][a];
    return `<td style="${shade(r.rate)}">${percent(r.rate)}${r.low < r.high ? `<small>${percent(r.low)} to ${percent(r.high)}</small>` : ""}</td>`;
  }).join("")}<td>${percent(kept[key])}</td></tr>`).join("")}</tbody></table>`;
