import random
from pathlib import Path
from scripts.logger import setup_logger

logger = setup_logger()

def select_audio(vibe: str, sounds_dir: str = "sounds") -> str:
    """Select a random MP3 file from the sounds directory based on vibe"""
    try:
        vibe = vibe.lower().strip()
        valid_vibes = ['calm', 'energy', 'dark', 'neutral']
        
        if vibe not in valid_vibes:
            logger.warning(f"⚠️  Invalid vibe '{vibe}', defaulting to 'neutral'")
            vibe = 'neutral'
        
        vibe_path = Path(sounds_dir) / vibe
        
        if not vibe_path.exists():
            logger.warning(f"⚠️  Vibe folder not found: {vibe_path}, trying 'neutral'")
            vibe_path = Path(sounds_dir) / 'neutral'
        
        audio_files = list(vibe_path.glob('*.mp3'))
        
        if not audio_files:
            logger.warning(f"⚠️  No MP3 files found in {vibe_path}")
            
            if vibe != 'neutral':
                neutral_path = Path(sounds_dir) / 'neutral'
                audio_files = list(neutral_path.glob('*.mp3'))
                
                if audio_files:
                    logger.info(f"📁 Using neutral fallback audio")
                else:
                    logger.error(f"❌ No audio files found in any folder")
                    return ""
            else:
                return ""
        
        selected = random.choice(audio_files)
        logger.info(f"🎵 Selected audio: {selected.name} (vibe: {vibe})")
        
        return str(selected)
        
    except Exception as e:
        logger.error(f"❌ Error selecting audio: {str(e)}")
        return ""