import yaml
from pathlib import Path
from datetime import datetime
import sys
import os

# Add parent directory to path so we can import scripts
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from scripts.logger import setup_logger
from scripts.load_content import load_content, load_generated_log, mark_as_generated
from scripts.render_template import render_text_image
from scripts.video_generator import create_video_from_image
from scripts.audio_selector import select_audio
from scripts.merge_audio import merge_video_audio
from scripts.caption_generator import generate_caption

logger = setup_logger()

def load_config(config_path: str = "config/settings.yaml") -> dict:
    """Load configuration from YAML file"""
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"✅ Loaded configuration from {config_path}")
        return config
    except Exception as e:
        logger.error(f"❌ Error loading config: {str(e)}")
        sys.exit(1)

def sanitize_filename(text: str, max_length: int = 50) -> str:
    """Create safe filename from text"""
    # Remove special characters
    safe = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' for c in text)
    # Replace spaces with hyphens
    safe = safe.replace(' ', '-').lower()
    # Limit length
    return safe[:max_length]

def process_content_item(content: dict, config: dict, generated_ids: set) -> bool:
    """
    Process a single content item through the full pipeline
    
    Returns:
        True if successful, False otherwise
    """
    content_id = content['id']
    text = content['text']
    vibe = content['vibe']
    hashtags = content['hashtags']
    
    # Skip if already generated
    if content_id in generated_ids:
        logger.info(f"⏭️  Skipping ID {content_id}: Already generated")
        return False
    
    logger.info(f"\n{'='*60}")
    logger.info(f"🎯 Processing: {text[:50]}...")  # Show first 50 chars of text
    logger.info(f"{'='*60}")
    
    try:
        # Generate filename base
        timestamp = datetime.now().strftime("%Y%m%d")
        safe_text = sanitize_filename(text)
        filename_base = f"{timestamp}_{content_id}_{safe_text}"
        
        # Step 1: Render template to image
        logger.info("📸 Step 1/5: Rendering template...")
        image_path = f"{config['paths']['rendered_images']}/{filename_base}.png"
        
        # Get username from config
        username = config.get('branding', {}).get('username', '@Hirely')
        
        success = render_text_image(
            text=text,  # Only text, no title
            output_path=image_path,
            username=username,
            width=config['video']['width'],
            height=config['video']['height'],
            font_path=config.get('branding', {}).get('font_path', None),
            base_font_size=config.get('branding', {}).get('base_font_size', 42),
            highlight_font_size=config.get('branding', {}).get('highlight_font_size', 64),


            username_font_size=config.get('branding', {}).get('username_font_size', 36)
        )
        
        if not success:
            logger.error(f"❌ Failed at Step 1: Template rendering")
            return False
        
        # Step 2: Create video from image
        logger.info("🎬 Step 2/5: Creating video...")
        video_no_audio_path = f"{config['paths']['rendered_videos']}/{filename_base}_no_audio.mp4"
        
        success = create_video_from_image(
            image_path=image_path,
            output_path=video_no_audio_path,
            duration=config['video']['duration'],
            fps=config['video']['fps'],
            fade_in=config['video'].get('fade_in', 1.0),
            fade_out=config['video'].get('fade_out', 0.5)
        )
        
        if not success:
            logger.error(f"❌ Failed at Step 2: Video creation")
            return False
        
        # Step 3: Select audio
        logger.info("🎵 Step 3/5: Selecting audio...")
        audio_path = select_audio(vibe=vibe, sounds_dir=config['paths']['sounds'])
        
        if not audio_path:
            logger.warning(f"⚠️  No audio found, continuing without audio")
            # Copy video without audio to final destination
            final_video_path = f"{config['paths']['ready_to_post']}/{filename_base}.mp4"
            import shutil
            shutil.copy(video_no_audio_path, final_video_path)
        else:
            # Step 4: Merge video with audio
            logger.info("🔊 Step 4/5: Merging audio...")
            final_video_path = f"{config['paths']['ready_to_post']}/{filename_base}.mp4"
            
            success = merge_video_audio(
                video_path=video_no_audio_path,
                audio_path=audio_path,
                output_path=final_video_path,
                volume=config['audio']['volume'],
                fade_in=config['audio']['fade_in'],
                fade_out=config['audio']['fade_out']
            )
            
            if not success:
                logger.error(f"❌ Failed at Step 4: Audio merging")
                return False
        
        # Step 5: Generate caption
        logger.info("📝 Step 5/5: Generating caption...")
        caption_path = f"{config['paths']['ready_to_post']}/{filename_base}.txt"
        
        success = generate_caption(
            
            text=text,
            hashtags=hashtags,
            output_path=caption_path
        )
        
        if not success:
            logger.error(f"❌ Failed at Step 5: Caption generation")
            return False
        
        # Mark as generated
        mark_as_generated(
            content_id=content_id,
            output_file=filename_base,
            csv_path=config['paths']['generated_csv']
        )
        
        logger.info(f"✅ SUCCESS! Ready to post: {filename_base}")
        logger.info(f"📹 Video: {final_video_path}")
        logger.info(f"📝 Caption: {caption_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error processing content ID {content_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def main():
    """Main pipeline execution"""
    # Change to project root directory
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    logger.info("🎬 AUTOREEL CREATOR - STARTING PIPELINE")
    logger.info("="*60)
    
    # Load configuration
    config = load_config()
    
    # Load content from Excel
    logger.info("📊 Loading content from Excel...")
    content_list = load_content(config['paths']['data'])
    
    if not content_list:
        logger.error("❌ No content found. Please add content to Excel file.")
        return
    
    # Load already generated content
    generated_ids = load_generated_log(config['paths']['generated_csv'])
    
    # Process each content item
    total = len(content_list)
    processed = 0
    successful = 0
    skipped = 0
    
    for idx, content in enumerate(content_list, 1):
        logger.info(f"\n📊 Processing item {idx}/{total}")
        
        if content['id'] in generated_ids:
            skipped += 1
            logger.info(f"⏭️  Skipping: Already generated")
            continue
        
        success = process_content_item(content, config, generated_ids)
        
        processed += 1
        if success:
            successful += 1
    
    # Final summary
    logger.info("\n" + "="*60)
    logger.info("🎉 PIPELINE COMPLETE!")
    logger.info("="*60)
    logger.info(f"📊 Total content items: {total}")
    logger.info(f"✅ Successfully processed: {successful}")
    logger.info(f"⏭️  Skipped (already generated): {skipped}")
    logger.info(f"❌ Failed: {processed - successful}")
    logger.info(f"\n📁 Check your videos in: {config['paths']['ready_to_post']}")
    logger.info("="*60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("\n⚠️  Pipeline interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)