# Remote Ludo — दो Android Apps

## फोल्डर
- `game-apk/`: Main Ludo game, board, 4 रंग, dice, turn, token move, capture, safe cells, six-to-start और win check का playable prototype.
- `controller-apk/`: अलग remote app; 1–6 manual dice number और New Game command भेजता है.
- `.github/workflows/build-apks.yml`: GitHub Actions से दोनों debug APK build.

## Firebase जरूरी है
1. Firebase Console में नया project बनाएँ: https://console.firebase.google.com/
2. Realtime Database बनाएँ और Project Settings में Web App register करें.
3. Web config के apiKey, authDomain, databaseURL, projectId, appId दोनों `firebase-config.js` में भरें.
4. Firebase Authentication जोड़ें और database rules को authenticated room members तक सीमित करें. बिना authentication के public read/write rules न लगाएँ.
5. दोनों ऐप में एक ही Room Code डालें. Main Game में Connect, फिर Controller में Connect.

## GitHub से APK build
1. ZIP extract करें.
2. ZIP के अंदर की सभी files/folders repository के root में upload करें (ZIP अकेली upload न करें).
3. `.github/workflows/build-apks.yml` repository में होना चाहिए.
4. Actions → Build Remote Ludo APKs → Run workflow.
5. दोनों matrix jobs सफल होने पर Artifacts से `game-apk-debug-apk` और `controller-apk-debug-apk` डाउनलोड करें. Artifact ZIP extract करके `app-debug.apk` install करें.

## जरूरी सीमाएँ
यह अभी परीक्षण योग्य prototype है; इसे final commercial-grade या Ludo King जैसा पूर्ण multiplayer game न मानें। Firebase config सेट है, लेकिन सुरक्षित live connection के लिए Firebase Authentication (Anonymous sign-in) enable करना और Database Rules लगाना बाकी है। Ludo King के proprietary graphics/sounds नहीं हैं। Firebase config के बिना internet remote काम नहीं करेगा। Debug APK testing के लिए है; Play Store/release के लिए signing key और release build चाहिए। दो फोन पर real testing के बाद rules, UX और edge cases को और सुधारना होगा.
