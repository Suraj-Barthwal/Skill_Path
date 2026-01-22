import spacy
from spacy.pipeline import EntityRuler
from database_manager import get_all_skills_from_jobs

# Global variable to cache the NLP model
_nlp = None

def load_spacy_model():
    """
    Load spaCy model (en_core_web_sm). Cache it to avoid reloading.
    
    Returns:
        spacy.Language: Loaded spaCy model
    """
    global _nlp
    
    if _nlp is None:
        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            raise Exception(
                "spaCy model 'en_core_web_sm' not found. "
                "Please install it using: python -m spacy download en_core_web_sm"
            )
    
    return _nlp


def build_entity_ruler(nlp, job_skills_db):
    """
    Build an EntityRuler with patterns for all skills in the database.
    
    Args:
        nlp: spaCy language model
        job_skills_db (dict): Job skills database
        
    Returns:
        spacy.Language: NLP model with EntityRuler added
    """
    # Get all unique skills
    all_skills = get_all_skills_from_jobs(job_skills_db)
    
    # Remove existing entity ruler if present
    if "entity_ruler" in nlp.pipe_names:
        nlp.remove_pipe("entity_ruler")
    
    # Create entity ruler
    ruler = nlp.add_pipe("entity_ruler", before="ner")
    
    # Build patterns for each skill
    patterns = []
    for skill in all_skills:
        # Add pattern for exact match (case-insensitive)
        patterns.append({
            "label": "SKILL",
            "pattern": [{"LOWER": token.lower()} for token in skill.split()]
        })
    
    ruler.add_patterns(patterns)
    
    return nlp


def extract_skills_from_text(resume_text, job_skills_db):
    """
    Extract skills from resume text using spaCy EntityRuler.
    
    Args:
        resume_text (str): Resume text to analyze
        job_skills_db (dict): Job skills database
        
    Returns:
        list: List of extracted skill names (lowercase)
    """
    # Load model and build entity ruler
    nlp = load_spacy_model()
    nlp = build_entity_ruler(nlp, job_skills_db)
    
    # Process the text
    doc = nlp(resume_text)
    
    # Extract unique skills
    extracted_skills = set()
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            # Normalize the skill name to match database format
            skill_text = ent.text.strip()
            
            # Find matching skill in database (case-insensitive)
            all_skills = get_all_skills_from_jobs(job_skills_db)
            for db_skill in all_skills:
                if db_skill.lower() == skill_text.lower():
                    extracted_skills.add(db_skill)
                    break
    
    return list(extracted_skills)


def get_skill_variations(skill_name):
    """
    Generate common variations of a skill name for better matching.
    
    Args:
        skill_name (str): Original skill name
        
    Returns:
        list: List of skill variations
    """
    variations = [skill_name, skill_name.lower()]
    
    # Add variations without spaces
    variations.append(skill_name.replace(" ", ""))
    variations.append(skill_name.replace(" ", "").lower())
    
    return variations
