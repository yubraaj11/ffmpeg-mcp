import json
import subprocess

import pytest

from ffmpeg_mcp.core.lossless import Part, plan_parts, probe, remap_chapters, whole_frames
from ffmpeg_mcp.services import lossless_cut
from tests.conftest import parse

SRT = '1\n00:00:01,000 --> 00:00:02,000\nfirst\n\n2\n00:00:12,500 --> 00:00:19,000\nlong one\n\n3\n00:00:21,000 --> 00:00:22,000\nlast\n'
CHAPTERS = ''.join(
	f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={s}\nEND={e}\ntitle={t}\n'
	for s, e, t in [(0, 10000, 'Intro'), (10000, 20000, 'Middle; part'), (20000, 30000, 'End')]
)


@pytest.fixture(scope='module')
def recording(tmp_path_factory):
	"""Like an OBS recording: H.264 with B-frames and a keyframe every 2 s, two audio tracks, subtitles, chapters."""
	d = tmp_path_factory.mktemp('lossless')
	(d / 'subs.srt').write_text(SRT)
	(d / 'chapters.txt').write_text(';FFMETADATA1\n' + CHAPTERS)
	files = {}
	for ext, subs in (('mkv', 'srt'), ('mp4', 'mov_text')):
		files[ext] = str(d / f"it's a recording.{ext}")
		args = [
			'-f',
			'lavfi',
			'-i',
			'testsrc2=s=640x360:r=30:d=30',
			'-f',
			'lavfi',
			'-i',
			'sine=f=440:d=30',
			'-f',
			'lavfi',
			'-i',
			'sine=f=880:d=30',
		]
		args += [
			'-i',
			str(d / 'subs.srt'),
			'-i',
			str(d / 'chapters.txt'),
			'-map',
			'0',
			'-map',
			'1',
			'-map',
			'2',
			'-map',
			'3',
			'-map_chapters',
			'4',
		]
		args += ['-c:v', 'libx264', '-preset', 'veryfast', '-bf', '2', '-g', '60', '-sc_threshold', '0', '-c:a', 'aac', '-c:s', subs]
		args += ['-metadata:s:a:0', 'language=eng', '-metadata:s:a:1', 'language=chi', '-disposition:a:1', '0']
		subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, files[ext]], check=True)
	return files


def frames(path):
	"""Hashes of the decoded frames."""
	out = subprocess.run(
		['ffmpeg', '-v', 'error', '-i', path, '-map', '0:v:0', '-fps_mode', 'passthrough', '-f', 'framemd5', '-'],
		capture_output=True,
		check=True,
	)
	assert not out.stderr, out.stderr.decode()
	return [ln.split(',')[-1].strip() for ln in out.stdout.decode().splitlines() if not ln.startswith('#')]


def packet_hashes(path, track):
	out = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-map', track, '-c', 'copy', '-f', 'framemd5', '-'], text=True)
	return [ln.split(',')[5].strip() for ln in out.splitlines() if not ln.startswith('#')]


@pytest.mark.parametrize('ext', ['mkv', 'mp4'])
def test_keeps_exact_frames_tracks_and_chapters(recording, ext):
	source = recording[ext]
	data = parse(lossless_cut(source, [{'start': 0, 'end': 4}, {'start': 13, 'end': 16}, {'start': 20, 'end': 24}]))
	assert data['output_path'].endswith(f'.{ext}')
	assert [s['actual_start'] for s in data['segments']] == pytest.approx([0, 12, 20], abs=0.05)
	assert data['new_duration'] == pytest.approx(12, abs=0.1)

	original, result = frames(source), frames(data['output_path'])
	assert result == original[0:120] + original[360:480] + original[600:720]

	for track in ('0:a:0', '0:a:1'):
		copied = packet_hashes(data['output_path'], track)
		assert len(copied) > 500 and set(copied) <= set(packet_hashes(source, track))

	info = probe(data['output_path'])
	assert [s['codec_type'] for s in info['streams'] if s['codec_type'] != 'data'] == ['video', 'audio', 'audio', 'subtitle']
	audio = [s for s in info['streams'] if s['codec_type'] == 'audio']
	assert [s['tags']['language'] for s in audio] == ['eng', 'chi']
	source_audio = [s for s in probe(source)['streams'] if s['codec_type'] == 'audio']
	assert [s['disposition']['default'] for s in audio] == [s['disposition']['default'] for s in source_audio]
	assert [c['tags']['title'] for c in info['chapters']] == ['Intro', 'Middle; part', 'End']
	assert [float(c['start_time']) for c in info['chapters']] == pytest.approx([0, 4, 8], abs=0.2)

	subs = json.loads(
		subprocess.check_output(
			[
				'ffprobe',
				'-v',
				'error',
				'-select_streams',
				's',
				'-show_entries',
				'packet=pts_time,size',
				'-of',
				'json',
				data['output_path'],
			]
		)
	)['packets']
	times = [float(p['pts_time']) for p in subs if int(p['size']) > 2]
	assert times == pytest.approx([1, 4.5, 9], abs=0.2)


