import { TalkingHead } from "talkinghead";

const state = document.querySelector("#state");
const message = document.querySelector("#message");
const textInput = document.querySelector("#text");
const voiceInput = document.querySelector("#voice");
const speakButton = document.querySelector("#speak");
const timingsOutput = document.querySelector("#timings");
let head;

async function initialize() {
  try {
    head = new TalkingHead(document.querySelector("#avatar"), {
      cameraView: "head", lipsyncLang: "en", lipsyncModules: ["en"],
    });
    await head.showAvatar({ url: "/avatars/mpfb.glb", body: "F" });
    state.textContent = "Avatar ready";
    await waitForModel();
  } catch (error) {
    state.textContent = "Avatar error";
    message.textContent = error instanceof Error ? error.message : "Could not load avatar.";
  }
}

async function waitForModel() {
  while (true) {
    try {
      const response = await fetch("/api/health");
      if (response.ok && (await response.json()).status === "ready") {
        message.textContent = "Ready. Enter text and press Speak.";
        speakButton.disabled = false;
        return;
      }
    } catch { /* Keep waiting while the local model finishes loading. */ }
    message.textContent = "Loading Kokoro model for CPU inference…";
    await new Promise((resolve) => window.setTimeout(resolve, 1500));
  }
}

function renderTimingTable(items) {
  timingsOutput.textContent = items.length
    ? items.map((item) => `${item.word.padEnd(16)} ${String(item.start_ms).padStart(7)} ms  +${item.duration_ms} ms`).join("\n")
    : "Kokoro returned no word timing tokens.";
}

speakButton.addEventListener("click", async () => {
  speakButton.disabled = true;
  state.textContent = "Speaking";
  message.textContent = "Synthesizing on CPU…";
  try {
    const response = await fetch("/api/synthesize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: textInput.value, voice: voiceInput.value }),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "Synthesis failed.");
    const bytes = Uint8Array.from(atob(payload.wav_base64), (char) => char.charCodeAt(0));
    await head.audioCtx.resume();
    const audio = await head.audioCtx.decodeAudioData(bytes.buffer);
    const words = payload.timings.map((item) => item.word);
    const wtimes = payload.timings.map((item) => item.start_ms);
    const wdurations = payload.timings.map((item) => item.duration_ms);
    renderTimingTable(payload.timings);
    message.textContent = `Generated ${(payload.duration_ms / 1000).toFixed(2)} s of audio and ${words.length} word timings.`;
    head.speakAudio({ audio, words, wtimes, wdurations });
  } catch (error) {
    state.textContent = "Error";
    message.textContent = error instanceof Error ? error.message : "Synthesis failed.";
  } finally {
    speakButton.disabled = false;
  }
});

initialize();
