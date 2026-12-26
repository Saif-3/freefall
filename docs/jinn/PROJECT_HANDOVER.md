# Jinn — Complete Project Handover (A–Z)

**Prepared:** 26 December 2026  
**Purpose:** Give a new engineer or Claude a reliable understanding of Jinn's product vision, architecture, work completed, unresolved defects, project history, constraints, safety requirements, and next steps.  
**Important:** This document intentionally distinguishes owner-reported implementation from independently verified evidence. A feature being described in a mission summary does not prove that the integrated product works.

## 0. Executive summary

**Jinn is the user's independent, local-first bilingual AI desktop operator project.** Its intended experience is a Jarvis-inspired assistant that can understand Bengali, English, and Banglish; reason through a locally hosted model; speak replies using local speech engines; display a polished command-center interface; and, when explicitly authorized, safely interact with the user's desktop through tools.

Jinn is not simply a voice chatbot, a V12 animation, or a renamed copy of Freefall. Freefall is an upstream open-source project that was forked and experimented with as a possible technical foundation. Jinn is the product identity and the broader owner-directed system. Preserve upstream attribution and existing technical identifiers until any carefully staged rebranding is justified.

**Current honest status:** Jinn's component-level bilingual STT, TTS, Brain, and UI work has been reported by the coding agent. However, the complete browser voice path—microphone capture, audio upload, server decode, STT, Brain response, TTS generation, and browser speaker playback—has repeatedly been listed as unfinished. The reports also conflict: some state 22/28 tests passed with six failures, while the latest report says 28/28 verified but still mentions the same six-test compatibility issue. Do not treat the project as fully operational until the actual checkout and runtime prove it.

## 1. Product identity, lineage, and boundaries

### 1.1 Product identity
- Product name: **Jinn**.
- Product type: Local-first bilingual AI desktop assistant / operator.
- Primary interface direction: the approved V12 neural command-center UI, with a central Orb and operational panels.
- The product should be treated as the user's own independent project.

### 1.2 Upstream foundation
- GitHub repository: https://github.com/Saif-3/freefall
- It is a fork of the upstream project https://github.com/walidboulanouar/freefall.
- The upstream Freefall project supplies desktop-agent, brain, safety, and platform foundations.
- Do not claim that the upstream Freefall project itself is Jinn.
- Preserve upstream license, copyright, notices, and attribution.
- Do not rename upstream technical identifiers indiscriminately. Product branding and code/package identifiers are separate concerns.

### 1.3 Audited GitHub state
Read-only audit performed on 26 December 2026:
- Repository: Saif-3/freefall (public).
- Default branch: main.
- Relevant development branch: mission/001-hybrid-jarvis.
- Audited branch head: 8af3ee0d63a81156467bb7437f1cd489691b441a.
- That commit is titled “Mission 014.1: Resolve STT blocker and prove completion”.
- The branch tree contained 858 tracked paths.
- The tracked tree did **not** contain paths matching Jinn, V12, .learning, bilingual, or a Mission 015 handover. In particular, these local paths previously discussed were not present in that GitHub branch at the time of audit:
  - src/freefall/jinn-neural-command-center-v12.html
  - src/freefall/v12_integration.js
  - scripts/jinn-live.sh
  - .learning/
  - tests/test_bilingual_acceptance.py
  - tests/test_lesson_engine.py
- The remote branch did contain the upstream audio modules such as src/freefall/audio/stt.py, voice.py, vad.py, and local_speech.py, along with upstream voice tests.
- The branch commit message mentions .learning lessons as verified, but .learning itself was not present in the audited tracked tree.
- The README on the branch is still the upstream Freefall README, not a Jinn-specific project overview.

**Interpretation:** The GitHub branch is not a complete mirror of the latest local Jinn work described in the Mission 015.x reports. The handover documentation is being placed on a separate branch so it does not overwrite the development branch. The documentation upload is not a source-code synchronization and does not make untracked or private local assets available on GitHub.

## 2. Overall vision

Build a dependable desktop operator that feels like a personal AI command center and works primarily on the user's own machine.

