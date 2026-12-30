// The page about the progress of the work: numbers from status.json (tools/status.mjs), texts from status-text.js.
import { I18N } from "./i18n.js";
import { TEXT } from "./status-text.js";

const $ = (id) => document.getElementById(id), LEVELS = ["state", "county", "district", "commune"];
let lang = SiteLang.pick(), status = null;
const s = (key, values = {}) => TEXT[lang][key].replace(/\{(\w+)\}/g, (_, k) => values[k]);
const el = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...kids); return e; };
const bar = ({ some, all }) => {
  const box = el("span", { class: "bar", "aria-hidden": "true" }), some_ = el("i"), all_ = el("b");
  some_.style.width = `${some}%`; all_.style.width = `${all}%`; box.append(some_, all_); return box;
};

function draw() {
  lang = SiteLang.apply(lang);
  document.title = `Hotar · ${s("title")}`;
  for (const e of document.querySelectorAll("[data-s]")) e.textContent = s(e.dataset.s);
  if (!status) return;
  const locale = SiteLang.locale(lang), number = new Intl.NumberFormat(locale), percent = (n) => new Intl.NumberFormat(locale, { style: "percent" }).format(n / 100);
  const figure = (value, kind) => el("p", { class: "figure" }, el("strong", {}, percent(value)), el("span", {}, el("i", { class: kind }), s(kind)));
  $("overall").replaceChildren(figure(status.overall.some, "some"), figure(status.overall.all, "all"), bar(status.overall));
  const names = I18N[lang], now = new Date().getUTCFullYear();
  $("grid").replaceChildren(
    el("thead", {}, el("tr", {}, el("th", { scope: "col" }, s("years")), ...LEVELS.map((l) => el("th", { scope: "col" }, names[l])))),
    el("tbody", {}, ...status.periods.map((p) => el("tr", {}, el("th", { scope: "row" }, el("bdi", {}, `${p.from}–${p.to >= now - 1 ? names.todayShort : p.to}`)),
      ...LEVELS.map((l) => { const v = p.levels[l]; return v ? el("td", { title: `${s("some")}: ${percent(v.some)}; ${s("all")}: ${percent(v.all)}` }, bar(v), el("span", { class: "n" }, percent(v.some)), el("span", { class: "n muted" }, percent(v.all))) : el("td", { class: "none" }, "–"); })))));
  const list = (key) => Object.keys(TEXT[lang]).filter((k) => new RegExp(`^${key}\\d+$`).test(k)).map((k) => el("li", {}, s(k, Object.fromEntries(Object.entries(status.open).map(([y, n]) => [`n${y}`, number.format(n)])))));
  for (const key of ["left", "waiting", "later", "done"]) $(key).replaceChildren(...list(key));
  $("updated").textContent = s("updated", { date: new Date(status.data).toLocaleDateString(locale, { dateStyle: "long", timeZone: "UTC" }) });
}

SiteLang.mount($("lang-menu"), (code) => { lang = code; draw(); });
draw();
try {
  const answer = await fetch("status.json", { cache: "no-cache" });
  if (!answer.ok) throw new Error(`status.json ${answer.status}`);
  status = await answer.json(); draw();
} catch (error) { $("overall").textContent = I18N[lang].error.replace("{e}", error.message); }
