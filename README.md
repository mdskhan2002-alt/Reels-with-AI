# Reels with AI | Windows starter

Create a 30-second vertical explainer from a short technology topic. Six scenes, one editable script, an audio track and captions. Start with the original English sample **How AI predicts words**. The example scores and token boundaries are illustrations.

## Windows 10 / 11 quick start

1. Extract the whole ZIP to a writable folder such as C:\Reels. Do not launch from inside the archive.
2. Install [64-bit Python 3.11](https://www.python.org/downloads/windows/) with the Python launcher. Verify with `py -3.11 --version`.
3. From [FFmpeg Windows builds](https://ffmpeg.org/download.html), choose a build with libx264, AAC and ffprobe. Extract it. Add the folder containing ffmpeg.exe and ffprobe.exe to your user **Path** under Environment Variables. Reopen Command Prompt. Check `ffmpeg -version` and `ffprobe -version`.
4. Double-click **setup.bat**. It creates a local virtual environment and installs Pillow. Internet is needed for the first install. Missing optional tools in the diagnostic list are fine.
5. Open **studio.bat**. Press **1** to generate the small sample preview. Watch for legibility, pronunciation and timing. Press **2** to render the sample at 1080 x 1920. Allow several minutes on CPU. Find the result in sample\export\reel.mp4.

## Make your own

In studio.bat press **3** and enter a short topic like Python automation. Press **4** to edit work\project.json in Notepad. Preserve the JSON quotes, commas and six 5-second slots. Save as UTF-8. Press **5** for the installed Windows voice or **6** for the optional online voice. Review the preview, then press **7** for the final MP4 and **8** for the folder. To keep an earlier project, rename the entire work folder before pressing 3 again.

The offline draft is a reusable experiment script that inserts your topic. Edit the lines to include your own examples. For a topic-specific AI draft use the optional local model below. The starter targets English text and narration. Use short sentences, preferably 7–10 words. Titles allow 26 characters, spoken lines 90 and keywords 36. Change style.json to reuse your own colors and series name. Always preview again after changes.

### Command Prompt alternative

Run these from the extracted folder after setup. Each new project needs an unused folder name.

```bat
call .venv\Scripts\activate.bat
python reel.py doctor
python reel.py new demo --topic "Image recognition"
notepad demo\project.json
python reel.py preview demo
start "" demo\export\preview.mp4
```

After review run `python reel.py render demo`. Editing the project, style or cached narration invalidates the preview receipt. Rendering reuses the preview audio. A new preview or render replaces the corresponding output in that project.

- **preview.mp4** uses 360 x 640 at 12 fps. **reel.mp4** uses 1080 x 1920 at 30 fps, H.264 with AAC.
- **captions.srt** contains the six scene cues. The same text is burned into the picture. No need to add another caption layer.
- **narration.wav** holds the preview audio. Each generated voice line fits one slot with silence or a modest speed adjustment. Shorten a line if it sounds rushed.
- To supply a recording, put a 30-second PCM voice.wav beside project.json, one line every five seconds. Use `python reel.py preview demo --engine recorded`. Replacing voice.wav requires running preview again to refresh the cached copy.

### Optional tools

Run commands in the activated environment. The basic sample needs only Pillow and FFmpeg.

| Tool | Windows setup and use |
| --- | --- |
| Windows speech | Default for new projects. Windows PowerShell 5.1 loads System.Speech and uses the installed default desktop voice. Install an English desktop voice or use a recording if unavailable. |
| [Edge TTS](https://github.com/rany2/edge-tts) | Run `python -m pip install edge-tts==7.4.3`, then `edge-tts --list-voices`. Run `python reel.py preview demo --engine edge --voice en-IN-NeerjaNeural`. This sends each line to an online speech service. Avoid private text. On connection or certificate errors use the Windows voice. |
| [Whisper](https://github.com/openai/whisper) | Install with `python -m pip install -U openai-whisper`. Needs FFmpeg, PyTorch dependencies and an initial model download. After preview run `python reel.py whisper demo`. Compare export/narration.srt against the script. This separate English transcription does not change the burned-in captions. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Optional separate HTML animation editor. Use Windows Studio or Node.js 22+ with `npx hyperframes doctor` to check the CLI and browser. This starter draws animations with Pillow and encodes with FFmpeg. It does not generate a HyperFrames HTML composition. |
| [Ollama](https://docs.ollama.com/api/generate) | Optional. Start Ollama with a downloaded local text model. Find its name with `ollama list`. For example, if llama3.2 is installed, run `python reel.py new ai-demo --topic "Speech recognition" --model llama3.2`. The app calls localhost port 11434. Review factual claims. Malformed or long responses may fail validation. Use the template without --model if needed. |

### Checks and scope

Run `python -m unittest -v`. To inspect the final sample run the following.

```bat
ffprobe -v error -show_entries stream=codec_name,width,height,duration,r_frame_rate sample\export\reel.mp4
```

Development checks used Linux, Python 3.12, Pillow 13 and FFmpeg 7.1.6. The recorded sample and template preview were exercised. The Ollama parser was tested with a mock. Windows launchers, System.Speech, live Ollama, Whisper and HyperFrames still need a local run. Edge TTS 7.4.3 installed but its voice listing encountered a TLS certificate error in the build environment.

The included narration was synthesized for this original script using Sound. All graphics are drawn by visuals.py. No external footage, music or API keys are included. The Windows font differs from the Linux sample. Review line breaks before export.