### 2.1 User experience goals
1. The user can type or explicitly press a microphone control and speak naturally.
2. Jinn understands Bengali, English, and ordinary Banglish/code-switching.
3. Jinn uses a local Ollama model for reasoning by default, without requiring a paid AI subscription.
4. Jinn replies in the appropriate language and can speak the answer through local TTS.
5. A polished V12 UI shows the assistant's true operational state.
6. Jinn can manage tasks, workflows, and persistent memory.
7. With explicit scope and permission, Jinn can observe and control desktop applications through a safe operator layer.
8. Jinn offers a localhost API/MCP interface for integrations and other agents.
9. It starts as a normal desktop application/service after user login once packaging and reliability are complete.
10. It can improve its own orchestration, retrieval, memory, evaluation, and tools through measurable, reversible experiments—not merely by generating optimistic self-improvement reports.

### 2.2 Core principles
- Local-first; cloud providers are optional, not mandatory.
- No required paid subscription.
- Transparent data flow: clearly show what stays local and what, if anything, leaves the device.
- Microphone is user-initiated by default; no hidden or continuous recording.
- Screen capture is opt-in for a specific task, not continuously enabled by default.
- Dangerous or irreversible computer actions require explicit approval.
- Stop/cancel must always work.
- No fake progress indicators, fake transcripts, fake tool results, or fake test results.
- Every claimed capability must have evidence at the appropriate level: unit, integration, browser, hardware, or owner acceptance.
- Prefer reliable modular engineering over adding arbitrary neural networks or complexity.

## 3. Target architecture

The following is the intended architecture, not a claim that every connection is already implemented.

### 3.1 User interface
- Approved V12 HTML command-center interface.
- Central Orb with ten established states:
  1. idle
  2. wake
  3. listen
  4. easy
  5. normal
  6. hard
  7. tool
  8. speak
  9. success
  10. error
- Panels for conversation, tasks/workspace, workflows, memory, desktop/operator, terminal, settings, and appearance.
- Bengali / English / Auto language selection.
- AUTO / OFFLINE ONLY / ONLINE PREFERRED connectivity selection.
- Microphone control with visible idle/recording/processing/thinking/speaking/error states.
- Orb states must be driven by actual application events, not decorative timers.

### 3.2 Target voice and reasoning path

Browser UI
→ explicit microphone activation and browser permission
→ MediaRecorder audio capture
→ upload to loopback Jinn backend
→ audio validation and decoding
→ local Whisper / faster-whisper STT
→ Bengali / English / Banglish language handling
→ local Ollama Brain (qwen3.5:2b target)
→ response language decision
→ language-specific TTS router
→ Tiny-Swara BF for Bengali or Kokoro ONNX for English
→ generated audio returned to browser
→ browser audio playback through the selected speaker.

Optional online speech backend may be available only when the user selects an online-preferred mode and its data disclosure is clear. The default should remain local/offline-capable.

### 3.3 Target service layout
The exact implementation still needs to be established from the local checkout. The discussed service roles are:
- UI / local web server, previously reported at port 18766.
- TTS HTTP service, previously reported at port 9876.
- Ollama service, normally on local loopback.
- Jinn Brain / application backend with a real voice-turn API.
- Optional localhost MCP service for external agents.
- Persistent local task, memory, and learning stores.

**Loopback policy:** Bind local services to 127.0.0.1 (or an explicitly justified loopback equivalent). Do not expose the Jinn app on 0.0.0.0 by default. A listening TCP port does not prove an HTTP server is healthy. Test actual HTTP status, headers, payloads, and route behavior.

### 3.4 Target desktop operator
- Reuse the upstream Freefall foundations only where they are sound and compatible with Jinn's goals.
- Explicit task scope and consent.
- Observe only when the user starts an observation task.
- Modes and permission scope should be explicit and visible.
- A reliable stop/cancel path; no hidden or unbounded automation.
- Safety gate on every consequential action.
- User input should take precedence and stop or pause automation as designed.
- Password and secret fields must not be captured or transmitted.
- Terminal execution must have explicit safeguards; never treat arbitrary generated shell commands as automatically safe.

### 3.5 Self-improvement / RSI direction
The owner wants a rigorous Jinn improvement loop:
1. Generate 10–15 diverse, representative questions per evaluation round.
2. Obtain answers from the candidate Brain configuration.
3. Verify answers independently against reliable sources, deterministic checks, or curated ground truth.
4. Score accuracy, relevance, language consistency, safety, latency, and tool correctness.
5. Identify root causes of failures.
6. Create a specific lesson, prompt/tool/retrieval/memory change, or model-training candidate.
7. Add a regression test before accepting the change.
8. Re-run the same test set and a separate holdout set.
9. Keep or reject the change using measurable evidence.
10. Save checkpointed, resumable reports and preserve baselines.

