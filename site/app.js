import { LEVELS, changeRange, holds, unitsOn, nearestTo, join } from "./resolve.js";
import { timeline } from "./timeline.js";
import { fold, searcher, todayFirst } from "./search.js";
import { I18N } from "./i18n.js";

const $ = (id) => document.getElementById(id);
const L = window.L, SiteLang = window.SiteLang;
const TODAY = new Date().toISOString().slice(0, 10), FIRST = 1775, START = "1904-07-01";
const JULIAN_UNTIL = "1919-04-01", ROMANIA = new Set(["h:tara-romaneasca", "h:tara-moldovei", "h:principatele-unite", "h:regatul-romaniei"]);
const UNITS = LEVELS.slice(1), COLOURS = ["county", "district", "commune", "region", "state"];
const el = (tag, props = {}, ...children) => { const e = Object.assign(document.createElement(tag), props); e.append(...children.filter((c) => c != null)); return e; };

let lang = SiteLang.pick(), day = START, by = "county", chosen = null;
let areas = [], arcs = [], shapes = [], data, byId, below, above, near = new Map(), nearOld = new Map(), joined = new Map(), joinedHere = new Map(), similar = new Set(), find, borders = [], stateLabels = [], todayLines = [], todayLabels = [], places = [], periods = [];
const t = (key, values = {}) => I18N[lang][key].replace(/\{(\w+)\}/g, (_, k) => values[k]);

// ---- towns

const TOWN = new Set(["oraș", "municipiu"]);
/** The largest cities, in the order in which their names get a place on the map; the other towns follow when it is closer. */
const LARGE = ["siruta:179132", "cuatm:0101000", "katottg:UA73060610010033137", "siruta:95079", "siruta:54984", "siruta:155252", "siruta:75105", "siruta:60428", "siruta:69919", "siruta:40205", "siruta:26573", "siruta:42691", "siruta:130543", "siruta:9271", "siruta:143469",
  "siruta:20304", "siruta:114328", "siruta:136492", "siruta:13178", "siruta:44827", "siruta:35740", "siruta:159623", "siruta:109782", "siruta:106327", "siruta:146272", "cuatm:0301000"];
const seats = new Map(), townsOf1930 = new Map();          // place → its town of 1930, for the days without a source about towns
/** Is this village the town itself, and not another village of it? */
function isSeat(p, unit) {
  const key = `${p.id} ${unit.id}`;
  if (!seats.has(key)) { const own = new Set(p.names.map((n) => fold(n.name))); seats.set(key, unit.names.some((n) => own.has(fold(n.name))) || (below.get(unit.id) ?? []).every((c) => c.child === p.id)); }
  return seats.get(key);
}
/** The town that a village is, on a day when its units are `communes` (ids): the unit, true when only the fact is known, or null. */
function townOf(p, communes) {
  const units = (communes ?? []).map((id) => byId.get(id)), town = units.find((u) => TOWN.has(u.type));
  if (town) return isSeat(p, town) ? town : null;
  if (units.some((u) => u.names.length && !u.id.startsWith("rohgis:"))) return null;
  return townsOf1930.get(p.id) ?? (TOWN.has(p.type) || null);
}
/** The local word for a place or unit: a village that was a town on that day is one. */
const typeOf = (e) => { const town = e.level === "village" && townOf(e, unitsOn(data, e.id, day).commune?.map((u) => u.id)); return town ? town.type ?? "oraș" : e.level === "village" && TOWN.has(e.type) ? "sat" : e.type; };

// ---- names and dates

const LANG_OF = { rom: "rmy" };
function nameOf(e, own = false) {
  if (!e.names.length) return t("unnamed", { code: e.code });
  const wanted = own ? null : e.names.find((n) => n.lang === (LANG_OF[lang] ?? lang));
  return (wanted ?? e.names.find((n) => n.lang === "ro") ?? e.names.find((n) => !own && n.lang === "en") ?? e.names[0]).name;
}
// a state or province (exonyms) is named in the language of the page; a unit with its full name, as in its own time
const unitName = (e) => (e.level === "state" || e.exonyms ? nameOf(e) : e.full ? e.names[0].name : nameOf(e, true));
const ARTICLED = { comună: "comuna", plasă: "plasa", plai: "plaiul", volost: "volostea", uezd: "județul", uciastoc: "sectorul de poliție", ocol: "ocolul", gubernie: "gubernia", județ: "județul", raion: "raionul", regiune: "regiunea", ținut: "ținutul", oraș: "orașul", municipiu: "municipiul", sector: "sectorul agricol" };
const withType = (e) => (e.level === "state" || e.exonyms || e.full || e.type === "oblast" || !e.names.length ? unitName(e) : `${ARTICLED[e.type] ?? e.type} ${unitName(e)}`);
function longDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Intl.DateTimeFormat(SiteLang.locale(lang), { day: "numeric", month: "long", year: "numeric", timeZone: "UTC", calendar: "gregory" }).format(new Date(Date.UTC(y, m - 1, d)));
}
function short(text) {                                     // a date as written in the data
  if (text.endsWith("~")) return t("about", { a: text.slice(0, -1) });
  if (text.includes("..")) return text.split("..").map((x) => x.slice(0, 4)).join("/");
  if (/^\d{4}-01-01$/.test(text)) return text.slice(0, 4);
  return text.length === 10 ? longDate(text) : text;
}
function when(c) {
  const years = (r) => r.split("..").map((x) => x.slice(0, 4));
  if (c.from && c.from === c.to && c.from.includes("..")) { const [a, b] = years(c.from); return t("between", { a, b }); }
  if (c.fromAttested && c.toAttested && c.from.endsWith("-01-01") && +c.to.slice(0, 4) === +c.from.slice(0, 4) + 1) return t("inYear", { a: c.from.slice(0, 4) });
  if (c.from && !c.to) return t(c.fromAttested ? "attestedFrom" : "since", { a: short(c.from) });
  if (!c.from) return c.to ? t("until", { b: short(c.to) }) : "";
  return t("span", { a: short(c.from), b: short(c.to) });
}
function julian(iso) {                                     // the Julian date of a Gregorian day, 1775-1919
  const [y, m, d] = iso.split("-").map(Number);
  const lag = iso < "1800-03-12" ? 11 : iso < "1900-03-14" ? 12 : 13;
  const date = new Date(Date.UTC(y, m - 1, d - lag));
  if (iso === "1800-03-12") return `1800-02-29`;
  if (iso === "1900-03-13") return `1900-02-29`;
  return date.toISOString().slice(0, 10);
}

