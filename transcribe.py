#!/usr/bin/env python3
"""
Stage Lyrics Transcriber
Transcribes audio recordings into performance-ready lyrics formatted for singing on stage.
"""

import sys
import os
import argparse
import whisper
import librosa
import numpy as np
from pathlib import Path
import warnings

# Suppress librosa warnings
warnings.filterwarnings('ignore')


class LyricsTranscriber:
    """Transcribes audio files and formats them for stage performance."""

    def __init__(self, model_name="base"):
        """
        Initialize the transcriber with a Whisper model.

        Args:
            model_name: Whisper model to use (tiny, base, small, medium, large)
        """
        print(f"Loading Whisper '{model_name}' model... (this may take a moment)")
        self.model = whisper.load_model(model_name)
        print("Model loaded successfully!")

    def load_audio(self, audio_path):
        """
        Load audio file and return audio data with sample rate.

        Args:
            audio_path: Path to audio file (.m4a, .mp3, .wav)

        Returns:
            tuple: (audio_data, sample_rate)
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Get file extension
        ext = Path(audio_path).suffix.lower()
        supported_formats = ['.m4a', '.mp3', '.wav', '.flac', '.ogg']

        if ext not in supported_formats:
            raise ValueError(f"Unsupported format '{ext}'. Supported: {', '.join(supported_formats)}")

        print(f"Loading audio file: {audio_path}")
        # librosa handles various formats automatically
        audio, sr = librosa.load(audio_path, sr=16000)  # Whisper uses 16kHz
        print(f"Audio loaded: {len(audio)/sr:.2f} seconds, {sr}Hz sample rate")

        return audio, sr

    def analyze_volume(self, audio, sr, timestamps):
        """
        Analyze volume (RMS energy) at different timestamps.

        Args:
            audio: Audio data
            sr: Sample rate
            timestamps: List of (start, end) time tuples for each word

        Returns:
            list: Volume levels for each timestamp
        """
        volumes = []

        for start, end in timestamps:
            start_sample = int(start * sr)
            end_sample = int(end * sr)

            # Extract audio segment
            segment = audio[start_sample:end_sample]

            if len(segment) > 0:
                # Calculate RMS energy (volume)
                rms = np.sqrt(np.mean(segment**2))
                volumes.append(rms)
            else:
                volumes.append(0.0)

        return volumes

    def detect_pauses(self, audio, sr, min_silence_duration=0.5, threshold_db=-40):
        """
        Detect pauses/silence in the audio.

        Args:
            audio: Audio data
            sr: Sample rate
            min_silence_duration: Minimum silence duration in seconds
            threshold_db: Silence threshold in dB

        Returns:
            list: List of (start, end) tuples for silent regions
        """
        # Convert to dB
        audio_db = librosa.amplitude_to_db(np.abs(audio), ref=np.max)

        # Find where audio is below threshold
        is_silent = audio_db < threshold_db

        # Find consecutive silent regions
        pauses = []
        in_pause = False
        pause_start = 0

        hop_length = 512
        frame_duration = hop_length / sr

        for i, silent in enumerate(is_silent):
            time = i * frame_duration

            if silent and not in_pause:
                pause_start = time
                in_pause = True
            elif not silent and in_pause:
                pause_duration = time - pause_start
                if pause_duration >= min_silence_duration:
                    pauses.append((pause_start, time))
                in_pause = False

        return pauses

    def transcribe(self, audio_path):
        """
        Transcribe audio file using Whisper.

        Args:
            audio_path: Path to audio file

        Returns:
            dict: Transcription result with segments and word-level timestamps
        """
        audio, sr = self.load_audio(audio_path)

        print("Transcribing audio with Whisper...")
        result = self.model.transcribe(
            audio_path,
            word_timestamps=True,
            verbose=False
        )
        print("Transcription complete!")

        # Analyze volume for each segment
        print("Analyzing volume and pauses...")

        # Detect pauses in the audio
        pauses = self.detect_pauses(audio, sr)

        # Add audio analysis to result
        result['audio'] = audio
        result['sample_rate'] = sr
        result['pauses'] = pauses

        return result

    def format_for_stage(self, transcription_result):
        """
        Format transcription into stage-ready lyrics.

        Args:
            transcription_result: Result from transcribe()

        Returns:
            str: Formatted lyrics
        """
        audio = transcription_result['audio']
        sr = transcription_result['sample_rate']
        segments = transcription_result['segments']
        pauses = transcription_result['pauses']

        formatted_lines = []
        formatted_lines.append("=" * 60)
        formatted_lines.append("STAGE LYRICS - YOUR PERFORMANCE SHEET")
        formatted_lines.append("=" * 60)
        formatted_lines.append("")

        # Calculate overall volume statistics for the entire audio
        overall_rms = np.sqrt(np.mean(audio**2))

        # Process each segment
        for i, segment in enumerate(segments):
            text = segment['text'].strip()
            start = segment['start']
            end = segment['end']

            # Calculate segment volume
            start_sample = int(start * sr)
            end_sample = int(end * sr)
            segment_audio = audio[start_sample:end_sample]
            segment_rms = np.sqrt(np.mean(segment_audio**2)) if len(segment_audio) > 0 else 0

            # Detect if this is loud singing (1.5x average volume)
            is_loud = segment_rms > (overall_rms * 1.5)

            # Check for held notes (repeated vowels in transcription)
            # Whisper sometimes represents held notes with repeated letters
            words = text.split()
            formatted_words = []

            for word in words:
                # Check if word has repeated vowel patterns (simple heuristic)
                if len(word) > 4:
                    # Check for patterns like "ooooh", "heaaaart", etc.
                    vowels = 'aeiouAEIOU'
                    has_repeated_vowel = False
                    for j in range(len(word) - 2):
                        if word[j] in vowels and word[j] == word[j+1]:
                            has_repeated_vowel = True
                            break

                    if has_repeated_vowel:
                        formatted_words.append(word)
                    else:
                        formatted_words.append(word)
                else:
                    formatted_words.append(word)

            formatted_text = ' '.join(formatted_words)

            # Determine if this is likely background vocals
            # Background vocals are typically quieter (less than 70% of average)
            is_background = segment_rms < (overall_rms * 0.7)

            # Check if there's a pause before this segment
            pause_before = False
            for pause_start, pause_end in pauses:
                if pause_start < start < pause_end:
                    pause_before = True
                    break

            # Add pause marker if needed
            if pause_before and i > 0:
                formatted_lines.append("")
                formatted_lines.append("[pause]")
                formatted_lines.append("")

            # Format the line
            if is_background:
                line = f"(background vocals: {formatted_text})"
            else:
                if is_loud:
                    # Mark loud sections in bold (using ** markdown which is readable in plain text)
                    formatted_text = f"**{formatted_text}**"
                line = f"YOU: {formatted_text}"

            formatted_lines.append(line)

            # Add breath markers for longer pauses within or after segments
            if 'words' in segment and segment['words']:
                words_data = segment['words']
                for j in range(len(words_data) - 1):
                    current_end = words_data[j].get('end', 0)
                    next_start = words_data[j + 1].get('start', 0)
                    gap = next_start - current_end

                    # If there's a significant gap, add a breath marker
                    if gap > 0.8:  # More than 0.8 seconds
                        formatted_lines[-1] += " [breath]"
                        break

        formatted_lines.append("")
        formatted_lines.append("=" * 60)
        formatted_lines.append("END OF LYRICS")
        formatted_lines.append("=" * 60)

        return '\n'.join(formatted_lines)

    def transcribe_and_format(self, audio_path, output_path):
        """
        Complete workflow: transcribe and format audio into stage lyrics.

        Args:
            audio_path: Path to input audio file
            output_path: Path to output text file
        """
        # Transcribe
        result = self.transcribe(audio_path)

        # Format for stage
        formatted_lyrics = self.format_for_stage(result)

        # Save to file
        print(f"Writing formatted lyrics to: {output_path}")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(formatted_lyrics)

        print("\n" + "=" * 60)
        print("SUCCESS! Stage lyrics created!")
        print("=" * 60)
        print(f"Output file: {output_path}")
        print(f"\nPreview:\n")
        print(formatted_lyrics[:500] + "..." if len(formatted_lyrics) > 500 else formatted_lyrics)


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description='Transcribe audio into stage-ready performance lyrics',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python transcribe.py recording.m4a lyrics.txt
  python transcribe.py my_song.mp3 output.txt
  python transcribe.py performance.wav stage_sheet.txt

Supported formats: .m4a, .mp3, .wav, .flac, .ogg
        """
    )

    parser.add_argument(
        'input_audio',
        help='Input audio file (.m4a, .mp3, .wav, .flac, .ogg)'
    )

    parser.add_argument(
        'output_lyrics',
        help='Output text file for formatted lyrics'
    )

    parser.add_argument(
        '--model',
        default='base',
        choices=['tiny', 'base', 'small', 'medium', 'large'],
        help='Whisper model to use (default: base). Larger = more accurate but slower.'
    )

    args = parser.parse_args()

    try:
        # Create transcriber
        transcriber = LyricsTranscriber(model_name=args.model)

        # Process audio
        transcriber.transcribe_and_format(args.input_audio, args.output_lyrics)

    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: An unexpected error occurred: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
