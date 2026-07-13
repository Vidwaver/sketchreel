import os
import shutil

from .scenes import split_into_scenes
from . import tts as tts_module
from . import render as render_module


def generate_video(script: str, title: str, job_dir: str, progress_cb=None):
    """
    Runs the full pipeline and writes final.mp4 into job_dir.
    progress_cb(fraction: float, message: str) is called periodically.
    Returns the path to the final video.
    """
    def report(frac, msg):
        if progress_cb:
            progress_cb(frac, msg)

    os.makedirs(job_dir, exist_ok=True)
    audio_dir = os.path.join(job_dir, "audio")
    clips_dir = os.path.join(job_dir, "clips")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(clips_dir, exist_ok=True)

    report(0.02, "Breaking script into scenes")
    scenes = split_into_scenes(script, title=title.strip() if title else None)
    n = len(scenes)

    clip_paths = []
    for idx, scene in enumerate(scenes):
        base = f"scene_{idx:02d}"
        wav_path = os.path.join(audio_dir, base + ".wav")

        report(0.05 + 0.7 * (idx / n), f"Recording voiceover for scene {idx + 1}/{n}")
        tts_module.synthesize(scene["text"], wav_path)
        duration = tts_module.get_duration(wav_path)

        report(0.05 + 0.7 * (idx / n) + 0.35 / n, f"Drawing scene {idx + 1}/{n}")
        clip_path = os.path.join(clips_dir, base + ".mp4")
        tmp_frames = os.path.join(clips_dir, base + "_frames")
        render_module.render_scene(scene, wav_path, duration, clip_path, tmp_frames)
        clip_paths.append(clip_path)

    report(0.85, "Stitching scenes together")
    final_path = os.path.join(job_dir, "final.mp4")
    render_module.concat_videos(clip_paths, final_path, job_dir)

    shutil.rmtree(audio_dir, ignore_errors=True)
    shutil.rmtree(clips_dir, ignore_errors=True)

    report(1.0, "Done")
    return final_path
