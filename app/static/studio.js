"use strict";
/* Adult tools. Active only when the page is served by `python -m app studio`. */
if (DATA.mode === "studio") {
  const post = async (path, body) => {
    const raw = body instanceof Blob;
    const r = await fetch("/api/" + path, { method: "POST", headers: { "X-EduCraft": "studio", ...(raw ? {} : { "Content-Type": "application/json" }) }, body: raw ? body : JSON.stringify(body) });
    const d = await r.json(); if (!r.ok) throw new Error(d.error || "Something went wrong"); return d;
  };
  const show = (el, e) => { el.innerHTML = `<p class="err" role="alert">${esc(e.message)}</p>`; };
  const busy = async (b, text, f) => { const old = b.innerHTML; b.disabled = true; b.textContent = text; try { await f(); } finally { b.disabled = false; b.innerHTML = old; } };
  const w = { pages: [], draft: null, ok: false };
  addEventListener("beforeunload", e => { if (w.pages.length || w.draft) e.preventDefault(); });

  window.studioCreate = () => w.draft ? step3() : w.pages.length ? step2() : step1();

  function step1() {
    main.innerHTML = `<div class="wrap">${back()}<h1>Create a learning adventure</h1><div class="card" style="display:grid;gap:16px"><h2>1. Add 1–30 photos</h2>
    <p>One flat page per photo, in good light. Photos are read on this computer and are not kept.</p>
    <label class="drop">${icon("image-plus")}<b>Choose photos</b><span>JPEG, PNG or WebP, up to 25 MB each</span><input id="files" type="file" accept="image/jpeg,image/png,image/webp" multiple></label>
    <label class="check"><input id="adult" type="checkbox"><span>I am an adult, and I may use these pages for this lesson.</span></label>
    <div class="row"><button class="btn go" id="read" type="button">Read pages</button></div><div id="msg" role="status"></div></div></div>`;
    on("#read", b => busy(b, "Reading…", async () => {
      const files = [...$("#files").files], msg = $("#msg");
      try {
        if (!files.length || files.length > 30) throw new Error("Choose 1 to 30 photos.");
        if (!$("#adult").checked) throw new Error("Tick the adult box first.");
        for (const [i, f] of files.entries()) {
          msg.textContent = `Reading page ${i + 1} of ${files.length}…`;
          w.pages.push({ url: URL.createObjectURL(f), ...await post("read", f) });
        }
        step2();
      } catch (e) { w.pages = []; show(msg, e); }
    }));
  }

  function step2() {
    main.innerHTML = `<div class="wrap">${back()}<h1>2. Check the words</h1><p class="note">Compare each page with its photo. Fix mistakes, remove handwriting and picture labels, and add any missing line. Yellow lines need a closer look.</p>
    ${w.pages.map((p, n) => `<section class="card review" data-p="${n}"><img src="${p.url}" alt="Photo of page ${n + 1}"><div><h2>Page ${n + 1}</h2><div class="lines" style="margin-top:10px"></div>
      <div class="row"><button class="btn add" type="button">${icon("plus")}Add a line</button></div>${p.set_aside.length ? `<details><summary>Set aside: probably the facing page (${p.set_aside.length})</summary>${p.set_aside.map(x =>
        `<button class="btn put" type="button" style="margin:4px">${icon("plus")}${esc(x)}</button>`).join("")}</details>` : ""}</div></section>`).join("")}
    <div class="card" style="display:grid;gap:14px"><label class="f">Lesson title<input id="title" type="text" maxlength="60" value="${esc(w.title || "")}" placeholder="For example: Plants"></label>
    <label class="check"><input id="seen" type="checkbox"><span>I compared every page with its photo.</span></label>
    <div class="row"><button class="btn" id="over" type="button">Start again</button><button class="btn go" id="sug" type="button">Suggest a lesson</button></div><div id="msg" role="status"></div></div></div>`;
    $$("[data-p]").forEach((el, n) => {
      const p = w.pages[n], box = $(".lines", el);
      const draw = () => {
        box.innerHTML = p.lines.map(x => `<div class="line ${x.check ? "check" : ""}"><input type="text" value="${esc(x.text)}" aria-label="Line of text"><button class="x" type="button" aria-label="Remove line">${icon("x")}</button></div>`).join("");
        $$("input", box).forEach((e, i) => e.addEventListener("input", () => { p.lines[i].text = e.value; }));
        $$(".x", box).forEach((e, i) => e.addEventListener("click", () => { p.lines.splice(i, 1); draw(); }));
      };
      draw();
      $(".add", el).addEventListener("click", () => { p.lines.push({ read: "", text: "" }); draw(); $$("input", box).at(-1).focus(); });
      $$(".put", el).forEach(b => b.addEventListener("click", () => { p.lines.push({ read: "", text: b.textContent.trim() }); b.remove(); draw(); }));
    });
    $("#title").addEventListener("input", e => { w.title = e.target.value; });
    on("#over", () => { w.pages = []; w.title = ""; step1(); });
    on("#sug", b => busy(b, "Thinking…", async () => {
      try {
        if (!$("#seen").checked) throw new Error("Compare every page with its photo, then tick the box.");
        const lines = w.pages.flatMap(p => p.lines).filter(x => x.text.trim());
        const d = await post("suggest", { title: w.title || "", text: lines.map(x => x.text).join("\n"), corrections: lines.filter(x => x.read && x.read !== x.text).map(x => ({ before: x.read, after: x.text })) });
        w.draft = { ...d, question: `What will we discover about ${d.title}?`, asker: "khokha", educator_notes: d.hints.map(h => h.note + (h.source ? ` Source: ${h.source}` : "")) };
        step3(); scrollTo(0, 0);
      } catch (e) { show($("#msg"), e); }
    }));
  }

  const ARTS = ["plants", "animals", "space", "body", "earth", "states", "cactus", "camouflage", "healthy", "moon", "evening", "ice", "planets", "plants2", "animals2", "hero"];
  function step3() {
    const d = w.draft;
    main.innerHTML = `<div class="wrap">${back()}<h1>3. Check the lesson</h1>
    ${d.leftovers?.length ? `<div class="note"><b>Not used, because these are not full sentences:</b> ${d.leftovers.map(esc).join(" · ")}</div>` : ""}
    ${d.educator_notes.length ? `<div class="note" style="background:#fff6df"><b>Notes for you, not for the child</b><ul>${d.educator_notes.map(n => `<li>${esc(n)}</li>`).join("")}</ul></div>` : ""}
    <div class="card" style="display:grid;gap:14px"><div class="grid" style="gap:14px"><label class="f">Title<input id="title" type="text" maxlength="60" value="${esc(d.title)}"></label><label class="f">Opening question<input id="question" type="text" maxlength="120" value="${esc(d.question)}"></label>
      <label class="f">What the child will learn<input id="goal" type="text" maxlength="200" value="${esc(d.goal || "")}"></label><label class="f">Picture<select id="art">${ARTS.map(a => `<option ${a === d.art ? "selected" : ""}>${a}</option>`).join("")}</select></label></div><img id="pic" src="${art(d.art)}" alt="" style="border-radius:16px;max-height:220px"></div>
    <h2>Shosho says</h2>${d.scenes.map((s, i) => `<div class="card" style="display:grid;gap:10px" data-s="${i}"><div class="row"><b>${i + 1}</b><input type="text" maxlength="80" value="${esc(s.heading)}" aria-label="Scene title" style="flex:1"><button class="x" type="button" aria-label="Remove scene">${icon("trash-2")}</button></div>
      <textarea rows="3" maxlength="600" aria-label="Scene text">${esc(s.text)}</textarea></div>`).join("")}
    <h2>Match the clues</h2><div class="card" style="display:grid;gap:8px">${d.pairs.map((p, i) => `<div class="line" data-m="${i}"><input type="text" value="${esc(p.term)}" aria-label="Word"><input type="text" value="${esc(p.match)}" aria-label="Clue"><button class="x" type="button" aria-label="Remove pair">${icon("trash-2")}</button></div>`).join("") || "<p>No pairs were found. Add two or more for the matching game.</p>"}<div class="row"><button class="btn" id="addp" type="button">${icon("plus")}Add a pair</button></div></div>
    <h2>Questions</h2><p>Remove any question that is unclear. Make sure every wrong answer is really wrong.</p>${d.exercises.map((e, i) => `<div class="ex" data-e="${i}"><div class="row"><b>${{ multiple_choice: "Choose", true_false: "True or false", fill_blank: "Fill the gap" }[e.kind]}</b><button class="x" type="button" aria-label="Remove question" style="margin-inline-start:auto">${icon("trash-2")}</button></div>
      <input type="text" class="pr" value="${esc(e.prompt)}" aria-label="Question">${e.kind === "multiple_choice" ? e.options.map((o, j) => `<label class="row"><input type="radio" name="a${i}" value="${j}" ${j === e.answer ? "checked" : ""} aria-label="Correct answer"><input type="text" class="op" value="${esc(o)}" aria-label="Answer ${j + 1}" style="flex:1"></label>`).join("")
        : e.kind === "true_false" ? `<select class="an" aria-label="Correct answer"><option value="true" ${e.answer ? "selected" : ""}>True</option><option value="false" ${e.answer ? "" : "selected"}>False</option></select>` : `<input type="text" class="an" value="${esc(e.answer)}" aria-label="Correct answer">`}</div>`).join("")}
    <div class="card" style="display:grid;gap:14px"><label class="check"><input id="appr" type="checkbox"><span>I checked the text, answers and notes. This lesson is ready for a child.</span></label>
      <div class="row"><button class="btn" id="bk" type="button">Back to the words</button><button class="btn go" id="pub" type="button">Make the lesson</button></div><div id="msg" role="status"></div></div></div>`;
    for (const f of ["title", "question", "goal", "art"]) $("#" + f).addEventListener("input", e => { d[f] = e.target.value; if (f === "art") $("#pic").src = art(d.art); });
    $$("[data-s]").forEach((el, i) => { $("input", el).addEventListener("input", e => { d.scenes[i].heading = e.target.value; }); $("textarea", el).addEventListener("input", e => { d.scenes[i].text = e.target.value; }); $(".x", el).addEventListener("click", () => {
      if (d.scenes.length <= 2) return show($("#msg"), new Error("A lesson needs at least two scenes."));
      d.scenes.splice(i, 1); d.exercises = d.exercises.filter(x => x.claim_index !== i).map(x => ({ ...x, claim_index: x.claim_index > i ? x.claim_index - 1 : x.claim_index })); step3(); }); });
    $$("[data-m]").forEach((el, i) => { const [a, b] = $$("input", el); a.addEventListener("input", () => { d.pairs[i].term = a.value; }); b.addEventListener("input", () => { d.pairs[i].match = b.value; }); $(".x", el).addEventListener("click", () => { d.pairs.splice(i, 1); step3(); }); });
    on("#addp", () => { d.pairs.push({ term: "", match: "" }); step3(); });
    $$("[data-e]").forEach((el, i) => {
      const e = d.exercises[i]; $(".pr", el).addEventListener("input", x => { e.prompt = x.target.value; });
      $$(".op", el).forEach((o, j) => o.addEventListener("input", () => { e.options[j] = o.value; })); $$("[type=radio]", el).forEach(r => r.addEventListener("change", () => { e.answer = +r.value; }));
      $(".an", el)?.addEventListener("input", x => { e.answer = e.kind === "true_false" ? x.target.value === "true" : x.target.value; });
      $(".x", el).addEventListener("click", () => { d.exercises.splice(i, 1); step3(); });
    });
    on("#bk", () => { if (!w.pages.length) return show($("#msg"), new Error("The photos of a saved lesson are not kept.")); w.draft = null; step2(); });
    on("#pub", b => busy(b, "Shosho is recording…", async () => {
      try {
        if (!$("#appr").checked) throw new Error("Check the lesson, then tick the box.");
        const r = await post("publish", { id: w.id, adult: true, permission: true, draft: { ...d, approved_by_adult: true } });
        w.pages = []; w.draft = null; w.id = undefined; w.title = ""; location.hash = "lesson-" + r.id; location.reload();
      } catch (e) { show($("#msg"), e); }
    }));
  }

  window.manageLessons = (el, mine) => {
    if (!mine.length) return;
    el.innerHTML = `<div class="card" style="display:grid;gap:10px"><h3>Manage my lessons</h3>${mine.map(l => `<div class="row"><b style="flex:1 1 160px">${esc(l.title)}</b><span>${l.revisions} saved version${l.revisions > 1 ? "s" : ""}${l.rating ? ` · ${l.rating.average} ★ (${l.rating.count})` : ""}</span>
      <a class="btn" href="pack/${esc(l.id)}.zip" download>${icon("download")}Offline pack</a><button class="btn del" data-id="${esc(l.id)}" type="button">${icon("trash-2")}Delete</button></div>`).join("")}<div id="mm" role="status"></div></div>`;
    $$(".del", el).forEach(b => b.addEventListener("click", async () => {
      if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = "Delete forever? Tap again"; return; }
      try { await post("delete", { id: b.dataset.id }); location.reload(); } catch (e) { show($("#mm", el), e); }
    }));
  };
  window.rateLesson = (el, l) => {
    let part = "content";
    el.innerHTML = `<details lang="en" dir="ltr"><summary>For the adult: rate this lesson</summary><div class="row"><select aria-label="Part" style="width:auto">${["content", "audio", "games", "quiz", "art", "print", "layout"].map(x => `<option>${x}</option>`).join("")}</select>
      <span class="stars">${[1, 2, 3, 4, 5].map(n => `<button type="button" aria-label="${n} stars">${icon("star")}</button>`).join("")}</span><span role="status"></span></div></details>`;
    $("select", el).addEventListener("change", e => { part = e.target.value; });
    $$(".stars button", el).forEach((b, i, all) => b.addEventListener("click", async () => {
      all.forEach((x, j) => x.classList.toggle("on", j <= i));
      try { await post("rate", { id: l.id, stars: i + 1, component: part }); $("[role=status]", el).textContent = "Saved. Thank you!"; } catch (e) { show($("[role=status]", el), e); }
    }));
  };
}
