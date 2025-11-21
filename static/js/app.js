document.getElementById("saveBtn").addEventListener("click", async () => {
    const note = document.getElementById("summaryText").textContent;

    if (!note.trim()) {
        alert("Nothing to save!");
        return;
    }

    fetch("/save_note", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ note })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
    });
});
