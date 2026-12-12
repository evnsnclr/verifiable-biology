"use strict";

const query = document.getElementById("query");
const kind = document.getElementById("kind");
const entries = [...document.querySelectorAll("details")];
const normalize = s => s.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const contents = entries.map(item => normalize([item.textContent, item.dataset.kind, item.dataset.slug, item.dataset.keywords].join(" ")));

function filter() {
  const words = normalize(query.value.trim()).split(/\s+/);
  let count = 0;
  entries.forEach((entry, i) => {
    const match = (!kind.value || kind.value === entry.dataset.kind)
      && words.every(word => contents[i].includes(word));
    entry.hidden = !match;
    if (match) count++;
  });
  document.getElementById("count").textContent = count;
  document.getElementById("empty").hidden = count !== 0;
  document.querySelector("kbd").hidden = Boolean(query.value);
}

function resetFilters() {
  query.value = kind.value = "";
  filter();
}

function reveal() {
  const entry = entries.find(e => "#" + e.id === location.hash);
  if (!entry) return;
  if (entry.hidden) resetFilters();
  entry.open = true;
  entry.scrollIntoView({block: "nearest"});
}

document.querySelector(".filters").hidden = false;
query.addEventListener("input", filter);
kind.addEventListener("change", filter);
document.getElementById("reset").addEventListener("click", () => { resetFilters(); query.focus(); });
document.addEventListener("keydown", event => {
  if (event.key === "/" && !event.altKey && !event.ctrlKey && !event.metaKey &&
      !["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName)) {
    event.preventDefault();
    query.focus();
  }
});
document.querySelector(".figure").addEventListener("click", () => {
  resetFilters();
  document.getElementById("VB-004").open = true;
});
window.addEventListener("hashchange", reveal);
for (const entry of entries) {
  const button = entry.querySelector(".copy");
  if (!button || !navigator.clipboard) continue;
  button.hidden = false;
  button.addEventListener("click", async () => {
    const citation = entry.querySelector("cite").textContent;
    try {
      await navigator.clipboard.writeText(citation);
      button.textContent = "Copied";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(entry.querySelector("cite"));
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = "Select and copy";
    }
    setTimeout(() => { button.textContent = "Copy citation"; }, 2200);
  });
}
filter();
reveal();
