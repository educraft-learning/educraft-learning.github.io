"use strict";
/* Learner site. Works from a web host, the studio, or index.html opened from a folder. */
const DATA = window.EDUCRAFT || { mode: "offline", lessons: [] };
const LESSONS = DATA.lessons;
const main = document.getElementById("main");
const CAST = [
  ["anous", "Anous", "Sums it up"], ["khokha", "Khokha", "Asks big questions"], ["mody", "Mody", "Spots things"],
  ["pip", "Pip", "Cheers you on"], ["shosho", "Shosho", "Scientist, tells every lesson"], ["yaso", "Yaso", "Gives hints"],
  ["yoma", "Yoma", "Sets the challenge"], ["younes", "Younes", "Loves to try"]];
const NAME = Object.fromEntries(CAST.map(c => [c[0], c[1]]));
/* Families may rename the friends. Names stay in this browser. */
const nameOf = id => { const v = store.get("names", {})[id]; return typeof v === "string" && v.trim() ? v.trim().slice(0, 16) : NAME[id] || NAME.khokha; };
const AR = {
  "Explore": "استكشف", "My Library": "مكتبتي", "Print Studio": "الطباعة", "Friends": "الأصدقاء", "About": "عن الموقع",
  "Turn lessons into": "حوّل الدروس إلى", "adventures!": "مغامرات!",
  "Turn textbook pages into narrated lessons, games and quizzes with your science friends.": "حوّل صفحات الكتاب إلى دروس مسموعة وألعاب واختبارات مع أصدقاء العلوم.",
  "Create adventure": "أنشئ مغامرة", "Explore demo": "جرّب درسًا", "Choose an adventure": "اختر مغامرة", "Download offline": "نزّل بدون إنترنت",
  "Adventure friends": "أصدقاء المغامرة", "All adventures": "كل المغامرات", "Study": "تعلّم", "Play": "العب", "Quiz": "اختبار", "Print": "اطبع",
  "Pick a number in the picture to explore.": "اختر رقمًا في الصورة لتستكشف.", "Next scene": "المشهد التالي", "Play a game": "العب لعبة", "Take quiz": "ابدأ الاختبار",
  "For educators • Source notes": "للمعلّم • ملاحظات", "Match the clues": "وصّل الدليل", "Choose a word, then find its clue.": "اختر كلمة ثم ابحث عن دليلها.",
  "Start over": "ابدأ من جديد", "Hint": "تلميح", "Build the word": "كوّن الكلمة", "Tap the letters in order.": "اضغط الحروف بالترتيب.", "Next word": "الكلمة التالية",
  "Next question": "السؤال التالي", "See my score": "شاهد نتيجتي", "True": "صح", "False": "خطأ", "Try again": "حاول مرة أخرى",
  "Your best score": "أفضل نتيجة لك", "Lesson": "الدرس", "Resource": "النوع", "Worksheet": "ورقة عمل", "Teacher answer key": "إجابات المعلّم", "Paper": "الورق", "Edition": "النسخة",
  "Color": "ملوّنة", "Ink saver": "توفير الحبر", "Print or save PDF": "اطبع أو احفظ PDF", "My Learning Library": "مكتبتي التعليمية", "Science lessons": "دروس العلوم",
  "My lessons": "دروسي", "About & privacy": "عن الموقع والخصوصية", "About EduCraft": "عن EduCraft", "Clear quiz scores": "امسح النتائج", "Cleared": "تم المسح",
  "Asks big questions": "تسأل أسئلة كبيرة", "Sums it up": "يلخّص", "Spots things": "يلاحظ", "Cheers you on": "يشجّعك", "Scientist, tells every lesson": "العالِمة، تشرح كل الدروس",
  "Give your friends any names you like. Use first names or nicknames only. Names stay in this browser.": "سمِّ أصدقاءك كما تحب، مثل أسماء أولادك. اكتب الاسم الأول أو اسم الدلع فقط. الأسماء تبقى في هذا المتصفح.",
  "Save names": "احفظ الأسماء", "Restore names": "أرجع الأسماء الأصلية", "Saved": "تم الحفظ",
  "Gives hints": "يعطي تلميحات", "Sets the challenge": "تطرح التحدي", "Loves to try": "يحب التجربة", "Goal": "الهدف"
};
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem("educraft." + k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem("educraft." + k, JSON.stringify(v)); } catch { /* private window */ } }
};
let lang = store.get("lang", "en");
const t = s => lang === "ar" && AR[s] || s;
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const icon = (n, c = "") => `<svg class="i ${c}" viewBox="0 0 24 24" aria-hidden="true">${window.ICONS[n]}</svg>`;
const art = n => `art/${esc(n)}.webp`;
const face = (n, alt = "") => `<img src="${art(n)}" alt="${alt}" width="128" height="128">`;
const tagged = id => `<span class="tagged">${face(id)}<span class="tag"><bdi>${esc(nameOf(id))}</bdi></span></span>`;
const back = (to = "home") => `<a class="back" href="#${to}">${icon("arrow-left", "flip")}${t("All adventures")}</a>`;
const $ = (s, root = main) => root.querySelector(s), $$ = (s, root = main) => [...root.querySelectorAll(s)];
const on = (s, f) => $$(s).forEach((e, i) => e.addEventListener("click", () => f(e, i)));
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

