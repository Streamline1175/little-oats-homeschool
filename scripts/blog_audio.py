#!/usr/bin/env python3
"""Read a blog post aloud in Wren's voice and save it as an .m4a for the Listen button.

Wren is the same voice the apps use: a fixed blend of Kokoro-82M voices saved as one
style table (little-oat-math/scripts/voice/voices/wren.bin), spoken at 0.92 speed.

Every post gets one. After writing or editing a post, before committing:

    ~/kokoro-env/bin/python scripts/blog_audio.py            # every post that needs it
    ~/kokoro-env/bin/python scripts/blog_audio.py --check    # only list those, change nothing
    ~/kokoro-env/bin/python scripts/blog_audio.py blog-welcome.html   # this one, needed or not

A post is any page in the site's root with an <article> and a "blog-prose" block. It needs
a recording when it has none or its words changed since the last one (assets/blog-audio/
index.json remembers), and a Listen button when the page has none: the button is added
under the byline, with the length. Writes assets/blog-audio/<page name>.m4a.
Runs on a Mac (encoding uses afconvert). Set WREN_BIN to use a different voice file.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'blog-audio'
INDEX = OUT / 'index.json'   # page name -> the words it was recorded from, and its length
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


def posts() -> list[Path]:
    """Every blog post: the pages in the site's root that have an article to read."""
    out = []
    for page in sorted(ROOT.glob('*.html')):
        src = page.read_text(encoding='utf-8')
        if '<article>' in src and '<div class="blog-prose">' in src:
            out.append(page)
    return out


def words_id(page: Path) -> str:
    return hashlib.sha1(json.dumps(blocks(page), ensure_ascii=False).encode()).hexdigest()[:16]


def load_index() -> dict:
    return json.loads(INDEX.read_text()) if INDEX.exists() else {}


def needs_recording(page: Path, index: dict) -> bool:
    return not (OUT / f'{page.stem}.m4a').exists() or index.get(page.stem, {}).get('words') != words_id(page)


def has_button(page: Path) -> bool:
    return 'class="blog-listen"' in page.read_text(encoding='utf-8')


BUTTON = """    <div class="blog-listen">
      <button type="button" class="listen-btn" data-listen aria-label="Listen to this post, read aloud by Wren">
        <svg class="ic-sound" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/></svg>
        <svg class="ic-pause" width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>
        <span class="listen-label">Listen</span>
      </button>
      <button type="button" class="listen-restart" data-restart aria-label="Start again from the beginning" title="Start again" hidden>
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg>
      </button>
      <span class="listen-meta" data-default="Read aloud by Wren · 0 min">Read aloud by Wren · 0 min</span>
      <audio preload="none" src="assets/blog-audio/PAGE.m4a"></audio>
    </div>
"""


def update_page(page: Path, seconds: float) -> None:
    """Adds the Listen button if the page has none, and puts the length on it."""
    src = before = page.read_text(encoding='utf-8')
    if 'class="blog-listen"' not in src:
        byline = re.search(r'    <div class="byline">.*?\n    </div>\n', src, flags=re.S)
        if not byline:
            sys.exit(f'{page.name}: no byline to put the Listen button under')
        src = src[:byline.end()] + BUTTON.replace('PAGE', page.stem) + src[byline.end():]
        # The button needs the current site.css and site.js: use the versions blog.html asks for.
        blog = (ROOT / 'blog.html').read_text(encoding='utf-8')
        for name in ('css/site.css', 'js/site.js'):
            now = re.search(re.escape(name) + r'\?v=\w+', blog)
            if now:
                src = re.sub(re.escape(name) + r'(\?v=\w+)?', now.group(0), src)
    minutes = max(1, int(seconds / 60 + 0.5))
    src = re.sub(r'Read aloud by Wren · \d+ min', f'Read aloud by Wren · {minutes} min', src)
    if src != before:
        page.write_text(src, encoding='utf-8')


def main(args: list[str]) -> None:
    index = load_index()
    if args:
        pages = [ROOT / a for a in args if a != '--check']
    else:
        pages = []
    if not pages:
        pages = [p for p in posts() if needs_recording(p, index) or not has_button(p)]
        if '--check' in args:
            for p in pages:
                print(f'{p.name}: ' + ('needs a recording' if needs_recording(p, index) else 'needs a Listen button'))
            print('Every post can be heard.' if not pages else f'{len(pages)} to do: run scripts/blog_audio.py')
            sys.exit(1 if pages else 0)
    if not pages:
        print('Every post can be heard.')
        return
    record(pages, index)


def record(pages: list[Path], index: dict) -> None:
    import numpy as np
    import pyloudnorm
    import soundfile as sf
    import torch
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    voice = torch.from_numpy(np.fromfile(WREN, dtype='<f4').reshape(510, 1, 256).copy())
    OUT.mkdir(parents=True, exist_ok=True)

    for page in pages:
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
        update_page(page, seconds)
        index[page.stem] = {'words': words_id(page), 'seconds': round(seconds)}
        INDEX.write_text(json.dumps(index, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
