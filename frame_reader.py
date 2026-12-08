# subprocess is used to call ffmpeg to read frames from a video file
import subprocess
# numpy is used to convert the byte data from ffmpeg into a numpy array for easier manipulation
import numpy as np
import camera_status


VIDEO_URL = "https://www.youtube.com/watch?v=" + camera_status.video_id

# ffmpeg command to read frames from the video URL
WIDTH = 1280
HEIGHT = 720 
FPS = 30  # Frames per second to read from the video
DURATION = 10  # Duration in seconds to read frames


def read_frames():
    # Use subprocess to call ffmpeg and read frames from the video URL
    stream_url = subprocess.check_output(
        ["yt-dlp","--no-playlist", "-f", "bestvideo/best", "-g", VIDEO_URL],
        text=True,
        timeout=10,
    ).strip()

    # Check if the stream URL is valid and contains only one line
    if len(stream_url.splitlines()) != 1:
        raise RuntimeError("Failed to get a single stream URL from yt-dlp output.")

    frame_count = FPS * DURATION
    frame_size = WIDTH * HEIGHT * 3 # 3 bytes per pixel for RGB

    # ffmpeg command to read frames from the stream URL
    filters = f"fps={FPS},scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2"

    command = [
        "ffmpeg", # ffmpeg command to read frames from the stream URL
        "-nostdin", # do not read from stdin
        "-loglevel", "error", # only show errors
        "-rw_timeout", "10000000", # set a timeout for reading frames
        "-i", stream_url, # input stream URL
        "-map", "0:v:0", # map the first video stream
        "-vf", filters, # apply the filters defined above
        "-frames:v", str(frame_count), # set the framerate to the number of frames to read
        "-pix_fmt", "bgr24", # set the pixel format to BGR24 for OpenCV compatibility
        "-f", "rawvideo", # set the output format to raw video
        "pipe:1" # output to stdout
    ]   

    # Use subprocess to call ffmpeg and read frames from the video URL
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        try: 
            for number in range(1, frame_count + 1):
                raw = process.stdout.read(frame_size)
                if len(raw) != frame_size:
                    raise RuntimeError(
                        f"Failed to read frame {number}/{frame_count}"
                    )

                # Convert the byte data from ffmpeg into a numpy array for easier manipulation
                frame = np.frombuffer(raw, dtype=np.uint8)
                # Reshape the numpy array into a 3D array with shape (HEIGHT, WIDTH, 3) for RGB format
                frame = frame.reshape(HEIGHT, WIDTH, 3).copy()

            
            yield number, frame

            # Wait for the ffmpeg process to finish and check for errors
            if process.wait(timeout=10) != 0:
                raise RuntimeError(f"ffmpeg exited with non-zero status {process.returncode}.")
        finally:
            # Ensure the ffmpeg process is terminated if it is still running
            if process.poll() is None:
                process.kill()

# Test the read_frames function by printing the shape and dtype of each frame read from the video URL
if __name__ == "__main__":
    for number, frame in read_frames():
        print(f"{number}. frame {frame.shape}, dtype {frame.dtype}")