function card(l, i) {
  return `<a class="card adv ${esc(l.color)}" href="#lesson-${esc(l.id)}"><img src="${art(l.art)}" alt="" loading="lazy"><span class="num">${i + 1}</span>
  <div><h3 lang="en"><bdi>${esc(l.title)}</bdi></h3><p lang="en"><bdi>${esc(l.question)}</bdi></p><span class="arrow">${icon("arrow-right", "flip")}</span></div></a>`;
}
const cast = () => `<div class="cast">${CAST.map(c => `<div>${tagged(c[0])}<small>${t(c[2])}</small></div>`).join("")}</div>`;
const download = () => DATA.mode === "web" || DATA.mode === "studio" ? `<a class="btn" href="educraft-offline.zip" download>${icon("download")}${t("Download offline")}</a>` : "";

const VIEWS = {
  home() {
    main.innerHTML = `<section class="hero"><h1>${t("Turn lessons into")} <span>${t("adventures!")}</span></h1>
    <p>${t("Turn textbook pages into narrated lessons, games and quizzes with your science friends.")}</p>
    <div class="row"><a class="btn go" href="#create">${icon("plus")}${t("Create adventure")}</a><a class="btn" href="#lesson-${esc(LESSONS[0].id)}">${icon("play")}${t("Explore demo")}</a></div>
    <figure><img src="${art("hero")}" alt="Shosho and Pip look at a seedling"></figure><svg class="wave" viewBox="0 0 400 24" preserveAspectRatio="none" aria-hidden="true"><path d="M0 12c60-16 120 10 200 4s140-14 200 0v8H0z" fill="#fffefa"/></svg></section>
    <div class="wrap"><div class="row"><h2 style="margin-inline-end:auto">${t("Choose an adventure")}</h2>${download()}</div>
    <div class="grid">${LESSONS.map(card).join("")}</div>
    <section class="friends"><h2>${t("Adventure friends")}</h2>${cast()}</section></div>`;
  },
  library() {
    const mine = LESSONS.filter(l => l.origin === "created"), demo = LESSONS.filter(l => l.origin !== "created");
    main.innerHTML = `<div class="wrap">${back()}<h1>${t("My Learning Library")}</h1><div class="row"><a class="btn go" href="#create">${icon("plus")}${t("Create adventure")}</a>${download()}</div>
    ${mine.length ? `<h2>${t("My lessons")}</h2><div class="grid">${mine.map(card).join("")}</div>` : ""}<div id="manage"></div>
    <h2>${t("Science lessons")}</h2><div class="grid">${demo.map(card).join("")}</div></div>`;
    window.manageLessons?.($("#manage"), mine);
  },
  friends() {
    main.innerHTML = `<div class="wrap">${back()}<section class="friends"><h1>${t("Adventure friends")}</h1><p>${t("Give your friends any names you like. Use first names or nicknames only. Names stay in this browser.")}</p>
    <form id="names"><div class="cast">${CAST.map(c => `<div>${tagged(c[0])}<small>${t(c[2])}</small><input type="text" id="name-${c[0]}" maxlength="16" autocomplete="off" value="${esc(nameOf(c[0]))}" aria-label="${c[1]}"></div>`).join("")}</div>
    <div class="row" style="margin-top:20px"><button class="btn go">${t("Save names")}</button><button class="btn" id="restore" type="button">${t("Restore names")}</button><span role="status" id="said"></span></div></form></section></div>`;
    CAST.forEach((c, i) => $("#name-" + c[0]).addEventListener("input", e => { $$(".tag bdi")[i].textContent = e.target.value.trim() || c[1]; }));
    $("#names").addEventListener("submit", e => {
      e.preventDefault();
      store.set("names", Object.fromEntries(CAST.map(c => [c[0], $("#name-" + c[0]).value.trim()]).filter(([id, v]) => v && v !== NAME[id])));
      $("#said").textContent = t("Saved");
    });
    on("#restore", () => { store.set("names", {}); VIEWS.friends(); $("#said").textContent = t("Saved"); });
  },
  about() {
    main.innerHTML = `<div class="wrap">${back()}<h1>${t("About EduCraft")}</h1><div class="card" style="display:grid;gap:14px">${lang === "ar" ? `
    <p>من حق كل طفل أن يستكشف العلوم مجانًا، حتى بدون إنترنت.</p><p>لا إعلانات ولا تتبّع ولا حسابات للأطفال. نتائج الاختبارات تبقى في هذا المتصفح فقط.</p>
    <p>تُقرأ صور الكتاب على جهاز الشخص الكبير ولا تُحفظ. ويراجع شخص كبير كل درس قبل أن يراه الطفل. لا يستطيع البرنامج التأكد من الدقة العلمية وحده.</p><p>صوت شوشو صوت صناعي، وليس تسجيلًا لطفل حقيقي.</p>` : `
    <p>Every child should be able to explore science for free, even without internet access.</p><p>No ads, tracking or child accounts. Quiz scores stay in this browser.</p>
    <p>Textbook photos are read on the adult's own computer and are not kept. An adult checks every lesson before a child sees it. The software cannot check scientific accuracy by itself.</p><p>Shosho's voice is computer-made. It is not a recording of a real child.</p>`}
    <div class="row"><button class="btn" id="clear" type="button">${t("Clear quiz scores")}</button></div></div></div>`;
    on("#clear", b => { store.set("scores", {}); b.textContent = t("Cleared"); });
  },
  create() {
    if (window.studioCreate) return window.studioCreate();
    main.innerHTML = `<div class="wrap">${back()}<h1>Create a learning adventure</h1><div class="note">${lang === "ar"
      ? "إنشاء الدروس يعمل في الاستوديو على جهاز كمبيوتر، حتى لا تخرج صور الكتاب من جهازك. هذه النسخة للتعلّم واللعب."
      : "Lessons are created in the studio on a computer, so textbook photos never leave it. This version is for learning and playing."}</div></div>`;
  },
  print() { printView(); }
};

