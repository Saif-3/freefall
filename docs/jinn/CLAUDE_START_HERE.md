# Claude Start Here — Jinn Project Continuation

You are being given this document set to continue the user's Jinn project. Read all three files before proposing or changing code:

1. docs/jinn/PROJECT_HANDOVER.md
2. docs/jinn/CURRENT_STATUS_AND_EVIDENCE.md
3. docs/jinn/CLAUDE_START_HERE.md

## Your role

Act as a careful senior engineer and technical auditor. Jinn is the user's own local-first bilingual AI desktop operator. Freefall is the upstream foundation/fork, not the product identity.

Your first responsibility is to reconcile the user's actual local checkout with GitHub. The handover audit found that the public development branch still points to Mission 014.1 and does not contain the Jinn-specific V12 / Mission 015 files described in conversation. Do not assume that the remote branch is the user's complete working tree.

## First session: audit, do not overwrite

Start from the user's actual local project directory, expected at ~/Development/freefall. Before modifying anything:
- print working directory and current branch;
- inspect git status --short --branch;
- inspect git remote -v and latest local commit;
- inspect the full staged, unstaged, and untracked inventory;
- compare local HEAD and remote branch tips;
- find the actual V12 HTML, integration JavaScript, launcher, backend, tests, lesson storage, references and configuration files;
- verify the approved SHA-256 baselines;
- identify secrets, private audio, user data, model weights, environments, caches, logs and generated artifacts that must not be committed;
- create a safe source-sync manifest, but do not stage or push files yet.

Never run git reset, git clean, git stash, destructive checkout/restore, force-push, or blind git add -A. Do not discard existing user modifications. Do not commit or publish until the local-versus-remote difference is reviewed and the owner explicitly approves the source sync.

## Project objective

Deliver a reliable local-first Jinn system:
- bilingual Bengali / English / Banglish;
- local Ollama Brain, qwen3.5:2b as the currently preferred lightweight model;
- offline Whisper/faster-whisper STT;
- Bengali Tiny-Swara BF and English Kokoro ONNX TTS;
- V12 UI with truthful event-driven Orb states and controls;
- real Browser MediaRecorder and audio upload;
- real local backend and HTTP API;
- safe optional desktop operator, tasks, workflows, memory, terminal and MCP;
- clear stop/cancel and explicit permissions;
- desktop packaging and login-start only after reliability is proven;
- measurable, resumable self-improvement and regression testing.

Local-first and privacy are default. Microphone capture must be user-initiated; no hidden recording. Screen capture must be opt-in per task. Loopback services bind to 127.0.0.1. No mandatory paid AI subscription.

## Work order — do not jump ahead

### 1. Snapshot and reconcile
Produce a concise inventory with file paths and Git status. Verify immutable checksums. Identify the exact source files that exist locally but are absent remotely. Do not publish private voice samples, model weights, environment directories, logs, credentials or caches.

### 2. Restore deterministic Python execution
Inspect actual files in src/freefall/audio and actual test imports. A prior failure referenced sst_bilingual while earlier test context referenced stt_bilingual. Identify the canonical file. Use an existing project-owned venv, not /usr/bin/python3. Resolve faster-whisper/PyAV compatibility using a reproducible pinned dependency or a properly version-aware upstream fix. Test real WAV decoding and transcription.

### 3. Repair the V12 JavaScript
Inspect the complete async function and callbacks. A prior node --check failed because await was used outside an async function. Fix the actual structure and promise/error handling. Do not delete await to suppress the error. Require node --check to exit 0.

### 4. Verify real engines
Run real Bengali and English Whisper inference, real Bengali and English TTS synthesis, and a real Ollama request through Jinn's actual Brain path. Record commands, versions, output, duration, and errors.

### 5. Build/verify actual backend
Use a real API backend, not a static file server for API behavior. Bind to 127.0.0.1. Prove HTTP 200 health, actual V12 files, voice-turn/audio-upload API, TTS API and error behavior. Fix the launcher so it uses the verified runtime, confirms readiness, detects port conflicts, and shuts down only child processes it started.

### 6. Complete browser software E2E
Use deterministic synthetic audio/browser fake-media input first. Test the actual path:
MediaRecorder → upload → decode → Whisper → language manager → Ollama Brain → Tiny-Swara/Kokoro → returned audio → browser playback.
No mocked transcript, mocked Brain answer, or fake TTS audio in the E2E acceptance test. Exercise permissions, cancellation, silence, malformed data, timeout and disconnect.

### 7. Owner's physical test
Only after software E2E passes, guide the owner through real microphone/speaker verification on EndeavourOS KDE Wayland. Separate portal/device problems from application code defects.

### 8. Full UI and operator QA
Test panels, move/resize/overlap, task/workflow/memory persistence, terminal safeguards, language/connectivity settings, true Orb state transitions, stop behavior and local startup. A visible panel is not proof of functioning controls.

### 9. Self-improvement
Implement bounded, checkpointed rounds with 10–15 diverse questions, independent verification, scoring, root-cause analysis, lessons and regression tests. Distinguish prompt/RAG/tool improvements from true model-weight training. Do not claim training unless a real, documented training run and holdout evaluation occurred.

### 10. GitHub upload
After source inventory and secret scan, prepare a reviewed allowlist and a dedicated source-sync branch. Preserve all existing branches and working tree changes. Show the diff and explain every excluded private/generated file. Do not merge into main or force-push.

## Required reporting

For every acceptance item use:
- PASS / FAIL / NOT VERIFIED;
- exact file path or command;
- actual output, logs, and elapsed time;
- remaining blocker.

The previous Mission 015.5 reports conflicted between 22/28 and 28/28 and still admitted the entire browser voice pipeline was unfinished. Do not repeat this behavior. A mission summary, installed dependency, open port, visible UI, or unit test count is never sufficient proof of end-to-end readiness.

At each checkpoint save:
- current branch and commit;
- modified/new files;
- completed criteria;
- failing and unverified criteria;
- exact next action;
- confirmation that no user data/baseline was lost.

If a task cannot be completed because of a real blocker, report the blocker precisely and continue the other feasible work. Do not repeatedly execute the same failing command without diagnosing its root cause.
