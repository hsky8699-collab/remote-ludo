# VoiceDrive Assistant — Python/Kivy

यह काम `voicedrive-python` branch में अलग रखा गया है; `main` branch और Ludo project को नहीं बदला गया है।

## Build APK
GitHub Actions में **Build VoiceDrive Python APK** workflow push पर अपने-आप चलेगा और Actions artifact में debug APK देगा। Workflow को Actions टैब से manually भी चलाया जा सकता है।

## Current scope
- Kivy आधारित Python Android UI
- Android shared-storage summary और user-granted all-files access
- File scan तथा SHA-256 duplicate detection
- Duplicate हटाने से पहले confirmation

## Known limitations
- Android device पर अभी real-device validation बाकी है। Android 11+ में all-files access special permission उपयोगकर्ता को Settings में देनी होगी; कुछ protected directories scan नहीं होंगी।
- Assistant अभी text-command आधारित है; speech recognition और Hindi TTS native bridge अधूरे हैं।
- Linux tab असली Kali Linux नहीं चलाता। Kali NetHunter/proot runtime अलग integration है और अभी शामिल नहीं है।
- APK को successful build और device testing के बाद ही complete माना जाएगा।
