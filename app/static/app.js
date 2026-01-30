async function loadEvents() {
  try {
    const res = await fetch("/events");
    const events = await res.json();

    const container = document.getElementById("events");
    container.innerHTML = "";

    events.forEach(e => {
      let text = "";

      if (e.action_type === "PUSH") {
        text = `${e.author} pushed to ${e.to_branch} on ${new Date(e.timestamp).toUTCString()}`;
      }

      if (e.action_type === "PULL_REQUEST") {
        text = `${e.author} submitted a pull request from ${e.from_branch} to ${e.to_branch} on ${new Date(e.timestamp).toUTCString()}`;
      }

      if (e.action_type === "MERGE") {
        text = `${e.author} merged branch ${e.from_branch} to ${e.to_branch} on ${new Date(e.timestamp).toUTCString()}`;
      }

      const div = document.createElement("div");
      div.className = "event";
      div.innerText = text;

      container.appendChild(div);
    });
  } catch (err) {
    console.error("Failed to load events", err);
  }
}

// initial load
loadEvents();

// poll every 15 seconds
setInterval(loadEvents, 15000);
