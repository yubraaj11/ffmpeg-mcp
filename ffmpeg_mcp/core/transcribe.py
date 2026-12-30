import asyncio
import logging
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from importlib.util import find_spec
from typing import Literal

import ffmpeg

from ffmpeg_mcp.core.runner import run

logger = logging.getLogger(__name__)

TranscriptionEngine = Literal['auto', 'tinyasr', 'whisper']

WHISPER_INSTALL_HINT = 'Whisper is not installed. Install it with: pip install "ffmpeg-mcp-studio[whisper]"'

_SENTENCE_END = ('.', '!', '?', '…', '。', '！', '？', '؟', '।')
_MAX_CUE_SECONDS = 7.0
_MAX_CUE_CHARS = 84

_MODELS: dict[str, object] = {}
_LOCK = threading.Lock()


class _TinyASRLanguageError(ValueError):
	"""TinyASR does not support the language, or could not tell which one is spoken."""


def _whisper_model(size: str):
	with _LOCK:
		if size not in _MODELS:
			from faster_whisper import WhisperModel  # heavy import, only when needed

			logger.info(f'Loading faster-whisper model "{size}" (first use downloads it)...')
			_MODELS[size] = WhisperModel(size, device='auto', compute_type='int8')
		return _MODELS[size]


def whisper_available() -> bool:
	return find_spec('faster_whisper') is not None


def extract_speech_wav(media_path: str, out_path: str) -> str:
	run(ffmpeg.input(media_path).audio.output(out_path, ac=1, ar=16000, acodec='pcm_s16le'), 'audio extraction')
	return out_path


def _merge_joined(raw_words) -> list[dict]:
	"""
	Attach tokens that continue the previous word (TinyASR marks them with `join`).

	Languages written without spaces join nearly every token; there only punctuation is attached, so that
	captions can still be split and highlighted token by token.
	"""
	followers = [w for w in raw_words[1:] if w.text.strip()[:1].isalnum()]
	spaced = sum(w.join for w in followers) * 2 <= len(followers)
	words: list[dict] = []
	for w in raw_words:
		token = w.text.strip()
		if not token:
			continue
		if words and w.join and (spaced or not any(c.isalnum() for c in token)):
			words[-1]['word'] += token
			words[-1]['end'] = round(w.end, 3)
		else:
			words.append({'word': token, 'start': round(w.start, 3), 'end': round(w.end, 3)})
	return words


def _split_cues(raw_words) -> list[dict]:
	"""Split one stretch of speech into subtitle-sized segments. TinyASR itself only splits on pauses."""
	cues: list[dict] = []
	current = None
	for w in raw_words:
		if not w.text.strip():
			continue
		if (
			current is None
			or not w.join
			and (
				current['text'].endswith(_SENTENCE_END)
				or w.end - current['start'] > _MAX_CUE_SECONDS
				or len(current['text']) + len(w.text) >= _MAX_CUE_CHARS
			)
			# Without spaces every token is joined, so a length limit has to be allowed to break there too.
			or w.join
			and w.text.strip()[0].isalnum()
			and (w.end - current['start'] > _MAX_CUE_SECONDS or len(current['text']) + len(w.text) > _MAX_CUE_CHARS)
		):
			current = {'start': round(w.start, 3), 'end': round(w.end, 3), 'text': w.text.strip()}
			cues.append(current)
		else:
			current['text'] += w.text if w.join else ' ' + w.text
			current['end'] = round(w.end, 3)
	return cues


def _transcribe_tinyasr(wav: str, language: str | None) -> dict:
	import aioasr

	# aioasr is async only, and MCP tools may already run inside an event loop, so give it a thread of its own.
	try:
		with ThreadPoolExecutor(max_workers=1) as pool:
			result = pool.submit(lambda: asyncio.run(aioasr.recognize(wav, language=language))).result()
	except aioasr.LanguageError as e:
		raise _TinyASRLanguageError(f'TinyASR: {e}') from e
	return {
		'language': result.language,
		'duration': round(result.duration, 3),
		'text': result.text,
		'words': [w for seg in result.segments for w in _merge_joined(seg.words)],
		'segments': [cue for seg in result.segments for cue in _split_cues(seg.words)],
	}