function lessonView(l, tab) {
  const tabs = [["study", "Study", "book-open"], ["play", "Play", "gamepad-2"], ["quiz", "Quiz", "pencil"], ["print", "Print", "printer"]];
  main.innerHTML = `<div class="wrap">${back()}<h1 lang="en"><bdi>${esc(l.title)}</bdi></h1><div class="row">${tabs.map(([id, n, i]) =>
    `<a class="btn ${id === tab ? "sel" : ""}" ${id === tab ? 'aria-current="page"' : ""} href="#lesson-${esc(l.id)}${id === "study" ? "" : "-" + id}">${icon(i)}${t(n)}</a>`).join("")}</div><section id="body"></section></div>`;
  ({ study, play, quiz, print: printView })[tab](l);
}

function study(l) {
  let at = 0;
  const body = $("#body");
  function draw(move) {
    const s = l.scenes[at], last = at === l.scenes.length - 1;
    body.innerHTML = `<div class="card study"><div style="display:grid;gap:12px"><div class="scenepic"><img src="${art(l.study_art || l.art)}" alt="">${l.scenes.map((x, i) =>
      x.spot ? `<button class="spot" type="button" style="left:${+x.spot[0]}%;top:${+x.spot[1]}%" aria-pressed="${i === at}" aria-label="${i + 1}. ${esc(x.heading)}">${i + 1}</button>` : "").join("")}</div>
      ${l.scenes[0].spot ? `<p>${t("Pick a number in the picture to explore.")}</p>` : ""}
      <div class="say">${face(l.asker in NAME ? l.asker : "khokha")}<p><b><bdi>${esc(nameOf(l.asker))}</bdi></b><bdi lang="en">${esc(l.question)}</bdi></p></div></div>
      <div class="scene" lang="en" dir="ltr"><div class="row">${`<img src="${art("shosho")}" alt="" width="64" height="64">`}<span class="who"><bdi>${esc(nameOf("shosho"))}</bdi> · ${at + 1} / ${l.scenes.length}</span></div>
      <h2 tabindex="-1" id="sh">${esc(s.heading)}</h2><p>${esc(s.text)}</p><audio controls preload="metadata" src="${esc(s.audio)}" aria-label="Shosho reads this scene"></audio>
      <div class="row">${at ? `<button class="btn" id="prev" type="button" aria-label="Previous scene">${icon("arrow-left")}</button>` : ""}
      ${last ? `<a class="btn go" href="#lesson-${esc(l.id)}-play">${t("Play a game")}${icon("arrow-right")}</a>` : `<button class="btn go" id="next" type="button">${t("Next scene")}${icon("arrow-right")}</button>`}</div></div></div>
      <details style="margin-top:14px" lang="en" dir="ltr"><summary>${t("For educators • Source notes")}</summary>${l.goal ? `<p><b>${t("Goal")}:</b> ${esc(l.goal)}</p>` : ""}<ul>${(l.educator_notes || []).map(n => `<li>${esc(n)}</li>`).join("")}</ul></details><div id="rate"></div>`;
    const go = i => { at = i; draw(true); };
    on(".spot", (_, i) => go(l.scenes.findIndex((x, n) => x.spot && l.scenes.slice(0, n).filter(y => y.spot).length === i)));
    on("#next", () => go(at + 1)); on("#prev", () => go(at - 1));
    window.rateLesson?.($("#rate"), l);
    if (move) { $("#sh").focus({ preventScroll: true }); $("audio").play().catch(() => { }); }
  }
  draw();
}