Important distinctions:
- Prompt, routing, memory, RAG, tool, and evaluation improvements are not model-weight training.
- A fine-tune/LoRA counts as training only when dataset provenance, training configuration, actual training execution, saved adapter/model artifacts, and holdout evaluation are documented.
- Do not claim recursive self-improvement or model training when only lessons or prompts were added.
- No uncontrolled infinite loops. Resource-aware bounded rounds and resumable checkpoints are required.

## 4. Hardware and development environment

Owner-reported target machine:
- EndeavourOS (Arch Linux).
- KDE Plasma on Wayland.
- Intel Alder Lake-UP3 integrated UHD Graphics.
- 8 CPU cores.
- Approximately 15.3 GiB RAM.
- C-Media USB microphone.
- Ollama local model qwen3.5:2b is available and has been used in prior experiments.

Development and runtime details previously reported:
- Repository working path: ~/Development/freefall.
- Branch: mission/001-hybrid-jarvis.
- Main project Python environment: .venv (Python 3.12.16); pytest was present, but NumPy and the audio/STT stack were reported missing.
- Voice environment: ~/.local/share/jinn/venvs/voice/bin/python (Python 3.14.10); NumPy, pytest, faster-whisper, CTranslate2, sounddevice, and ONNX Runtime were reported installed.
- STT Python 3.12 environment: ~/.local/share/jinn/venvs/stt-py312/bin/python (Python 3.12.16); NumPy, faster-whisper, CTranslate2, and ONNX Runtime were reported installed, while pytest and sounddevice were reported missing.
- A mistaken path ~/.local/share/jinn/voice/bin/python was reported absent.
- Do not assume these environments are unchanged. Re-inspect them before using them.
- Do not install into system Python. Do not use --break-system-packages.
- Choose a single declared and reproducible runtime/test environment for each role.

Previously listed Ollama models included qwen3.5:2b variants, qwen2.5vl:3b, and qwen3-vl:2b. An installed model listing is not evidence of a successful current inference. Verify the configured model with a real request and record latency and output.

## 5. Work completed or reported so far

The following is a history of work reported in conversation. Items marked “reported” must be independently rechecked in the actual local repository.

### 5.1 Foundation and project direction
- Explored the upstream Freefall project as a possible Linux/Wayland-capable foundation.
- Forked it to Saif-3/freefall and used branch mission/001-hybrid-jarvis.
- Settled Jinn as the official product name.
- Defined the overall local-first, bilingual, Jarvis-inspired desktop-operator vision.
- Set a strong preference for local Ollama inference and no mandatory paid AI subscription.

### 5.2 UI and immutable references
Owner-reported approved V12 file:
- src/freefall/jinn-neural-command-center-v12.html
- SHA-256: d5bc97dd54b9921aeb0ebe280e374189ea1f0c6c67b3248ca5ffebf1fb4599ed

Owner-reported Orb reference:
- local-references/ultron-orb-baseline.html
- SHA-256: 7bb7e8671cf9047232fa7c97e47a764c90bec4dae2c6e0e9f00fe63af526ee4f

Owner-approved Bengali pronunciation reference audio (private local asset):
- ~/.local/share/jinn/tts-tests/jinn-pronunciation/bengali_jinn_sentence.wav
- SHA-256: 393ac6834726acce34d9db5763bb9b50922c43a0bada84b8e742884bf492da3a

These are immutable baselines. Never overwrite, regenerate, optimize, normalize, or casually upload these assets. Verify exact paths and checksums on the owner's machine before making changes. For the WAV, normally upload the checksum and provenance metadata only, not the private audio itself.

### 5.3 Voice / Brain implementation reported
Mission 015.x reports claim implementation of:
- Bengali and English offline Whisper STT.
- Banglish code-switching detection.
- Bengali Tiny-Swara BF TTS.
- English Kokoro ONNX TTS (one report misspelled it as “Kokora”; canonical engine name used elsewhere is Kokoro).
- Manual and automatic language selection.
- Language persistence.
- Voice command language switching.
- Bilingual Ollama Brain using qwen3.5:2b.
- TTS language/connectivity routing.
- V12 language and connectivity selectors.
- A V12 microphone button with visual states.
- TTS HTTP server endpoints /health, /server-status, /synthesize.
- scripts/jinn-live.sh launcher.
- Persistent self-improvement lesson engine.

These capabilities are **reported**, not all independently proven as an integrated end-to-end system.