// ---- data

async function load() {
  const get = async (path) => { const r = await fetch(`data/${path}`); if (!r.ok) throw new Error(`${path}: ${r.status}`); return r.json(); };
  const index = await get("index.json");
  const of = (what) => index.files.filter((f) => f.what === what);
  const [links, base, lines, zones, present, ...files] = await Promise.all([get(index.links), ...["base", "borders", "areas", "today"].map((w) => Promise.all(of(w).map((f) => get(f.path)))), ...of("units").map((f) => get(f.path))]);
  data = join(files, links.same);
  todayFirst(data, files[of("units").findIndex((f) => f.path === "wikidata/today.json")]);
  for (const f of [...base, ...lines, ...zones, ...present]) Object.assign(data.sources, f.sources);
  byId = new Map(data.entities.map((e) => [e.id, e]));
  below = new Map(); above = new Map();
  for (const c of data.claims) { if (!below.has(c.parent)) below.set(c.parent, []); below.get(c.parent).push(c); if (!above.has(c.child)) above.set(c.child, []); above.get(c.child).push(c); }
  const id = (x) => data.alias.get(x) ?? x;
  for (const [old, now, km] of links.near) { near.set(id(old), [now, km]); nearOld.set(now, [...(nearOld.get(now) ?? []), [id(old), km]]); }
  for (const [old, now, src] of links.joined ?? []) { joined.set(id(old), [id(now), src]); joinedHere.set(id(now), [...(joinedHere.get(id(now)) ?? []), id(old)]); }
  for (const [a, b, how] of links.same) if (how === "spelling") similar.add(id(b));
  for (const f of zones) {
    const first = arcs.length;
    arcs.push(...f.arcs.map((line) => ({ line, sides: [] })));
    const at = (n) => (n < 0 ? ~(~n + first) : n + first);
    for (const a of f.areas) {
      const area = { ...a, unit: id(a.unit), county: a.county && id(a.county), rim: f.rim, rings: a.rings.map((r) => r.map(at)) };
      areas.push(area);
      for (const n of area.rings.flat()) arcs[n < 0 ? ~n : n].sides.push(area);
    }
  }
  places = data.entities.filter((e) => e.level === "village" && e.coord);
  // the last day on which a source names a place in a unit; its land has a state also after that
  for (const p of places) p.last = (above.get(p.id) ?? []).reduce((last, c) => { const to = ["region", "state"].includes(byId.get(c.parent).level) ? "" : c.to ? changeRange(c.to)[1] : "9999"; return to > last ? to : last; }, "");
  for (const c of data.claims) { const unit = byId.get(c.parent), p = byId.get(c.child); if (/^193[01]/.test(c.from ?? "") && unit.type === "oraș" && p.level === "village" && isSeat(p, unit)) townsOf1930.set(p.id, unit); }
  places.sort((a, b) => ever(b) - ever(a));                 // the larger circles of the towns are drawn first, so that they cover no village
  todayLines = present.flatMap((f) => f.lines); todayLabels = present.flatMap((f) => f.labels ?? []);
  borders = lines.flatMap((f) => f.lines); stateLabels = lines.flatMap((f) => f.labels ?? []);
  const size = new Map(); for (const [k, v] of below) size.set(k, v.length);
  find = searcher(data.entities, (e) => (e.level === "village" && e.coord ? 2 : 0) + ((size.get(e.id) ?? 0) > 5 ? 1 : 0) + (e.level === "village" && ever(e) ? 2 : TOWN.has(e.type) ? 1 : 0));
  periods = index.periods;
  return base.flatMap((f) => f.lines);
}

const ever = (p) => TOWN.has(p.type) || (above.get(p.id) ?? []).some((c) => { const unit = byId.get(c.parent); return TOWN.has(unit.type) && isSeat(p, unit); });

const cache = new Map();
/** place id → { level: [unit id, …] } for the map. Results change only on the dates of claims, so one is kept per span. */
let cuts;
const spanNumber = new Map(), spans = [];                  // the few hundred pairs of dates that the many claims share
function spanOf(c) {
  const text = `${c.from ?? ""}|${c.to ?? ""}`;
  if (!spanNumber.has(text)) { spanNumber.set(text, spans.length); spans.push({ from: c.from, to: c.to }); }
  return spanNumber.get(text);
}
function unitsOfAll() {
  cuts ??= [...new Set(data.claims.flatMap((c) => [c.from, c.to].filter(Boolean).flatMap((d) => { const [a, b] = changeRange(d); return a === b ? [a] : [a, b]; })))].sort();
  // the first and the last day of an uncertain change need their own span
  const at = cuts.findIndex((c) => c > day), key = `${at}|${cuts.includes(day)}`;
  if (!cache.has(key)) {
    if (cache.size > 12) cache.delete(cache.keys().next().value);
    // places with the same claims on this day (one commune) have the same units: worked out once
    const same = new Map(), hold = [];
    cache.set(key, new Map(places.map((p) => {
      let claims = "";
      for (const c of above.get(p.id) ?? []) { const n = (c.spanNumber ??= spanOf(c)), how = hold[n] === undefined ? (hold[n] = holds(spans[n], day)) : hold[n]; if (how) claims += `${c.parent} ${how} ${!!c.preferred},`; }
      if (!same.has(claims)) same.set(claims, claims ? Object.fromEntries(Object.entries(unitsOn(data, p.id, day)).map(([l, u]) => [l, u.map((x) => x.id)])) : {});
      return [p.id, same.get(claims)];
    })));
  }
  return cache.get(key);
}

// ---- map