function play(l) {
  const words = l.pairs.map(p => p.term.replace(/^(the|a|an) /i, "")).filter(w => /^[a-z]{3,10}$/i.test(w));
  let mode = l.pairs.length >= 2 ? "match" : "word", at = 0;
  const body = $("#body");
  const frame = (who, title, text, inner) => {
    body.innerHTML = `<div class="card" style="display:grid;gap:14px">${l.pairs.length >= 2 && words.length ? `<div class="row">${[["match", "Match the clues"], ["word", "Build the word"]].map(m =>
      `<button class="btn ${m[0] === mode ? "sel" : ""}" data-m="${m[0]}" type="button">${t(m[1])}</button>`).join("")}</div>` : ""}
      <div class="banner">${tagged(who)}<div><h2>${t(title)}</h2><p>${t(text)}</p></div>${tagged("yaso")}</div>${inner}
      <p class="msg" role="status" id="msg"></p><div class="row"><button class="btn" id="again" type="button">${icon("rotate-ccw")}${t("Start over")}</button><button class="btn" id="hint" type="button">${icon("lightbulb")}<bdi>${esc(nameOf("yaso"))}</bdi> · ${t("Hint")}</button>
      <a class="btn go" href="#lesson-${esc(l.id)}-quiz">${t("Take quiz")}${icon("arrow-right", "flip")}</a></div></div>`;
    on("[data-m]", b => { mode = b.dataset.m; start(); }); on("#again", () => start());
  };
  const say = (s, good) => { const m = $("#msg"); m.textContent = s; m.classList.toggle("good", !!good); };
  function start() { mode === "match" ? match() : word(); }
  function match() {
    const right = shuffle(l.pairs.map((_, i) => i)); let pick = null, done = 0, tries = 0;
    frame("yoma", "Match the clues", "Choose a word, then find its clue.", `<div class="game" lang="en" dir="ltr">${l.pairs.map((p, i) =>
      `<button class="tile l" type="button" aria-pressed="false" data-i="${i}">${esc(p.term)}</button><button class="tile r" type="button" data-i="${right[i]}">${esc(l.pairs[right[i]].match)}</button>`).join("")}</div>`);
    on(".l", b => { if (b.disabled) return; $$(".l").forEach(x => x.setAttribute("aria-pressed", x === b)); pick = +b.dataset.i; say(`${l.pairs[pick].term}: …?`); });
    on(".r", b => {
      if (pick === null) return say("Choose a word on the left first.");
      tries++;
      if (l.pairs[+b.dataset.i].match === l.pairs[pick].match) {
        const a = $(`.l[data-i="${pick}"]`); [a, b].forEach(x => { x.classList.add("ok"); x.disabled = true; }); a.setAttribute("aria-pressed", "false");
        done++; say(done === l.pairs.length ? `${nameOf("pip")}: You found them all in ${tries} tries!` : `Yes! ${l.pairs[pick].term}: ${l.pairs[pick].match}.`, true); pick = null;
      } else { b.classList.add("no"); setTimeout(() => b.classList.remove("no"), 700); say(`Not that one. Think about ${l.pairs[pick].term}.`); }
    });
    on("#hint", () => { const i = pick ?? +$(".l:not(.ok)")?.dataset.i; if (l.pairs[i]) say(`${nameOf("yaso")}: the clue for ${l.pairs[i].term} starts with “${l.pairs[i].match.split(" ").slice(0, 2).join(" ")}…”`); });
  }
  function word() {
    const w = words[at % words.length].toUpperCase(), clue = l.pairs.find(p => p.term.toUpperCase().endsWith(w)).match; let got = "";
    let mix = shuffle([...w]); if (mix.join("") === w) mix.reverse();
    frame("yoma", "Build the word", "Tap the letters in order.", `<div style="display:grid;gap:14px;justify-items:center" lang="en"><p>${esc(clue)}</p><div class="word">${[...w].map(() => `<span class="slot"></span>`).join("")}</div>
      <div class="word">${mix.map(c => `<button class="tile" type="button">${c}</button>`).join("")}</div><button class="btn" id="nw" type="button" hidden>${t("Next word")}</button></div>`);
    on(".word .tile", b => {
      if (b.disabled) return;
      if (b.textContent !== w[got.length]) { b.classList.add("no"); setTimeout(() => b.classList.remove("no"), 500); return say("Try another letter."); }
      $$(".slot")[got.length].textContent = b.textContent; got += b.textContent; b.disabled = true; b.classList.add("ok");
      if (got === w) { say(`${nameOf("pip")}: ${w}! Well done!`, true); $("#nw").hidden = words.length < 2; } else say("");
    });
    on("#hint", () => say(`${nameOf("yaso")}: the next letter is ${w[got.length] || "done"}.`)); on("#nw", () => { at++; word(); });
  }
  start();
}

