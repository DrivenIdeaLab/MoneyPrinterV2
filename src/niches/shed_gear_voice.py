"""Natural Australian neural narration for Shed Gear AU (edge-tts, $0 spend).

- Engine: Microsoft Edge neural TTS via the free edge-tts package.
- Voice: en-AU-WilliamNeural at +8% rate (en-AU-NatashaNeural is the checked backup voice).
- Word-level WordBoundary events drive caption / highlight timing.
- Audio mastering: trim only pure leading/trailing dead air (keeping a small pad
  so opening consonants are never clipped), stitch beats with short natural
  gaps, then two-pass EBU R128 loudnorm to -14 LUFS / -1.5 dBTP.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from typing import Any

import numpy as np

TTS_ENGINE = "edge-tts"
TTS_VOICE = "en-AU-WilliamNeural"
TTS_BACKUP_VOICE = "en-AU-NatashaNeural"
TTS_RATE = "+8%"
TTS_SAMPLE_RATE = 48000

LOUDNORM_TARGET_I = -14.0
LOUDNORM_TARGET_TP = -1.5
LOUDNORM_TARGET_LRA = 11.0

LEAD_PAD_SEC = 0.03
TRAIL_PAD_SEC = 0.08
INTER_BEAT_GAP_SEC = 0.16
SILENCE_THRESHOLD = 0.012

TICKS_PER_SEC = 10_000_000  # edge-tts offsets are in 100 ns units

# Spoken-form normalisations so the neural voice reads specs naturally.
PRONUNCIATION_MAP: tuple[tuple[str, str], ...] = (
    (r"\b1/4[- ]inch\b", "quarter-inch"),
    (r"\b3/8[- ]inch\b", "three-eighths-inch"),
    (r"\b1/2[- ]inch\b", "half-inch"),
    (r"\b1/4\"", "quarter-inch"),
    (r"\b3/8\"", "three-eighths-inch"),
    (r"\b1/2\"", "half-inch"),
    (r"\bISO[ -]?6789\b", "ISO sixty-seven eighty-nine"),
    (r"\b(\d+)\.(\d+)\s?V\b", r"\1 point \2 volts"),
    (r"\b(\d+)\s?V\b", r"\1-volt"),
    (r"\b(\d+)\s?mm\b", r"\1-millimetre"),
    (r"\bNm\b", "Newton-metres"),
    (r"\bCAT\s+IV\b", "Cat four"),
    (r"\bCAT\s+III\b", "Cat three"),
    (r"\bCAT\s+II\b", "Cat two"),
    (r"\bM35\b", "M-thirty-five"),
    (r"\bHSS\b", "H-S-S"),
    (r"\bTiN\b", "titanium nitride"),
    (r"\bHRC\b", "H-R-C"),
    (r"\bRPM\b", "R-P-M"),
    (r"\b(\d+)\s?°", r"\1-degree"),
)


@dataclass
class WordTiming:
    text: str
    start: float
    end: float


@dataclass
class BeatAudio:
    samples: np.ndarray
    words: list[WordTiming] = field(default_factory=list)


def normalize_for_speech(text: str) -> str:
    """Rewrite symbols/abbreviations into natural spoken Australian forms."""
    out = text
    for pattern, repl in PRONUNCIATION_MAP:
        out = re.sub(pattern, repl, out, flags=re.IGNORECASE)
    return out


async def _synthesize(text: str, voice: str, rate: str, mp3_path: str) -> list[WordTiming]:
    import edge_tts

    communicate = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words: list[WordTiming] = []
    with open(mp3_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / TICKS_PER_SEC
                words.append(
                    WordTiming(
                        text=str(chunk["text"]),
                        start=start,
                        end=start + chunk["duration"] / TICKS_PER_SEC,
                    )
                )
    return words


def decode_audio(path: str, sample_rate: int = TTS_SAMPLE_RATE) -> np.ndarray:
    """Decode any audio file to mono float32 PCM via ffmpeg."""
    proc = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", path,
            "-f", "f32le", "-ac", "1", "-ar", str(sample_rate), "-",
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def trim_dead_air(
    samples: np.ndarray,
    words: list[WordTiming],
    sample_rate: int = TTS_SAMPLE_RATE,
    lead_pad_sec: float = LEAD_PAD_SEC,
    trail_pad_sec: float = TRAIL_PAD_SEC,
    threshold: float = SILENCE_THRESHOLD,
) -> BeatAudio:
    """Trim only pure leading/trailing silence, keeping pads; shift word times."""
    if samples.size == 0:
        return BeatAudio(samples=samples, words=words)
    active = np.where(np.abs(samples) > threshold)[0]
    if active.size == 0:
        return BeatAudio(samples=samples, words=words)
    start = max(0, int(active[0]) - int(lead_pad_sec * sample_rate))
    end = min(samples.size, int(active[-1]) + int(trail_pad_sec * sample_rate))
    shift = start / sample_rate
    new_len = (end - start) / sample_rate
    shifted = [
        WordTiming(
            text=w.text,
            start=max(0.0, w.start - shift),
            end=min(new_len, max(0.0, w.end - shift)),
        )
        for w in words
    ]
    return BeatAudio(samples=samples[start:end].copy(), words=shifted)


def synthesize_beat(
    text: str,
    workdir: str,
    name: str,
    voice: str = TTS_VOICE,
    rate: str = TTS_RATE,
    max_attempts: int = 4,
) -> BeatAudio:
    """Synthesize one narration beat with the AU neural voice and word timings (with backoff retry)."""
    import time as _time

    mp3_path = os.path.join(workdir, f"{name}.mp3")
    spoken = normalize_for_speech(text)
    last_err: Exception | None = None
    words: list[WordTiming] = []
    for attempt in range(1, max_attempts + 1):
        try:
            words = asyncio.run(_synthesize(spoken, voice, rate, mp3_path))
            if os.path.isfile(mp3_path) and os.path.getsize(mp3_path) > 0:
                break
            raise RuntimeError("edge-tts returned empty MP3 file")
        except Exception as exc:
            last_err = exc
            if os.path.isfile(mp3_path):
                try:
                    os.remove(mp3_path)
                except OSError:
                    pass
            if attempt >= max_attempts:
                raise
            _time.sleep(1.5 * (2 ** (attempt - 1)))
    else:
        if last_err is not None:
            raise last_err
    samples = decode_audio(mp3_path)
    return trim_dead_air(samples, words)


def _loudnorm_measure(wav_path: str) -> dict[str, Any]:
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", wav_path,
            "-af",
            f"loudnorm=I={LOUDNORM_TARGET_I}:TP={LOUDNORM_TARGET_TP}:LRA={LOUDNORM_TARGET_LRA}:print_format=json",
            "-f", "null", "-",
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, re.DOTALL)
    if not match:
        raise RuntimeError("loudnorm measurement JSON not found")
    return json.loads(match.group(0))


def loudness_normalize(in_wav: str, out_wav: str) -> None:
    """Two-pass loudnorm to -14 LUFS integrated / -1.5 dBTP, 48 kHz mono PCM."""
    m = _loudnorm_measure(in_wav)
    filt = (
        f"loudnorm=I={LOUDNORM_TARGET_I}:TP={LOUDNORM_TARGET_TP}:LRA={LOUDNORM_TARGET_LRA}"
        f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
        f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
        f":offset={m['target_offset']}:linear=true:print_format=summary"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", in_wav,
            "-af", filt, "-ar", str(TTS_SAMPLE_RATE), "-ac", "1",
            "-c:a", "pcm_s16le", out_wav,
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def measure_loudness(media_path: str) -> dict[str, float]:
    """Return volumedetect mean/max dB plus EBU R128 integrated loudness and true peak."""
    vol = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", media_path, "-af", "volumedetect", "-f", "null", "-"],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    ).stderr
    ebu = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", media_path, "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    ).stderr
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", vol)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", vol)
    integ = re.findall(r"I:\s*(-?[\d.]+) LUFS", ebu)
    tpk = re.findall(r"Peak:\s*(-?[\d.inf]+) dBFS", ebu)
    return {
        "mean_volume_db": float(mean.group(1)) if mean else float("nan"),
        "max_volume_db": float(peak.group(1)) if peak else float("nan"),
        "integrated_lufs": float(integ[-1]) if integ else float("nan"),
        "true_peak_dbfs": float(tpk[-1]) if tpk and "inf" not in tpk[-1] else float("nan"),
    }


def detect_audio_start_sec(media_path: str, noise_db: float = -45.0) -> float:
    """Seconds of leading silence before the first audible sound (ffmpeg silencedetect)."""
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", media_path,
            "-af", f"silencedetect=noise={noise_db}dB:d=0.005", "-f", "null", "-",
        ],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    err = proc.stderr
    start = re.search(r"silence_start:\s*(-?[\d.]+)", err)
    if not start or float(start.group(1)) > 0.001:
        return 0.0
    end = re.search(r"silence_end:\s*([\d.]+)", err)
    return float(end.group(1)) if end else 0.0


def find_long_silences(media_path: str, min_gap_sec: float = 0.7) -> list[tuple[float, float]]:
    """Return silences longer than min_gap_sec (robotic-pause check)."""
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", media_path,
            "-af", f"silencedetect=noise=-45dB:d={min_gap_sec}", "-f", "null", "-",
        ],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", proc.stderr)]
    return list(zip(starts, ends))


def generate_transition_sfx(
    duration_sec: float = 0.14,
    sample_rate: int = TTS_SAMPLE_RATE,
    style: str = "click",
) -> np.ndarray:
    """Synthesize a clean, subtle workshop transition cue (zero external audio files).

    Mixed softly under narration (e.g. -24 dB) so voice remains 100% dominant.
    """
    n = max(1, int(round(duration_sec * sample_rate)))
    t = np.linspace(0.0, duration_sec, n, endpoint=False, dtype=np.float32)
    if style == "whoosh":
        # Soft frequency-swept low-mid air whoosh
        env = np.sin(np.pi * t / duration_sec) ** 2
        freq = 180.0 + 420.0 * (t / duration_sec)
        phase = 2.0 * np.pi * np.cumsum(freq) / sample_rate
        sig = 0.35 * np.sin(phase) * env
    else:
        # Crisp damped metallic workshop detent click
        env = np.exp(-t * 42.0) * (1.0 - np.exp(-t * 600.0))
        sig = (0.55 * np.sin(2.0 * np.pi * 1150.0 * t) + 0.30 * np.sin(2.0 * np.pi * 2450.0 * t)) * env
    return sig.astype(np.float32)