def test_audio_stays_in_sync_over_many_cuts(recording):
	data = parse(lossless_cut(recording['mkv'], [{'start': s, 'end': s + 1} for s in range(0, 30, 2)]))
	streams = json.loads(
		subprocess.check_output(
			['ffprobe', '-v', 'error', '-show_entries', 'packet=stream_index,pts_time', '-of', 'json', data['output_path']]
		)
	)['packets']
	last = {i: max(float(p['pts_time']) for p in streams if p['stream_index'] == i) for i in (0, 1, 2)}
	packets = {i: sorted(float(p['pts_time']) for p in streams if p['stream_index'] == i) for i in (0, 1, 2)}
	for times in packets.values():
		assert max(b - a for a, b in zip(times, times[1:])) < 0.06
	assert max(last.values()) - min(last.values()) < 0.15
	assert 15 <= data['new_duration'] <= 16  # each part may run on for a frame or two


def test_gap_without_keyframe_is_not_repeated(recording):
	data = parse(lossless_cut(recording['mkv'], [{'start': 0, 'end': 5}, {'start': 5.5, 'end': 8}]))
	assert [s['merged_with_previous'] for s in data['segments']] == [False, True]
	assert data['new_duration'] == pytest.approx(8, abs=0.15)
	result = frames(data['output_path'])
	assert len(result) == len(set(result))


def test_cut_on_a_keyframe_when_sound_starts_first(recording, tmp_path):
	source = str(tmp_path / 'late_video.mkv')
	inputs = ['-itsoffset', '0.05', '-i', recording['mkv'], '-i', recording['mkv']]
	subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-map', '0:v', '-map', '1:a', '-c', 'copy', source], check=True)
	data = parse(lossless_cut(source, [{'start': 4, 'end': 6}, {'start': 20, 'end': 22}]))
	assert [s['actual_start'] for s in data['segments']] == pytest.approx([4, 20], abs=0.005)
	original = frames(source)
	assert frames(data['output_path']) == original[120:180] + original[600:660]


def test_mpegts_and_attachments(recording, tmp_path):
	ts, mkv, font = str(tmp_path / 'r.ts'), str(tmp_path / 'r.mkv'), tmp_path / 'font.ttf'
	font.write_bytes(b'not really a font')
	copy = ['ffmpeg', '-v', 'error', '-y', '-i', recording['mkv'], '-map', '0:v', '-map', '0:a', '-c', 'copy']
	subprocess.run([*copy, ts], check=True)
	subprocess.run([*copy, '-attach', str(font), '-metadata:s:t', 'mimetype=font/ttf', mkv], check=True)
	for source in (ts, mkv):
		data = parse(lossless_cut(source, [{'start': 2.5, 'end': 4}, {'start': 10.5, 'end': 12}]))
		assert len(frames(data['output_path'])) in range(118, 126)
	assert probe(data['output_path'])['streams'][-1]['tags']['mimetype'] == 'font/ttf'


def test_rejects_bad_segments(recording):
	for segments, message in (([], 'at least one'), ([{'start': 5, 'end': 5}], 'after start'), ([{'start': 99, 'end': 100}], 'only 30')):
		data = json.loads(lossless_cut(recording['mkv'], segments))
		assert data['status'] == 'ERROR' and message in json.dumps(data)


def test_plan_keeps_requested_order():
	parts, owners = plan_parts([(20, 22), (3, 5)], [0.0, 2.0, 4.0, 20.0])
	assert [p.start for p in parts] == [20.0, 2.0]
	assert owners == [0, 1]


def test_chapter_spanning_a_cut_stays_one_chapter():
	chapters = [{'start_time': '0', 'end_time': '30', 'tags': {'title': 'All'}}]
	assert remap_chapters(chapters, [Part(0, 4, 0), Part(10, 12, 10)]) == [(0, 6, 'All')]


def test_stops_only_where_no_frame_is_missing():
	# Shown 0..6, stored as I P B B P B B; stopping at 2 would leave out the frames before the P at 3.
	packets = [(float(t), t == 0) for t in (0, 3, 1, 2, 6, 4, 5)]
	assert whole_frames(packets, 0.0, 2.0) == (4, 4, 4.0)
	assert whole_frames(packets, 0.0, 4.0) == (4, 4, 4.0)
