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
