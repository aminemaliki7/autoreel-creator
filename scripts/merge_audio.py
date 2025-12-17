from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
from pathlib import Path
from scripts.logger import setup_logger

logger = setup_logger()

def merge_video_audio(
    video_path: str,
    audio_path: str,
    output_path: str,
    volume: float = 0.8,
    fade_in: float = 0.5,
    fade_out: float = 0.5
) -> bool:
    """
    Merge video with audio, trim audio to video length, and normalize volume
    
    Args:
        video_path: Path to input video (no audio)
        audio_path: Path to audio file (MP3)
        output_path: Path for final output video
        volume: Audio volume (0.0 to 1.0)
        fade_in: Fade in duration in seconds
        fade_out: Fade out duration in seconds
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Load video and audio
        video = VideoFileClip(video_path)
        audio = AudioFileClip(audio_path)
        
        # Get video duration
        video_duration = video.duration
        
        # Trim or loop audio to match video duration
        if audio.duration > video_duration:
            # Trim audio
            audio = audio.subclip(0, video_duration)
        elif audio.duration < video_duration:
            # Loop audio to fill video duration
            loops_needed = int(video_duration / audio.duration) + 1
            audio = CompositeAudioClip([audio] * loops_needed).subclip(0, video_duration)
        
        # Apply volume
        audio = audio.volumex(volume)
        
        # Apply fade effects
        if fade_in > 0:
            audio = audio.audio_fadein(fade_in)
        if fade_out > 0:
            audio = audio.audio_fadeout(fade_out)
        
        # Set audio to video
        final_video = video.set_audio(audio)
        
        # Create output directory
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Write final video
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            preset='medium',
            logger=None  # Suppress moviepy logs
        )
        
        # Clean up
        video.close()
        audio.close()
        final_video.close()
        
        logger.info(f"✅ Merged video with audio: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error merging audio: {str(e)}")
        return False

def remove_audio_from_video(video_path: str, output_path: str) -> bool:
    """
    Remove audio track from video
    """
    try:
        video = VideoFileClip(video_path)
        video_no_audio = video.without_audio()
        
        video_no_audio.write_videofile(
            output_path,
            codec='libx264',
            logger=None
        )
        
        video.close()
        video_no_audio.close()
        
        logger.info(f"✅ Removed audio from video: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error removing audio: {str(e)}")
        return False