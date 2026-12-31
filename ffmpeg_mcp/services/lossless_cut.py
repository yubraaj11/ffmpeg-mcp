import os

from pydantic import BaseModel, Field

from ffmpeg_mcp.core.lossless import copy_parts, plan_parts, probe, read_packets, remux_to_mkv, start_time
from ffmpeg_mcp.core.paths import job_dir, output_path
from ffmpeg_mcp.core.runner import success, tool_errors
from ffmpeg_mcp.utils import validate_input_video_path


class CutSegment(BaseModel):
	start: float = Field(ge=0, description='Seconds into the source')
	end: float = Field(gt=0, description='Seconds into the source')


def _check_segments(segments: list[CutSegment], duration: float) -> list[tuple[float, float]]:
	cuts = []
	for i, s in enumerate(segments, 1):
		if s.end <= s.start:
			raise ValueError(f'Segment {i}: end must be after start')
		if duration and s.start >= duration:
			raise ValueError(f'Segment {i} starts at {s.start}s, but the video is only {duration:.3f}s long')
		cuts.append((s.start, min(s.end, duration) if duration else s.end))
	return cuts


@tool_errors
@validate_input_video_path
def lossless_cut(input_video_path: str, segments: list[CutSegment], output_filename: str | None = None) -> str:
	"""
	Keep one or more parts of a video and join them into one file without re-encoding: no quality loss, and fast.

	Keeps the resolution, codecs, container (MKV stays MKV), all audio and subtitle tracks, and chapters. Each part
	can only begin on a keyframe, so it starts at the keyframe at or before the requested time. The result lists the
	real start of every segment. For frame-exact cuts, use a tool that re-encodes, such as render_composition.

	Args:
	    input_video_path: Source video.
	    segments: Parts to keep, in output order: [{"start": 12.5, "end": 40}, ...], in seconds of the source.
	    output_filename: Optional output file name. Its extension picks the container; the default is the source's.

	Returns:
	    JSON with output_path, duration, and each segment's requested and actual start. merged_with_previous means
	    the gap before a segment held no keyframe, so the gap was kept instead of repeating footage.
	"""
	wanted = [CutSegment.model_validate(s) for s in segments]
	if not wanted:
		raise ValueError('Give at least one segment to keep')
	stem, ext = os.path.splitext(os.path.basename(input_video_path))
	with job_dir('lossless') as work:
		source, info = input_video_path, probe(input_video_path)
		if info['format'].get('format_name') == 'mpegts':
			source = os.path.join(work, 'source.mkv')
			remux_to_mkv(input_video_path, source)
			info = probe(source)
		duration = float(info['format'].get('duration') or 0)
		cuts = _check_segments(wanted, duration)
		video = next(
			(s for s in info['streams'] if s.get('codec_type') == 'video' and not (s.get('disposition') or {}).get('attached_pic')), None
		)
		if video is None:
			raise ValueError('The file has no video stream')
		packets = read_packets(source, video['index'], start_time(info))
		keyframes = sorted(t for t, key in packets if key)
		if not keyframes:
			raise ValueError('No keyframes found, so the video cannot be cut without re-encoding')
		parts, owners = plan_parts(cuts, keyframes)
		out = output_path('lossless_cuts', output_filename, f'{stem}_cut', ext)
		copy_parts(source, info, packets, parts, work, out)

	report = []
	for i, ((start, end), owner) in enumerate(zip(cuts, owners)):
		merged = i > 0 and owners[i - 1] == owner
		actual = cuts[i - 1][1] if merged else parts[owner].start
		report.append({'start': start, 'end': end, 'actual_start': round(actual, 3), 'merged_with_previous': merged})
	return success(
		output_path=out,
		original_duration=round(duration, 3),
		new_duration=round(float(probe(out)['format']['duration']), 3),
		segments=report,
	)
