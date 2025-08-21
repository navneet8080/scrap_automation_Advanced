let manifest = [];
let index = 0;

// मैनिफेस्ट फ़ाइल लोड करें
fetch('/manifest')
  .then(res => res.json())
  .then(data => {
    manifest = data;
    // पहली बार चलाने के लिए फ़ंक्शन कॉल करें
    playNext();
  })
  .catch(err => console.error("Manifest load error:", err));

function playNext() {
  // अगर मैनिफेस्ट खाली है तो रुक जाएं
  if (manifest.length === 0) return;

  const item = manifest[index];
  const headlineEl = document.getElementById('headline');
  const audioPlayer = document.getElementById('audioPlayer');

  // हेडलाइन टेक्स्ट सेट करें
  headlineEl.textContent = item.text;

  // ऑडियो का सोर्स सेट करें
  audioPlayer.src = "/static/" + item.audio;

  // 💡 **यही असली फिक्स है**
  // प्ले करने का प्रयास करें और एरर को पकड़ें
  const playPromise = audioPlayer.play();

  if (playPromise !== undefined) {
    playPromise.then(_ => {
      // ऑडियो सफलतापूर्वक चल रहा है
      console.log("Audio playing successfully:", item.audio);
    }).catch(error => {
      // ऑडियो चलाने में विफल रहा
      console.error("Audio play failed:", error);
      // आप यहां ऑडियो को म्यूट करके चलाने का प्रयास कर सकते हैं
      // audioPlayer.muted = true;
      // audioPlayer.play();
    });
  }

  // अगले आइटम के लिए इंडेक्स बढ़ाएं
  index = (index + 1) % manifest.length;

  // 15 सेकंड के बाद अगला आइटम चलाएं
  setTimeout(playNext, 15000);
}