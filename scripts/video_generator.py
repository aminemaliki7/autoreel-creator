from moviepy.editor import ImageClip
from pathlib import Path
from scripts.logger import setup_logger

logger = setup_logger()

def create_video_from_image(
    image_path: str,
    output_path: str,
    duration: int = 6,
    fps: int = 30,
    fade_in: float = 1.0,
    fade_out: float = 0.5
) -> bool:
    """
    Convert static PNG image to MP4 video with smooth fade-in/out.
    Designed for dark minimal reels (black background + text).
    """
    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Load static image
        clip = ImageClip(image_path).set_duration(duration)

        # Apply fade effects
        if fade_in > 0:
            clip = clip.fadein(fade_in)

        if fade_out > 0:
            clip = clip.fadeout(fade_out)

        # Export video
        clip.write_videofile(
            output_path,
            fps=fps,
            codec="libx264",
            audio=False,
            preset="medium",
            threads=4,
            logger=None
        )

        clip.close()
        logger.info(f"✅ Video created: {output_path}")
        return True

    except Exception as e:
        logger.error(f"❌ Video generation failed: {str(e)}")
        return False
