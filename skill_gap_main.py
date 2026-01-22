import streamlit as st
import json
from database_manager import load_job_skills, load_questions, load_learning_resources
from skill_extractor import extract_skills_from_text
from quiz_module import build_dynamic_quiz, score_quiz
from gap_analyzer import analyze_gap

# Page configuration
st.set_page_config(page_title="Skill Gap Analyzer", layout="wide")

# Initialize session state
if 'stage' not in st.session_state:
    st.session_state.stage = 'input'
if 'extracted_skills' not in st.session_state:
    st.session_state.extracted_skills = []
if 'quiz_questions' not in st.session_state:
    st.session_state.quiz_questions = []
if 'user_answers' not in st.session_state:
    st.session_state.user_answers = {}
if 'achieved_levels' not in st.session_state:
    st.session_state.achieved_levels = {}

# Title
st.title("🎯 Skill Gap Analyzer")
st.markdown("---")

# Load databases
try:
    job_skills_db = load_job_skills()
    questions_db = load_questions()
    learning_resources_db = load_learning_resources()
except Exception as e:
    st.error(f"Error loading databases: {e}")
    st.stop()

# Stage 1: Input & Extraction
if st.session_state.stage == 'input':
    st.header("Step 1: Provide Your Resume and Select Target Job")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Resume Input")
        input_method = st.radio("Choose input method:", ["Text Area", "Upload .txt File"])
        
        resume_text = ""
        if input_method == "Text Area":
            resume_text = st.text_area("Paste your resume here:", height=300)
        else:
            uploaded_file = st.file_uploader("Upload your resume (.txt only)", type=['txt'])
            if uploaded_file is not None:
                resume_text = uploaded_file.read().decode('utf-8')
                st.text_area("Resume content:", resume_text, height=200)
    
    with col2:
        st.subheader("Target Job")
        job_roles = list(job_skills_db.keys())
        target_job = st.selectbox("Select your target job role:", job_roles)
        
        if target_job:
            st.info(f"**Required Skills for {target_job}:**")
            for skill_info in job_skills_db[target_job]['required_skills']:
                st.write(f"• {skill_info['skill']} ({skill_info['level']})")
    
    if st.button("Extract Skills & Generate Quiz", type="primary"):
        if not resume_text.strip():
            st.error("Please provide your resume text!")
        elif not target_job:
            st.error("Please select a target job!")
        else:
            with st.spinner("Extracting skills from your resume..."):
                # Extract skills
                st.session_state.extracted_skills = extract_skills_from_text(
                    resume_text, 
                    job_skills_db
                )
                
                # Build quiz
                st.session_state.quiz_questions = build_dynamic_quiz(
                    st.session_state.extracted_skills,
                    target_job,
                    job_skills_db,
                    questions_db
                )
                
                st.session_state.target_job = target_job
                st.session_state.stage = 'quiz'
                st.rerun()

# Stage 2: Quiz
elif st.session_state.stage == 'quiz':
    st.header("Step 2: Complete the Skills Assessment Quiz")
    
    if not st.session_state.quiz_questions:
        st.warning("No quiz questions available. You may not have the required skills in your resume.")
        if st.button("← Back to Input"):
            st.session_state.stage = 'input'
            st.rerun()
    else:
        st.info(f"**Extracted Skills:** {', '.join(st.session_state.extracted_skills)}")
        st.markdown(f"**Number of Questions:** {len(st.session_state.quiz_questions)}")
        st.markdown("---")
        
        # Display quiz questions
        for idx, q_data in enumerate(st.session_state.quiz_questions):
            st.subheader(f"Question {idx + 1}: {q_data['skill']} ({q_data['level']})")
            st.write(q_data['question'])
            
            answer = st.radio(
                f"Select your answer for Q{idx + 1}:",
                q_data['options'],
                key=f"q_{idx}",
                index=None
            )
            st.session_state.user_answers[idx] = answer
            st.markdown("---")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("← Back to Input"):
                st.session_state.stage = 'input'
                st.session_state.user_answers = {}
                st.rerun()
        
        with col2:
            if st.button("Submit Quiz & View Results →", type="primary"):
                # Check if all questions are answered
                unanswered = [i for i in range(len(st.session_state.quiz_questions)) 
                             if st.session_state.user_answers.get(i) is None]
                
                if unanswered:
                    st.error(f"Please answer all questions! Unanswered: {len(unanswered)}")
                else:
                    with st.spinner("Scoring your quiz..."):
                        st.session_state.achieved_levels = score_quiz(
                            st.session_state.quiz_questions,
                            st.session_state.user_answers
                        )
                        st.session_state.stage = 'results'
                        st.rerun()

# Stage 3: Results & Gap Analysis
elif st.session_state.stage == 'results':
    st.header("Step 3: Skill Gap Analysis Results")
    
    # Display gap analysis
    analyze_gap(
        st.session_state.achieved_levels,
        st.session_state.target_job,
        job_skills_db,
        learning_resources_db  # <-- This is the corrected line
    )
    
    st.markdown("---")
    if st.button("Start New Analysis", type="primary"):
        # Reset session state
        st.session_state.stage = 'input'
        st.session_state.extracted_skills = []
        st.session_state.quiz_questions = []
        st.session_state.user_answers = {}
        st.session_state.achieved_levels = {}
        st.rerun()