const map = L.map("map", { preferCanvas: true, zoomControl: false, minZoom: 5, maxZoom: 15, zoomSnap: 0.5 }).fitBounds([[43.5, 20.4], [48.5, 30.2]]);
L.control.zoom({ position: "topright" }).addTo(map);
map.attributionControl.setPrefix(false);
for (const [name, z] of [["areas", 290], ["water", 300], ["points", 450], ["borders", 455]]) map.createPane(name).style.zIndex = z;
map.getPane("borders").style.pointerEvents = "none";       // the borders lie over the circles, and a click goes through to the circles
const canvas = Object.fromEntries(["areas", "water", "borders", "points"].map((pane) => [pane, L.canvas({ pane })]));
const water = L.layerGroup().addTo(map), areaLayer = L.layerGroup().addTo(map), borderLayer = L.layerGroup().addTo(map), labels = L.layerGroup().addTo(map), cityNames = L.layerGroup().addTo(map), dots = new Map();
const osm = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' });
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
let waterLines = [];
let stateBoxes = [];                                       // where the names of the states are, in pixels of the layer
const meet = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
const UNCHANGED = "1991-12-26";                            // since then the borders on the map are those of today

const hues = new Map();
function colour(id) {                                      // units next to each other in the list get distant hues
  if (!hues.size) UNITS.forEach((level) => data.entities.filter((e) => e.level === level).forEach((e, i) => hues.set(e.id, [(i * 137.5) % 360, i % 3])));
  const [h, tone] = hues.get(id) ?? [0, 0], dark = css("--map").startsWith("#1");
  return `hsl(${h} ${[62, 48, 72][tone]}% ${(dark ? [62, 70, 56] : [42, 50, 34])[tone]}%)`;
}
const radius = () => Math.max(shapes.length ? 1 : 1.6, (map.getZoom() - (shapes.length ? 5 : 4.6)) * 0.95);

