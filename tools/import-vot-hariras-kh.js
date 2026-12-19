// एक बार चलने वाला: vbe-order-tracker के granth ऐप से हरिरस पाठ ख (गुजराती स्रोत, 1–361)
// को इस साइट के JSON ढाँचे में बदलता है। पाठ अक्षरशः वैसा ही, सिर्फ़ ढाँचा बदलता है।
// उपयोग: node tools/import-vot-hariras-kh.js <vot-repo-path>
const fs = require("fs"), path = require("path");
const SRC = process.argv[2], OUT = path.join(__dirname, "..", "data/sahitya/isardas-ji/hariras-kh");
global.window = {};
for (const f of ["hariras-meta.js", "hariras-kh.js"]) require(path.resolve(SRC, "data", f));
const R = t => [{ t, sup: false }];
const m = window.GRANTH_DATA.hariras, KH = window.GRANTH_TEXT.hariras.kh;
const khand = m.bhaag.map(b => {
  const typ = (b.title.match(/·\s*(\S+)/) || [])[1] || "दोहा";
  const items = [];
  for (let n = b.from; n <= b.to; n++) {
    const v = KH[n]; if (!v) continue;
    const c = { "प्रकार": v.chhand || typ, "संख्या": v.id, "मूल_पाठ": v.mool.map(R) };
    if (v.arth) c["व्याख्या"] = [R(v.arth)];
    items.push(c);
  }
  return { "शीर्षक": b.subtitle, "प्रकार": "मूल ग्रंथ", "सामग्री": items };
});
const book = { id: "hariras-kh", "शीर्षक": "हरिरस — पाठ ख", "उपशीर्षक": "गुजराती स्रोत · सम्पूर्ण " + m.count + " छंद, हिंदी अर्थ सहित", "रचयिता": m.author, "विषय_संत": ["ईसरदास जी"], "भाषा": ["डिंगल", "हिन्दी"], "छंद": "दोहा, छंद, छप्पय", "खंड": khand };
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, "hariras-kh.json"), JSON.stringify(book, null, 1));
const all = JSON.stringify(book); let n = 0, miss = 0, cnt = 0;
for (const k of Object.keys(KH)) for (const t of [...KH[k].mool, KH[k].arth || ""]) if (t) { n++; if (!all.includes(JSON.stringify(t))) miss++; }
khand.forEach(k => cnt += k["सामग्री"].length);
console.log("पाठ ख:", cnt, "छंद,", khand.length, "खंड · जाँचे", n, "टुकड़े, छूटे", miss, "· स्रोत में", Object.keys(KH).length);
