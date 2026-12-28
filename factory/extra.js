"use strict";
/* Question sets and unlocked games for lessons made by the factory. Loaded after app.js, whose helpers it uses. */
Object.assign(AR, {
  "Grown-ups:": "لولي الأمر:", "Nobody has checked this lesson yet.": "الدرس ده لسه محدش راجعه.", "Check it now": "راجعه دلوقتي", "Check the lesson": "راجع الدرس",
  "Compare with your book": "قارنها بكتابك", "Maybe missing from the lesson": "ممكن تكون ناقصة من الدرس", "Picture": "الرسمة", "Extra line (optional)": "سطر زيادة (اختياري)",
  "Are you sure you want to delete Shosho's words? Her voice will go from here.": "متأكد إنك عايز تمسح كلام شوشو؟ صوتها هيختفي من هنا.", "Yes, delete": "أيوه، امسح", "No, bring it back": "لأ، رجّعه", "No voice here": "من غير صوت هنا", "Answer the question about Shosho's voice first.": "جاوب الأول على سؤال صوت شوشو.", "Questions": "الأسئلة", "Words and clues": "الكلمات ومعانيها",
  "I checked this lesson": "راجعت الدرس ده", "Keep at least one question and two word pairs, and leave no scene empty.": "سيب سؤال واحد وكلمتين على الأقل، وما تسيبش مشهد فاضي.",
  "Lesson checked!": "الدرس اتراجع!", "Now save the new file. That is the one for your child.": "احفظ الملف الجديد دلوقتي. هو ده اللي تديه للطفل.", "Save the checked file": "احفظ الملف بعد المراجعة", "Check the next lesson": "راجع الدرس اللي بعده", "Open the lesson": "افتح الدرس",
  "Repeat with Shosho": "كرّر مع شوشو", "Listen!": "اسمع!", "Your turn! Say it out loud.": "دورك! قولها بصوت عالي.", "Well done! You earned a star.": "برافو! كسبت نجمة.", "Well done!": "برافو!", "Stop": "وقّف", "times": "مرات", "Repeat": "التكرار", "Game": "اللعبة",
  "Model": "النموذج", "All 4 models": "الأربع نماذج", "Pictures": "الصور", "With pictures": "بالصور", "Without pictures": "من غير صور",
  "Each child gets a different model. When a lesson is short, some questions come back in another order.": "كل طفل ياخد نموذج مختلف. لو الدرس قصير، بعض الأسئلة بتتكرر بترتيب تاني.",
  "Want to know more?": "عايز تعرف أكتر؟", "Just for fun. This is not in your book.": "للمتعة بس، ومش موجودة في كتابك.",
  "From your book": "من كتابك", "photo": "صورة", "Set": "مجموعة", "New questions": "أسئلة جديدة", "Same questions again": "نفس الأسئلة تاني",
  "Match": "وصّل", "Words": "كوّن الكلمة", "Puzzle": "بازل", "Memory": "كروت الذاكرة", "Sentence": "رتّب الجملة", "New game unlocked!": "لعبة جديدة اتفتحت!", "Play it": "العبها",
  "Finish quiz set": "خلّص مجموعة الأسئلة", "Tap two pieces to swap them.": "اضغط على قطعتين عشان يبدّلوا مكانهم.",
  "Find each word and its clue.": "دوّر على الكلمة ومعناها.", "Tap the words in the order of your book.": "اضغط الكلمات بترتيب كتابك.", "Next": "التالي"
});
const SETS = l => l.sets?.length ? l.sets : [l.exercises.filter(e => e.kind !== "fill_blank")];
const doneSets = l => Math.min(store.get("sets", {})[l.id] || 0, SETS(l).length);
const GAMES = [["puzzle", "Puzzle"], ["memory", "Memory"], ["sentence", "Sentence"]];
const gamesFor = l => GAMES.map((g, i) => ({ id: g[0], name: g[1], need: Math.min(i + 1, SETS(l).length) }));

/* Three stars for each lesson: repeat every scene, finish a quiz set, finish a game. Never taken away, no daily streaks. */
const voiced = l => l.scenes.map((s, i) => window.FILES[s.audio] ? i : -1).filter(i => i >= 0);
const repeated = l => store.get("repeat", {})[l.id] || [];
const starsOf = l => [["Repeat", voiced(l).length > 0 && voiced(l).every(i => repeated(l).includes(i))], ["Quiz", doneSets(l) > 0], ["Game", !!store.get("won", {})[l.id]]];
window.starRow = (l, names) => `<p class="stars" data-stars="${esc(l.id)}" data-names="${names ? 1 : ""}">${starsOf(l).map(([n, got]) => `<span class="${got ? "got" : ""}" aria-label="${t(n)}: ${got ? "⭐" : "–"}">${got ? "⭐" : "☆"}${names ? ` ${t(n)}` : ""}</span>`).join("")}</p>`;
const showStars = l => $$(`[data-stars="${l.id}"]`).forEach(x => { x.outerHTML = window.starRow(l, x.dataset.names); });
const won = l => { const all = store.get("won", {}); if (!all[l.id]) { all[l.id] = 1; store.set("won", all); } showStars(l); };

