let recordBtn = document.getElementById('recordBtn');
let micIcon = document.getElementById('micIcon');
let transcript = document.getElementById('transcript');
let summarizeBtn = document.getElementById('summarizeBtn');
let saveBtn = document.getElementById('saveBtn');
let message = document.getElementById('message');

let recognition;
let finalTranscript = '';

if ('webkitSpeechRecognition' in window) {
  recognition = new webkitSpeechRecognition();
  recognition.continuous = true;
  recognition.interimResults = true;
  recognition.lang = 'en-IN';
} else {
  alert("Speech Recognition not supported in your browser 😔");
}

recordBtn.addEventListener('click', () => {
  if (recordBtn.innerText === 'Start Recording') {
    recognition.start();
    micIcon.classList.add('active');
    recordBtn.innerText = 'Stop Recording';
    message.innerText = "Listening...";
  } else {
    recognition.stop();
    micIcon.classList.remove('active');
    recordBtn.innerText = 'Start Recording';
    message.innerText = "Recording stopped.";
  }
});

recognition.onresult = (event) => {
  let interimTranscript = '';
  for (let i = event.resultIndex; i < event.results.length; ++i) {
    if (event.results[i].isFinal) {
      finalTranscript += event.results[i][0].transcript + ' ';
    } else {
      interimTranscript += event.results[i][0].transcript;
    }
  }
  transcript.value = finalTranscript + interimTranscript;
};

recognition.onerror = (e) => {
  message.innerText = "Error: " + e.error;
  micIcon.classList.remove('active');
  recordBtn.innerText = 'Start Recording';
};

// 🧠 Summarize Text via Flask Backend
summarizeBtn.addEventListener('click', async () => {
  let text = transcript.value.trim();
  if (!text) return (message.innerText = "Please record or type something first.");

  message.innerText = "Summarizing...";
  try {
    const res = await fetch('http://127.0.0.1:5000/summarize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });

    if (!res.ok) throw new Error("Network error");
    const data = await res.json();
    transcript.value = data.summary;
    message.innerText = "✅ Summarization complete.";
  } catch (err) {
    message.innerText = "❌ Network error summarizing.";
  }
});

// 💾 Save Button (optional local save)
saveBtn.addEventListener('click', () => {
  if (!transcript.value.trim()) return (message.innerText = "Nothing to save!");
  const blob = new Blob([transcript.value], { type: "text/plain;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "note.txt";
  link.click();
  message.innerText = "✅ Note saved locally!";
});
