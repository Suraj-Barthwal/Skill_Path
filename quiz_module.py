def get_level_hierarchy():
    """
    Define the hierarchy of skill levels.
    
    Returns:
        dict: Mapping of level names to their numeric rank
    """
    return {
        "Basic": 1,
        "Intermediate": 2,
        "Advanced": 3
    }


def should_include_question(question_level, required_level):
    """
    Determine if a question should be included based on required level.
    Only include questions up to and including the required level.
    
    Args:
        question_level (str): Level of the question
        required_level (str): Required level for the skill
        
    Returns:
        bool: True if question should be included
    """
    levels = get_level_hierarchy()
    
    question_rank = levels.get(question_level, 0)
    required_rank = levels.get(required_level, 0)
    
    # Include question if its level is <= required level
    return question_rank <= required_rank


def build_dynamic_quiz(extracted_skills, target_job, job_skills_db, questions_db):
    """
    Build a dynamic quiz based on extracted skills and job requirements.
    
    Args:
        extracted_skills (list): Skills extracted from resume
        target_job (str): Target job role
        job_skills_db (dict): Job skills database
        questions_db (dict): Questions database
        
    Returns:
        list: List of quiz questions with metadata
    """
    quiz_questions = []
    
    # Get job requirements
    job_data = job_skills_db.get(target_job, {})
    required_skills = job_data.get('required_skills', [])
    
    # Create a mapping of skill name to required level
    skill_requirements = {}
    for skill_info in required_skills:
        skill_requirements[skill_info['skill']] = skill_info['level']
    
    # Find skills to quiz (intersection of extracted and required)
    skills_to_quiz = [
        skill for skill in extracted_skills 
        if skill in skill_requirements
    ]
    
    # Build quiz for each skill
    for skill in skills_to_quiz:
        required_level = skill_requirements[skill]
        
        # Get questions for this skill
        skill_questions = questions_db.get(skill, [])
        
        # Filter questions based on required level
        for question in skill_questions:
            if should_include_question(question['level'], required_level):
                quiz_questions.append({
                    'skill': skill,
                    'level': question['level'],
                    'question': question['question'],
                    'options': question['options'],
                    'answer': question['answer']
                })
    
    return quiz_questions


def score_quiz(quiz_questions, user_answers):
    """
    Score the quiz using graded scoring logic.
    Users must pass lower levels before being credited with higher levels.
    
    Args:
        quiz_questions (list): List of quiz questions
        user_answers (dict): User's answers (index -> answer)
        
    Returns:
        dict: Achieved levels for each skill (skill_name -> level)
    """
    levels = get_level_hierarchy()
    
    # Organize questions and answers by skill and level
    skill_performance = {}
    
    for idx, q_data in enumerate(quiz_questions):
        skill = q_data['skill']
        level = q_data['level']
        correct_answer = q_data['answer']
        user_answer = user_answers.get(idx)
        
        # Initialize skill if not present
        if skill not in skill_performance:
            skill_performance[skill] = {
                "Basic": {"correct": 0, "total": 0},
                "Intermediate": {"correct": 0, "total": 0},
                "Advanced": {"correct": 0, "total": 0}
            }
        
        # Record performance
        skill_performance[skill][level]["total"] += 1
        if user_answer == correct_answer:
            skill_performance[skill][level]["correct"] += 1
    
    # Calculate achieved levels using graded logic
    achieved_levels = {}
    
    for skill, performance in skill_performance.items():
        achieved_level = "None"
        
        # Check each level in order (Basic -> Intermediate -> Advanced)
        for level_name in ["Basic", "Intermediate", "Advanced"]:
            level_data = performance[level_name]
            
            if level_data["total"] > 0:
                # Calculate pass rate (70% threshold)
                pass_rate = level_data["correct"] / level_data["total"]
                
                if pass_rate >= 0.7:
                    # User passed this level
                    achieved_level = level_name
                else:
                    # User failed this level, stop checking higher levels
                    break
            else:
                # No questions at this level, stop checking
                break
        
        achieved_levels[skill] = achieved_level
    
    return achieved_levels


def get_pass_threshold():
    """
    Get the pass threshold percentage for quiz scoring.
    
    Returns:
        float: Pass threshold (0.7 = 70%)
    """
    return 0.7
