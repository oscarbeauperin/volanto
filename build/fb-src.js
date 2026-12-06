import { initializeApp } from "firebase/app";
import { getAuth, onAuthStateChanged, GoogleAuthProvider, signInWithPopup, signInWithRedirect, signOut, browserLocalPersistence, setPersistence } from "firebase/auth";
import { initializeFirestore, persistentLocalCache, persistentMultipleTabManager, collection, doc, setDoc, deleteDoc, onSnapshot } from "firebase/firestore";

const cfg = window.FIREBASE_CONFIG;
if (cfg && cfg.apiKey) {
  const app = initializeApp(cfg);
  const auth = getAuth(app);
  setPersistence(auth, browserLocalPersistence).catch(() => {});
  let fs;
  try { fs = initializeFirestore(app, { localCache: persistentLocalCache({ tabManager: persistentMultipleTabManager() }) }); }
  catch (e) { fs = initializeFirestore(app, {}); }
  const wrapDoc = s => ({ id: s.id, exists: s.exists(), data: () => s.data(), metadata: s.metadata });
  const docRef = (base, path) => {
    const r = doc(fs, base + "/" + path);
    return {
      set: data => setDoc(r, data),
      delete: () => deleteDoc(r),
      onSnapshot: (next, err) => onSnapshot(r, s => next(wrapDoc(s)), err),
    };
  };
  const api = {
    onUser: cb => onAuthStateChanged(auth, cb),
    signIn: async () => {
      const p = new GoogleAuthProvider();
      p.setCustomParameters({ prompt: "select_account" });
      try { await signInWithPopup(auth, p); }
      catch (e) {
        if (e && (e.code === "auth/popup-blocked" || e.code === "auth/operation-not-supported-in-this-environment")) await signInWithRedirect(auth, p);
        else throw e;
      }
    },
    signOut: () => signOut(auth),
    db: uid => {
      const base = "users/" + uid;
      return {
        doc: path => docRef(base, path),
        collection: name => {
          const c = collection(fs, base + "/" + name);
          return {
            doc: id => docRef(base, name + "/" + id),
            onSnapshot: (next, err) => onSnapshot(c, s => next({ docs: s.docs.map(wrapDoc), metadata: s.metadata, size: s.size, empty: s.empty }), err),
          };
        },
      };
    },
  };
  window.FB = api;
}