function drawWater() {
  water.clearLayers();
  for (const w of waterLines) L.polyline(w.line, { renderer: canvas.water, interactive: false, color: css("--water"), weight: w.kind === "river" ? 1 : 1.6 }).addTo(water);
}
/** Today's borders on every date (solid), under those of the date (dashed), so that a border of the past is seen as past. */
function drawBorders() {
  borderLayer.clearLayers(); labels.clearLayers();
  const solid = (kind, more) => L.polyline(todayLines.filter((l) => l.kind === kind).map((l) => l.line), { renderer: canvas.borders, interactive: false, color: css("--today"), weight: 2.4, ...more }).addTo(borderLayer);
  solid("coast", { color: css("--water"), weight: 1.6 }); solid("border", { color: css("--map"), weight: 5, opacity: 0.75 }); solid("border"); solid("disputed", { weight: 2, dashArray: "1 5" });
  const unchanged = day >= UNCHANGED;
  for (const b of borders) if (!(unchanged && !b.to) && holds(b, day)) L.polyline(b.line, { renderer: canvas.borders, interactive: false, color: css("--border"), weight: 1.8, dashArray: "7 4" }).addTo(borderLayer);
  for (const s of data.entities) {
    if (s.level !== "state" || !s.coord || !s.spans?.some(([from, to]) => holds({ from, to }, day))) continue;
    const text = el("span", {}, nameOf(s), s.note === "bulgaria-1878-1908" ? el("small", {}, t("bulgaria")) : null);
    L.tooltip({ permanent: true, direction: "center", className: "state", interactive: false }).setLatLng(s.coord).setContent(text).addTo(labels);
  }
  stateBoxes = [];
  const shown = new Set([...data.entities.filter((s) => s.level === "state" && s.coord && s.spans?.some(([from, to]) => holds({ from, to }, day))), ...stateLabels.filter((s) => holds(s, day) === "certain").map((s) => byId.get(s.unit))].map((s) => nameOf(s)));
  const box = (at, name) => { const p = map.latLngToLayerPoint(at), half = Math.min(75, name.length * 4.2 + 4), lines = name.length > 17 ? 2 : 1; return [p.x - half, p.y - 11 * lines, p.x + half, p.y + 11 * lines]; };
  for (const s of stateLabels) if (holds(s, day) === "certain") stateBoxes.push(box(s.at, nameOf(byId.get(s.unit))));
  for (const s of data.entities) if (s.level === "state" && s.coord && s.spans?.some(([from, to]) => holds({ from, to }, day))) stateBoxes.push(box(s.coord, nameOf(s)));
  for (const s of todayLabels) {
    const own = box(s.at, nameOf(s));
    if (shown.has(nameOf(s)) || stateBoxes.some((b) => meet(b, own))) continue;      // the name of the time has the place
    stateBoxes.push(own);
    L.tooltip({ permanent: true, direction: "center", className: "state present", interactive: false }).setLatLng(s.at).setContent(el("span", {}, nameOf(s), unchanged ? null : el("small", {}, t("nowName")))).addTo(labels);
  }
  for (const s of stateLabels) if (holds(s, day) === "certain") L.tooltip({ permanent: true, direction: "center", className: "state", interactive: false }).setLatLng(s.at).setContent(el("span", {}, nameOf(byId.get(s.unit)))).addTo(labels);
}
const unitOf = (a) => (by === "county" ? a.county ?? a.unit : by === "state" || by === "region" ? null : a.unit);
const isChosen = (a) => chosen && (a.unit === chosen || a.county === chosen);
const areasNow = () => areas.filter((a) => holds(a, day));
/** The areas of the day, if a source has them: a fill for each unit, then the lines between units, counties and states. */
function drawAreas() {
  areaLayer.clearLayers();
  shapes = areasNow();
  if (!shapes.length) return;
  const now = new Set(shapes), complete = shapes.some((a) => a.rim), pick = css("--pick"), line = css("--border");
  const ring = (r) => r.flatMap((n) => { const p = arcs[n < 0 ? ~n : n].line; return (n < 0 ? [...p].reverse() : p).slice(0, -1); });
  for (const a of shapes) {
    a.shape ??= a.rings.map(ring);
    const unit = unitOf(a);
    L.polygon(a.shape, { renderer: canvas.areas, interactive: false, stroke: false, fillColor: unit ? colour(unit) : line, fillOpacity: isChosen(a) ? 0.5 : unit ? 0.2 : complete ? 0.06 : 0, fillRule: "evenodd" }).addTo(areaLayer);
  }
  const edge = { units: [], counties: [], state: [], chosen: [] };
  for (const arc of arcs) {
    const sides = arc.sides.filter((a) => now.has(a));
    if (!sides.length) continue;
    edge[sides.length === 1 ? (sides[0].rim ? "state" : "counties") : sides[0].county !== sides[1].county ? "counties" : "units"].push(arc.line);
    if (sides.filter(isChosen).length === 1) edge.chosen.push(arc.line);
  }
  const draw = (lines, color, weight, more) => lines.length && L.polyline(lines, { renderer: canvas.areas, interactive: false, color, weight, ...more }).addTo(areaLayer);
  if (map.getZoom() >= 7 || by === "district" || by === "commune") draw(edge.units, line, 0.6, { opacity: 0.5 });
  draw(edge.counties, line, 1.2, { opacity: 0.8 });
  draw(edge.state, line, 1.8, { dashArray: "7 4" });
  draw(edge.chosen, pick, 2.4);
}
/** The area under a point of the map (even-odd rule). */
function areaAt({ lat, lng }) {
  return shapes.find((a) => a.shape.reduce((n, r) => { for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][0] > lat) !== (r[j][0] > lat) && lng < (r[j][1] - r[i][1]) * (lat - r[i][0]) / (r[j][0] - r[i][0]) + r[i][1]) n++; return n; }, 0) % 2);
}
function drawPoints() {
  const all = unitsOfAll(), r = radius(), none = css("--none"), pick = css("--pick"), group = chosen && groupOf(chosen, all), dim = group && byId.get(chosen).level !== "village";
  for (const p of places) {
    const units = all.get(p.id), old = p.id.startsWith("rohgis:") || p.old;
    const here = units[by]?.[0] ?? (units.commune && byId.get(units.commune[0]).skips?.includes(by) ? units.commune[0] : by === "county" && !units.county ? units.district?.[0] : undefined);
    const dot = dots.get(p.id), shown = Object.keys(units).some((l) => l !== "state") || (units.state && day <= p.last) || (old && day < "1950") || p.id === chosen;
    const isOne = p.id === chosen, isGroup = group?.has(p.id);
    dot.setStyle(!shown ? { opacity: 0, fillOpacity: 0 } : {
      opacity: dim && !isGroup ? 0.35 : 1, weight: isOne ? 3 : isGroup ? 1.6 : here ? 0 : 1, color: isOne || isGroup ? pick : none,
      fillOpacity: here ? (dim && !isGroup ? 0.25 : 0.9) : 0, fillColor: here ? colour(here) : none,
    });
    dot.shown = !!shown;
    const size = shown && townOf(p, units.commune) ? r * 1.4 + 1 : r;
    dot.setRadius(isOne ? size + 4 : isGroup ? size + 1.4 : size);
  }
  if (chosen && dots.has(chosen)) dots.get(chosen).bringToFront();
  drawCityNames();
}
/** The names of the towns on that day: the large cities first, and only where there is room. */
function drawCityNames() {
  cityNames.clearLayers();
  const all = unitsOfAll(), zoom = map.getZoom(), view = map.getBounds().pad(0.05), taken = [...stateBoxes];
  const rank = (p) => { const i = LARGE.indexOf(p.id); return i < 0 ? LARGE.length : i; };
  for (const p of places.filter((p) => dots.get(p.id).shown && view.contains(p.coord) && (zoom >= 9 || LARGE.includes(p.id))).sort((a, b) => rank(a) - rank(b))) {
    const town = townOf(p, all.get(p.id).commune);
    if (!town) continue;
    const name = nameOf(town.names?.length ? town : p, true), at = map.latLngToLayerPoint(p.coord), half = name.length * 3.6 + 5;
    const box = [at.x - half, at.y - 24, at.x + half, at.y - 4];
    if (taken.some((t) => meet(t, box))) continue;
    taken.push(box);
    L.tooltip({ permanent: true, direction: "top", offset: [0, -3], className: "city", interactive: false }).setLatLng(p.coord).setContent(el("span", { lang: "ro" }, name)).addTo(cityNames);
  }
}
/** The places whose circles are under a point of the map: the nearest one, and any others drawn on the same spot. */
function placesAt(point) {
  const reach = map.getZoom() < 6 ? 5 : matchMedia("(pointer: coarse)").matches ? 16 : 6, most = radius() * 1.4 + 5 + reach;
  const a = map.containerPointToLatLng([point.x - most, point.y + most]), b = map.containerPointToLatLng([point.x + most, point.y - most]), found = [];
  for (const p of places) {
    const [lat, lng] = p.coord;
    if (lat < a.lat || lat > b.lat || lng < a.lng || lng > b.lng) continue;
    const dot = dots.get(p.id);
    if (!dot.shown) continue;
    const at = map.latLngToContainerPoint(p.coord), away = at.distanceTo(point);
    if (away <= dot.getRadius() + reach) found.push({ p, at, away });
  }
  found.sort((x, y) => x.away - y.away);
  return found.filter((x) => x.at.distanceTo(found[0].at) < 2).map((x) => x.p);
}
/** The places to highlight: the members of a chosen unit, or the other villages of a chosen village's commune. */
function groupOf(id, all) {
  const e = byId.get(id), level = e.level === "village" ? "commune" : e.level;
  const unit = e.level === "village" ? all.get(id)?.commune?.[0] : id;
  if (!unit) return null;
  return new Set(places.filter((p) => all.get(p.id)[level]?.includes(unit)).map((p) => p.id));
}
function addDots() {
  for (const p of places) {
    const dot = L.circleMarker(p.coord, { renderer: canvas.points, radius: 2, weight: 0, interactive: false });      // placesAt finds the circle
    dot.addTo(map); dots.set(p.id, dot);
  }
}

/** What the pointer shows for the places on one spot: each name, and the units of the first. */
function placeHint(found) {
  const u = unitsOfAll().get(found[0].id), names = found.slice(0, 6).map((p) => nameOf(p, true)).join(" · ") + (found.length > 6 ? " …" : "");
  return el("span", {}, el("b", {}, names), ...["commune", "district", "county"].map((l) => u[l]?.map((x) => withType(byId.get(x))).join(" / ")).filter(Boolean).flatMap((x) => [el("br"), x]));
}

// ---- the card of a place or a unit

