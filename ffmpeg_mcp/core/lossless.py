"""Cut and join parts of one file by copying packets, without re-encoding."""

import json
import os
import subprocess
from bisect import bisect_right
from dataclasses import dataclass

from ffmpeg_mcp.core.runner import FFmpegRunError

# MP4 fills the time between subtitles with empty entries. The muxer writes new ones, and old ones get in the way.
_DROP_BLANK = "noise=drop='lte(size,2)'"
_TIMEBASE = 1000  # chapter times are written in milliseconds


@dataclass
class Part:
	"""A stretch of the source that is copied as one piece."""

	start: float  # always a keyframe
	end: float
	seek: float  # where to ask ffmpeg to seek so that it lands on `start`


def _run(args: list[str], description: str) -> str:
	result = subprocess.run(args, capture_output=True, stdin=subprocess.DEVNULL)
	if result.returncode:
		tail = '\n'.join(result.stderr.decode('utf-8', errors='replace').strip().splitlines()[-15:])
		raise FFmpegRunError(f'{description} failed:\n{tail}')
	return result.stdout.decode('utf-8', errors='replace')


def probe(path: str) -> dict:
	args = ['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-show_chapters', '-of', 'json', path]
	return json.loads(_run(args, 'probing'))


def read_packets(path: str, stream_index: int) -> tuple[list[tuple[float, bool]], float]:
	"""
	(time, is_keyframe) of every video packet, in decode order, and the timestamp of the first picture.

	Times count from the first picture. Sound often begins a few milliseconds earlier, and counting from there
	would push a cut that was asked for exactly on a keyframe back to the previous one. Nothing is decoded.
	"""
	args = ['ffprobe', '-v', 'error', '-select_streams', str(stream_index), '-show_entries', 'packet=pts_time,flags', '-of', 'json', path]
	found = json.loads(_run(args, 'reading keyframes')).get('packets', [])
	packets = [(float(p['pts_time']), 'K' in p.get('flags', '')) for p in found if 'pts_time' in p]
	origin = min((t for t, _ in packets), default=0.0)
	return [(t - origin, key) for t, key in packets], origin


def whole_frames(packets: list[tuple[float, bool]], start: float, end: float) -> tuple[int, int, float]:
	"""
	What to copy from the keyframe at `start` to cover up to `end`.

	Returns the number of packets to read, how many of those are kept, and where the part really ends.

	Packets are stored in decode order, so stopping anywhere could leave out a frame that is shown earlier than
	one already copied. This goes on, usually for a frame or two, until the pictures have no hole.
	"""
	first = next(i for i, (t, key) in enumerate(packets) if key and abs(t - start) < 1e-6)
	tail = packets[first:]
	shown = sorted(t for t, _ in tail if t >= start - 1e-6)
	latest, skipped = start, 0
	for count, (t, _) in enumerate(tail, 1):
		if t < start - 1e-6:  # open GOP: a frame that is shown before the keyframe
			skipped += 1
			continue
		latest = max(latest, t)
		n = count - skipped
		if n == len(shown):
			break
		if shown[n] >= end - 1e-3 and latest < shown[n]:
			return count, n, shown[n]
	return len(tail), len(shown), max(end, latest)


def plan_parts(segments: list[tuple[float, float]], keyframes: list[float]) -> tuple[list[Part], list[int]]:
	"""
	Move each start back to the keyframe at or before it.

	When that would reach into the segment before it, the two are copied as one part, because the same footage
	would otherwise appear twice. Returns the parts and, for each segment, the index of its part.
	"""
	parts: list[Part] = []
	owners: list[int] = []
	previous_end = None
	for start, end in segments:
		i = max(0, bisect_right(keyframes, start + 5e-3) - 1)
		key = keyframes[i]
		if previous_end is not None and start >= previous_end - 1e-3 and key < previous_end:
			parts[-1].end = end
		else:
			# ffmpeg seeks up to 0.13 s early in some containers, so aim a little after the keyframe.
			gap = keyframes[i + 1] - key if i + 1 < len(keyframes) else 1.0
			parts.append(Part(start=key, end=end, seek=key + min(0.2, gap / 2)))
		owners.append(len(parts) - 1)
		previous_end = end
	return parts, owners


def remap_chapters(chapters: list[dict], parts: list[Part], origin: float = 0.0) -> list[tuple[float, float, str]]:
	"""Place the source chapters on the new timeline, dropping what was cut out."""
	result: list[tuple[float, float, str]] = []
	last_id = None
	offset = 0.0
	for part in parts:
		for number, chapter in enumerate(chapters):
			start = max(float(chapter['start_time']) - origin, part.start)
			end = min(float(chapter['end_time']) - origin, part.end)
			if end - start < 1e-3:
				continue
			new_start, new_end = offset + start - part.start, offset + end - part.start
			if number == last_id:  # the chapter continues across a cut
				result[-1] = (result[-1][0], new_end, result[-1][2])
			else:
				result.append((new_start, new_end, (chapter.get('tags') or {}).get('title', '')))
			last_id = number
		offset += part.end - part.start
	return result


