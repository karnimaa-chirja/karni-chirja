// गाँव के नाम का मिलान जाँचना (v156): node tools/gaon_jaanch.js <gaon.json> [नाम …]; app.js का असली कोड चलता है. नाम न दें तो पक्की कसौटी, ग़लत हो तो exit 1
const fs = require("fs"), s = fs.readFileSync(__dirname + "/../src/app.js", "utf8"), d = JSON.parse(fs.readFileSync(process.argv[2] || __dirname + "/../public/gaon.json", "utf8"));
const kaat = (a, b) => s.slice(s.indexOf(a), s.indexOf(b, s.indexOf(a)));
const M = new Function("getJ", "esc", kaat("  var RK = {", "  /* पहले अक्षर वाली खोज") + "var GAN=null;" + kaat("  var gaonQ = null;", "  function gaonKhana(") + ";return {lao:gaonLao, saaf:saafGaon, likho:gLikho, sujhav:function(q){return gSujhav(q).map(function(r){return gLikho(r.e.dn||r.e.x[0],r.e.x[2])})}}")(() => ({ then: f => f(d) }), x => x);
M.lao(() => {});
const m = v => { const r = M.saaf(v); return r ? M.likho(r.g, r.d) : null; };
if (process.argv[3]) { for (const v of process.argv.slice(3)) console.log(v, "→", m(v), "| सुझाव:", M.sujhav(v).join(" ; ")); process.exit(); }
const K = { "Bhadresh": "भादरेश, जिला बाड़मेर", "bhadaresh": "भादरेश, जिला बाड़मेर", "भादरेस": "भादरेश, जिला बाड़मेर", "भादरेश, जिला बाड़मेर": "भादरेश, जिला बाड़मेर", "Balewa, Barmer": "बालेवा, जिला बाड़मेर", "राणास (नागौर)": "राणास, जिला नागौर", "sura charnan": "सुरा, जिला बाड़मेर", "Shiv marwar nagour": "शिव, जिला नागौर", "नगरी जिला जयपुर": "नगरी, जिला जयपुर", "Bhinyad": "भींयाड़, जिला बाड़मेर", "mirgesar": "मिरगेसर, जिला पाली", "पुषड": "पुषड, जिला बाड़मेर", "रामपुरा": null, "शिव": null, "jodhpur": null, "bhad": null, "harsani": "हरसांणी, जिला बाड़मेर", "": null };
let g = 0; for (const v in K) { const r = m(v), a = r && r.normalize("NFC"), b = K[v] && K[v].normalize("NFC"); if (a !== b) { g++; console.log("✗", v, "→", r, "चाहिए", K[v]); } }
console.log(g ? `✗ गाँव के मिलान में ${g} ग़लत` : `✓ गाँव का मिलान ठीक (${Object.keys(K).length} नमूने, ${d.g.length} गाँव)`); process.exit(g ? 1 : 0);