let cited;
function cite(src) {
  const sup = el("sup");
  for (const s of src) { if (!cited.includes(s)) cited.push(s); sup.append(el("a", { href: `#source-${s}`, title: data.sources[s]?.title ?? s, onclick: (ev) => { ev.preventDefault(); $(`source-${s}`)?.scrollIntoView({ block: "center" }); } }, `[${cited.indexOf(s) + 1}]`)); }
  return sup;
}
const unitButton = (id) => { const e = byId.get(id), b = el("button", { type: "button", className: "unit", onclick: () => choose(id, true) }, withType(e)); if (e.names[0]) b.lang = e.level === "state" || e.exonyms ? lang : e.full ? e.names[0].lang : "ro"; return b; };
/** The name in the language of the page, for a unit that is named as in its own time. */
const gloss = (id) => { const e = byId.get(id), n = e.full && e.names.find((x) => x.lang === (LANG_OF[lang] ?? lang)) ; return n && n.name !== e.names[0].name ? el("span", { className: "gloss" }, n.name) : null; };
/** A source may give the county and the state of a place, and not the state of the county: the units its places belonged to. */
function throughPlaces(e) {
  const all = unitsOfAll(), out = {}, seen = new Set();
  for (const p of places) {
    const u = all.get(p.id);
    if (!u[e.level]?.includes(e.id) || seen.has(u)) continue;            // places with the same claims share one object
    seen.add(u);
    for (const [level, units] of Object.entries(unitsOn(data, p.id, day))) if (LEVELS.indexOf(level) > LEVELS.indexOf(e.level)) for (const x of units) if (!out[level]?.some((o) => o.id === x.id)) (out[level] ??= []).push(x);
  }
  return out;
}
/** One source that has a place in two states at once: one administered it, the other claimed it. */
const contested = (states) => states?.some((a, i) => states.some((b, k) => k > i && a.certain && b.certain && a.src.some((s) => b.src.includes(s))));
function chain(id) {
  const now = unitsOn(data, id, day), close = nearestTo(data, id, day), list = el("dl"), e = byId.get(id);
  const own = new Set(Object.keys(now)), above = e.level === "village" ? {} : throughPlaces(e);
  for (const l in above) if (!own.has(l)) now[l] = above[l];
  let conflict = false;
  for (const level of UNITS.slice(UNITS.indexOf(e.level) + 1)) {
    if (level === "region" && !now.region) continue;
    if (level === "commune" && !now.commune && day < "1864" && now.state?.some((u) => u.id === "h:tara-romaneasca")) continue;      // no communes in Wallachia before the law of 1864
    if (level === "district" && !now.district && day >= "1968-12-20" && now.state?.some((u) => ["h:rsr", "h:romania"].includes(u.id))) continue;      // Romania has none since law 2/1968
    const dd = el("dd"), through = !own.has(level) && now[level];
    if (through) { dd.append(...through.map((u) => el("div", {}, unitButton(u.id), cite(u.src), gloss(u.id))), el("div", { className: "note" }, t("throughPlaces"))); list.append(el("div", {}, el("dt", {}, t(level)), dd)); continue; }
    for (const u of now[level] ?? []) dd.append(el("div", {}, unitButton(u.id), cite(u.src), gloss(u.id), u.certain ? null : el("span", { className: "tag", title: t("possibleHint") }, t("possible")), u.preferred && now[level].length > 1 ? " " : null, u.preferred && now[level].length > 1 ? el("span", { className: "tag" }, t("preferred")) : null));
    // two units of one source, both only possible, are a change on an unknown day and not a disagreement
    if (now[level]?.length > 1 && (now[level].some((u) => u.preferred) || new Set(now[level].map((u) => u.src.join())).size > 1)) conflict = true;
    if (level === "state" && contested(now.state)) dd.append(el("div", { className: "note" }, t("contested")));
    const outside = !now[level] && [...(now.commune ?? []).map((u) => u.id), e.id].some((u) => byId.get(u).skips?.includes(level));
    if (outside) dd.append(el("div", { className: "muted" }, t(level === "county" ? "cityOutside" : "townOutside")));
    else if (!now[level]) {
      dd.append(el("div", { className: "muted" }, t("gap")));
      for (const u of close[level] ?? []) dd.append(el("div", { className: "near" }, t("nearest", { date: u.span[0].slice(0, 4) === u.span[1].slice(0, 4) ? longDate(u.day) : `${u.span[0].slice(0, 4)}–${u.span[1].slice(0, 4)}` }) + " ", unitButton(u.id), cite(u.src), gloss(u.id)));
    }
    list.append(el("div", {}, el("dt", {}, t(level)), dd));
  }
  return [list, conflict ? el("p", { className: "muted" }, t("disagree")) : null];
}
function history(id) {
  const rows = [], seen = new Set(), queue = [[id, null]];
  while (queue.length) {
    const [child, via] = queue.shift();
    if (seen.has(child)) continue;
    seen.add(child);
    for (const c of data.claims) if (c.child === child) { rows.push([c, via]); queue.push([c.parent, c.parent]); }
  }
  const start = (c) => (c.from ? changeRange(c.from)[0] : "");
  rows.sort(([a], [b]) => LEVELS.indexOf(byId.get(a.parent).level) - LEVELS.indexOf(byId.get(b.parent).level) || (start(a) < start(b) ? -1 : start(a) > start(b) ? 1 : 0));
  return el("details", {}, el("summary", {}, t("history")), el("ul", { className: "history" }, ...rows.map(([c, via]) =>
    el("li", {}, unitButton(c.parent), " ", when(c), cite(c.src), via ? el("span", { className: "note" }, t("via", { name: withType(byId.get(via)) })) : null, c.note ? el("span", { className: "note", lang: "en", dir: "ltr" }, c.note) : null))));
}
/** The years or the day of a part of the timeline. */
function span(s) {
  const a = s.from.slice(0, 4), b = s.to.slice(0, 4);
  if (s.sometime) return t("between", { a, b });
  if (s.now) return t(s.attested ? "todayShort" : "since", { a });
  if (s.from === s.to) return longDate(s.from);
  return s.open ? t("until", { b }) : a === b ? a : t("span", { a, b });
}
const middle = (s) => (s.now ? TODAY : new Date((Date.parse(s.from) + Date.parse(s.to)) / 2).toISOString().slice(0, 10));
let eras = [], erasOf = null, picked = null;
function timelinePart(e) {
  if (erasOf !== e.id) { eras = timeline(data, e.id, `${FIRST}-01-01`, TODAY); erasOf = e.id; }
  const own = fold(nameOf(e, true)), here = eras.flatMap((era) => era.steps).filter((s) => s.from <= day && day <= s.to).at(-1);
  const units = (list) => list.flatMap((u, i) => [i ? " / " : "", unitButton(u.id), u.certain && !u.partly ? null : el("span", { className: "tag", title: t("possibleHint") }, t(u.certain ? "partly" : "possible"))]);
  const row = (s, bare) => {
    const go = el("button", { type: "button", className: "when", title: t("showDate"), onclick: () => { picked = s.from; setDay(middle(s)); } }, span(s));
    go.dataset.from = s.from;
    const li = el("li", { className: s.units ? "" : "gap" }, go);
    if (s === here) { li.classList.add("here"); go.setAttribute("aria-current", "date"); }
    if (!s.units) { li.append(el("div", { className: "muted" }, t(bare ? "gapSpan" : "onlyState"))); return li; }
    if (s.names.some((n) => fold(n.name) !== own)) li.append(el("div", { className: "then", lang: "ro" }, el("bdi", {}, [...new Set(s.names.map((n) => n.name))].join(" / "))));
    li.append(el("div", {}, ...UNITS.filter((l) => s.units[l]).flatMap((l, i) => [i ? " · " : "", ...units(s.units[l].map((u) => (s.sometime ? { ...u, certain: true, partly: false } : u)))]), cite(s.src)));
    li.append(...s.notes.map((n) => el("span", { className: "note", lang: "en", dir: "ltr" }, n)));
    return li;
  };
  return [el("h3", {}, t("timeline")), el("ol", { className: "timeline" }, ...eras.map((era) => {
    const bare = !era.state.length;
    return el("li", { className: bare ? "bare" : "" }, bare && !era.steps.some((s) => s.units) ? null : el("div", { className: "era" }, ...(bare ? [`${t("state")}: ${t("gapSpan")}`] : [...units(era.state.map((u) => ({ ...u, certain: true, partly: false }))), cite([...new Set(era.state.flatMap((u) => u.src))])]), " ", el("span", { className: "muted" }, span(era)), contested(era.state) ? el("span", { className: "note" }, t("contested")) : null),
      el("ol", {}, ...era.steps.map((s) => row(s, bare))));
  }))];
}
function todayPart(e) {
  const part = [el("h3", {}, t("today"))], units = unitsOn(data, e.id, TODAY);
  const link = (x) => (x.xref?.wikidata ? el("a", { href: `https://www.wikidata.org/wiki/${x.xref.wikidata}`, target: "_blank", rel: "noopener" }, "Wikidata") : null);
  const line = (x, u) => [el("bdi", {}, nameOf(x, true)), ...["commune", "district", "county", "region", "state"].flatMap((l) => (u[l] ?? []).slice(0, 1).flatMap((k) => [" · ", unitButton(k.id)])), " · ", link(x)];
  if (Object.keys(units).some((l) => l !== "state")) {        // a place that is no more has only the state of its land
    part.push(el("div", {}, ...line(e, units)));
    if (similar.has(e.id)) part.push(el("span", { className: "note" }, t("spelling")));
  } else if (joined.has(e.id)) {
    const [id, src] = joined.get(e.id), town = byId.get(id);
    part.push(el("div", {}, `${t("todayJoined")}: `, el("button", { type: "button", className: "unit", onclick: () => choose(id) }, nameOf(town, true)), ...line(town, unitsOn(data, id, TODAY)).slice(1)), el("span", { className: "note", lang: "en", dir: "ltr" }, src));
  } else if (near.has(e.id)) { const [id, km] = near.get(e.id); part.push(el("div", { className: "near" }, `${t("todayNear")} (${km} km): `, ...line(byId.get(id), unitsOn(data, id, TODAY)))); }
  else part.push(el("div", { className: "muted" }, t("noMatch")));
  const parts = joinedHere.get(e.id) ?? [];
  if (parts.length) part.push(el("div", { className: "near" }, `${t("joinedHere")}: `, ...parts.map((id) => byId.get(id)).sort((a, b) => nameOf(a, true).localeCompare(nameOf(b, true), "ro")).flatMap((x, i) => [i ? ", " : "", el("button", { type: "button", className: "unit", onclick: () => choose(x.id) }, nameOf(x, true))])));
  for (const [id, km] of (nearOld.get(e.id) ?? []).slice(0, 5)) part.push(el("div", { className: "near" }, `${t("oldNear")} (${km} km): `, el("button", { type: "button", className: "unit", onclick: () => choose(id) }, nameOf(byId.get(id), true))));
  return part;
}
function membersPart(e) {
  const all = unitsOfAll(), list = places.filter((p) => all.get(p.id)[e.level]?.includes(e.id)).sort((a, b) => nameOf(a, true).localeCompare(nameOf(b, true), "ro"));
  return [el("h3", {}, t("members", { n: list.length.toLocaleString(SiteLang.locale(lang)) })), e.level === "state" || shapes.some(isChosen) ? null : el("p", { className: "note" }, t("borderUnknown")),
    el("div", { className: "members", lang: "ro" }, ...list.slice(0, 300).map((p) => el("button", { type: "button", className: "unit", onclick: () => choose(p.id) }, nameOf(p, true))), list.length > 300 ? "…" : null)];
}
function drawCard() {
  const card = $("card"), e = byId.get(chosen);
  card.hidden = !e;
  if (!e) return;
  cited = [];
  const stepAt = () => picked && card.querySelector(`.when[data-from="${picked}"]`), before = stepAt()?.getBoundingClientRect().top;
  const others = e.names.filter((n) => n.name !== unitName(e));
  const body = [
    el("div", { className: "head" }, el("h2", { lang: e.level === "state" ? lang : "ro" }, unitName(e)), el("button", { type: "button", className: "icon", ariaLabel: t("close"), title: t("close"), onclick: () => choose(null) }, "×")),
    el("div", { className: "muted" }, typeOf(e), e.coord || e.level !== "village" ? "" : ` · ${t("noCoord")}`),
    ...(e.level === "state" ? [] : [el("h3", {}, t("onDate", { date: longDate(day) })), ...chain(e.id)]),
    ...(e.level === "village" ? [...timelinePart(e), ...todayPart(e)] : membersPart(e)),
    others.length ? el("h3", {}, t("otherNames")) : null,
    others.length ? el("div", { className: "names" }, ...others.map((n) => el("span", { lang: n.lang === "rmy" ? "rom" : n.lang, dir: "auto", title: n.lang }, n.name))) : null,
    history(e.id),
  ];
  const report = "https://github.com/costinfl/hotar/issues/new?" + new URLSearchParams({ title: `${unitName(e)} (${e.id})`, body: `${location.href}\n\n` });
  card.replaceChildren(...body.filter(Boolean), el("h3", {}, t("sources")), el("ol", { className: "sources" }, ...cited.map((s) => sourceLine(s))), el("p", {}, el("a", { href: report, target: "_blank", rel: "noopener" }, t("report"))));
  const step = stepAt(); picked = null;
  if (step) {                                               // the step that was clicked stays under the pointer
    const box = document.querySelector("main"), scroller = getComputedStyle(box).overflowY === "auto" ? box : document.scrollingElement;
    step.focus({ preventScroll: true }); scroller.scrollTop += step.getBoundingClientRect().top - before;
  }
}
function sourceLine(id) {
  const s = data.sources[id] ?? { title: id };
  return el("li", { id: `source-${id}` }, s.credit ? `${s.credit}, ` : "", s.url ? el("a", { href: s.url, target: "_blank", rel: "noopener" }, s.title) : s.title,
    s.licence ? el("span", {}, " · ", s.licence_url ? el("a", { href: s.licence_url, target: "_blank", rel: "noopener" }, s.licence) : s.licence) : null, s.changes ? el("span", { className: "note", lang: "en", dir: "ltr" }, s.changes) : null);
}