function quiz(l) {
  const qs = l.exercises.filter(e => e.kind === "multiple_choice" || e.kind === "true_false"); let at = 0, score = 0;
  const body = $("#body");
  function draw() {
    if (at === qs.length) {
      const all = store.get("scores", {}); all[l.id] = Math.max(all[l.id] || 0, score); store.set("scores", all);
      body.innerHTML = `<div class="card" style="display:grid;gap:14px;justify-items:center;text-align:center">${face("pip")}<h2>${score} / ${qs.length}</h2><p>${score === qs.length ? "Amazing, scientist!" : `Good work! Listen to ${esc(nameOf("shosho"))} again and try once more.`}</p>
        <p>${t("Your best score")}: ${all[l.id]} / ${qs.length}</p><div class="row"><button class="btn" id="again" type="button">${t("Try again")}</button><a class="btn go" href="#home">${t("All adventures")}</a></div></div>`;
      return on("#again", () => { at = score = 0; draw(); });
    }
    const q = qs[at], tfq = q.kind === "true_false", opts = tfq ? [true, false] : shuffle(q.options.map((_, i) => i));
    body.innerHTML = `<div class="card" style="display:grid;gap:14px" lang="en" dir="ltr"><div class="row"><img src="${art("yoma")}" alt="" width="64" height="64"><b>${at + 1} / ${qs.length}</b></div><h2 id="q" tabindex="-1">${tfq ? "True or false? " : ""}${esc(q.prompt)}</h2>
      <div class="opts">${opts.map(o => `<button class="tile" type="button" data-o="${o}">${esc(tfq ? t(o ? "True" : "False") : q.options[o])}</button>`).join("")}</div><p class="msg" role="status" id="msg"></p><div class="row"><button class="btn go" id="next" type="button" hidden>${t(at + 1 === qs.length ? "See my score" : "Next question")}${icon("arrow-right")}</button></div></div>`;
    let first = true;
    on(".tile", b => {
      const good = String(q.answer) === b.dataset.o; b.classList.add(good ? "ok" : "no");
      if (!good) { first = false; b.disabled = true; $("#msg").textContent = "Not quite. Look again!"; return; }
      if (first) score++;
      $$(".tile").forEach(x => x.disabled = true); const m = $("#msg"); m.classList.add("good"); m.textContent = "Yes! " + (q.explanation || ""); $("#next").hidden = false; $("#next").focus();
    });
    on("#next", () => { at++; draw(); if (at < qs.length) $("#q").focus({ preventScroll: true }); });
  }
  draw();
}

