import pandas as pd
from pathlib import Path
from typing import List, Dict
from scripts.logger import setup_logger

logger = setup_logger()

def load_content(excel_path: str = "data/content.xlsx") -> List[Dict]:
    """
    Load content from Excel file and validate required columns
    
    Returns:
        List of content dictionaries
    """
    try:
        # Check if file exists
        if not Path(excel_path).exists():
            logger.error(f"❌ Excel file not found: {excel_path}")
            return []
        
        # Load Excel
        df = pd.read_excel(excel_path)
        logger.info(f"📊 Loaded {len(df)} rows from Excel")
        
        # Validate required columns
        required_cols = [ 'text', 'vibe', 'hashtags']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            logger.error(f"❌ Missing columns: {', '.join(missing_cols)}")
            return []
        
        # Clean and prepare data
        content_list = []
        for idx, row in df.iterrows():
            # Skip empty rows
            if  pd.isna(row['text']):
                logger.warning(f"⚠️  Skipping row {idx + 1}: Missing  text")
                continue
            
            content = {
                'id': idx,
                'text': str(row['text']).strip(),
                'vibe': str(row['vibe']).strip().lower() if not pd.isna(row['vibe']) else 'neutral',
                'hashtags': str(row['hashtags']).strip() if not pd.isna(row['hashtags']) else ''
            }
            
            # Validate vibe
            valid_vibes = ['calm', 'energy', 'dark', 'neutral']
            if content['vibe'] not in valid_vibes:
                logger.warning(f"⚠️  Invalid vibe '{content['vibe']}' for row {idx + 1}, defaulting to 'neutral'")
                content['vibe'] = 'neutral'
            
            content_list.append(content)
        
        logger.info(f"✅ Validated {len(content_list)} content items")
        return content_list
        
    except Exception as e:
        logger.error(f"❌ Error loading content: {str(e)}")
        return []

def load_generated_log(csv_path: str = "data/generated.csv") -> set:
    """
    Load list of already generated content IDs
    
    Returns:
        Set of generated IDs
    """
    try:
        if not Path(csv_path).exists():
            # Create empty CSV
            pd.DataFrame(columns=['id',  'timestamp', 'output_file']).to_csv(csv_path, index=False)
            logger.info(f"📝 Created new generated log: {csv_path}")
            return set()
        
        df = pd.read_csv(csv_path)
        generated_ids = set(df['id'].tolist())
        logger.info(f"📋 Found {len(generated_ids)} already generated items")
        return generated_ids
        
    except Exception as e:
        logger.error(f"❌ Error loading generated log: {str(e)}")
        return set()

def mark_as_generated(content_id: int, output_file: str, csv_path: str = "data/generated.csv"):
    """
    Mark content as generated in the log
    """
    try:
        df = pd.read_csv(csv_path)
        new_row = pd.DataFrame([{
            'id': content_id,
            'timestamp': pd.Timestamp.now(),
            'output_file': output_file
        }])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv(csv_path, index=False)
        logger.debug(f"✓ Marked ID {content_id} as generated")
        
    except Exception as e:
        logger.error(f"❌ Error marking as generated: {str(e)}")