// ---- controls

function choose(id, fit = false) {
  chosen = id;
  const e = byId.get(id);
  if (e?.level === "village" && e.coord) { if (!map.getBounds().pad(-0.1).contains(e.coord) || map.getZoom() < 9) map.setView(e.coord, Math.max(map.getZoom(), 10)); }
  else if (e && fit) {
    const all = unitsOfAll(), points = places.filter((p) => all.get(p.id)[e.level]?.includes(id)).map((p) => p.coord);
    if (points.length) map.fitBounds(points, { padding: [30, 30], maxZoom: 12 });
  }
  drawAreas(); drawPoints(); drawCard(); remember();
}
let pending = 0;
function setDay(next) {
  if (!/^\d{4}-\d\d-\d\d$/.test(next)) return;
  try { changeRange(next); } catch { return; }
  day = next < `${FIRST}-01-01` ? `${FIRST}-01-01` : next > TODAY ? TODAY : next;
  drawTime();
  cancelAnimationFrame(pending);
  pending = requestAnimationFrame(() => { drawAreas(); drawBorders(); drawPoints(); drawCard(); remember(); });
}
function setYear(y) {
  const rest = day.slice(4) === "-02-29" ? "-02-28" : day === TODAY ? "-07-01" : day.slice(4);
  const only = periods.find((p) => p.day && p.from === +y && p.last === +y);      // a census speaks about one day of its year
  setDay(only?.day ?? `${y}${rest}`);
}
function drawTime() {
  $("year").value = day.slice(0, 4); $("year-text").textContent = day.slice(0, 4);
  $("year").setAttribute("aria-valuetext", longDate(day));
  if ($("date").value !== day) $("date").value = day;
  const state = chosen ? unitsOn(data, chosen, day).state : null;
  const romanian = state ? state.some((s) => ROMANIA.has(s.id)) : day >= "1881-03-26";
  $("julian").textContent = romanian && day < JULIAN_UNTIL ? t("julian", { date: longDate(julian(day)) }) : "";
}
function drawPeriods() {
  const span = +TODAY.slice(0, 4) - FIRST, weight = (p) => 0.1 + 0.2 * p.levels.length;
  $("band").replaceChildren(...periods.map((p) => { const a = p.from ?? 0, b = p.last ?? 0; const i = el("i"); i.style.cssText = `left:${(a - FIRST) / span * 100}%;width:${Math.max(0, b - a) / span * 100}%;opacity:${Math.min(1, weight(p))};${p.now ? "left:auto;right:0" : ""}`; return i; }));
  $("span").textContent = `${FIRST}–${TODAY.slice(0, 4)} (${periods.length})`;
  $("periods").replaceChildren(...periods.map((p) => el("button", { type: "button", onclick: () => setDay(p.now ? TODAY : p.day ?? `${Math.max(p.from + 1, Math.min(p.last - 1, +day.slice(0, 4)))}-07-01`) },
    `${p.now ? t("todayShort") : p.from === p.last ? p.from : `${p.from}–${p.last}`} · ${t(p.area)}: ${p.levels.map((l) => (lang === "de" ? t(l) : t(l).toLocaleLowerCase(SiteLang.locale(lang)))).join(", ")}`)));
}
function remember() {
  const hash = new URLSearchParams();
  if (chosen) hash.set("place", chosen);
  hash.set("date", day); if (by !== "county") hash.set("by", by); hash.set("lang", lang);
  history_.replaceState(null, "", "#" + hash.toString().replaceAll("%3A", ":"));
}
const history_ = window.history;
function readHash() {
  const hash = new URLSearchParams(location.hash.slice(1));
  const id = hash.get("place"), known = id && (data.alias.get(id) ?? id);
  chosen = byId.has(known) ? known : null;
  if (COLOURS.includes(hash.get("by"))) by = hash.get("by");
  if (I18N[hash.get("lang")]) lang = hash.get("lang");
  return hash.get("date") ?? day;
}

