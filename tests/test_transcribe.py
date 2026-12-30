import asyncio
from types import SimpleNamespace

import pytest

from ffmpeg_mcp.core import transcribe as t
from tests.conftest import parse


def word(text, start, end, join=False):
	return SimpleNamespace(text=text, start=start, end=end, join=join)


RESULT = {'language': 'en', 'duration': 1.0, 'text': 'hi', 'words': [], 'segments': []}


@pytest.fixture
def engines(monkeypatch):
	"""Replace both engines with stubs that record which one ran."""
	calls = []
	monkeypatch.setattr(t, 'extract_speech_wav', lambda media, out: out)
	monkeypatch.setattr(t, 'whisper_available', lambda: True)
	monkeypatch.setattr(t, '_transcribe_tinyasr', lambda wav, language: calls.append('tinyasr') or RESULT)
	monkeypatch.setattr(t, '_transcribe_whisper', lambda wav, size, language: calls.append(f'whisper:{size}') or RESULT)
	return calls


@pytest.mark.parametrize(
	'kwargs, expected',
	[
		({}, 'tinyasr'),
		({'engine': 'tinyasr'}, 'tinyasr'),
		({'engine': 'whisper'}, 'whisper:base'),
		({'model_size': 'small'}, 'whisper:small'),
	],
)
def test_engine_choice(engines, kwargs, expected):
	result = t.transcribe('in.mp4', '.', **kwargs)
	assert engines == [expected]
	assert result['engine'] == expected.split(':')[0]


def _unsupported(wav, language):
	raise t._TinyASRLanguageError('unknown language')


def test_auto_falls_back_to_whisper(engines, monkeypatch):
	monkeypatch.setattr(t, '_transcribe_tinyasr', _unsupported)
	assert t.transcribe('in.mp4', '.', language='ne')['engine'] == 'whisper'
	with pytest.raises(ValueError, match='unknown language'):
		t.transcribe('in.mp4', '.', engine='tinyasr', language='ne')


def test_missing_whisper_explains_install(engines, monkeypatch):
	monkeypatch.setattr(t, 'whisper_available', lambda: False)
	for kwargs in ({'engine': 'whisper'}, {'model_size': 'small'}):
		with pytest.raises(ValueError, match=r'\[whisper\]'):
			t.transcribe('in.mp4', '.', **kwargs)
	monkeypatch.setattr(t, '_transcribe_tinyasr', _unsupported)
	with pytest.raises(ValueError, match=r'\[whisper\]'):
		t.transcribe('in.mp4', '.', language='ne')


def test_model_size_rejected_for_tinyasr(engines):
	with pytest.raises(ValueError, match='only applies to Whisper'):
		t.transcribe('in.mp4', '.', engine='tinyasr', model_size='small')


def test_unknown_language_is_reported_without_download():
	with pytest.raises(t._TinyASRLanguageError):
		t._transcribe_tinyasr('unused.wav', 'cy')


def test_joined_tokens_are_merged():
	words = t._merge_joined([word('Well', 0, 1), word('-known', 1, 2, True), word('fact', 2, 3), word('.', 3, 3.1, True)])
	assert [w['word'] for w in words] == ['Well-known', 'fact.']
	assert words[0]['end'] == 2
	chinese = t._merge_joined([word('你', 0, 1), word('好', 1, 2, True), word('。', 2, 2.1, True)])
	assert [w['word'] for w in chinese] == ['你', '好。']


def test_long_speech_is_split_into_cues():
	cues = t._split_cues([word('One.', 0, 1), *[word(f'w{i}', i, i + 0.9) for i in range(1, 21)]])
	assert cues[0]['text'] == 'One.'
	assert len(cues) > 3
	assert all(c['end'] - c['start'] <= t._MAX_CUE_SECONDS for c in cues)
	unspaced = t._split_cues([word('字', i, i + 1, i > 0) for i in range(20)])
	assert all(c['end'] - c['start'] <= t._MAX_CUE_SECONDS for c in unspaced)
	assert ''.join(c['text'] for c in unspaced) == '字' * 20


@pytest.mark.parametrize('engine', ['tinyasr', 'whisper'])
def test_real_engines_inside_event_loop(needs_speech, engine):
	if engine == 'whisper':
		pytest.importorskip('faster_whisper')
	from ffmpeg_mcp.services import transcribe_audio

	async def call():
		return transcribe_audio(input_media_path=needs_speech['talk'], engine=engine, language='en')

	data = parse(asyncio.run(call()))
	assert data['engine'] == engine
	assert 'edit' in data['text'].lower()
	assert data['word_count'] > 10
