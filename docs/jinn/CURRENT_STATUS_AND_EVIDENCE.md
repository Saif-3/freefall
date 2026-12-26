# Jinn — Current Status and Evidence Ledger

**Snapshot date:** 26 December 2026  
**Status:** INCOMPLETE — core components reported; full integrated browser voice experience not yet proven.

This ledger is intentionally conservative. “Reported” means a mission summary or owner conversation said the feature exists. “Verified remotely” means a GitHub API/tree inspection confirmed it exists on the audited branch. “Not verified” means there is no sufficient current test/runtime evidence.

## 1. GitHub reality check

| Item | Finding |
|---|---|
| Repository | Saif-3/freefall |
| Visibility | Public |
| Default branch | main |
| Development branch | mission/001-hybrid-jarvis |
| Audited branch HEAD | 8af3ee0d63a81156467bb7437f1cd489691b441a |
| Latest commit message | Mission 014.1: Resolve STT blocker and prove completion |
| Tracked paths in branch tree | 858 |
| Jinn/V12/.learning/Mission 015 files in remote tree | No matches found |
| Remote V12 HTML | Not present in audited tree |
| Remote V12 integration JS | Not present in audited tree |
| Remote jinn-live launcher | Not present in audited tree |
| Remote bilingual acceptance test | Not present in audited tree |
| README | Upstream Freefall README |

This means Mission 015.5 local work is not represented in the audited branch. A separate handover branch contains documentation only; it does not synchronize the local code/assets.

## 2. Latest reported implementation

Mission 015.5 summaries have claimed these components:
- Bengali and English offline Whisper STT.
- Banglish code-switching.
- Bengali Tiny-Swara BF TTS.
- English Kokoro ONNX TTS.
- Manual and automatic language selection.
- Language persistence and voice command language switching.
- Ollama qwen3.5:2b bilingual Brain.
- TTS backend routing based on language/connectivity.
- V12 language and connectivity controls.
- V12 microphone button and visual states.
- TTS HTTP endpoints: /health, /server-status, /synthesize.
- One-command launcher scripts/jinn-live.sh.
- Persistent self-improvement lesson engine.

**These claims are not all currently verified by raw logs or by the remote source tree.**

## 3. Conflicting test reports

| Report | Claim | Assessment |
|---|---|---|
| Earlier Mission 015.5 | 22/28 passed; 6 failed | Incomplete test result |
| Later Mission 015.5 | 28/28 verified | Contradicts later mention of six known compatibility failures |
| Later report | Six tests still fail because faster-whisper/PyAV | Also contradicts 28/28 |
| Screenshot of test invocation | ModuleNotFoundError importing src.freefall.audio.sst_bilingual while using /usr/bin/python3 | Actual command/import failure shown; not a PyAV failure |

Until the exact test command, selected interpreter, full output, skipped tests and exit code are available, no 28/28 claim should be accepted.

## 4. Specific technical blockers

### A. Python import and interpreter
A screenshot showed:
- Interpreter: /usr/bin/python3.
- Import attempted: src.freefall.audio.sst_bilingual.
- Error: ModuleNotFoundError.

Earlier test context referred to src.freefall.audio.stt_bilingual. Inspect actual files and fix spelling/module/package configuration based on source. Use the correct Jinn virtual environment, not system Python.

Previously reported environments (recheck before use):
- ~/.local/share/jinn/venvs/voice/bin/python — Python 3.14.10; NumPy, pytest, faster-whisper, CTranslate2, sounddevice, ONNX Runtime reportedly available.
- ~/.local/share/jinn/venvs/stt-py312/bin/python — Python 3.12.16; NumPy, faster-whisper, CTranslate2, ONNX Runtime reportedly available; pytest and sounddevice reportedly absent.
- .venv/bin/python — Python 3.12.16; pytest reportedly installed, but NumPy and voice dependencies reportedly absent.
- ~/.local/share/jinn/voice/bin/python — previously reported missing.

### B. faster-whisper / PyAV
Reports identify faster-whisper 1.2.1 and PyAV 19.1.0, with a call to av.open() using metadata_errors. Reproduce in the selected Jinn environment. Choose and document a safe dependency pin or upstream compatibility fix. Prove with a real WAV decode and all affected tests. Do not claim fixed merely because an import succeeds.

### C. V12 JavaScript
A previous node --check reported:
“SyntaxError: await is only valid in async functions and the top level bodies of modules”
near the Jinn.engine.getBrainResponse call in src/freefall/v12_integration.js.

A fresh successful node --check output has not been provided. Inspect the entire enclosing function/callback and promise error handling. Do not remove await just to silence syntax validation.

### D. Backend and launcher
Prior reports mentioned:
- TTS health at 127.0.0.1:9876.
- A later typo wrote 127.0.1:9876.
- UI port 18766.
- A previous diagnostic found a listener on 0.0.0.0:18766 and curl returned Empty reply from server.
- Earlier launcher inspection found a static Python HTTP server path and inconsistent Python executable paths.

Re-inspect current files and running processes before changing anything. Do not kill unknown processes. All local service binds should be 127.0.0.1. A static server cannot substitute for a voice API backend. Check real HTTP 200 responses and route payloads.

### E. Browser voice E2E
Still explicitly reported as remaining:
- MediaRecorder microphone capture.
- Real audio upload.
- Backend audio decode.
- Entire browser → STT → Brain → TTS → browser playback.
- Physical microphone/speaker test.

Use browser synthetic media first to test software integration. Physical hardware should be the final owner test.

## 5. Immutable owner-approved checksums

| Asset | SHA-256 |
|---|---|
| V12 HTML | d5bc97dd54b9921aeb0ebe280e374189ea1f0c6c67b3248ca5ffebf1fb4599ed |
| Orb reference | 7bb7e8671cf9047232fa7c97e47a764c90bec4dae2c6e0e9f00fe63af526ee4f |
| Bengali reference WAV | 393ac6834726acce34d9db5763bb9b50922c43a0bada84b8e742884bf492da3a |

Recompute on the owner's machine. Do not edit in place. Keep the reference WAV private; normally upload the hash/provenance only.

## 6. Immediate next actions

1. Audit the complete local working tree and compare it to the remote handover branch.
2. Verify the three baseline hashes.
3. Confirm canonical Python module filename and correct venv; fix import failure.
4. Reproduce and fix PyAV compatibility.
5. Make JS syntax valid and run relevant tests.
6. Verify TTS synthesis and actual Ollama inference.
7. Fix real backend and launcher, loopback-only, with HTTP readiness.
8. Complete synthetic browser E2E using real audio processing, Brain and TTS.
9. Perform owner microphone/speaker test.
10. Then proceed to whole-UI QA, desktop operator, auto-start packaging and measurable self-improvement.

No item should be marked PASS without the exact command and evidence. Keep unresolved items as NOT VERIFIED.
