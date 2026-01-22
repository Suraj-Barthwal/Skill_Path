import json
import os

def load_job_skills(filepath='job_skills.json'):
    """
    Load the job skills database from JSON file.
    
    Args:
        filepath (str): Path to the job_skills.json file
        
    Returns:
        dict: Job skills database
    """
    try:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Job skills database not found at {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            job_skills = json.load(f)
        
        return job_skills
    except json.JSONDecodeError as e:
        raise Exception(f"Error parsing job_skills.json: {e}")
    except Exception as e:
        raise Exception(f"Error loading job skills: {e}")


def load_questions(filepath='questions.json'):
    """
    Load the quiz questions database from JSON file.
    
    Args:
        filepath (str): Path to the questions.json file
        
    Returns:
        dict: Questions database organized by skill
    """
    try:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Questions database not found at {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            questions = json.load(f)
        
        return questions
    except json.JSONDecodeError as e:
        raise Exception(f"Error parsing questions.json: {e}")
    except Exception as e:
        raise Exception(f"Error loading questions: {e}")


def load_learning_resources(filepath='learning_resources.json'):
    """
    Load the learning resources database from JSON file.
    
    Args:
        filepath (str): Path to the learning_resources.json file
        
    Returns:
        dict: Learning resources organized by skill
    """
    try:
        if not os.path.exists(filepath):
            # Return empty dict if file is not found, as it's optional
            return {}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            resources = json.load(f)
        
        return resources
    except json.JSONDecodeError as e:
        raise Exception(f"Error parsing learning_resources.json: {e}")
    except Exception as e:
        raise Exception(f"Error loading learning resources: {e}")


def get_all_skills_from_jobs(job_skills_db):
    """
    Extract all unique skills from the job skills database.
    
    Args:
        job_skills_db (dict): Job skills database
        
    Returns:
        set: Set of all unique skill names
    """
    all_skills = set()
    
    for job_data in job_skills_db.values():
        # Add required skills
        if 'required_skills' in job_data:
            for skill_info in job_data['required_skills']:
                all_skills.add(skill_info['skill'])
        
        # Add preferred skills
        if 'preferred_skills' in job_data:
            for skill_info in job_data['preferred_skills']:
                all_skills.add(skill_info['skill'])
    
    return all_skills