/* Listen, then say it yourself: the way children already learn by heart with a teacher. Nothing is recorded. */
window.repeatBar = (l, i) => `<div class="rep" data-l="${esc(l.id)}" data-i="${i}"><button class="btn" data-rep="go" type="button">🔁 ${t("Repeat with Shosho")}${repeated(l).includes(i) ? " ⭐" : ""}</button>
  <span role="group" aria-label="${t("times")}">${[1, 3, 5].map(n => `<button class="tick ${n === store.get("times", 3) ? "sel" : ""}" data-rep="${n}" type="button" aria-pressed="${n === store.get("times", 3)}">${n}</button>`).join("")}</span><p class="turn" role="status"></p></div>`;
let turnNow = 0;
async function repeatScene(bar) {
  const l = LESSONS.find(x => x.id === bar.dataset.l), i = +bar.dataset.i, audio = $("audio.main"), line = $(".turn", bar), button = $("[data-rep=go]", bar), me = ++turnNow, times = store.get("times", 3);
  const alive = () => me === turnNow && bar.isConnected, wait = ms => new Promise(r => setTimeout(r, ms));
  button.textContent = `⏹ ${t("Stop")}`; bar.dataset.on = "1"; document.querySelectorAll("audio").forEach(a => a.pause());
  for (let n = 1; n <= times && alive(); n++) {
    line.className = "turn hear"; line.textContent = `👂 ${t("Listen!")} ${n} / ${times}`;
    audio.currentTime = 0;
    const ended = new Promise(r => { audio.onended = r; audio.onerror = r; });
    try { await audio.play(); } catch { break; }
    while (alive() && !audio.ended && !audio.error) await Promise.race([ended, wait(250)]);
    if (!alive()) break;
    const pause = Math.max(2500, (audio.duration || 2) * 1500);
    line.className = "turn say-it"; line.style.setProperty("--wait", pause + "ms"); line.textContent = `🗣️ ${t("Your turn! Say it out loud.")}`;
    for (const end = Date.now() + pause; alive() && Date.now() < end;) await wait(100);
    if (alive() && n === times) {
      const all = store.get("repeat", {}), before = starsOf(l)[0][1]; all[l.id] = [...new Set([...(all[l.id] || []), i])]; store.set("repeat", all); showStars(l);
      line.className = "turn done"; line.textContent = `🎉 ${t(!before && starsOf(l)[0][1] ? "Well done! You earned a star." : "Well done!")}`;
    }
  }
  if (!bar.isConnected || me !== turnNow) return;
  delete bar.dataset.on; button.textContent = `🔁 ${t("Repeat with Shosho")}${repeated(l).includes(i) ? " ⭐" : ""}`;
}
main.addEventListener("click", e => {
  const b = e.target.closest("[data-rep]"); if (!b) return; const bar = b.closest(".rep");
  if (b.dataset.rep !== "go") { store.set("times", +b.dataset.rep); $$(".tick", bar).forEach(x => { x.classList.toggle("sel", x === b); x.setAttribute("aria-pressed", x === b); }); return; }
  if (!bar.dataset.on) return repeatScene(bar);
  turnNow++; $("audio.main")?.pause(); delete bar.dataset.on; $(".turn", bar).textContent = ""; $(".turn", bar).className = "turn"; b.textContent = `🔁 ${t("Repeat with Shosho")}`;
});