function setUpSearch() {
  const q = $("q"), box = $("results"); let active = -1, found = [];
  const close = () => { box.hidden = true; q.setAttribute("aria-expanded", "false"); q.removeAttribute("aria-activedescendant"); };
  const mark = (i) => { active = i; [...box.children].forEach((li, k) => li.setAttribute("aria-selected", k === i)); if (i >= 0) { q.setAttribute("aria-activedescendant", `r${i}`); box.children[i].scrollIntoView({ block: "nearest" }); } };
  const pick = (i) => { if (!found[i]) return; close(); q.value = found[i].name; choose(found[i].entity.id, true); };
  const run = () => {
    found = find(q.value); active = -1;
    if (q.value.trim().length < 2) return close();
    box.replaceChildren(...(found.length ? found.map(({ entity: e, name }, i) => {
      let u = unitsOn(data, e.id, day);
      if (!Object.keys(u).some((l) => l !== "state")) u = Object.assign(Object.fromEntries(Object.entries(nearestTo(data, e.id, day, 300))), u);
      const where = ["commune", "district", "county", "state"].filter((l) => LEVELS.indexOf(l) > LEVELS.indexOf(e.level) && u[l] && !(l === "state" && u.county)).map((l) => withType(byId.get(u[l][0].id)));
      const main = nameOf(e, true);
      return el("li", { id: `r${i}`, role: "option", onmousedown: (ev) => { ev.preventDefault(); pick(i); } }, el("b", { dir: "auto" }, name), name === main ? "" : ` → ${main}`, " ", el("span", { className: "muted" }, typeOf(e)), el("small", {}, where.join(" · ")));
    }) : [el("li", { className: "muted" }, t("noResult"))]));
    box.hidden = false; q.setAttribute("aria-expanded", "true");
  };
  let timer; q.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(run, 120); });
  q.addEventListener("focus", () => { if (q.value.trim().length > 1 && box.hidden) run(); });
  q.addEventListener("blur", () => setTimeout(close, 100));
  q.addEventListener("keydown", (ev) => {
    if (ev.key === "ArrowDown" || ev.key === "ArrowUp") { ev.preventDefault(); if (found.length) mark((active + (ev.key === "ArrowDown" ? 1 : -1) + found.length) % found.length); }
    else if (ev.key === "Enter") { clearTimeout(timer); if (box.hidden || !found.length) run(); pick(Math.max(active, 0)); }
    else if (ev.key === "Escape") close();
  });
}