const KINDS = [["multiple_choice", "Choose the correct answer", "p1"], ["fill_blank", "Complete the sentences", "p2"], ["true_false", "True or false?", "p3"], ["matching", "Match", "p4"]];
function sheet(l, key, ink) {
  const list = key ? l.worksheet.teacher_key.map((k, i) => ({ ...l.worksheet.student[i], ans: k.answer })) : l.worksheet.student;
  const answer = x => x.kind === "matching" ? `<div>${x.ans.map(a => `${esc(a.left)} → ${esc(a.right)}`).join("<br>")}</div>` : `<div style="color:#0a6b3d">✓ ${esc(x.ans === true ? "True" : x.ans === false ? "False" : x.ans)}</div>`;
  const blank = x => ({
    multiple_choice: () => `<div class="o" style="flex-direction:column">${x.options.map(o => `<i>${esc(o)}</i>`).join("")}</div>`,
    true_false: () => `<div class="o"><i>True</i><i>False</i></div>`, fill_blank: () => "",
    matching: () => `<table>${x.left.map((a, i) => `<tr><td>${esc(a)}</td><td><span class="dot"></span></td><td><span class="dot"></span></td><td>${esc(x.right[i])}</td></tr>`).join("")}</table>`
  })[x.kind]();
  return `<article class="sheet ${ink ? "ink" : ""}" lang="en"><div class="sign" style="background-image:url(${art(l.art)})"><div class="plank"><b>${esc(l.title)}</b><span>${key ? "Teacher answer key" : "Discover • Learn • Grow"}</span></div></div>
  ${key ? "<div style='height:3mm'></div>" : `<div class="fields"><span>Name:</span><span>Class:</span><span>Date:</span></div>`}<div class="panels">${KINDS.map(([k, title, c]) => {
    const items = list.filter(x => x.kind === k);
    return items.length ? `<section class="panel ${c}"><h4>${title}</h4><ol>${items.map(x => `<li><b>${x.number}</b>${esc(k === "fill_blank" ? x.prompt.replace("______", "______________") : x.prompt)}${key ? answer(x) : blank(x)}</li>`).join("")}</ol></section>` : "";
  }).join("")}</div><div class="bye"><img src="${art("shosho")}" alt="">Keep exploring, scientist! • EduCraft AI</div></article>`;
}
function printView(l) {
  const pick = (id, name, opts, v) => `<label class="f">${t(name)}<select id="${id}">${opts.map(o => `<option value="${esc(o[0])}" ${o[0] === v ? "selected" : ""}>${esc(o[2] ? o[1] : t(o[1]))}</option>`).join("")}</select></label>`;
  const html = `${l ? "" : `${back()}<h1>${t("Print Studio")}</h1>`}<div class="card noprint" style="display:grid;gap:14px;margin-bottom:16px"><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px">
    ${pick("pl", "Lesson", LESSONS.map(x => [x.id, x.title, 1]), (l || LESSONS[0]).id)}${pick("pk", "Resource", [["s", "Worksheet"], ["k", "Teacher answer key"]], "s")}${pick("pp", "Paper", [["A4", "A4", 1], ["letter", "US Letter", 1]], "A4")}${pick("pi", "Edition", [["c", "Color"], ["i", "Ink saver"]], "c")}</div>
    <div class="row">${DATA.mode === "preview" ? `<p class="note">Printing works in the full version, not in this preview.</p>` : `<button class="btn go" id="pb" type="button">${icon("printer")}${t("Print or save PDF")}</button>`}</div></div><div class="sheetbox" id="ps" tabindex="0"></div>`;
  if (l) $("#body").innerHTML = html; else main.innerHTML = `<div class="wrap">${html}</div>`;
  // Largest text that still fits one page, then scale the preview to the screen.
  const fit = () => {
    const s = $(".sheet"), b = $("#ps"); if (!s) return;
    s.style.zoom = 1;
    const page = ($("#pp").value === "A4" ? 275 : 257) * 96 / 25.4;
    let size = 15.5; do { size -= .5; s.style.fontSize = size + "pt"; } while (s.scrollHeight > page && size > 9);
    s.style.setProperty("--page", s.scrollHeight > page ? "0" : page + "px");
    s.style.zoom = Math.min(1, (b.clientWidth - 28) / 703);
  };
  const draw = () => {
    $("#ps").innerHTML = sheet(LESSONS.find(x => x.id === $("#pl").value), $("#pk").value === "k", $("#pi").value === "i");
    let st = document.getElementById("page"); if (!st) { st = document.createElement("style"); st.id = "page"; document.head.append(st); }
    st.textContent = `@page{size:${$("#pp").value === "A4" ? "A4" : "letter"};margin:10mm 12mm}`; fit();
  };
  $$("select").forEach(s => s.addEventListener("change", draw)); on("#pb", () => window.print()); draw(); addEventListener("resize", fit); document.fonts?.ready.then(fit);
}

