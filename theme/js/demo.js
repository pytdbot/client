{
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const wait = (ms) => new Promise((done) => setTimeout(done, ms));
  const make = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  // Run once when an element is first in view
  const whenSeen = (element, run, threshold = 0.35) => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          observer.disconnect();
          run();
        }
      },
      { threshold },
    );
    observer.observe(element);
  };

  // The logo: typing dots become the eyes of a bot, then the name comes out of it

  const logo = document.querySelector(".top .wordmark");
  let introduced = false;
  try {
    introduced = sessionStorage.getItem("introduced");
    sessionStorage.setItem("introduced", "1");
  } catch {}

  if (logo && document.documentElement.classList.contains("on-home") && !still.matches && !introduced) {
    const svg = "http://www.w3.org/2000/svg";
    const eyes = logo.querySelector(".eyes");
    const letters = [...logo.querySelectorAll(".letters path")];
    const dots = [40, 68, 96].map((x) => {
      const dot = document.createElementNS(svg, "circle");
      dot.setAttribute("cx", x);
      dot.setAttribute("cy", 68);
      dot.setAttribute("r", 10);
      logo.querySelector(".head").append(dot);
      return dot;
    });
    const spring = getComputedStyle(document.documentElement).getPropertyValue("--spring").trim();
    const ease = CSS.supports("transition-timing-function", spring) ? spring : "ease-out";
    const typing = 1100;

    eyes.style.opacity = 0;
    dots.forEach((dot, index) => {
      dot.style.fill = "var(--night)";
      dot.animate(
        [{ transform: "none" }, { transform: "translateY(-22px)", offset: 0.3 }, { transform: "none", offset: 0.6 }, { transform: "none" }],
        { duration: 550, iterations: 2, delay: index * 90, easing: "ease-in-out" },
      );
    });
    letters.forEach((letter, index) =>
      letter.animate(
        [{ transform: `translateX(${-150 - index * 70}px)`, opacity: 0 }, { opacity: 1, offset: 0.35 }, { transform: "none", opacity: 1 }],
        { duration: 700, delay: typing + 260 + index * 55, easing: ease, fill: "backwards" },
      ),
    );
    setTimeout(async () => {
      const goals = [12, 24];
      await Promise.all(
        dots.map((dot, index) => {
          const to = index < 2 ? `translate(${goals[index]}px, -2px) scale(0.75, 1.7)` : "scale(0)";
          return dot.animate([{ transform: "none" }, { transform: to }], { duration: 260, easing: "ease-in", fill: "forwards" }).finished;
        }),
      );
      for (const dot of dots) dot.remove();
      eyes.style.opacity = "";
      eyes.animate([{ transform: "scaleY(1)" }, { transform: "scaleY(1.2)" }, { transform: "none" }], { duration: 240 });
    }, typing + 120);
    for (const dot of dots) {
      dot.style.transformBox = "fill-box";
      dot.style.transformOrigin = "center";
    }
  }

  // The bot looks at the pointer, and at the chat when something happens in it

  const bot = document.querySelector(".bot");
  const lookAt = (x, y) => {
    if (!bot || still.matches) return;
    const box = bot.getBoundingClientRect();
    const dx = x - (box.left + box.width * 0.53);
    const dy = y - (box.top + box.height * 0.38);
    const far = Math.hypot(dx, dy) || 1;
    const reach = Math.min(1, far / 260);
    bot.querySelector(".look").style.transform = `translate(${(dx / far) * 13 * reach}px, ${(dy / far) * 15 * reach}px)`;
  };
  if (bot && matchMedia("(hover: hover)").matches) {
    let queued = false;
    addEventListener(
      "pointermove",
      ({ clientX, clientY }) => {
        if (queued) return;
        queued = true;
        requestAnimationFrame(() => {
          queued = false;
          lookAt(clientX, clientY);
        });
      },
      { passive: true },
    );
  }

  // Install command

  for (const button of document.querySelectorAll(".install-copy")) {
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(button.dataset.copy);
        button.textContent = "Copied";
      } catch {
        button.textContent = "Copy failed";
      }
      setTimeout(() => (button.textContent = "Copy"), 1500);
    });
  }

  // Stage: play what the recorder wrote down

  const stage = document.querySelector(".stage");
  if (stage) {
    const scenes = JSON.parse(stage.querySelector(".scenes").textContent);
    const log = stage.querySelector(".chat-log");
    const draft = stage.querySelector(".draft");
    const state = stage.querySelector(".chat-state");
    const replay = stage.querySelector(".replay");
    const status = { Typing: "typing…", UploadingPhoto: "sending a photo…" };
    const fountain =
      `<svg viewBox="0 0 240 170" role="img" aria-label="King Fahd's Fountain at night"><path fill="#12405c" d="M0 0h240v170H0z"/><path fill="#ffd23f" d="M60 24a19 19 0 1 0 14 32A21 21 0 0 1 60 24z"/><path fill="#0c2a3d" d="M0 130v-13h10v-9h13v6h9v-20h9v20h8v5h15v-9h11v11h14v9zm196 0v-15h9v-25l5-9 5 9v25h7v-9h9v7h9v17z"/><path fill="#ffd23f" d="M14 113h3v3h-3zm21-13h3v3h-3zm0 9h3v3h-3zm33 7h3v3h-3zm140-19h3v3h-3zm0 10h3v3h-3zm18 6h3v3h-3z"/><g class="jet"><path fill="#9ad8fb" opacity=".4" d="M150 130c0-44 0-78 4-104 12-10 25-2 31 16 8 24 10 54 13 88z"/><path fill="#9ad8fb" opacity=".6" d="M150 118c0-40 0-70 3-93 11-9 21-3 25 11 6 20 7 44 9 70-5-18-8-30-13-38 0 20 1 34 2 52-6-20-9-34-13-46-3 14-6 28-13 44z"/><path fill="#fff" d="M147 130c0-42 0-74 2-102-3-2-3-7 1-8 0-6 7-8 10-4 5-3 11 1 11 6 5 2 6 8 4 12 2 8 2 15 1 24-2-8-4-13-7-17 0 10-1 18-3 27-1-10-3-18-6-24-4 24-6 52-7 86z"/></g><path fill="#0c1c27" d="M0 130h240v40H0z"/><path fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".5" d="M136 138h30m-22 8h19m-24 8h12m6 7h9"/><path fill="#fff" d="M58 146V98q24 20 27 42z"/><path fill="#3db5f2" d="M34 144q26 9 60-4-5 18-16 18H47q-9 0-13-14z"/></svg>`;
    let scene;
    let name;
    let turn = 0;
    let started = false;

    class Interrupted extends Error {}

    const code = () => stage.querySelector(`#stage-${name}`);

    function light(first, last) {
      const panel = code();
      for (const line of panel.querySelectorAll(".ln.on")) line.classList.remove("on");
      if (!first) return;
      const lines = [...panel.querySelectorAll(".ln")].filter(({ dataset }) => dataset.n >= first && dataset.n <= last);
      if (!lines.length) return;
      for (const line of lines) line.classList.add("on");
      const top = lines[0].offsetTop - panel.offsetTop;
      const bottom = top + lines.length * lines[0].offsetHeight;
      const height = panel.clientHeight;
      if (top < panel.scrollTop + 20 || bottom > panel.scrollTop + height - 20) {
        panel.scrollTo({ top: Math.max(0, (top + bottom - height) / 2), behavior: still.matches ? "auto" : "smooth" });
      }
    }

    const toEnd = () => log.scrollTo({ top: log.scrollHeight, behavior: still.matches ? "auto" : "smooth" });

    function fill(node, message) {
      node.replaceChildren();
      if (message.forwarded) {
        const bubble = make("div", "bubble");
        bubble.append(make("span", "from", "Forwarded to Saved Messages"), scene.before);
        node.append(bubble);
      } else {
        const bubble = make("div", "bubble");
        if (message.photo) {
          bubble.classList.add("media");
          bubble.innerHTML = fountain;
          bubble.append(make("span", "", message.text));
        } else if (message.html) {
          // Recorded from docs/snippets, never what a visitor typed
          bubble.innerHTML = message.html;
          for (const box of bubble.querySelectorAll("input")) box.disabled = true;
        } else if (message.file) {
          bubble.classList.add("document");
          const about = make("div");
          about.append(make("b", "", message.file), make("small", "", `${(message.size / 1024).toFixed(1)} KB`));
          bubble.append(make("i", "", message.file.split(".").at(-1).toUpperCase()), about);
        } else if (message.link) {
          const [start, end] = message.link;
          bubble.append(message.text.slice(0, start), make("span", "mention", message.text.slice(start, end)), message.text.slice(end));
        } else {
          bubble.append(message.text);
        }
        if (message.edited) bubble.append(make("span", "edited", "edited"));
        node.append(bubble);
      }
      if (message.keyboard) {
        const keys = make("div", "keys");
        for (const row of message.keyboard) {
          const line = make("div");
          for (const { text, data } of row) {
            const button = make("button", "", text);
            button.type = "button";
            button.addEventListener("click", () => begin(() => run(data)));
            line.append(button);
          }
          keys.append(line);
        }
        node.append(keys);
      }
    }

    function show(message, mine) {
      const node = make("div", mine ? "msg mine" : "msg");
      if (message.id) node.dataset.id = message.id;
      fill(node, message);
      log.append(node);
      toEnd();
      return node;
    }

    // Every pause ends the run when the visitor started another one
    async function pause(ms) {
      const mine = turn;
      await wait(still.matches ? 0 : ms);
      if (mine !== turn) throw new Interrupted();
    }

    function begin(play) {
      turn += 1;
      light();
      log.querySelector(".typing")?.remove();
      log.querySelector(".toast")?.remove();
      state.textContent = scene.account ? "last seen recently" : "bot";
      draft.textContent = "";
      play().catch((error) => {
        if (!(error instanceof Interrupted)) throw error;
      });
    }

    async function run(key) {
      const chat = log.getBoundingClientRect();
      let dots;
      for (const event of scene.runs[key]) {
        if (event.lines) {
          light(...event.lines);
          await pause(300);
        } else if (event.action) {
          state.textContent = status[event.action] ?? "typing…";
          dots = make("div", "typing");
          dots.append(make("i"), make("i"), make("i"));
          log.append(dots);
          toEnd();
          await pause(1100);
        } else if (event.toast) {
          const toast = make("div", "toast", event.toast);
          log.append(toast);
          toEnd();
          await pause(2200);
          toast.remove();
        } else {
          dots?.remove();
          dots = undefined;
          state.textContent = scene.account ? "last seen recently" : "bot";
          if (event.edit) {
            const node = log.querySelector(`[data-id="${event.edit.id}"]`);
            fill(node, { ...event.edit, edited: scene.account });
            toEnd();
          } else {
            show(event.send, scene.account);
          }
          lookAt(chat.left + chat.width / 2, chat.bottom);
          if (bot && !still.matches) {
            bot.classList.remove("nod");
            void bot.getBoundingClientRect();
            bot.classList.add("nod");
          }
          await pause(420);
        }
      }
      light();
    }

    async function play() {
      log.replaceChildren();
      code().scrollTop = 0;
      if (scene.before) show({ text: scene.before }, false);
      await pause(500);
      let id = 1;
      for (const input of scene.inputs) {
        const text = input.file ?? input;
        if (!still.matches) {
          for (let end = 1; end <= text.length && !input.file; end += 1) {
            draft.textContent = text.slice(0, end);
            await pause(34);
          }
          await pause(300);
        }
        draft.textContent = "";
        show(input.file ? input : { text, id: scene.account ? 2 : undefined }, true);
        id += 1;
        await pause(450);
        await run(text);
        await pause(900);
      }
      for (const label of scene.press ?? []) {
        const button = [...log.querySelectorAll(".keys button")].find(({ textContent }) => textContent === label);
        await pause(500);
        button.classList.add("pressed");
        await pause(260);
        button.classList.remove("pressed");
        const data = scene.pressed.shift();
        await run(data);
      }
    }

    // The presses that play by themselves, as callback data
    function dataFor(current) {
      const found = [];
      let events = current.runs[current.inputs[0]];
      for (const label of current.press ?? []) {
        const message = events.findLast((event) => event.send || event.edit);
        const { data } = (message.send ?? message.edit).keyboard.flat().find(({ text }) => text === label);
        found.push(data);
        events = current.runs[data];
      }
      return found;
    }

    function open(next) {
      name = next;
      scene = { ...scenes[name], pressed: dataFor(scenes[name]) };
      stage.querySelector(".chat-name").textContent = scene.chat;
      stage.querySelector(".face").textContent = scene.chat[0];
      if (started) begin(play);
    }

    stage.addEventListener("tab", ({ detail }) => {
      started = true;
      open(detail);
    });
    replay.addEventListener("click", () => {
      started = true;
      open(name);
    });
    open(Object.keys(scenes)[0]);
    state.textContent = "bot";
    whenSeen(stage, () => {
      if (started) return;
      started = true;
      setTimeout(() => open(name), introduced || still.matches ? 200 : 1500);
    }, 0.15);
  }

  // One file, sent through the Bot API and through Pytdbot

  const sender = document.querySelector(".send");
  if (sender) {
    const ways = [...sender.querySelectorAll(".way")];
    let turn = 0;

    async function upload(way, name, size, mine) {
      const fits = size <= Number(way.dataset.limit);
      const result = way.querySelector(".way-result");
      const show = (state, text) => {
        way.classList.remove("sending", "sent", "failed");
        void way.offsetWidth;
        way.classList.add(state);
        way.setAttribute("aria-busy", state === "sending");
        result.textContent = text;
      };
      way.querySelector(".bubble b").textContent = name;
      way.querySelector("small").textContent = `${size} MB`;
      if (!still.matches) {
        show("sending", "Sending…");
        // Larger files take longer, and a refused one never gets far
        const time = fits ? 500 + 32 * Math.sqrt(size) : 700;
        const start = performance.now();
        for (let part = 0; part < 1; ) {
          await new Promise(requestAnimationFrame);
          if (mine !== turn) return;
          part = Math.min(1, Math.max(0, performance.now() - start) / time);
          way.style.setProperty("--done", part * (fits ? 1 : 0.12));
        }
      }
      show(fits ? "sent" : "failed", fits ? "Sent" : "Too large, not sent");
    }

    const send = () => {
      const { value, dataset } = sender.querySelector("input:checked");
      turn += 1;
      for (const way of ways) upload(way, dataset.name, Number(value), turn);
    };
    sender.addEventListener("change", send);
    if (!still.matches) whenSeen(sender, () => turn || send(), 0.6);
  }

  // Editor: complete a method as an editor does

  const editor = document.querySelector(".editor");
  if (editor) {
    const base = document.body.dataset.base;
    const input = editor.querySelector("input");
    const list = editor.querySelector(".complete");
    const about = editor.querySelector(".complete-doc");
    let methods;
    let touched = false;

    const load = () =>
      (methods ??= fetch(`${base}/search/reference.json`)
        .then((response) => response.json())
        .then(({ entries }) => entries.filter(([, kind]) => kind === "method")));

    async function complete() {
      const query = input.value.trim().toLowerCase().replaceAll("_", "");
      const all = await load();
      if (query !== input.value.trim().toLowerCase().replaceAll("_", "")) return;
      const found = [
        ...all.filter(([name]) => name.toLowerCase().startsWith(query)),
        ...all.filter(([name]) => name.toLowerCase().indexOf(query) > 0),
      ].slice(0, 6);
      list.replaceChildren(
        ...found.map(([name], index) => {
          const item = make("li", index ? "" : "on");
          const link = make("a");
          link.href = `${base}/reference/functions/${name}/`;
          const at = name.toLowerCase().indexOf(query);
          link.append(name.slice(0, at), make("mark", "", name.slice(at, at + query.length)), name.slice(at + query.length));
          item.append(link);
          return item;
        }),
      );
      about.textContent = found.length ? `${found[0][2].replace(/…$/, "…")}` : `TDLib has no method with “${input.value}” in its name.`;
    }

    input.addEventListener("input", () => {
      touched = true;
      complete();
    });
    input.addEventListener("keydown", (event) => {
      if (event.key === "Enter") list.querySelector(".on a")?.click();
    });
    whenSeen(editor, async () => {
      await load();
      const text = input.value;
      if (!still.matches) {
        for (let end = 3; end <= text.length && !touched; end += 1) {
          input.value = text.slice(0, end);
          complete();
          await wait(95);
        }
      }
      if (!touched) complete();
    });
  }
}
