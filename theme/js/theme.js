{
  const base = document.body.dataset.base;
  const root = document.documentElement;

  // Theme

  document.querySelector(".theme-toggle").addEventListener("click", () => {
    const dark = root.dataset.theme
      ? root.dataset.theme === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    const change = () => (root.dataset.theme = dark ? "light" : "dark");
    if (document.startViewTransition && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
      document.startViewTransition(change);
    } else {
      change();
    }
    try {
      localStorage.setItem("theme", dark ? "light" : "dark");
    } catch {}
  });

  // The intro of the logo: a paper plane flies in and becomes the t

  const logo = document.querySelector(".top .wordmark");
  const intro = logo.querySelector(".head").getAnimations()[0];
  if (intro) {
    // The same points on the outline of the plane and of the t
    const plane = "381.4 3.2 380.8 7.5 377.8 27.3 369.8 74 369.4 76.2 368.8 78.8 366.6 84.7 362.8 88.2 362.1 88.4 359.4 88.7 357.3 88.4 356.1 88.1 349.9 85 348.1 83.8 321.7 65.9 312.1 59.4 311.7 58.9 308.6 54.3 308.6 53.3 309 51.3 312.4 46.8 314.5 44.7 321.9 37.7 329 31 336.4 24 343.4 17.3 350.1 10.4 350.4 9.9 350.9 8.6 350.1 6.9 347.8 6.8 345.9 7.9 310.6 31.2 299.7 38.6 295.3 41.5 287.4 45.1 283.3 45.6 276.2 44.5 269.9 42.8 257.3 38.8 253.7 37.2 251.6 35 251.7 32 254.6 29.2 260.3 26.4 280.9 17.4 310.2 4.8 328 -2.8 349.9 -11.8 364.8 -17.7 372.9 -20.2 376.8 -20.7 380.5 -19.8 382.7 -17.3 383.2 -11.6".split(" ");
    const letter = "358 36 353.3 36 332 36 332 86.5 332.3 88.9 333 91.6 336.6 97.2 341.2 100.5 341.9 100.8 344.7 101.6 346.9 102 348.3 102 355.7 102 358 102 358 136 345.6 135.9 345 135.9 339 135.2 338 135 335.8 134.5 330.1 132.7 327.1 131.4 317.8 125.8 310.2 118.8 304 109.8 300.1 100.3 298.2 90.2 298.1 89.6 298 88.1 298 86 298 83.4 298 81.2 298 36 284 36 284 30.4 284 21.1 284 16.7 284 9 284 2 298 2 298 -2.3 298 -5.6 298 -8.9 298 -13.2 298 -20.1 298 -44 332 -44 332 -23.3 332 2 349 2 358 2 358 6.3 358 10.3 358 13.9 358 20".split(" ");
    const make = (d) => {
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      return path;
    };
    const route = make("M-120-150C40-190 150-120 205 20C232 90 262 92 322 34");
    const length = route.getTotalLength();
    const paper = logo.appendChild(make(""));
    const [sky, ink] = [".head", ".letters"].map((part) => getComputedStyle(logo.querySelector(part)).fill);
    const between = (time, from, to) => Math.min(Math.max((time - from) / (to - from), 0), 1);
    const smooth = (x) => x * x * (3 - 2 * x);
    const draw = () => {
      const time = document.timeline.currentTime - intro.startTime;
      if (time > 2850) return paper.remove();
      const flown = 1 - (1 - between(time, 1350, 2500)) ** 1.7;
      const folded = smooth(between(time, 2500, 2840));
      const { x, y } = route.getPointAtLength(flown * length);
      const [back, front] = [-9, 9].map((step) => route.getPointAtLength(flown * length + step));
      const turn = (Math.atan2(front.y - back.y, front.x - back.x) * 180) / Math.PI + 40;
      const level = 1 - smooth(between(time, 2270, 2500));
      const size = 0.55 + 0.25 * smooth(between(time, 1350, 1640)) + 0.2 * smooth(between(time, 2210, 2500));
      paper.setAttribute("d", `M${plane.map((from, i) => +from + (letter[i] - from) * folded).join(" ")}Z`);
      paper.setAttribute("transform", `translate(${x} ${y}) rotate(${turn * level}) scale(${size}) translate(-322 -34)`);
      paper.style.fill = `color-mix(in srgb, ${ink} ${folded * 100}%, ${sky})`;
      paper.style.opacity = between(time, 1350, 1440);
      requestAnimationFrame(draw);
    };
    intro.ready.then(draw);
  }

  // Code and tables

  for (const block of document.querySelectorAll(".highlight:has(pre):not(.no-copy)")) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "copy";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(block.querySelector("pre").textContent.trimEnd());
        button.textContent = "Copied";
      } catch {
        button.textContent = "Copy failed";
      }
      setTimeout(() => (button.textContent = "Copy"), 1500);
    });
    block.append(button);
  }

  // Let the keyboard scroll what is wider than its box.
  for (const pre of document.querySelectorAll(".highlight pre")) {
    if (pre.scrollWidth > pre.clientWidth) pre.tabIndex = 0;
  }

  for (const table of document.querySelectorAll(".prose table")) {
    const wrapper = document.createElement("div");
    wrapper.className = "table";
    table.replaceWith(wrapper);
    wrapper.append(table);
    if (wrapper.scrollWidth > wrapper.clientWidth) wrapper.tabIndex = 0;
  }

  // Tabs

  for (const group of document.querySelectorAll("[data-tabs]")) {
    const tabs = Array.from(group.querySelectorAll('[role="tab"]'));
    const select = (tab) => {
      for (const other of tabs) {
        const selected = other === tab;
        other.setAttribute("aria-selected", selected);
        other.tabIndex = selected ? 0 : -1;
        document.getElementById(other.getAttribute("aria-controls")).hidden = !selected;
      }
      group.dispatchEvent(new CustomEvent("tab", { detail: tab.dataset.name }));
    };

    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => select(tab));
      tab.addEventListener("keydown", (event) => {
        const next = {
          ArrowRight: tabs[(index + 1) % tabs.length],
          ArrowLeft: tabs.at(index - 1),
          Home: tabs[0],
          End: tabs.at(-1),
        }[event.key];
        if (next) {
          event.preventDefault();
          select(next);
          next.focus();
        }
      });
    });
  }

  // Filter for the long lists of the reference

  const filter = document.querySelector(".filter");
  if (filter) {
    const field = filter.querySelector("input");
    const count = filter.querySelector("output");
    const lists = Array.from(document.querySelectorAll(".entries"), (list) => ({
      list,
      heading: list.previousElementSibling,
      items: Array.from(list.children, (item) => {
        const link = item.firstElementChild;
        const prefix = link.querySelector("i")?.textContent.length ?? 0;
        const full = link.textContent.toLowerCase();
        return { item, full: prefix ? full : "", name: full.slice(prefix) };
      }),
    }));
    const apply = () => {
      const query = field.value.trim().toLowerCase();
      let total = 0;
      for (const { list, heading, items } of lists) {
        let shown = 0;
        for (const { item, name, full } of items) {
          // Every update begins with "update", which only counts once it is typed
          const match = name.includes(query) || (query.length > 2 && full.startsWith(query));
          item.hidden = !match;
          shown += match;
        }
        list.hidden = heading.hidden = !shown;
        total += shown;
      }
      count.textContent = query ? `${total.toLocaleString("en")} found` : "";
    };
    filter.hidden = false;
    field.addEventListener("input", apply);
    if (field.value) apply();
  }

  // Table of contents

  const toc = document.querySelector(".toc");
  if (toc) {
    const entries = Array.from(toc.querySelectorAll("a"), (link) => ({
      link,
      heading: document.getElementById(decodeURIComponent(link.hash.slice(1))),
    })).filter(({ heading }) => heading);
    let active;

    const update = () => {
      const line = Number.parseFloat(getComputedStyle(root).scrollPaddingTop) + 8;
      const atEnd = innerHeight + scrollY >= root.scrollHeight - 2 && scrollY > 0;
      const passed = entries.filter(({ heading }) => heading.getBoundingClientRect().top <= line);
      const current = (atEnd ? entries : passed).at(-1)?.link;
      if (current === active) return;
      active?.classList.remove("active");
      current?.classList.add("active");
      active = current;
      if (current) {
        const top = current.getBoundingClientRect().top - toc.getBoundingClientRect().top;
        if (top < 60 || top > toc.clientHeight - 60) toc.scrollTop += top - toc.clientHeight / 2;
      }
    };
    addEventListener("scroll", update, { passive: true });
    update();
  }

  const here = document.querySelector(".side [aria-current]");
  if (here) {
    const side = here.closest(".side");
    const top = here.getBoundingClientRect().top - side.getBoundingClientRect().top;
    if (top > side.clientHeight - 80) side.scrollTop = top - side.clientHeight / 2;
  }

  // Dialogs

  const menu = document.querySelector("dialog.menu");
  const search = document.querySelector("dialog.search");
  const input = search.querySelector("input");
  const list = search.querySelector("ul");
  const status = search.querySelector(".search-status");

  for (const dialog of [menu, search]) {
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog || event.target.closest("a")) dialog.close();
    });
  }
  document.querySelector(".menu-open").addEventListener("click", () => menu.showModal());

  // Search
  //
  // Guides are searched by their text, the reference by its names. The reference
  // has thousands of entries, so it is one compact list: [name, kind, summary].

  let index;
  let results = [];
  let selected = 0;

  const read = (name) =>
    fetch(`${base}/search/${name}.json`).then((response) => {
      if (!response.ok) throw new Error(response.statusText);
      return response.json();
    });

  function loadIndex() {
    index ??= Promise.all([read("guides"), read("reference")])
      .then(([guides, reference]) => [
        ...guides.map((entry) => ({
          ...entry,
          kind: "guide",
          low: entry.title.toLowerCase(),
          page_low: entry.page.toLowerCase(),
          text_low: entry.text.toLowerCase(),
        })),
        ...reference.entries.map(([name, kind, text, url]) => ({
          url: `reference/${url ?? `${reference.folders[kind]}/${/type|update/.test(kind) ? name[0].toLowerCase() + name.slice(1) : name}/`}`,
          title: name,
          kind,
          text,
          page: "",
          low: name.toLowerCase(),
          page_low: "",
          text_low: "",
        })),
      ])
      .catch((error) => {
        index = undefined;
        throw error;
      });
    return index;
  }

  // send_message finds sendMessage, and "reply text" finds Message.reply_text
  const parts = (name) => name.replace(/([a-z0-9])([A-Z])/g, "$1 $2").toLowerCase().split(/[\s._]+/);

  function score(entry, words, joined) {
    let total = entry.kind === "guide" ? (entry.page ? 0 : 6) : 0;
    if (entry.kind !== "guide") {
      const name = entry.low.replaceAll("_", "");
      const last = name.split(".").at(-1);
      if (name === joined || last === joined) return 90 - entry.title.length / 50;
      if (name.startsWith(joined) || last.startsWith(joined)) total += 22;
      else if (name.includes(joined)) total += 9;
      total -= entry.title.length / 12;
    }

    for (const word of words) {
      if (entry.low === word) total += 42;
      else if (entry.low.startsWith(word)) total += 24;
      else if (parts(entry.title).some((part) => part.startsWith(word))) total += 16;
      else if (entry.low.includes(word)) total += 6;
      else if (entry.page_low.includes(word)) total += 7;
      else if (entry.text_low.includes(word)) total += 2 + Math.min(3, entry.text_low.split(word).length - 2);
      else return 0;
    }
    return Math.max(total, 0.1);
  }

  // Page text is added as text nodes, never as markup.
  function marked(text, words) {
    const fragment = document.createDocumentFragment();
    const lower = text.toLowerCase();
    let at = 0;
    while (at < text.length) {
      const [start, word] = words
        .map((word) => [lower.indexOf(word, at), word])
        .filter(([found]) => found >= 0)
        .sort((a, b) => a[0] - b[0] || b[1].length - a[1].length)[0] ?? [text.length, ""];
      fragment.append(text.slice(at, start));
      if (!word) break;
      const mark = document.createElement("mark");
      mark.textContent = text.slice(start, start + word.length);
      fragment.append(mark);
      at = start + word.length;
    }
    return fragment;
  }

  function choose(next) {
    list.children[selected]?.setAttribute("aria-selected", "false");
    selected = next;
    const option = list.children[selected];
    if (option) {
      option.setAttribute("aria-selected", "true");
      option.scrollIntoView({ block: "nearest" });
      input.setAttribute("aria-activedescendant", option.id);
    } else {
      input.removeAttribute("aria-activedescendant");
    }
  }

  async function run() {
    const query = input.value;
    const words = query.toLowerCase().split(/[\s_.()]+/).filter(Boolean);
    const joined = words.join("");
    let entries;
    try {
      entries = await loadIndex();
    } catch {
      status.textContent = "Search could not load. Check your connection and try again.";
      return;
    }
    if (query !== input.value) return;

    results = words.length
      ? entries
          .map((entry) => ({ entry, points: Math.max(score(entry, words, joined), score(entry, [joined], joined)) }))
          .filter(({ points }) => points)
          .sort((a, b) => b.points - a.points)
          .slice(0, 30)
          .map(({ entry }) => entry)
      : entries.filter(({ kind, page }) => kind === "guide" && !page);

    status.textContent = !words.length
      ? "All guides"
      : results.length
        ? `${results.length === 30 ? "Top 30" : results.length} ${results.length === 1 ? "result" : "results"}`
        : `Nothing matches “${query.trim()}”`;

    const highlighted = [...new Set([joined, ...words])].filter(Boolean);
    list.replaceChildren(
      ...results.map((entry, position) => {
        const item = document.createElement("li");
        item.id = `search-result-${position}`;
        item.setAttribute("role", "option");
        item.setAttribute("aria-selected", "false");
        const link = document.createElement("a");
        link.href = `${base}/${entry.url}`;
        link.tabIndex = -1;
        const title = document.createElement("b");
        if (entry.kind !== "guide") title.className = "name";
        title.append(marked(entry.title, highlighted));
        const kind = document.createElement("span");
        kind.textContent = entry.kind === "guide" ? entry.page : entry.kind;
        link.append(title, kind);
        const found = highlighted.map((word) => entry.text.toLowerCase().indexOf(word)).find((at) => at >= 0) ?? 0;
        const from = found > 40 ? entry.text.indexOf(" ", found - 30) + 1 : 0;
        const excerpt = entry.text.slice(from, from + 140);
        if (excerpt) {
          const small = document.createElement("small");
          small.append(from ? "… " : "", marked(excerpt, highlighted));
          link.append(small);
        }
        item.append(link);
        item.addEventListener("pointermove", () => selected !== position && choose(position));
        return item;
      }),
    );
    list.scrollTop = 0;
    selected = 0;
    choose(0);
  }

  function openSearch() {
    if (menu.open) menu.close();
    search.showModal();
    input.select();
    run();
  }

  for (const button of document.querySelectorAll(".search-open, [data-search]")) {
    button.addEventListener("click", openSearch);
  }
  input.addEventListener("input", run);
  input.addEventListener("keydown", (event) => {
    if (event.isComposing) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      if (results.length) choose((selected + step + results.length) % results.length);
    } else if (event.key === "Enter") {
      event.preventDefault();
      list.children[selected]?.querySelector("a").click();
    }
  });
  document.addEventListener("keydown", (event) => {
    const typing = event.target.closest?.("input, textarea, select, [contenteditable]");
    const shortcut =
      (event.key === "/" && !typing && !event.ctrlKey && !event.metaKey && !event.altKey) ||
      (event.key.toLowerCase() === "k" && (event.ctrlKey || event.metaKey));
    if (shortcut && !search.open) {
      event.preventDefault();
      openSearch();
    }
  });
}
