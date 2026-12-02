# Aaron's 40th: pick our beach

A one-page site where friends browse the trip options, vote as often as they like, and comment. No accounts needed.

- `index.html`: the whole site (GitHub Pages serves it).
- `firestore.rules`: the database rules that keep votes and comments tidy.

Until the database is connected, the page runs in preview mode and saves votes and comments only in each visitor's own browser.

## Set up the shared database (Firebase, free Spark plan)

1. Go to console.firebase.google.com and create a project (Google Analytics can be off).
2. Build > Firestore Database > Create database. Pick a location near your friends and start in **production mode**.
3. Firestore > Rules: replace everything with the contents of `firestore.rules`, then Publish.
4. Project settings (gear icon) > Your apps > Web (`</>`). Register an app (no Hosting needed) and copy the `firebaseConfig` object.
5. In `index.html`, find `const FIREBASE_CONFIG = null;` and replace `null` with that object.

The web config isn't a secret; it's meant to sit in public pages. The rules are what protect the data.

## Publish on GitHub Pages

1. Create a **public** repository (Pages on a private repo needs a paid plan).
2. Add `index.html` (and these other files) to the main branch.
3. Settings > Pages > Source: "Deploy from a branch", branch `main`, folder `/ (root)`. Save.
4. After a minute the site is at `https://<your-username>.github.io/<repo-name>/`.

## What open voting means

- Anyone with the link can vote as many times as they want, so the counts show enthusiasm, not a headcount.
- Anyone with the link can post a comment under any name. There's no moderation.
- The rules stop the worst of it: votes only go up by one at a time, nobody can lower or delete a count, and comments are capped at 1,000 characters.
- To remove a comment or reset a count, open Firestore in the Firebase console and delete the document.
- Usage stays well inside the free plan for a group of friends.

## Where the numbers come from

Expedia week totals with taxes for Aug 7 to 14, 2027, checked Dec 2, 2026. Flights aren't included. Prices change; check the listing before booking.

Resort photos are each resort's main photo on Tripadvisor, linked to its Tripadvisor page. Divi Village uses a listing photo saved in `img/`. Houses with an Expedia listing show that listing's main photo. The four Costa Rica villas without a listing use a Wikimedia Commons beach photo linked to its file page for credit and license. If a photo can't load, the card shows a drawn beach instead.
