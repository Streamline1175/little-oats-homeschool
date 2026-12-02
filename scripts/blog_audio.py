#!/usr/bin/env python3
"""Read a blog post aloud in Wren's voice and save it as an .m4a for the Listen button.

Wren is the same voice the apps use: a fixed blend of Kokoro-82M voices saved as one
style table (little-oat-math/scripts/voice/voices/wren.bin), spoken at 0.92 speed.

    ~/kokoro-env/bin/python scripts/blog_audio.py blog-welcome.html [more.html ...]

Writes assets/blog-audio/<page name>.m4a and prints each file's length. Re-run it for a
post whenever that post's text changes, so the recording matches the page.
Runs on a Mac (encoding uses afconvert). Set WREN_BIN to use a different voice file.
"""
from __future__ import annotations

import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'blog-audio'
WREN = Path(os.environ.get('WREN_BIN', Path.home() / 'little-oat-math/scripts/voice/voices/wren.bin'))
SR = 24000
SPEED = 0.92
TARGET_LUFS = -18.0
PAUSE = {'h1': 0.9, 'h2': 0.7, 'p': 0.5, 'li': 0.4}   # seconds of silence after each block
BEFORE_HEADING = 0.35                                  # extra breath before a section heading

# Words that come out unclear, spelled the way they should sound. ("co-op" is fine as is.)
RESPELL = {
    r'\bplaydough\b': 'play dough',   # one word comes out close to "Plato"
}


def blocks(page: Path) -> list[tuple[str, str]]:
    """The post's title, then its headings, paragraphs and list items, in order."""
    src = page.read_text(encoding='utf-8')
    article = src[src.index('<article>'):src.index('</article>')]
    title = re.search(r'<h1>(.*?)</h1>', article, flags=re.S).group(1)
    prose = article[article.index('<div class="blog-prose">'):]
    prose = prose[:prose.index('<div class="blog-disclaimer">')] if 'blog-disclaimer' in prose else prose
    out = [('h1', title)]
    for tag, inner in re.findall(r'<(h2|p|li)\b[^>]*>(.*?)</\1>', prose, flags=re.S):
        # A paragraph that is nothing but a link ("See the app") is a button, not prose.
        if tag == 'p' and re.fullmatch(r'\s*<a\b[^>]*>.*?</a>\s*', inner, flags=re.S):
            continue
        out.append((tag, inner))
    clean = []
    for tag, inner in out:
        text = html.unescape(re.sub(r'<[^>]+>', '', inner))
        text = re.sub(r'\s+', ' ', text).strip().replace('—', ', ').replace('–', ', ')
        if text and text[-1] not in '.!?:':
            text += '.'
        if text:
            clean.append((tag, text))
    return clean


def spoken(text: str) -> str:
    for pattern, sound in RESPELL.items():
        text = re.sub(pattern, sound, text, flags=re.I)
    return text


def main(pages: list[str]) -> None:
    import pyloudnorm
    import torch
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    voice = torch.from_numpy(np.fromfile(WREN, dtype='<f4').reshape(510, 1, 256).copy())
    OUT.mkdir(parents=True, exist_ok=True)

    for name in pages:
        page = ROOT / name
        parts: list[np.ndarray] = [np.zeros(int(0.25 * SR), dtype=np.float32)]
        for tag, text in blocks(page):
            if tag == 'h2':
                parts.append(np.zeros(int(BEFORE_HEADING * SR), dtype=np.float32))
            for result in pipeline(spoken(text), voice=voice, speed=SPEED):
                parts.append(np.asarray(result.audio, dtype=np.float32))
            parts.append(np.zeros(int(PAUSE[tag] * SR), dtype=np.float32))
        audio = np.concatenate(parts)

        loudness = pyloudnorm.Meter(SR).integrated_loudness(audio)
        audio = audio * 10 ** ((TARGET_LUFS - loudness) / 20)
        audio = np.clip(audio, -0.97, 0.97)

        target = OUT / (page.stem + '.m4a')
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / 'post.wav'
            sf.write(wav, audio, SR, subtype='PCM_16')
            subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '48000', str(wav), str(target)],
                           check=True, capture_output=True)
        seconds = len(audio) / SR
        print(f'{target.relative_to(ROOT)}  {int(seconds // 60)}:{int(seconds % 60):02d}  '
              f'{target.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