def _transcribe_whisper(wav: str, model_size: str, language: str | None) -> dict:
	if not whisper_available():
		raise ValueError(WHISPER_INSTALL_HINT)
	import soundfile

	samples, _ = soundfile.read(wav, dtype='float32')  # decode ourselves; avoids faster-whisper's PyAV decoder
	if samples.size == 0:
		raise ValueError('The media has no audio to transcribe')
	model = _whisper_model(model_size)
	segments_iter, info = model.transcribe(samples, word_timestamps=True, vad_filter=True, language=language)
	words, segments = [], []
	for seg in segments_iter:
		segments.append({'start': round(seg.start, 3), 'end': round(seg.end, 3), 'text': seg.text.strip()})
		for w in seg.words or []:
			token = w.word.strip()
			if token:
				words.append({'word': token, 'start': round(w.start, 3), 'end': round(w.end, 3)})
	return {
		'language': info.language,
		'duration': round(info.duration, 3),
		'text': ' '.join(s['text'] for s in segments),
		'words': words,
		'segments': segments,
	}


def transcribe(
	media_path: str,
	work_dir: str,
	engine: TranscriptionEngine = 'auto',
	model_size: str | None = None,
	language: str | None = None,
) -> dict:
	"""
	Transcribe speech with word-level timestamps.

	"auto" uses TinyASR, and Whisper when a model_size is given or TinyASR cannot handle the language.

	Returns {engine, language, duration, text, words: [{word, start, end}], segments: [{start, end, text}]}.
	"""
	if engine not in ('auto', 'tinyasr', 'whisper'):
		raise ValueError(f'Unknown engine "{engine}". Use auto, tinyasr or whisper')
	if engine == 'tinyasr' and model_size:
		raise ValueError('model_size only applies to Whisper. Omit it, or use engine="whisper"')
	use_whisper = engine == 'whisper' or bool(model_size)
	if use_whisper and not whisper_available():
		raise ValueError(f'{WHISPER_INSTALL_HINT}. Or omit engine and model_size to use TinyASR')

	wav = extract_speech_wav(media_path, os.path.join(work_dir, 'speech_16k.wav'))
	if not use_whisper:
		try:
			return {'engine': 'tinyasr', **_transcribe_tinyasr(wav, language)}
		except _TinyASRLanguageError as e:
			if engine == 'tinyasr':
				raise
			if not whisper_available():
				raise ValueError(f'{e}. Pass a supported language, or use Whisper. {WHISPER_INSTALL_HINT}') from e
			logger.warning(f'{e}. Falling back to Whisper.')
	return {'engine': 'whisper', **_transcribe_whisper(wav, model_size or 'base', language)}


def _fmt_srt_time(t: float) -> str:
	ms = int(round(t * 1000))
	h, ms = divmod(ms, 3_600_000)
	m, ms = divmod(ms, 60_000)
	s, ms = divmod(ms, 1000)
	return f'{h:02}:{m:02}:{s:02},{ms:03}'


def to_srt(segments: list[dict]) -> str:
	blocks = []
	for i, seg in enumerate(segments, 1):
		blocks.append(f'{i}\n{_fmt_srt_time(seg["start"])} --> {_fmt_srt_time(seg["end"])}\n{seg["text"]}\n')
	return '\n'.join(blocks)


def _parse_srt_time(value: str) -> float:
	hms, ms = value.strip().replace('.', ',').split(',')
	h, m, s = hms.split(':')
	return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def words_from_srt(srt_text: str) -> list[dict]:
	"""Approximate word timings from SRT cues by spreading each cue's duration across its words."""
	words = []
	for block in srt_text.replace('\r', '').strip().split('\n\n'):
		lines = [ln for ln in block.split('\n') if ln.strip()]
		arrow = next((i for i, ln in enumerate(lines) if '-->' in ln), None)
		if arrow is None:
			continue
		start_s, end_s = lines[arrow].split('-->')
		start, end = _parse_srt_time(start_s), _parse_srt_time(end_s.split()[0])
		tokens = ' '.join(lines[arrow + 1 :]).split()
		if not tokens or end <= start:
			continue
		weights = [len(t) + 2 for t in tokens]
		total = sum(weights)
		t = start
		for token, wgt in zip(tokens, weights):
			dur = (end - start) * wgt / total
			words.append({'word': token, 'start': round(t, 3), 'end': round(t + dur, 3)})
			t += dur
	return words
