const STATE_LABELS = {
  idle: "Idle",
  listening_wake: "Listening for wake word",
  listening_command: "Listening...",
  thinking: "Thinking...",
  speaking: "Speaking",
};

const orb = document.getElementById("orb");
const stateLabel = document.getElementById("state-label");
const heardPreview = document.getElementById("heard-preview");
const messagesEl = document.getElementById("messages");
const toolsListEl = document.getElementById("tools-list");
const connDot = document.getElementById("conn-dot");
const statusModel = document.getElementById("status-model");
const statusStt = document.getElementById("status-stt");
const statusVoice = document.getElementById("status-voice");
const statusConn = document.getElementById("status-conn");
const voiceSelect = document.getElementById("voice-select");
const manualText = document.getElementById("manual-text");
const manualBtn = document.getElementById("manual-btn");
const clearBtn = document.getElementById("clear-btn");

let activeTools = new Map();
let heardClearTimer = null;
let ws = null;

function setState(state) {
  orb.className = `orb ${state}`;
  stateLabel.textContent = STATE_LABELS[state] || state;
  stateLabel.classList.toggle("active", state !== "idle");
}

function addMessage(role, text) {
  const empty = messagesEl.querySelector(".empty");
  if (empty) empty.remove();
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  const roleSpan = document.createElement("span");
  roleSpan.className = "role";
  roleSpan.textContent = role.toUpperCase();
  const textSpan = document.createElement("span");
  textSpan.className = "text";
  textSpan.textContent = text;
  div.appendChild(roleSpan);
  div.appendChild(textSpan);
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function refreshTools() {
  toolsListEl.innerHTML = "";
  if (activeTools.size === 0) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = "No active tool calls";
    toolsListEl.appendChild(li);
    return;
  }
  for (const [id, t] of activeTools) {
    const li = document.createElement("li");
    li.className = "tool" + (t.error ? " error" : "");
    const name = document.createElement("div");
    name.className = "name";
    name.textContent = t.name;
    const args = document.createElement("div");
    args.className = "args";
    args.textContent = JSON.stringify(t.input || {});
    li.appendChild(name);
    li.appendChild(args);
    if (t.result) {
      const result = document.createElement("div");
      result.className = "result";
      result.textContent = "→ " + t.result.slice(0, 200);
      li.appendChild(result);
    }
    toolsListEl.appendChild(li);
  }
}

function showHeard(text) {
  heardPreview.textContent = `"${text}"`;
  if (heardClearTimer) clearTimeout(heardClearTimer);
  heardClearTimer = setTimeout(() => (heardPreview.textContent = ""), 4000);
}

function setConnected(ok) {
  connDot.classList.toggle("connected", ok);
  statusConn.textContent = ok ? "Connected" : "Disconnected";
}

async function loadVoices() {
  try {
    const res = await fetch("/api/voices");
    const data = await res.json();
    voiceSelect.innerHTML = "";
    for (const v of data.options) {
      const opt = document.createElement("option");
      opt.value = v.id;
      opt.textContent = v.label;
      if (v.id === data.current) opt.selected = true;
      voiceSelect.appendChild(opt);
    }
    statusVoice.textContent = data.current;
  } catch (e) {
    console.error(e);
  }
}

async function loadStatus() {
  try {
    const res = await fetch("/api/status");
    const data = await res.json();
    statusModel.textContent = data.model;
    statusStt.textContent = `Whisper ${data.whisper_model}`;
    statusVoice.textContent = data.voice;
  } catch (e) {
    console.error(e);
  }
}

voiceSelect.addEventListener("change", async () => {
  const voice = voiceSelect.value;
  await fetch(`/api/voice/${encodeURIComponent(voice)}`, { method: "POST" });
  statusVoice.textContent = voice;
});

manualBtn.addEventListener("click", async () => {
  const text = manualText.value.trim();
  if (!text) return;
  await fetch("/api/say", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  manualText.value = "";
});

manualText.addEventListener("keydown", (e) => {
  if (e.key === "Enter") manualBtn.click();
});

clearBtn.addEventListener("click", () => {
  messagesEl.innerHTML = "";
  activeTools.clear();
  refreshTools();
});

function connect() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  ws = new WebSocket(`${proto}://${location.host}/ws`);

  ws.onopen = () => setConnected(true);
  ws.onclose = () => {
    setConnected(false);
    setTimeout(connect, 2000);
  };
  ws.onerror = () => setConnected(false);

  ws.onmessage = (e) => {
    const event = JSON.parse(e.data);
    switch (event.type) {
      case "state":
        setState(event.state);
        if (event.state !== "thinking" && event.state !== "speaking") {
          // clear active tools when going idle/listening
          if (event.state === "idle" || event.state.startsWith("listening")) {
            // keep tools visible briefly, then clear
            setTimeout(() => {
              activeTools.clear();
              refreshTools();
            }, 5000);
          }
        }
        break;
      case "transcript":
        addMessage(event.role, event.text);
        break;
      case "heard":
        showHeard(event.text);
        break;
      case "tool_call": {
        const id = event.name + Date.now();
        activeTools.set(id, { name: event.name, input: event.input });
        refreshTools();
        addMessage("tool", `${event.name}(${JSON.stringify(event.input || {})})`);
        // store latest id for matching result
        window._lastToolId = id;
        break;
      }
      case "tool_result": {
        // attach result to most recent matching tool
        for (const [id, t] of [...activeTools].reverse()) {
          if (t.name === event.name && !t.result) {
            t.result = event.result;
            t.error = !!event.error;
            break;
          }
        }
        refreshTools();
        break;
      }
      case "voice_changed":
        statusVoice.textContent = event.voice;
        break;
      case "status":
        // listener status messages
        break;
      case "error":
        addMessage("tool", "Error: " + event.message);
        break;
    }
  };
}

loadStatus();
loadVoices();
connect();
