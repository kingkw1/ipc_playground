"""Phase 1 Gradio scaffold for the Read-Along AI Hugging Face Space.

This module intentionally uses mocked audio wrappers so the first phase can
validate the user flow, custom HTML reading surface, and state transitions
without introducing machine-learning dependencies.
"""

from __future__ import annotations

import html
import time
import wave
from pathlib import Path

import gradio as gr

APP_DIR = Path(__file__).resolve().parent
DUMMY_AUDIO_PATH = APP_DIR / "dummy_silence.wav"
SAMPLE_READING_TEXT = "The dog ran fast."


def ensure_dummy_audio_file() -> str:
    """Create a tiny silent WAV file and return its path."""
    if DUMMY_AUDIO_PATH.exists():
        return str(DUMMY_AUDIO_PATH)

    sample_rate = 16_000
    duration_seconds = 1
    silence = b"\x00\x00" * sample_rate * duration_seconds

    with wave.open(str(DUMMY_AUDIO_PATH), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(silence)

    return str(DUMMY_AUDIO_PATH)


def transcribe_audio(audio_path: str | None) -> str:
    """Mock speech-to-text wrapper for the Phase 1 API contract."""
    time.sleep(1)
    return "The dog ran fast."


def synthesize_speech(text: str) -> str:
    """Mock text-to-speech wrapper for the Phase 1 API contract."""
    time.sleep(1)
    return ensure_dummy_audio_file()


def reading_html(text: str, *, success: bool = False) -> str:
    """Render the reading prompt as clickable word spans inside custom HTML."""
    state_class = "success" if success else "waiting"
    safe_words = [html.escape(word) for word in text.split()]
    spans = "".join(
        (
            f'<span class="read-word" role="button" tabindex="0" data-word="{index}" '
            'onclick="this.classList.toggle(\'selected\')" '
            'onkeydown="if(event.key===\'Enter\'||event.key===\' \'){event.preventDefault();this.classList.toggle(\'selected\')}"'
            f'>{word}</span>'
        )
        for index, word in enumerate(safe_words, start=1)
    )
    label = "Great job — your reading matched the prompt!" if success else "Tap a word, then read the sentence aloud."

    return f"""
    <section class="reading-card {state_class}" aria-live="polite">
      <p class="reading-eyebrow">Read-Along AI</p>
      <div class="reading-text">{spans}</div>
      <p class="reading-feedback">{label}</p>
    </section>
    """


def run_reading_check(audio_path: str | None) -> tuple[str, str, str]:
    """Run the mocked read-along flow and return UI updates."""
    transcript = transcribe_audio(audio_path)
    audio_response = synthesize_speech(transcript)
    status = f'Mock transcript received: "{transcript}"'
    return reading_html(transcript, success=True), status, audio_response


CUSTOM_CSS = """
:root {
  --readalong-ink: #15111f;
  --readalong-paper: #fff7df;
  --readalong-coral: #ff6b5f;
  --readalong-teal: #00b8a9;
  --readalong-violet: #6c4cff;
  --readalong-shadow: 10px 10px 0 #15111f;
}

.gradio-container {
  background:
    radial-gradient(circle at 10% 10%, rgba(255, 107, 95, 0.25), transparent 28%),
    radial-gradient(circle at 90% 0%, rgba(0, 184, 169, 0.20), transparent 30%),
    linear-gradient(135deg, #fef3c7 0%, #f9d7ff 100%);
  color: var(--readalong-ink);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

#app-shell {
  max-width: 980px;
  margin: 0 auto;
  padding: 2rem 1rem 3rem;
}

.hero-panel,
.control-panel,
.output-panel {
  border: 4px solid var(--readalong-ink) !important;
  border-radius: 28px !important;
  box-shadow: var(--readalong-shadow) !important;
  background: rgba(255, 247, 223, 0.96) !important;
}

.hero-title {
  font-size: clamp(2.5rem, 8vw, 5.25rem);
  line-height: 0.9;
  margin: 0;
  letter-spacing: -0.08em;
}

.hero-copy {
  max-width: 42rem;
  font-size: 1.1rem;
}

.reading-card {
  background: #ffffff;
  border: 4px solid var(--readalong-ink);
  border-radius: 24px;
  padding: clamp(1.25rem, 4vw, 2.25rem);
  box-shadow: 8px 8px 0 var(--readalong-coral);
}

.reading-card.success {
  box-shadow: 8px 8px 0 var(--readalong-teal);
}

.reading-eyebrow {
  color: var(--readalong-violet);
  font-size: 0.8rem;
  font-weight: 900;
  letter-spacing: 0.18em;
  margin: 0 0 0.75rem;
  text-transform: uppercase;
}

.reading-text {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  font-size: clamp(2.5rem, 8vw, 5rem);
  font-weight: 950;
  line-height: 1;
}

.read-word {
  border: 3px solid transparent;
  border-radius: 18px;
  cursor: pointer;
  padding: 0.25rem 0.45rem 0.4rem;
  transition: transform 140ms ease, background 140ms ease, border-color 140ms ease;
}

.read-word:hover,
.read-word:focus,
.read-word.selected {
  background: #ffe45f;
  border-color: var(--readalong-ink);
  outline: none;
  transform: rotate(-2deg) translateY(-2px);
}

.reading-feedback {
  font-size: 1rem;
  font-weight: 800;
  margin: 1rem 0 0;
}

#record-button {
  background: var(--readalong-coral) !important;
  border: 3px solid var(--readalong-ink) !important;
  border-radius: 999px !important;
  color: var(--readalong-ink) !important;
  font-weight: 900 !important;
}
"""


with gr.Blocks(css=CUSTOM_CSS, title="Read-Along AI") as demo:
    with gr.Column(elem_id="app-shell"):
        with gr.Group(elem_classes="hero-panel"):
            gr.HTML(
                """
                <div style="padding: 2rem;">
                  <p class="reading-eyebrow">Phase 1 Prototype</p>
                  <h1 class="hero-title">Read-Along AI</h1>
                  <p class="hero-copy">
                    Practice a sentence, record your voice, and watch the playful
                    HTML reading card update when the mock API flow completes.
                  </p>
                </div>
                """
            )

        reading_surface = gr.HTML(reading_html(SAMPLE_READING_TEXT), elem_classes="reading-surface")

        with gr.Row():
            with gr.Column(scale=2, elem_classes="control-panel"):
                microphone = gr.Audio(
                    sources=["microphone"],
                    type="filepath",
                    label="Record your reading",
                )
                record_button = gr.Button("Check my reading", elem_id="record-button", variant="primary")
            with gr.Column(scale=1, elem_classes="output-panel"):
                status_output = gr.Markdown("Record audio, then press **Check my reading**.")
                audio_output = gr.Audio(label="Mock synthesized speech", interactive=False)

        record_button.click(
            fn=run_reading_check,
            inputs=microphone,
            outputs=[reading_surface, status_output, audio_output],
        )


if __name__ == "__main__":
    ensure_dummy_audio_file()
    demo.launch()