def _write_chapters(chapters: list[tuple[float, float, str]], path: str) -> None:
	with open(path, 'w', encoding='utf-8') as f:
		f.write(';FFMETADATA1\n')
		for start, end, title in chapters:
			escaped = ''.join(f'\\{c}' if c in '=;#\\\n' else c for c in title)
			f.write(
				f'[CHAPTER]\nTIMEBASE=1/{_TIMEBASE}\nSTART={round(start * _TIMEBASE)}\nEND={round(end * _TIMEBASE)}\ntitle={escaped}\n'
			)


def copy_parts(
	source: str, info: dict, packets: list[tuple[float, bool]], origin: float, parts: list[Part], work_dir: str, out_path: str
) -> None:
	"""Copy the parts of `source` into one file with all video, audio and subtitle tracks, chapters and tags."""
	kept = [
		s
		for s in info['streams']
		if s.get('codec_type') in ('video', 'audio', 'subtitle') and not (s.get('disposition') or {}).get('attached_pic')
	]
	maps = [arg for s in kept for arg in ('-map', f'0:{s["index"]}')]
	video = next(i for i, s in enumerate(kept) if s['codec_type'] == 'video')
	ext = os.path.splitext(source)[1]
	base = ['ffmpeg', '-hide_banner', '-v', 'error', '-y']
	lead = origin - float(info['format'].get('start_time') or 0)  # ffmpeg counts seek positions from the container's start
	playlist, expected = ['ffconcat version 1.0'], 0
	for i, part in enumerate(parts):
		name = f'part_{i:04d}{ext}'
		count, frames, part.end = whole_frames(packets, part.start, part.end)
		expected += frames
		args = ['-ss', f'{part.seek + lead:.6f}', '-i', source, '-t', f'{part.end - part.seek:.6f}', *maps, '-c', 'copy']
		# Packets stored next to the keyframe can belong before it; drop those, and the video after its last frame.
		# (-frames would end the other tracks early too.)
		early = f'lt(pts*tb,{part.start - part.seek - 0.0005:.6f})'
		for j, stream in enumerate(kept):
			drop = f'{early}+gte(n,{count})' if j == video else early
			filters = f"noise=drop='{drop}'"
			if stream['codec_type'] == 'subtitle':  # do not let a line stay on screen past the cut
				filters += f",setts=duration='min(DURATION,max(1,({part.end - part.seek:.6f}-PTS*TB)/TB))'"
			if stream.get('codec_name') == 'mov_text':
				filters = f'{_DROP_BLANK},{filters}'
			args += [f'-bsf:{j}', filters]
		args += ['-map_chapters', '-1', '-avoid_negative_ts', 'make_zero']
		_run([*base, *args, os.path.join(work_dir, name)], f'copying part {i + 1}')
		playlist += [f'file {name}', f'duration {part.end - part.start:.6f}']

	list_path, chapter_path = os.path.join(work_dir, 'parts.ffconcat'), os.path.join(work_dir, 'chapters.txt')
	with open(list_path, 'w', encoding='utf-8') as f:
		f.write('\n'.join(playlist) + '\n')
	_write_chapters(remap_chapters(info.get('chapters', []), parts, origin), chapter_path)

	args = ['-f', 'concat', '-i', list_path, '-i', source, '-f', 'ffmetadata', '-i', chapter_path, '-map', '0', '-map', '1:t?']
	args += ['-c', 'copy', '-map_metadata', '1', '-map_chapters', '2']
	for i, s in enumerate(kept):  # track names, languages and default flags
		flags = '+'.join(k for k, on in (s.get('disposition') or {}).items() if on) or '0'
		if s.get('codec_name') == 'mov_text':
			args += [f'-bsf:{i}', _DROP_BLANK]
		args += [f'-map_metadata:s:{i}', f'1:s:{s["index"]}', f'-disposition:{i}', flags]
	attachments = [s['index'] for s in info['streams'] if s.get('codec_type') == 'attachment']
	for i, index in enumerate(attachments, len(kept)):  # such as subtitle fonts
		args += [f'-map_metadata:s:{i}', f'1:s:{index}']
	_run([*base, *args, out_path], 'joining parts')

	count = ['ffprobe', '-v', 'error', '-select_streams', str(video), '-count_packets', '-show_entries', 'stream=nb_read_packets']
	written = json.loads(_run([*count, '-of', 'json', out_path], 'checking the result'))['streams'][0]['nb_read_packets']
	if int(written) != expected:
		os.remove(out_path)
		raise FFmpegRunError(
			f'The cut would have been damaged: {written} of {expected} frames were copied. Try converting the source to MKV first'
		)


def remux_to_mkv(source: str, path: str) -> None:
	"""Copy into MKV, for sources that ffmpeg cannot seek in precisely."""
	_run(
		['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', source, '-map', '0:v', '-map', '0:a?', '-map', '0:s?', '-c', 'copy', path],
		'remuxing',
	)
