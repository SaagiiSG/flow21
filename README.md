<p align="center">
  <img src="branding/flow21-app-icon-256.png" width="128" alt="flow21 app icon">
</p>

<h1 align="center">flow21</h1>

<p align="center">Hold a key, talk, and your words appear in any app.<br>Runs on your Mac. Your voice never leaves it.</p>

---

## Download

**[Download the latest flow21 for Mac](../../releases/latest)** (`flow21-macos-apple-silicon.zip`)

Needs a Mac with an Apple chip (M1, M2, M3, M4 or newer). Intel Macs aren't supported yet.

## Install

1. Unzip the download and drag **flow21** into **Applications**.
2. Open it. macOS will say it can't verify the developer, because flow21 isn't sold through Apple. Click **Done**.
3. Open **System Settings → Privacy & Security**, scroll down, and click **Open Anyway** next to flow21. You only do this once.

   Or paste this into Terminal instead:
   ```bash
   xattr -dr com.apple.quarantine /Applications/flow21.app
   ```
4. Allow **Microphone** and **Accessibility** when flow21 asks. Accessibility is what lets it type into other apps.
5. Pick a speech model. **Parakeet V3** is fast and good for English. The Whisper models cover more languages but are bigger and slower.

## Use it

- **Hold** `Option + Space`, talk, let go. The text is typed wherever your cursor is.
- Or **tap** the shortcut once to start and again to stop.
- Change the shortcut in Settings.
- **Optional AI clean-up:** under Settings → Post-processing, add an API key (OpenRouter, OpenAI, Anthropic and others). flow21 then fixes punctuation and drops the "um"s before pasting.

**AirPods / Bluetooth tip:** recording through a Bluetooth headset mic can make your audio sound worse while you talk. For the best quality, pick your Mac's built-in mic in Settings.

## How it's different from Handy

flow21 is built on [Handy](https://github.com/cjpais/Handy) by CJ Pais, a free, open-source dictation app. Changes in flow21:

- New name, logo and colours.
- **Reliable Paste is on by default.** Handy restores your clipboard 60 ms after pasting, which in Chrome and Instagram could paste your *old* clipboard instead of what you said. flow21 waits until the app has read the text.
- Auto-updates are off, so it never gets replaced by an upstream Handy release.

## Build from source

You need [Rust](https://rustup.rs), [Bun](https://bun.sh), CMake (`brew install cmake`) and the Xcode Command Line Tools (`xcode-select --install`).

```bash
bun install
mkdir -p src-tauri/resources/models
curl -L -o src-tauri/resources/models/silero-vad-v6.2-F32.gguf \
  https://huggingface.co/handy-computer/silero-vad-v6.2-gguf/resolve/main/silero-vad-v6.2-F32.gguf
CMAKE_POLICY_VERSION_MINIMUM=3.5 bun run tauri build --bundles app
```

The app lands in `src-tauri/target/release/bundle/macos/flow21.app`. The first build takes about 20 minutes.

If linking fails with `tapi error: malformed file` / `unknown architecture`, your Command Line Tools default to an SDK newer than your linker can read. Point the build at an older SDK:

```bash
SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk CMAKE_POLICY_VERSION_MINIMUM=3.5 bun run tauri build --bundles app
```

To change the logo, edit the SVGs in `branding/`, then run:

```bash
python3 branding/apply.py && bun tauri icon branding/flow21-app-icon-1024.png
```

More detail on Handy's internals: [BUILD.md](BUILD.md) and the [Handy README](https://github.com/cjpais/Handy#readme).

## Credits and license

flow21 is a fork of [Handy](https://github.com/cjpais/Handy), © 2025 CJ Pais, used under the [MIT License](LICENSE). Speech-to-text runs on transcribe.cpp and ggml. Logo by Saran-Ochir Sergelen.