function translate() {
  lang = SiteLang.apply(lang);
  for (const e of document.querySelectorAll("[data-i18n]")) e.textContent = t(e.dataset.i18n);
  for (const e of document.querySelectorAll("[data-i18n-placeholder]")) e.placeholder = t(e.dataset.i18nPlaceholder);
  document.title = `${t("title")} · ${t("tagline")}`;
  $("map").setAttribute("aria-label", t("place"));
  $("by").replaceChildren(...COLOURS.map((l) => el("option", { value: l, selected: l === by }, t(l))));
  if (!data) return;
  const credits = Object.entries(data.sources).filter(([id, s], i, all) => s.licence && !/^act\d/.test(id) && all.findIndex(([, o]) => o.url === s.url && o.title === s.title && o.licence === s.licence) === i)      // the acts since 1981 are named where they are cited; the law that they change is here
    .map(([, s]) => `<a href="${s.url}" rel="noopener">${s.credit ? s.credit + ", " : ""}${s.title}</a> (${s.licence_url ? `<a href="${s.licence_url}" rel="noopener">${s.licence}</a>` : s.licence})`).join("; ");
  $("footer").innerHTML = t("purpose") + " " + t("footer", { sources: credits }) + ` <a href="status.html">${t("progress")}</a> · <a href="https://github.com/costinfl/hotar/blob/main/NOTICE.md">GitHub</a>`;
  drawPeriods(); drawTime();
}
function drawAll() { hues.clear(); drawAreas(); drawWater(); drawBorders(); drawPoints(); drawCard(); }

async function main() {
  $("year").min = FIRST; $("year").max = TODAY.slice(0, 4); $("date").max = TODAY;
  SiteLang.mount($("lang-menu"), (code) => { lang = code; translate(); drawBorders(); drawCard(); remember(); });
  translate();
  $("footer").textContent = t("loading");
  try { waterLines = await load(); } catch (error) { $("footer").textContent = t("error", { e: error.message }); return; }
  const old = new Set([...data.alias].filter(([from]) => from.startsWith("rohgis:")).map(([, to]) => to));
  for (const p of places) p.old = old.has(p.id);
  const wanted = readHash();
  addDots(); translate(); setUpSearch(); drawWater();
  map.invalidateSize({ animate: false }).fitBounds([[43.5, 20.4], [48.5, 30.2]], { animate: false });     // the controls have their full height now
  setDay(wanted);
  if (chosen) choose(chosen, true);
  $("year").addEventListener("input", (e) => setYear(e.target.value));
  $("prev").addEventListener("click", () => setYear(+day.slice(0, 4) - 1));
  $("next").addEventListener("click", () => setYear(+day.slice(0, 4) + 1));
  $("date").addEventListener("change", (e) => setDay(e.target.value));
  $("by").addEventListener("change", (e) => { by = e.target.value; drawAreas(); drawPoints(); remember(); });
  $("osm").addEventListener("change", (e) => { if (e.target.checked) osm.addTo(map); else osm.remove(); });
  map.on("zoomend", () => { drawAreas(); drawBorders(); drawPoints(); });
  map.on("moveend", drawCityNames);
  new ResizeObserver(() => map.invalidateSize({ animate: false })).observe($("map"));      // the controls below it change their height with the date
  const hint = L.tooltip({ direction: "top", offset: [0, -6] });
  let over = null, moving = 0;
  map.on("mousemove", (e) => {
    cancelAnimationFrame(moving);
    moving = requestAnimationFrame(() => {
      const found = placesAt(e.containerPoint), a = found[0] ?? areaAt(e.latlng);
      $("map").classList.toggle("pick", !!a);
      if (!a) { over = null; hint.remove(); return; }
      if (found.length) { if (a !== over) hint.setContent(placeHint(found)); over = a; hint.setLatLng(a.coord).addTo(map); return; }
      if (a !== over) hint.setContent([...new Set([a.unit, a.county])].filter(Boolean).map((u) => withType(byId.get(u))).join(" · "));
      over = a; hint.setLatLng(e.latlng).addTo(map);
    });
  });
  map.on("mouseout", () => { cancelAnimationFrame(moving); over = null; hint.remove(); });
  map.on("click", (e) => {
    const found = placesAt(e.containerPoint), a = !found.length && areaAt(e.latlng);
    if (found.length) choose(found[(found.findIndex((p) => p.id === chosen) + 1) % found.length].id);      // a second click takes the next place on the same spot
    else if (a) choose(by === "county" ? a.county ?? a.unit : a.unit);
  });
  window.addEventListener("hashchange", () => { const d = readHash(); translate(); setDay(d); if (chosen) choose(chosen, true); });
  new MutationObserver(drawAll).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", drawAll);
  document.body.dataset.ready = "1";
}
main();
