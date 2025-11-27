# Stage Lyrics Transcriber

A Python tool that transcribes audio recordings of singing performances into **performance-ready lyric sheets** optimized for reading on stage.

## Purpose

When you record yourself singing along to songs with background vocals, harmonies, and backing tracks, this tool helps you create clean, readable lyric sheets that show:

- **What YOU sing** (the main/lead voice - loudest in the recording)
- Background vocals marked clearly in parentheses
- Held notes ("heaaaaaart" for extended notes)
- Pauses and breath marks
- Volume changes (loud/belting vs. normal singing)

Perfect for performers who need clear, readable lyrics while singing on stage!

## Features

- 🎤 **Lead Voice Detection**: Automatically identifies YOUR voice (the loudest) vs. background vocals
- 📊 **Volume Analysis**: Detects loud/belting sections and marks them in **bold**
- ⏸️ **Pause Detection**: Marks breathing points and pauses between phrases
- 🎵 **Held Note Detection**: Shows extended notes with repeated letters
- 📝 **Stage-Optimized Format**: Clean, readable output with no complex markdown or hard-to-read formatting
- 🎧 **Multiple Formats**: Supports .m4a, .mp3, and .wav files

## Installation

### Prerequisites

- Python 3.8 or higher
- ffmpeg (required for audio processing)

### Install ffmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `openai-whisper` - AI transcription
- `librosa` - Audio analysis
- `soundfile` - Audio file handling
- `numpy` - Numerical processing
- `pydub` - Audio format conversion

**Note:** The first time you run the tool, Whisper will automatically download the model (~140MB for "base" model).

## Usage

Basic usage:
```bash
python transcribe.py input_audio.m4a output_lyrics.txt
```

### Examples

Transcribe an M4A recording:
```bash
python transcribe.py my_singing.m4a stage_lyrics.txt
```

Transcribe an MP3 file:
```bash
python transcribe.py performance.mp3 lyrics_sheet.txt
```

Transcribe a WAV file:
```bash
python transcribe.py recording.wav my_lyrics.txt
```

## Output Format

The tool creates highly readable lyrics formatted for stage performance:

```
YOU: Think of your fellow man... [breath]
YOU: Lend him a helping hand
(background vocals: ooh, ahhh)
YOU: Put a little love in your heaaaaaart

[pause]

YOU: You see it's getting late
YOU: **OH PLEASE** don't hesitate
(background vocals: don't hesitate)
YOU: Put a little love in your heaaaaaart
```

### Format Legend

- `YOU:` - Main vocals (your voice - the loudest in the recording)
- `(background vocals: ...)` - Backup singers or harmonies
- `**LOUD TEXT**` - Belting or significantly louder singing
- `heaaaaaart` - Held/extended notes
- `[breath]` - Longer pause (breathing point)
- `...` - Short pause between phrases
- Line breaks - Natural phrase boundaries

## How It Works

1. **Audio Loading**: Loads your audio file and converts it to a processable format
2. **Whisper Transcription**: Uses OpenAI's Whisper AI model to transcribe all vocals
3. **Volume Analysis**: Analyzes RMS energy to detect loud vs. soft singing
4. **Pause Detection**: Identifies silence/breathing points between phrases
5. **Lead Detection**: Identifies the loudest voice (YOU) vs. background vocals
6. **Smart Formatting**: Applies stage-optimized formatting for easy reading

## Tips for Best Results

- **Record clearly**: Make sure your voice is the loudest in the recording
- **Good audio quality**: Higher quality audio = better transcription
- **Distinct sections**: Clear pauses between phrases help with formatting
- **Test and adjust**: Review the output and make manual adjustments if needed

## Limitations

- Background vocal detection is based on volume analysis (may need manual review)
- Very complex harmonies might need manual editing
- Whisper accuracy depends on audio quality and clarity
- Non-English lyrics may have mixed results depending on the language

## Troubleshooting

**"No module named 'whisper'"**
- Run: `pip install -r requirements.txt`

**"FileNotFoundError: ffmpeg not found"**
- Install ffmpeg (see Installation section above)

**"Unsupported audio format"**
- Ensure your file is .m4a, .mp3, or .wav
- Try converting your audio file using an audio converter

**Transcription is inaccurate**
- Try recording with clearer audio
- Ensure your voice is louder than background vocals
- Consider using a better quality audio source

## License

MIT License - See LICENSE file for details

## Contributing

This is a tool designed for performers by performers. Suggestions and improvements are welcome!

## Author

Created for singers who need readable, stage-ready lyric sheets from their practice recordings.
