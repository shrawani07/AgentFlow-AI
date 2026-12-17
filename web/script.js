const $ = (id) => document.getElementById(id);

function show(event) {
  if (event.agent) {
    const item = document.createElement("li");
    const box = document.createElement("details");
    const title = document.createElement("summary");
    const body = document.createElement("pre");
    title.textContent = `${event.agent}: ${event.status}`;
    body.textContent = `Input:\n${event.input}\n\nOutput:\n${event.output || event.error}`;
    box.append(title, body);
    item.append(box);
    $("agents").append(item);
    $("message").textContent = event.error || "Working…";
  } else if (event.error) {
    $("message").textContent = event.error;
  } else {
    $("verdict").textContent = event.review.approved
      ? "Approved by the AI reviewer. This is not independent fact verification."
      : `Not approved. Check the claims yourself. ${event.review.feedback}`;
    $("report").textContent = `${event.report}\n\nReferences\n${event.references}`;
    $("download").href = `/api/report/${event.id}`;
    $("result").hidden = false;
    $("message").textContent = "Done.";
  }
}

$("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const button = e.target.querySelector("button");
  button.disabled = true;
  $("agents").replaceChildren();
  $("result").hidden = true;
  $("message").textContent = "Working…";
  try {
    const response = await fetch("/api/research", { method: "POST", body: new FormData(e.target) });
    if (!response.ok) throw new Error((await response.json()).detail);
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      const lines = (buffer + value).split("\n");
      buffer = lines.pop();
      lines.filter(Boolean).forEach((line) => show(JSON.parse(line)));
    }
  } catch (error) {
    $("message").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