function route() {
  const h = decodeURIComponent(location.hash.slice(1)) || "home";
  document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  const section = h.startsWith("lesson-") ? "home" : h;
  document.getElementById("nav").innerHTML = [["home", "Explore", "compass"], ["library", "My Library", "book-open"], ["print", "Print Studio", "printer"], ["friends", "Friends", "sparkles"], ["about", "About", "info"]]
    .map(n => `<a href="#${n[0]}" ${n[0] === section ? 'aria-current="page"' : ""}>${icon(n[2])}${t(n[1])}</a>`).join("");
  document.getElementById("lang").innerHTML = `${icon("globe")}${lang === "ar" ? "English" : "العربية"}`;
  document.querySelector("footer a").textContent = t("About & privacy");
  const id = h.startsWith("lesson-") ? h.slice(7) : "", tail = id.match(/^(.+)-(play|quiz|print)$/);
  const whole = LESSONS.find(x => x.id === id), l = whole || (tail && LESSONS.find(x => x.id === tail[1]));
  if (l) lessonView(l, whole ? "study" : tail[2]); else (VIEWS[h] || VIEWS.home)();
  scrollTo(0, 0);
}
document.getElementById("lang").addEventListener("click", () => { lang = lang === "ar" ? "en" : "ar"; store.set("lang", lang); route(); });
addEventListener("hashchange", () => { route(); main.focus({ preventScroll: true }); });
addEventListener("DOMContentLoaded", route);
