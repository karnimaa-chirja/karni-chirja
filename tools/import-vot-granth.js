// एक बार चलने वाला: vbe-order-tracker के granth ऐप (data/*.js) से हरिरस (पाठ क) और देवियांण
// को इस साइट के JSON ढाँचे में बदलता है। पाठ अक्षरशः वैसा ही, सिर्फ़ ढाँचा बदलता है।
// उपयोग: node tools/import-vot-granth.js <vot-repo-path>
const fs = require("fs"), path = require("path");
const SRC = process.argv[2], OUT = path.join(__dirname, "..", "data/sahitya/isardas-ji");
global.window = {};
for (const f of ["hariras-meta.js", "hariras-k.js", "deviyaan.js"]) require(path.resolve(SRC, "data", f));
const R = t => [{ t, sup: false }];
const L = lines => lines.map(R);

// ---- हरिरस (पाठ क · महादान जी बारहठ संपादित) ----
const m = window.GRANTH_DATA.hariras, K = window.GRANTH_TEXT.hariras.k;
const ids = Object.keys(K).map(Number).sort((a, b) => a - b);
const kh = []; let cur = null;
for (const id of ids) {
  const v = K[id];
  if (!cur || (v.shirshak && v.shirshak !== cur["शीर्षक"])) { cur = { "शीर्षक": v.shirshak || "हरिरस", "प्रकार": "मूल ग्रंथ", "सामग्री": [] }; kh.push(cur); }
  const c = { "प्रकार": v.chhand, "संख्या": v.id, "मूल_पाठ": L(v.mool) };
  if (v.arth) c["व्याख्या"] = [R(v.arth)];
  if (v.shabdarth && v.shabdarth.length) c["शब्दार्थ"] = v.shabdarth.map(s => `${s.shabd} – ${s.arth}`);
  kh[kh.length - 1]["सामग्री"].push(c);
}
const types = [...new Set(ids.map(i => K[i].chhand))];
const hariras = { id: "hariras", "शीर्षक": m.title + " — पाठ क", "उपशीर्षक": m.note, "रचयिता": m.author, "संपादक": "महादान जी बारहठ", "विषय_संत": ["ईसरदास जी"], "भाषा": ["डिंगल", "हिन्दी"], "छंद": types.join(", "), "खंड": kh };

// ---- देवियांण ----
const d = window.GRANTH_DATA.deviyaan;
const dkh = d.sections.map(s => {
  const typ = s.title.replace(/^छ(?:न्|ं)?द\s*[–-]\s*/, "").replace(/^देवियांण पाठ माहात्म्य$/, "पाठ माहात्म्य");
  const items = [];
  if (s.id === "chittilaul") items.push({ "प्रकार": "गद्य", "पाठ": R(s.subtitle) });
  for (const v of s.verses) {
    if (v.n == null) { items.push({ "प्रकार": "पद्य", "पाठ": L(v.lines) }); continue; }
    const c = { "प्रकार": typ, "संख्या": v.n, "मूल_पाठ": L(v.lines) };
    if (v.artha) c["व्याख्या"] = [R(v.artha)];
    if (v.shabdarth && v.shabdarth.length) c["शब्दार्थ"] = v.shabdarth.map(x => typeof x === "string" ? x : `${x.shabd} – ${x.arth}`);
    items.push(c);
  }
  return { "शीर्षक": s.title, "प्रकार": "मूल ग्रंथ", "सामग्री": items };
});
const deviyaan = { id: "deviyaan", "शीर्षक": d.title, "उपशीर्षक": d.note, "रचयिता": "चारण महात्मा श्री ईसरदासजी बारहठ", "विषय_संत": ["ईसरदास जी"], "भाषा": ["डिंगल", "हिन्दी"], "छंद": "अडल, भुजंगी, छप्पय, चित्त इलौळ", "खंड": dkh };

for (const [id, obj] of [["hariras", hariras], ["deviyaan", deviyaan]]) {
  fs.mkdirSync(path.join(OUT, id), { recursive: true });
  fs.writeFileSync(path.join(OUT, id, id + ".json"), JSON.stringify(obj, null, 1));
}
// मिलान: हर मूल पंक्ति और अर्थ नए JSON में अक्षरशः
let n = 0, miss = 0;
const all = JSON.stringify([hariras, deviyaan]);
for (const id of ids) for (const t of [...K[id].mool, K[id].arth || ""]) { if (t) { n++; if (!all.includes(JSON.stringify(t))) miss++; } }
for (const s of d.sections) for (const v of s.verses) for (const t of [...v.lines, v.artha || ""]) { if (t) { n++; if (!all.includes(JSON.stringify(t))) miss++; } }
console.log("हरिरस", ids.length, "दोहा/छंद,", kh.length, "खंड · देवियांण", dkh.map(k => k["सामग्री"].length).join("+"), "· जाँचे", n, "टुकड़े, छूटे", miss);
