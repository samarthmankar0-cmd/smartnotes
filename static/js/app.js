// ======== MIC (Browser Speech API) ========
const recordBtn = document.getElementById("recordBtn");
const micIcon = document.getElementById("micIcon");
const transcriptArea = document.getElementById("transcript");

let recognition;
let isRecording = false;

if (!("webkitSpeechRecognition" in window)) {
    alert("Speech recognition not supported. Use Google Chrome.");
}

recordBtn.addEventListener("click", () => {
    if (!recognition) {
        recognition = new webkitSpeechRecognition();
        recognition.lang = "en-IN";
        recognition.continuous = true;
        recognition.interimResults = true;

        recognition.onstart = () => {
            isRecording = true;
            recordBtn.innerText = "Stop Recording";
            micIcon.classList.add("recording");
        };

        recognition.onresult = (event) => {
            let text = "";
            for (let i = event.resultIndex; i < event.results.length; i++) {
                text += event.results[i][0].transcript;
            }
            transcriptArea.value = text;
        };

        recognition.onerror = (event) => {
            alert("Mic error: " + event.error);
        };

        recognition.onend = () => {
            isRecording = false;
            recordBtn.innerText = "Start Recording";
            micIcon.classList.remove("recording");
        };
    }

    if (!isRecording) recognition.start();
    else recognition.stop();
});

// ======== SUMMARIZE BUTTON ========
const summarizeBtn = document.getElementById("summarizeBtn");
const summaryOutput = document.getElementById("summaryOutput");

summarizeBtn.addEventListener("click", async () => {
    const text = transcriptArea.value.trim();
    if (!text) return alert("Enter or record text first!");

    try {
        const res = await fetch("/summarize", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });
        const data = await res.json();
        summaryOutput.innerText = data.summary || data.error;
    } catch (err) {
        alert("Error summarizing: " + err);
    }
});

// ======== SAVE BUTTON ========
const saveBtn = document.getElementById("saveBtn");

saveBtn.addEventListener("click", async () => {
    const text = transcriptArea.value.trim();
    if (!text) return alert("Enter or record text first!");

    try {
        const res = await fetch("/save_note", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ note: text })
        });

        const data = await res.json();
        if (res.ok) {
            alert(data.message);
            transcriptArea.value = "";
            summaryOutput.innerText = "";
        } else {
            alert(data.message || data.error);
        }
    } catch (err) {
        alert("Error saving note: " + err);
    }
});