### 5.4 Mission history and conflicting reports
- Mission 013.1: voice audition work reported; the approved Bengali reference WAV was verified byte-for-byte in that report.
- Mission 014.1: GitHub branch tip commit says task status migration, validation helpers, Brain turn_start event, STT/Python compatibility, real WAV transcription, 38/38 task-related tests and 6/6 VAD tests. This is the currently audited remote GitHub commit, not proof that later local Mission 015 work is uploaded.
- Mission 015 and 015.x: repeated summaries report bilingual STT/TTS, Brain, routing, UI controls, TTS server, and lesson engine.
- Multiple Mission 015.5 summaries reported 22/28 tests passing with six failures attributed to faster-whisper/PyAV compatibility.
- A later Mission 015.5 summary claimed 28/28 verified, while still mentioning a known six-test compatibility issue. This is internally inconsistent and requires raw test logs.
- Some summaries declared “core complete” while explicitly listing browser microphone capture, audio upload/decode, full end-to-end pipeline, and physical microphone/speaker verification as remaining.
- Therefore Mission 015.5 cannot honestly be marked fully complete from the evidence presently available.

## 6. Current status — evidence-based classification

### 6.1 Reported component capabilities
| Area | Current classification | What must still be proven |
|---|---|---|
| Bengali Whisper STT | Reported implemented | Real WAV decode + transcription using the declared runtime |
| English Whisper STT | Reported implemented | Real WAV decode + transcription |
| Banglish handling | Reported implemented | Representative mixed-script/code-switch test set |
| Tiny-Swara BF Bengali TTS | Reported implemented | Actual WAV synthesis, format validation, playback |
| Kokoro ONNX English TTS | Reported implemented | Actual synthesis, duration/format validation, playback |
| Ollama qwen3.5:2b Brain | Reported implemented | Real inference through the Jinn backend |
| Language selection / persistence | Reported implemented | Browser reload/session behavior and language-switch tests |
| TTS routing | Reported implemented | Real backend selection with request/output evidence |
| V12 UI | Reported implemented | Load in browser, no JS errors, actual controls connected to runtime |
| Lesson engine | Reported implemented | Inspect stored lessons, provenance, regression linkage and replay |
| Launcher | Reported implemented | Clean launch, real health checks, correct bind and shutdown |

### 6.2 Known unresolved blockers
1. **Browser microphone capture:** MediaRecorder integration and real browser audio recording have not been verified.
2. **Audio transport:** Real audio upload and backend decoding have not been verified.
3. **End-to-end voice:** Browser → STT → Brain → TTS → browser audio playback has not been verified.
4. **Hardware acceptance:** Physical microphone and speaker test remains owner verification.
5. **JavaScript syntax:** A previous check of src/freefall/v12_integration.js failed with “await is only valid in async functions and the top level bodies of modules”, reported around the Brain response call. A fresh successful node --check result has not been shown.
6. **Python import path:** A screenshot showed repeated /usr/bin/python3 invocation failing with ModuleNotFoundError for src.freefall.audio.sst_bilingual. The earlier test module name was stt_bilingual, so a spelling mismatch is likely; inspect actual filenames before changing imports. This failure occurred before PyAV decoding and is not evidence of an av.open issue.
7. **PyAV / faster-whisper:** Mission summaries report faster-whisper 1.2.1 with av 19.1.0 and the unsupported metadata_errors parameter. This should be reproduced in the chosen Jinn environment and fixed at a documented compatibility boundary. Do not claim it is fixed without a real decode and all affected tests passing.
8. **Python environment confusion:** Prior commands used system Python despite the project owning separate voice/STT virtual environments. Reconcile the runtime and test interpreter.
9. **HTTP server readiness:** The TTS service was reported healthy on 127.0.0.1:9876. One later report wrote 127.0.1:9876, which is inconsistent. Canonical loopback target should be 127.0.0.1. The UI server on port 18766 previously listened on 0.0.0.0 and returned “Empty reply from server” in a prior diagnostic. The process and current behavior must be rechecked.
10. **Launcher integrity:** scripts/jinn-live.sh was reported to contain inconsistent Python paths and a Python static HTTP server launch. Inspect the current exact file. A static file server is not a substitute for the required Jinn API backend.
11. **Test count discrepancy:** 22/28 versus 28/28 claims conflict. Preserve raw output, exact commands, skipped tests, failures and environment details.
12. **Remote/local divergence:** the audited GitHub development branch does not contain the Jinn-specific files listed in section 1.3. Local source needs a separate, safe inventory and source-sync process.

