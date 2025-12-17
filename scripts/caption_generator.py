from pathlib import Path
from scripts.logger import setup_logger

logger = setup_logger()

def generate_caption(
    text: str,
    hashtags: str,
    output_path: str
) -> bool:
    """
    Generate Instagram caption from  text, and hashtags
    Save as .txt file next to the video
    
    Args:
        text: Body text
        hashtags: Hashtag string (can be comma or space separated)
        output_path: Path for caption .txt file
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Build caption
        caption_parts = []
        
        # Add title with emoji
        
        # Add text
        caption_parts.append(f"{text}\n")
        
        # Process hashtags
        if hashtags and hashtags.strip():
            # Clean and format hashtags
            hashtag_list = []
            
            # Split by common delimiters
            raw_tags = hashtags.replace(',', ' ').split()
            
            for tag in raw_tags:
                tag = tag.strip()
                # Ensure hashtag starts with #
                if tag and not tag.startswith('#'):
                    tag = f"#{tag}"
                if tag and len(tag) > 1:
                    hashtag_list.append(tag)
            
            # Add hashtags section
            if hashtag_list:
                caption_parts.append("\n")
                caption_parts.append(" ".join(hashtag_list[:10]))  # Limit to 10 hashtags
        
        # Combine all parts
        final_caption = "\n".join(caption_parts)
        
        # Create output directory
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_caption)
        
        logger.info(f"✅ Generated caption: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error generating caption: {str(e)}")
        return False

def read_caption(caption_path: str) -> str:
    """
    Read caption from file
    """
    try:
        with open(caption_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"❌ Error reading caption: {str(e)}")
        return ""

def validate_caption_length(caption: str, max_length: int = 2200) -> tuple:
    """
    Validate caption length (Instagram limit is 2200 chars)
    
    Returns:
        (is_valid, current_length)
    """
    length = len(caption)
    is_valid = length <= max_length
    
    if not is_valid:
        logger.warning(f"⚠️  Caption exceeds Instagram limit: {length}/{max_length} chars")
    
    return is_valid, length