import subprocess

import numpy as np

FPS = 30


def tiny_gray_frames(video):
    """Every frame as a 24x32 grayscale thumbnail: enough to see cuts, cheap enough for a whole batch."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={FPS},scale=24:32,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 32, 24).astype(np.int16)


def flash_frames(video):
    """Shots of 1 to 4 frames in an edited video: a frame from another take leaking through a cut.
    A flash is two hard cuts close together where the frames before and after
    look more like each other than like the flash itself. Returns [(start, end)] in frames."""
    fr = tiny_gray_frames(video)
    if len(fr) < 4:
        return []
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    threshold = max(18.0, 6 * float(np.median(d)))
    cuts = [i + 1 for i in range(len(d)) if d[i] > threshold]
    return [(a, b) for a, b in zip(cuts, cuts[1:])
            if b - a <= 4 and np.abs(fr[a - 1] - fr[b]).mean() < min(d[a - 1], d[b - 1])]


def hard_cuts_in_source(video):
    """Frames where the raw footage itself jumps between takes (creators often stitch takes on the phone).
    Segment edges near these cuts get snapped to them, so no frame of the other take leaks in."""
    fr = tiny_gray_frames(video)
    if len(fr) < 3:
        return []
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    threshold = max(30.0, 8 * float(np.median(d)))
    return [i + 1 for i in range(len(d))
            if d[i] > threshold and d[i] > 3 * max(d[max(0, i - 3):i].max(initial=0), d[i + 1:i + 4].max(initial=0))]