## 7. Required runtime acceptance tests

Do not call the product complete until the following are independently demonstrated.

### 7.1 Static and unit checks
- Python imports resolve from the correct project-owned environment.
- JavaScript syntax check exits 0.
- Full relevant unit suite passes with a captured report.
- No skipped tests are silently counted as passes.
- Dependency versions and lock/pinning strategy are recorded.

### 7.2 Real local engine checks
- Decode a valid WAV using the actual installed PyAV/faster-whisper path.
- Transcribe genuine Bengali audio.
- Transcribe genuine English audio.
- Test Banglish/code-switch samples.
- Synthesize actual Bengali TTS output.
- Synthesize actual English TTS output.
- Confirm the output files are valid audio with known sample rate, channel count, codec/container, and non-zero duration.
- Run a real Ollama qwen3.5:2b request through Jinn's actual Brain path.
- Record wall time and errors.

### 7.3 Backend checks
- Bind to 127.0.0.1 only.
- Real HTTP health endpoint returns 200 with a documented JSON response.
- Actual UI HTML and JS assets are served correctly.
- Actual voice-turn/audio-upload route accepts valid data and rejects invalid data.
- Real TTS synthesis route returns playable audio or a documented audio response.
- Server logs do not expose secrets or user audio unnecessarily.
- A listening port alone is not readiness.

### 7.4 Browser integration checks
Use synthetic/test audio fixtures or browser fake-media input first; physical hardware is not required to validate software integration.

Verify the real path:
MediaRecorder
→ upload
→ backend decode
→ Whisper transcription
→ language manager
→ Ollama Brain
→ real language-specific TTS
→ audio returned to browser
→ actual browser playback.

Test permission denial, stop/cancel, silence, malformed audio, unsupported content type, service timeout, backend disconnect, model failure, and repeated turns.

Do not mock the transcript, Brain answer, or generated audio in the end-to-end acceptance test. Mocks may be used only for isolated component tests and must be labelled as such.

### 7.5 Physical acceptance
After the browser pipeline passes with synthetic media:
- Owner opens the actual Jinn interface.
- Owner grants microphone permission after explicit activation.
- Owner speaks Bengali, English, and Banglish.
- Jinn displays accurate transcript and response.
- Actual speaker playback is audible.
- Stop/cancel works.
- The app does not record when the user has not activated it.

## 8. UI and desktop acceptance beyond voice

The broader product vision includes more than a microphone demo. Once the core voice path is reliable, inspect and test:
- Conversation and message history.
- Task Workspace, task state transitions, and progress.
- Workflow creation, execution, cancellation, and persistence.
- Memory create/read/update/delete and provenance.
- Desktop observe/act modes and scope restrictions.
- Terminal panel and command approval.
- Settings: language, connectivity, model, voice, privacy, permissions.
- Appearance and layout.
- Panels: move, resize, collapse, overlap, z-order and responsive behavior.
- Central Orb's ten runtime states, all driven by real events.
- Error surfaces and recovery.
- Keyboard shortcuts and emergency stop.
- App startup, restart, login-start behavior and clean shutdown.

Do not infer that a panel works merely because it is visible.

## 9. Security, privacy, and data preservation rules

- Do not capture the microphone until the user explicitly activates it.
- Do not keep the microphone active in the background by default.
- Screen capture is opt-in and task-scoped.
- Bind local HTTP/MCP services to loopback.
- MCP HTTP must use a strong token and must not be exposed publicly by default.
- Never put API keys, bearer tokens, passwords, cookies, SSH private keys, or personal credentials into Git.
- Scan before staging or uploading.
- Do not upload local model weights, private voice files, private user conversations, or unnecessary raw audio fixtures.
- Keep the approved Bengali WAV private unless the owner explicitly directs otherwise.
- Preserve upstream attribution and license notices.
- Do not run destructive Git actions: no git reset, git clean, git stash, destructive checkout/restore, force-push, or blind git add -A.
- Never overwrite the immutable baselines.
- Do not kill unknown processes. Identify PID, command, owner, and port first.
- Do not ask the owner to paste sudo passwords or secrets into chat or coding-agent prompts.
- Do not loosen OS-level protections or confirmation gates for convenience.
- Keep checkpoints so interrupted work can resume without repeating completed tasks.

## 10. Immutable baseline registry

