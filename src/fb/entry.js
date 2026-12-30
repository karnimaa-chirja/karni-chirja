// Firebase (auth + firestore) — esbuild से public/fb.js बनता है (tools/build_fb.sh). app.js इसे ज़रूरत पर लोड करता है.
import { initializeApp } from "firebase/app";
import { getAuth, onAuthStateChanged, createUserWithEmailAndPassword, signInWithEmailAndPassword, signOut, deleteUser, GoogleAuthProvider, signInWithPopup, browserLocalPersistence, setPersistence } from "firebase/auth";
import { getFirestore, doc, getDoc, setDoc, deleteDoc, collection, getDocs, serverTimestamp, increment } from "firebase/firestore";
const DOM = "@u.karni-chirja.web.app";
let app, auth, db, oapp, oauth, odb;
const OWNER = "karnimaachirja@gmail.com";
function initO() { // संकलनकर्ता का अलग instance — आम खाते को लॉगआउट नहीं करता
  if (oapp) return;
  oapp = initializeApp(window.KC_FB, "owner");
  oauth = getAuth(oapp); odb = getFirestore(oapp);
  setPersistence(oauth, browserLocalPersistence).catch(() => {});
}
function init() {
  if (app) return;
  app = initializeApp(window.KC_FB);
  auth = getAuth(app); db = getFirestore(app);
  setPersistence(auth, browserLocalPersistence).catch(() => {});
}
const api = {
  onUser(cb) { init(); return onAuthStateChanged(auth, cb); },
  phoneOf(u) { return u && u.email && u.email.endsWith(DOM) ? u.email.slice(0, -DOM.length) : ""; },
  async signup(phone, pin, data) {
    init();
    const c = await createUserWithEmailAndPassword(auth, phone + DOM, pin);
    let old = {};
    try { const s = await getDoc(doc(db, "users", phone)); if (s.exists()) old = s.data(); } catch (e) {}
    const d = Object.assign({ fav: [], vfav: [], visits: 0 }, old, data, { phone, created: old.created || serverTimestamp(), seen: serverTimestamp() });
    await setDoc(doc(db, "users", phone), d);
    return c.user;
  },
  async login(phone, pin) { init(); const c = await signInWithEmailAndPassword(auth, phone + DOM, pin); return c.user; },
  async load(phone) { init(); const s = await getDoc(doc(db, "users", phone)); return s.exists() ? s.data() : null; },
  async save(phone, patch) { init(); await setDoc(doc(db, "users", phone), Object.assign({}, patch, { seen: serverTimestamp() }), { merge: true }); },
  async visit(phone) { init(); await setDoc(doc(db, "users", phone), { seen: serverTimestamp(), visits: increment(1) }, { merge: true }); },
  async logout() { init(); await signOut(auth); },
  async remove(phone) { init(); await deleteDoc(doc(db, "users", phone)); await deleteUser(auth.currentUser); },
  async ownerLogin() { initO(); const p = new GoogleAuthProvider(); p.setCustomParameters({ prompt: "select_account" }); const u = (await signInWithPopup(oauth, p)).user; if (u.email !== OWNER) { await signOut(oauth); throw { code: "owner/wrong" }; } return u; },
  ownerUser(cb) { initO(); const off = onAuthStateChanged(oauth, (u) => { off(); cb(u && u.email === OWNER ? u : null); }); },
  async ownerLogout() { initO(); await signOut(oauth); },
  async janLikho(t) { initO(); await setDoc(doc(odb, "jan", "pasand"), { t, at: serverTimestamp() }); }, // v180: सबकी पसंद की कुल गिनती (किसी का नाम नहीं)
  async allUsers() { initO(); const q = await getDocs(collection(odb, "users")); return q.docs.map((d) => Object.assign({ id: d.id }, d.data(), { created: d.data().created && d.data().created.toDate ? d.data().created.toDate().getTime() : 0, seen: d.data().seen && d.data().seen.toDate ? d.data().seen.toDate().getTime() : 0 })); },
};
window.KCFB = api;
window.dispatchEvent(new Event("kcfb"));
