#!/usr/bin/env python3
"""Find when each word is said, so effects can land on the right word.

usage: python words.py input.mp4            -> prints "12.34  word" lines and saves input.words.json
Set WHISPER_LANG (fr, es, pt ... or auto) for a video that isn't in English.
Uses faster-whisper (installed into the skill's .venv on first run). On a Mac with mlx-whisper installed, that is used instead.
"""
import json, os, subprocess, sys

LANG = os.environ.get('WHISPER_LANG', '').strip().lower() or None
src = sys.argv[1]
out = os.path.splitext(src)[0] + '.words.json'
words = []
try:
    import mlx_whisper
    r = mlx_whisper.transcribe(src, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True, language=None if LANG == 'auto' else (LANG or 'en'))
    words = [{'w': w['word'].strip(), 's': round(w['start'], 2), 'e': round(w['end'], 2)} for seg in r['segments'] for w in seg.get('words', [])]
except ImportError:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print('Installing the transcriber (one time, about 1 minute)...', flush=True)
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'faster-whisper'], check=True)
        from faster_whisper import WhisperModel
    name = os.environ.get('WHISPER_MODEL', 'base')
    if LANG and LANG != 'en' and name.endswith('.en'): name = name[:-3]      # the .en models only know English
    model = WhisperModel(name, device='cpu', compute_type='int8')
    segs, info = model.transcribe(src, word_timestamps=True, vad_filter=True, language=None if LANG == 'auto' else LANG)
    words = [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for s in segs for w in (s.words or [])]

json.dump(words, open(out, 'w', encoding='utf-8'), indent=0)
for w in words: print(f"{w['s']:7.2f}  {w['w']}")
print(f'\nSaved {len(words)} words to {out}')
