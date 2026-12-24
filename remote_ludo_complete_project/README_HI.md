# Remote Ludo — दो Android Apps

## ऐप
- `game-apk/`: 4 रंगों वाला Ludo बोर्ड और Game स्क्रीन।
- `controller-apk/`: दूसरे मोबाइल से पासा फेंकने और नया गेम शुरू करने का Controller।
- दोनों ऐप एक ही Firebase Room Code पर बात करते हैं।
- Firebase Anonymous Authentication SDK कोड में जोड़ा गया है।

## Firebase सेटअप — एक बार करना जरूरी
Firebase प्रोजेक्ट: `remote-ludo-6d557`

1. [Authentication Providers](https://console.firebase.google.com/project/remote-ludo-6d557/authentication/providers) खोलें।
2. **Sign-in method** में **Anonymous** चुनकर Enable करें और Save दबाएँ।
3. [Realtime Database Rules](https://console.firebase.google.com/project/remote-ludo-6d557/database/remote-ludo-6d557-default-rtdb/rules) खोलें।
4. इस repository की `database.rules.json` फाइल का पूरा JSON Rules editor में paste करके **Publish** दबाएँ।
5. दोनों ऐप में एक ही Room Code डालें। पहले Game ऐप में Connect, फिर Controller ऐप में Connect करें।

नोट: API key वेब ऐप की सामान्य Firebase config है। Database access को Anonymous sign-in और Rules से सीमित किया गया है। Room code को निजी पासवर्ड न मानें।

## APK बनाना
1. GitHub में **Actions** खोलें।
2. **Build Capacitor Android APKs** चुनें।
3. **Run workflow** दबाकर branch `firebase-setup` चुनें।
4. दोनों jobs सफल होने पर इसी run के Artifacts से `game-apk-debug-apk` और `controller-apk-debug-apk` ZIP डाउनलोड करें।
5. ZIP extract करके `app-debug.apk` install करें।

## अभी की स्थिति और सीमाएँ
यह परीक्षण योग्य prototype है, अभी final commercial-grade Ludo या Ludo King के बराबर पूर्ण multiplayer game नहीं है। Firebase rules publish करना, Anonymous provider enable करना, वर्तमान branch से नया APK build करना और दो असली Android फोन पर परीक्षण बाकी है। Debug APK testing के लिए है; Play Store/release APK के लिए signing configuration चाहिए।