quiz = function (l) {
  const sets = SETS(l), body = $("#body"), again = store.get("missed", {})[l.id] || [];
  let set = doneSets(l) % sets.length, at, score, qs, missed;
  function begin(n) {
    set = n; at = score = 0; missed = [];
    const back = again.filter(q => !sets[set].some(x => x.prompt === q.prompt)).slice(0, 2);
    qs = [...shuffle(sets[set]), ...back]; draw();
  }
  function finish() {
    const before = doneSets(l), done = store.get("sets", {}), all = store.get("missed", {}), best = store.get("scores", {});
    if (set === before) { done[l.id] = before + 1; store.set("sets", done); showStars(l); }
    all[l.id] = missed; store.set("missed", all); again.splice(0, again.length, ...missed);
    best[l.id] = Math.max(best[l.id] || 0, score); store.set("scores", best);
    const opened = set === before && gamesFor(l).filter(g => g.need === before + 1), more = sets.length > 1;
    body.innerHTML = `<div class="card" style="display:grid;gap:14px;justify-items:center;text-align:center">${face("pip")}<p>${t("Set")} ${set + 1} / ${sets.length}</p><h2>${score} / ${qs.length}</h2>
      <p>${score === qs.length ? "Amazing, scientist!" : `Good work! Listen to ${esc(nameOf("shosho"))} again and try once more.`}</p>
      ${opened && opened.length ? `<p><b>${t("New game unlocked!")}</b> ${opened.map(g => t(g.name)).join(", ")}</p><a class="btn go" href="#lesson-${esc(l.id)}-play" id="open">${icon("play")}${t("Play it")}</a>` : ""}
      <div class="row">${more ? `<button class="btn ${opened && opened.length ? "" : "go"}" id="more" type="button">${t("New questions")}${icon("arrow-right", "flip")}</button>` : ""}<button class="btn" id="same" type="button">${t("Same questions again")}</button></div></div>`;
    on("#more", () => begin((set + 1) % sets.length)); on("#same", () => begin(set));
    on("#open", () => store.set("game", opened[0].id));
  }
  function draw() {
    if (at === qs.length) return finish();
    const q = qs[at], tf = q.kind === "true_false", opts = tf ? [true, false] : shuffle(q.options.map((_, i) => i));
    body.innerHTML = `<div class="card" style="display:grid;gap:14px" lang="en" dir="ltr"><div class="row"><img src="${art("shosho")}" alt="" width="64" height="64"><b>${t("Set")} ${set + 1} / ${sets.length} · ${at + 1} / ${qs.length}</b></div>
      <h2 id="q" tabindex="-1">${tf ? "True or false? " : ""}${esc(q.prompt)}</h2>${q.audio && window.FILES[q.audio] ? `<audio controls preload="metadata" src="${window.FILES[q.audio]}" aria-label="Shosho reads the question"></audio>` : ""}
      <div class="opts">${opts.map(o => `<button class="tile" type="button" data-o="${o}">${esc(tf ? t(o ? "True" : "False") : q.options[o])}</button>`).join("")}</div><p class="msg" role="status" id="msg"></p>
      <div class="row"><button class="btn go" id="next" type="button" hidden>${t(at + 1 === qs.length ? "See my score" : "Next question")}${icon("arrow-right")}</button></div></div>`;
    let first = true;
    on(".tile", b => {
      const good = String(q.answer) === b.dataset.o; b.classList.add(good ? "ok" : "no");
      if (!good) { if (first) missed.push(q); first = false; b.disabled = true; $("#msg").textContent = "Not quite. Look again!"; return; }
      if (first) score++;
      $$(".tile").forEach(x => x.disabled = true); const m = $("#msg"); m.classList.add("good"); m.textContent = "Yes! " + (q.explanation || ""); $("#next").hidden = false; $("#next").focus();
    });
    on("#next", () => { at++; draw(); if (at < qs.length) $("#q").focus({ preventScroll: true }); });
  }
  begin(set);
};