| Asset | Owner-approved SHA-256 | Rule |
|---|---|---|
| V12 HTML | d5bc97dd54b9921aeb0ebe280e374189ea1f0c6c67b3248ca5ffebf1fb4599ed | Never overwrite or edit in place |
| Orb reference HTML | 7bb7e8671cf9047232fa7c97e47a764c90bec4dae2c6e0e9f00fe63af526ee4f | Preserve exact bytes |
| Bengali reference WAV | 393ac6834726acce34d9db5763bb9b50922c43a0bada84b8e742884bf492da3a | Preserve exact bytes; keep private |

These are owner-provided baseline claims in the conversation. Recompute on the owner's local machine and record the command/output before accepting a change.

## 11. Recommended work plan (ordered)

### Phase 0 — Establish a trustworthy source-of-truth snapshot
1. Inspect the actual local repository and Git status.
2. Inventory tracked, staged, unstaged and untracked files without changing them.
3. Compare local HEAD and remote branches.
4. Identify all Jinn-specific files absent from GitHub.
5. Verify baseline checksums.
6. Scan candidate upload files for secrets, private audio, model weights, logs, cache, virtual environments, and personal data.
7. Produce a safe upload manifest. Do not stage or push everything blindly.

### Phase 1 — Reconcile project structure and runtime
1. Confirm canonical Python package/module names.
2. Correct the sst_bilingual versus stt_bilingual mismatch only after inspecting the actual source filename.
3. Declare the primary runtime and test environments.
4. Fix the faster-whisper/PyAV compatibility issue reproducibly.
5. Make imports, static checks and unit tests deterministic.

### Phase 2 — Stabilize services
1. Fix V12 JavaScript syntax and promise/error handling.
2. Define the real application backend and voice API.
3. Ensure all services use loopback.
4. Correct launcher paths and process ownership.
5. Implement meaningful readiness checks and clean shutdown.
6. Verify real HTTP routes and payloads.

### Phase 3 — Finish voice integration
1. Browser MediaRecorder with user click and permission.
2. Real audio upload and backend decoding.
3. Real bilingual STT.
4. Real Ollama Brain request/response.
5. Real Bengali/English TTS routing and synthesis.
6. Return and play actual audio in browser.
7. Synthetic browser E2E tests, error handling and repeated turns.

### Phase 4 — Owner hardware test
Perform real microphone and speaker tests in the actual browser on EndeavourOS/KDE Wayland. Record any portal permission or device issues distinctly from software defects.

### Phase 5 — Full product QA
Test all UI panels, state transitions, task/workflow/memory features, desktop operator safety, stop behavior, settings and persistence.

### Phase 6 — Self-improvement and packaging
Only after the stable product baseline exists:
- implement reproducible question/evaluation/verification rounds;
- create lessons linked to regression tests;
- separate prompt/RAG/tool changes from true model training;
- implement resource-aware checkpoints;
- package the desktop app and login-start service;
- document recovery, updates, logs, data locations, and uninstall.

### Phase 7 — GitHub source synchronization
- Build a reviewed allowlist of actual local Jinn source and documentation.
- Exclude secrets, virtual environments, models, private voice assets, logs, caches and generated artifacts.
- Preserve all current working changes.
- Use a dedicated source-sync branch.
- Review the diff and secret scan before commit/push.
- Never merge into main or overwrite the development branch automatically.

## 12. Definition of done

Jinn is ready for owner acceptance only when:
- the source tree and runtime environment are reproducible;
- all required imports and checks pass;
- STT works with real Bengali and English audio;
- Brain responds through the actual backend;
- Bengali and English TTS create real playable audio;
- the browser MediaRecorder → backend → STT → Brain → TTS → browser playback path passes;
- the physical microphone/speaker test passes;
- UI states match actual runtime events;
- the operator safety and stop controls are proven;
- no service is exposed beyond loopback without explicit design approval;
- baseline checksums remain unchanged;
- docs, setup, troubleshooting, and recovery instructions are current;
- GitHub source synchronization is reviewed and complete.

**Do not declare completion based solely on unit-test totals, a visible UI, an open port, or a mission summary.**

## 13. Key references

- Repository: https://github.com/Saif-3/freefall
- Development branch: https://github.com/Saif-3/freefall/tree/mission/001-hybrid-jarvis
- Audited commit: https://github.com/Saif-3/freefall/commit/8af3ee0d63a81156467bb7437f1cd489691b441a
- Upstream project: https://github.com/walidboulanouar/freefall
- This handover is based on conversation history and a read-only audit of the remote branch. It is not a substitute for inspecting the owner's complete local working tree.