const firstPlay = play;
play = function (l) {
  const body = $("#body"), done = doneSets(l), open = gamesFor(l).filter(g => done >= g.need).map(g => g.id);
  let mode = store.get("game", ""); if (!open.includes(mode)) mode = "";
  const bar = document.createElement("div"), room = document.createElement("div");
  bar.className = "row"; bar.style.marginBottom = "14px"; body.replaceChildren(bar, room);
  const say = (s, good) => { const m = $("#gm"); if (good && s !== "Yes!") won(l); m.textContent = s; m.classList.toggle("good", !!good); };
  const frame = (who, title, text, inner) => {
    room.innerHTML = `<div class="card" style="display:grid;gap:14px"><div class="banner">${tagged(who)}<div><h2>${t(title)}</h2><p>${t(text)}</p></div></div>${inner}<p class="msg" role="status" id="gm"></p>
      <div class="row"><button class="btn" id="ga" type="button">${icon("rotate-ccw")}${t("Start over")}</button><button class="btn go" id="gn" type="button" hidden>${t("Next")}${icon("arrow-right", "flip")}</button></div></div>`;
    on("#ga", () => show(mode));
  };
  let turn = 0;
  const RUN = {
    puzzle() {
      const s = l.scenes[turn % l.scenes.length], n = 3, order = shuffle([...Array(n * n).keys()]); let pick = null;
      if (order.every((v, i) => v === i)) order.reverse();
      frame("yoma", "Puzzle", "Tap two pieces to swap them.", `<div dir="ltr" style="display:grid;grid-template-columns:repeat(${n},1fr);gap:3px;aspect-ratio:1024/688">${order.map(() => `<button class="pz" type="button" style="border:0;border-radius:8px;padding:0;background-size:${n * 100}% ${n * 100}%"></button>`).join("")}</div>`);
      const cells = $$(".pz", room);
      const paint = () => cells.forEach((c, i) => {
        c.style.backgroundImage = `url(${art(s.art)})`; c.style.backgroundPosition = `${order[i] % n * 50}% ${Math.floor(order[i] / n) * 50}%`;
        c.style.outline = pick === i ? "4px solid #ffb21c" : "none"; c.setAttribute("aria-label", `Piece ${order[i] + 1}, place ${i + 1}`);
      });
      cells.forEach((c, i) => c.addEventListener("click", () => {
        if (pick === null) { pick = i; return paint(); }
        [order[pick], order[i]] = [order[i], order[pick]]; pick = null; paint();
        if (order.every((v, k) => v === k)) { say(`${nameOf("pip")}: ${s.heading}! Well done!`, true); cells.forEach(x => x.disabled = true); $("#gn").hidden = false; }
      }));
      on("#gn", () => { turn++; RUN.puzzle(); }); paint();
    },
    memory() {
      const cards = shuffle(l.pairs.flatMap((p, i) => [[i, p.term], [i, p.match]])); let up = [], found = 0, tries = 0;
      frame("mody", "Memory", "Find each word and its clue.", `<div class="game" lang="en" dir="ltr">${cards.map(() => `<button class="tile mm" type="button" style="min-height:74px">?</button>`).join("")}</div>`);
      $$(".mm", room).forEach((b, i) => b.addEventListener("click", () => {
        if (up.length === 2 || up.includes(i) || b.disabled) return;
        b.textContent = cards[i][1]; up.push(i); if (up.length < 2) return;
        tries++; const [x, y] = up.map(k => $$(".mm", room)[k]);
        if (cards[up[0]][0] === cards[up[1]][0]) { [x, y].forEach(e => { e.classList.add("ok"); e.disabled = true; }); up = []; found++; say(found === l.pairs.length ? `${nameOf("pip")}: You found them all in ${tries} tries!` : "Yes!", true); }
        else { say("Look carefully…"); setTimeout(() => { x.textContent = y.textContent = "?"; up = []; }, 1600); }
      }));
    },
    sentence() {
      const list = l.sentences, words = list[turn % list.length].split(" "); let at = 0;
      frame("younes", "Sentence", "Tap the words in the order of your book.", `<p id="line" lang="en" dir="ltr" style="min-height:3.2em;font-size:1.15em"></p><div lang="en" dir="ltr" style="display:flex;flex-wrap:wrap;gap:8px">${shuffle(words).map(w => `<button class="tile ww" type="button">${esc(w)}</button>`).join("")}</div>`);
      $$(".ww", room).forEach(b => b.addEventListener("click", () => {
        if (b.disabled) return;
        if (b.textContent !== words[at]) { b.classList.add("no"); setTimeout(() => b.classList.remove("no"), 500); return say("Try another word."); }
        at++; b.disabled = true; b.classList.add("ok"); $("#line").textContent = words.slice(0, at).join(" "); say("");
        if (at === words.length) { say(`${nameOf("pip")}: Just like your book!`, true); $("#gn").hidden = list.length < 2; }
      }));
      on("#gn", () => { turn++; RUN.sentence(); });
    }
  };
  function show(name) {
    mode = name; store.set("game", name);
    bar.innerHTML = `<button class="btn ${name ? "" : "sel"}" data-g="" type="button">${t("Match")}</button>` + gamesFor(l).map(g => done >= g.need ? `<button class="btn ${name === g.id ? "sel" : ""}" data-g="${g.id}" type="button">${t(g.name)}</button>`
      : `<button class="btn" type="button" disabled style="opacity:.55">🔒 ${t(g.name)} · ${t("Finish quiz set")} ${g.need}</button>`).join("");
    $$("[data-g]", bar).forEach(b => b.addEventListener("click", () => { turn = 0; show(b.dataset.g); }));
    room.onclick = null; if (name) return RUN[name]();
    room.innerHTML = '<div id="inner"></div>'; body.id = ""; $("#inner").id = "body";
    room.onclick = () => setTimeout(() => { const all = $$(".game .tile", room); if (all.length && all.every(x => x.classList.contains("ok"))) won(l); }, 50);
    try { firstPlay(l); } finally { $("#body").id = ""; body.id = "body"; }
  }
  show(mode);
};
/* Print Studio: four models of one worksheet. The same letter always gives the same sheet, so its answer key fits. */
const MODELS = [["A", "#00806e"], ["B", "#c25a00"], ["C", "#6a3fc4"], ["D", "#c22b6b"]];
const seeded = seed => () => { seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
const mixed = (a, rnd) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
function model(l, m) {
  const rnd = seeded(m * 7919 + 11), used = new Set(), out = {};
  for (const [kind, need] of [["fill_blank", 3], ["true_false", 3], ["multiple_choice", 4]]) {
    const all = l.bank.filter(q => q.kind === kind), turn = all.map((_, i) => all[(i + m * need) % all.length]);
    /* First questions about sentences this sheet has not used, so one answer does not give away another. */
    const fresh = turn.filter(q => !used.has(q.fact)), take = [];
    for (const q of [...fresh, ...turn]) if (take.length < need && !take.includes(q) && !take.some(x => x.fact === q.fact && fresh.length >= need)) take.push(q);
    take.forEach(q => used.add(q.fact)); out[kind] = mixed(take, rnd);
  }
  let n = 0; const list = [];
  for (const kind of ["multiple_choice", "fill_blank", "true_false"]) for (const q of out[kind])
    list.push({ ...q, number: ++n, options: q.options && mixed(q.options, rnd), ans: kind === "multiple_choice" ? q.options[q.answer] : q.answer });
  const pairs = mixed(l.pairs, rnd); let right = mixed(pairs, rnd);
  if (right.every((p, i) => p === pairs[i])) right = [...right.slice(1), right[0]];
  if (pairs.length > 1) list.push({ kind: "matching", number: ++n, prompt: "Draw a line from each word to its clue.", left: pairs, right });
  return list;
}
const FRIENDS = ["pip", "khokha", "younes", "yoma", "mody", "yaso", "anous"];
function modelSheet(l, m, key, ink, pics) {
  const [letter, color] = MODELS[m], list = model(l, m);
  const sticker = x => !pics || key || x.kind === "matching" ? "" : x.kind === "fill_blank" ? `<img class="st round" src="${art(FRIENDS[(x.number + m) % FRIENDS.length])}" alt="">` : `<img class="st" src="${art((l.scenes[x.scene] || l.scenes[0]).art)}" alt="">`;
  const body = x => key ? (x.kind === "matching" ? `<div>${x.left.map(p => `${esc(p.term)} → ${esc(p.match)}`).join("<br>")}</div>` : `<div style="color:${ink ? "#000" : "#0a6b3d"}">✓ ${esc(x.ans === true ? "True" : x.ans === false ? "False" : x.ans)}</div>`) : ({
    multiple_choice: () => `<div class="o" style="flex-direction:column">${x.options.map(o => `<i>${esc(o)}</i>`).join("")}</div>`,
    true_false: () => `<div class="o"><i>True</i><i>False</i></div>`, fill_blank: () => "",
    matching: () => `<table>${x.left.map((p, i) => `<tr><td>${esc(p.term)}</td><td><span class="dot"></span></td><td><span class="dot"></span></td><td>${esc(x.right[i].match)}</td></tr>`).join("")}</table>`
  })[x.kind]();
  return `<article class="sheet ${ink ? "ink" : ""}" lang="en" style="--m:${ink ? "#000" : color}"><div class="sign" style="background-image:url(${art(l.sheet_art || l.art)})"><div class="plank"><b>${esc(l.title)}</b><span>${key ? "Teacher answer key" : "Discover • Learn • Grow"}</span></div><div class="mbadge"><small>Model</small>${letter}</div></div>
  ${key ? "<div style='height:3mm'></div>" : `<div class="fields"><span>Name:</span><span>Class:</span><span>Date:</span></div>`}<div class="panels">${KINDS.map(([k, title, c]) => {
    const items = list.filter(x => x.kind === k);
    return items.length ? `<section class="panel ${c}"><h4>${title}</h4><ol>${items.map(x => `<li>${sticker(x)}<b>${x.number}</b>${esc(k === "fill_blank" ? x.prompt.replace("______", "______________") : x.prompt)}${body(x)}</li>`).join("")}</ol></section>` : "";
  }).join("")}</div><div class="bye"><img src="${art("shosho")}" alt="">Keep exploring, scientist! • EduCraft AI<span style="margin-inline-start:auto">Model ${letter}</span></div></article>`;
}
document.head.insertAdjacentHTML("beforeend", `<style id="models">.stars{display:flex;gap:6px 14px;flex-wrap:wrap;margin:4px 0;font-weight:800;color:#5b6b83}.stars .got{color:#a84600}.rep{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.rep .tick{min-width:44px;min-height:44px;border-radius:50%;border:2px solid #d8e8e6;background:#fff;font-weight:800;color:#17315b}.rep .tick.sel{background:#e6f8f1;border-color:#00806e}.turn{flex-basis:100%;margin:0;border-radius:16px;font-weight:800;font-size:1.15em;position:relative;overflow:hidden}.turn:not(:empty){padding:12px 14px;background:#e6f8f1}.turn.say-it{background:#fff0cc}.turn.say-it::after{content:"";position:absolute;left:0;bottom:0;height:5px;width:100%;background:#ffb21c;transform-origin:left;animation:left var(--wait) linear forwards}@keyframes left{to{transform:scaleX(0)}}.turn.done{background:#ffe3ec}.askbox{background:#fff6df;border-radius:16px;padding:12px 14px;display:grid;gap:10px}.askbox[hidden]{display:none}ins.mine{font-style:italic;color:#00806e;text-decoration:underline dotted 2px;text-underline-offset:4px}.mbadge{position:absolute;right:5mm;top:5mm;width:19mm;height:19mm;border-radius:50%;background:var(--m);color:#fff;border:1mm solid #fff;display:grid;place-content:center;text-align:center;font:700 24pt/.95 Fredoka;box-shadow:0 1mm 0 #0003}.mbadge small{font:800 7pt/1 Nunito;display:block}
.ink .mbadge{background:#fff;color:#000;border-color:#000;width:15mm;height:15mm;top:2mm;font-size:18pt;box-shadow:none}.fields span{border-color:var(--m)!important}
.panel li::after{content:"";display:block;clear:both}.st{float:right;width:19mm;height:13mm;object-fit:cover;border-radius:2.5mm;margin:0 0 1mm 2mm;border:.4mm solid var(--m)}.st.round{width:12mm;height:12mm;border-radius:50%}.ink .st{filter:grayscale(1) contrast(.8) brightness(1.3)}
.sheetbox .sheet+.sheet{margin-top:16px}@media print{.sheetbox .sheet+.sheet{margin-top:0;break-before:page}}</style>`);
printView = function (l) {
  const pick = (id, name, opts, v) => `<label class="f">${t(name)}<select id="${id}">${opts.map(o => `<option value="${esc(o[0])}" ${o[0] === v ? "selected" : ""}>${esc(o[2] ? o[1] : t(o[1]))}</option>`).join("")}</select></label>`;
  const html = `${l ? "" : `${back()}<h1>${t("Print Studio")}</h1>`}<div class="card noprint" style="display:grid;gap:14px;margin-bottom:16px"><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px">
    ${pick("pl", "Lesson", LESSONS.map(x => [x.id, x.title, 1]), (l || LESSONS[0]).id)}${pick("pm", "Model", [...MODELS.map((x, i) => [String(i), x[0], 1]), ["all", "All 4 models"]], "0")}${pick("pk", "Resource", [["s", "Worksheet"], ["k", "Teacher answer key"]], "s")}${pick("pi", "Edition", [["c", "Color"], ["i", "Ink saver"]], "c")}${pick("pg", "Pictures", [["y", "With pictures"], ["n", "Without pictures"]], "y")}${pick("pp", "Paper", [["A4", "A4", 1], ["letter", "US Letter", 1]], "A4")}</div>
    <p style="margin:0">${t("Each child gets a different model. When a lesson is short, some questions come back in another order.")}</p>
    <div class="row"><button class="btn go" id="pb" type="button">${icon("printer")}${t("Print or save PDF")}</button></div></div><div class="sheetbox" id="ps" tabindex="0"></div>`;
  if (l) $("#body").innerHTML = html; else main.innerHTML = `<div class="wrap">${html}</div>`;
  const fit = () => {
    const b = $("#ps"); if (!b) return;
    const page = ($("#pp").value === "A4" ? 275 : 257) * 96 / 25.4;
    $$(".sheet").forEach(s => {
      s.style.zoom = 1; s.style.setProperty("--page", "0");
      let size = 15.5; do { size -= .5; s.style.fontSize = size + "pt"; } while (s.scrollHeight > page && size > 9);
      s.style.setProperty("--page", s.scrollHeight > page ? "0" : page + "px"); s.style.zoom = Math.min(1, (b.clientWidth - 28) / 703);
    });
  };
  let sheets;
  const draw = () => {
    const x = LESSONS.find(y => y.id === $("#pl").value), which = $("#pm").value === "all" ? [0, 1, 2, 3] : [+$("#pm").value];
    $("#ps").innerHTML = which.map(m => modelSheet(x, m, $("#pk").value === "k", $("#pi").value === "i", $("#pg").value === "y")).join("");
    let st = document.getElementById("page"); if (!st) { st = document.createElement("style"); st.id = "page"; document.head.append(st); }
    st.textContent = `@page{size:${$("#pp").value === "A4" ? "A4" : "letter"};margin:10mm 12mm}`; fit();
    const wall = new Image(); wall.src = art(x.sheet_art || x.art);
    // Print only when every picture is on the sheet, but never keep a parent waiting for a broken one.
    const ready = Promise.race([Promise.all([wall, ...$$("#ps img")].map(i => i.decode().catch(() => { }))), new Promise(go => setTimeout(go, 8000))]);
    sheets = ready; $("#pb").disabled = true; ready.then(() => { if (sheets === ready && $("#pb")) $("#pb").disabled = false; });
  };
  $$("select").forEach(x => x.addEventListener("change", draw)); on("#pb", () => window.print()); draw(); addEventListener("resize", fit); document.fonts?.ready.then(fit);
};

/* A grown-up compares the lesson with the book, corrects it, and saves a checked copy of this file. */
const quoted = q => ((q.explanation || "").match(/“([^]*)”/) || [])[1];
function review(l) {
  const body = $("#body"), all = [...new Map([...SETS(l).flat(), ...l.exercises, ...(l.bank || [])].map(q => [q.prompt, q])).values()];
  const reply = q => q.kind === "true_false" ? t(q.answer ? "True" : "False") : q.kind === "fill_blank" ? q.answer : q.options[q.answer];
  const tick = (cls, i, inner) => `<label style="display:flex;gap:10px;align-items:flex-start;padding:7px 0"><input class="${cls}" data-i="${i}" type="checkbox" checked style="width:22px;height:22px;flex:none;min-height:0"><span>${inner}</span></label>`;
  const folded = (title, n, inner) => `<details class="card"><summary style="font-size:1.15em">${t(title)} (${n})</summary>${inner}</details>`;
  body.innerHTML = `<div style="display:grid;gap:14px"><h2 id="rh" tabindex="-1">${t("Check the lesson")}</h2>
    ${(l.missing || []).length ? `<div class="card" style="background:#fff6df"><b>${t("Maybe missing from the lesson")}</b><ul lang="en" dir="ltr">${l.missing.map(n => `<li>${esc(n)}</li>`).join("")}</ul></div>` : ""}
    ${l.scenes.map((s, i) => `<div class="card" style="display:grid;gap:8px"><img src="${art(s.art)}" alt="" style="width:100%;border-radius:18px">${tick("rp", i, t("Picture"))}
      ${s.check ? `<b style="color:#a84600">${t("Compare with your book")} · ${t("photo")} ${esc(s.book)}</b>` : ""}
      <textarea class="rt" data-i="${i}" lang="en" dir="ltr" rows="3" aria-label="${t("Text from the book")} ${i + 1}">${esc(s.text)}</textarea><div class="rv" role="alert" hidden></div>
      <textarea class="rx" lang="en" dir="auto" rows="2" placeholder="💡 ${t("Extra line (optional)")}" aria-label="${t("Extra line (optional)")} ${i + 1}">${esc(s.more || "")}</textarea><div class="rvx" role="alert" hidden></div></div>`).join("")}
    ${folded("Questions", all.length, all.map((q, i) => tick("rq", i, `<bdi lang="en">${esc(q.prompt)}</bdi><br><b><bdi>✓ ${esc(reply(q))}</bdi></b>`)).join(""))}
    ${folded("Words and clues", l.pairs.length, l.pairs.map((p, i) => tick("rw", i, `<bdi lang="en"><b>${esc(p.term)}</b>: ${esc(p.match)}</bdi>`)).join(""))}
    <p class="msg" role="status" id="rmsg"></p><button class="btn go" id="rok" type="button">${t("I checked this lesson")}</button></div>`;
  scrollTo(0, 0); $("#rh").focus({ preventScroll: true });
  /* Adding words keeps Shosho's voice. Touching even one letter of hers asks first, and then her voice goes. */
  const guard = (box, ask, said) => {
    let safe = box.value;
    const quiet = () => { ask.hidden = true; ask.innerHTML = ""; delete box.dataset.state; };
    box.addEventListener("input", () => {
      if (!said || !compareWords(said, box.value).gone.length) { safe = box.value; return quiet(); }
      if (box.dataset.state) return;
      box.dataset.state = "ask"; ask.hidden = false; ask.className = ask.className.split(" ")[0] + " askbox";
      ask.innerHTML = `<b>${t("Are you sure you want to delete Shosho's words? Her voice will go from here.")}</b><div class="row"><button class="btn" data-a="yes" type="button">${t("Yes, delete")}</button><button class="btn go" data-a="no" type="button">${t("No, bring it back")}</button></div>`;
    });
    ask.addEventListener("click", e => {
      const a = e.target.closest("[data-a]")?.dataset.a; if (!a) return;
      if (a === "no") { box.value = safe; quiet(); return box.focus(); }
      box.dataset.state = "gone"; ask.innerHTML = `<span>🔇 ${t("No voice here")}</span><button class="btn" data-a="no" type="button">${t("No, bring it back")}</button>`;
    });
  };
  l.scenes.forEach((s, i) => { guard($$(".rt")[i], $$(".rv")[i], window.FILES[s.audio] && (s.said ?? s.text)); guard($$(".rx")[i], $$(".rvx")[i], window.FILES[s.more_audio] && (s.more_said ?? s.more)); });
  on("#rok", () => {
    const open = $("[data-state=ask]");
    if (open) { $("#rmsg").textContent = t("Answer the question about Shosho's voice first."); open.scrollIntoView({ block: "center" }); return; }
    const keep = cls => new Set($$("." + cls).filter(x => x.checked).map(x => +x.dataset.i)), texts = $$(".rt").map(x => x.value.trim().replace(/\s+/g, " "));
    const first = l.scenes.map(s => s.said ?? s.text), kept = first.map((x, i) => !compareWords(x, texts[i]).gone.length);
    const book = [...texts, ...first.filter((_, i) => kept[i])].join(" "), wanted = keep("rq"), words = keep("rw"), pics = keep("rp"), more = $$(".rx").map(x => x.value.trim().replace(/\s+/g, " "));
    /* A question whose book sentence was corrected would now disagree with the lesson, so it goes too. */
    const good = q => { const i = all.findIndex(x => x.prompt === q.prompt), said = quoted(q); return wanted.has(i) && (!said || book.includes(said)); };
    const left = SETS(l).flat().filter(good);
    if (!left.length || words.size < 2 || texts.some(x => !x)) { $("#rmsg").textContent = t("Keep at least one question and two word pairs, and leave no scene empty."); return; }
    l.scenes.forEach((s, i) => {
      /* said: what the recording says. The page marks every other word as added by a grown-up. */
      if (texts[i] !== s.text) {
        s.text = texts[i]; s.said = first[i];
        if (compareWords(first[i], texts[i]).gone.length) { delete window.FILES[s.audio]; delete s.said; } else if (s.said === s.text) delete s.said;
      }
      if (more[i] !== (s.more || "")) {
        const old = s.more_said ?? s.more ?? "";
        s.more = more[i]; s.more_said = old;
        if (!more[i] || compareWords(old, more[i]).gone.length) { delete window.FILES[s.more_audio]; delete s.more_audio; if (more[i]) s.more_said = ""; }
        if (!more[i]) { delete s.more; delete s.more_said; }
      }
      if (!pics.has(i)) { if (s.art.startsWith("new-")) delete window.FILES[`art/${s.art}.webp`]; s.art = l.sheet_art; }
    });
    l.art = l.study_art = l.scenes[0].art;
    SETS(l).flat().filter(q => !good(q)).forEach(q => delete window.FILES[q.audio]);
    l.sets = []; for (let i = 0; i < left.length; i += 6) l.sets.push(left.slice(i, i + 6));
    l.exercises = l.exercises.filter(good); if (!l.exercises.length) l.exercises = left.slice(0, 6);
    l.pairs = l.pairs.filter((_, i) => words.has(i));
    l.bank = (l.bank || []).filter(good); delete l.worksheet; /* the printed models are made from these */
    const lines = l.sentences.filter(x => book.includes(x)); l.sentences = lines.length ? lines : [texts[0]];
    l.checked = true; checkedView(l);
  });
}
function checkedView(l) {
  const next = LESSONS.find(x => !x.checked), body = $("#body");
  body.innerHTML = `<div class="card" style="display:grid;gap:14px;justify-items:center;text-align:center">${face("pip")}<h2>${t("Lesson checked!")}</h2><p>${t("Now save the new file. That is the one for your child.")}</p>
    <button class="btn go" id="rsave" type="button">${icon("download")}${t("Save the checked file")}</button>
    <div class="row">${next ? `<button class="btn" id="rnext" type="button">${t("Check the next lesson")}</button>` : ""}<button class="btn" id="ropen" type="button">${t("Open the lesson")}</button></div></div>`;
  scrollTo(0, 0);
  on("#rsave", () => {
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([checkedPage()], { type: "text/html" }));
    a.download = "EduCraft-checked-lessons.html"; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  });
  on("#rnext", () => { lessonView(next, "study"); review(next); }); on("#ropen", () => lessonView(l, "study"));
}
function checkedPage() {
  const page = document.documentElement.cloneNode(true), safe = x => JSON.stringify(x).replace(/</g, "\\u003c");
  page.querySelector("#main").innerHTML = page.querySelector("#nav").innerHTML = page.querySelector("#lang").innerHTML = ""; page.querySelector("#page")?.remove(); page.querySelector("#models")?.remove();
  page.querySelector("#lesson-data").textContent = `window.FILES=${safe(window.FILES)};\nwindow.EDUCRAFT=${safe(DATA)};`;
  return "<!DOCTYPE html>\n" + page.outerHTML;
}
main.addEventListener("click", e => { const b = e.target.closest("[data-review]"); if (b) review(LESSONS.find(l => l.id === b.dataset.review)); });
window.dispatchEvent(new HashChangeEvent("hashchange"));
