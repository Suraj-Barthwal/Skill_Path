import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt 

def get_level_rank(level):
    """
    Get numeric rank for a skill level.
    
    Args:
        level (str): Skill level name
        
    Returns:
        int: Numeric rank
    """
    levels = {
        "None": 0,
        "Basic": 1,
        "Intermediate": 2,
        "Advanced": 3
    }
    return levels.get(level, 0)


def compare_levels(achieved_level, required_level):
    """
    Compare achieved level with required level.
    
    Args:
        achieved_level (str): User's achieved level
        required_level (str): Job's required level
        
    Returns:
        str: Comparison result ('met', 'below', 'exceeded')
    """
    achieved_rank = get_level_rank(achieved_level)
    required_rank = get_level_rank(required_level)
    
    if achieved_rank >= required_rank:
        if achieved_rank > required_rank:
            return 'exceeded'
        return 'met'
    else:
        return 'below'


def analyze_gap(achieved_levels, target_job, job_skills_db, learning_resources_db):
    """
    Analyze the gap between achieved and required skill levels.
    Display results in Streamlit.
    
    Args:
        achieved_levels (dict): User's achieved levels (skill -> level)
        target_job (str): Target job role
        job_skills_db (dict): Job skills database
    """
    # Get job requirements
    job_data = job_skills_db.get(target_job, {})
    required_skills = job_data.get('required_skills', [])
    
    # Categorize skills
    skills_met = []
    skills_exceeded = []
    skills_below = []
    skills_missing = []
    
    # --- MODIFICATION: New variables for proportional scoring ---
    total_required_rank = 0
    total_achieved_rank = 0
    # --- End Modification ---

    for skill_info in required_skills:
        skill_name = skill_info['skill']
        required_level = skill_info['level']
        achieved_level = achieved_levels.get(skill_name, "None")
        
        comparison = compare_levels(achieved_level, required_level)
        
        skill_data = {
            'skill': skill_name,
            'required': required_level,
            'achieved': achieved_level
        }

        # --- MODIFICATION: Calculate proportional ranks ---
        required_rank = get_level_rank(required_level)
        achieved_rank = get_level_rank(achieved_level)

        total_required_rank += required_rank
        # Cap achieved rank at the required rank so you can't get >100%
        # This gives partial credit (e.g., Basic=1 vs Required=2 gives 1/2)
        total_achieved_rank += min(achieved_rank, required_rank)
        # --- End Modification ---

        
        if achieved_level == "None":
            skills_missing.append(skill_data)
        elif comparison == 'exceeded':
            skills_exceeded.append(skill_data)
        elif comparison == 'met':
            skills_met.append(skill_data)
        else:  # below
            skills_below.append(skill_data)
    
    # Display results
    st.success(f"###  Analysis Complete for: **{target_job}**")
    st.markdown("---")
    
    # Create columns for summary
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(" Skills Met", len(skills_met))
    with col2:
        st.metric(" Need Improvement", len(skills_below))
    with col3:
        st.metric(" Missing Skills", len(skills_missing))
    
    st.markdown("---")
    st.subheader(" Skill Level Comparison")

# Prepare data for the bar chart
    chart_data = []
    for skill_info in required_skills:
        skill_name = skill_info['skill']
        required_level_str = skill_info['level']
        achieved_level_str = achieved_levels.get(skill_name, "None")
        
        chart_data.append({
            "Skill": skill_name,
            "Your Level": get_level_rank(achieved_level_str),
            "Required Level": get_level_rank(required_level_str)
        })

    if chart_data:
        df = pd.DataFrame(chart_data)
        df = df.set_index("Skill") 
        
        # 1. Create a Matplotlib figure and axis
        fig, ax = plt.subplots(figsize=(10, 6))

        # 2. Use Pandas' plot function to create the grouped bar chart
        df.plot(kind='bar', ax=ax, width=0.8)
        
        # 3. Customize the plot
        ax.set_title(f'Skill Journey for {target_job}', fontsize=16)
        ax.set_ylabel('Skill Level', fontsize=12)
        ax.set_xlabel('')
        
        # Set custom y-axis ticks to match your levels
        ax.set_yticks([0, 1, 2, 3])
        ax.set_yticklabels(['None', 'Basic', 'Intermediate', 'Advanced'])
        
        # Rotate x-axis labels for better readability
        plt.xticks(rotation=45, ha='right')
        
        # Adjust layout to prevent labels from being cut off
        plt.tight_layout() 
        
        # 4. Display the Matplotlib figure in Streamlit
        st.pyplot(fig)
        
        # ▲▲▲ END OF MATPLOTLIB BLOCK ▲▲▲

    else:
        st.info("No required skills to display in chart.")

    st.markdown("---")
    
    # Skills that meet requirements
    if skills_met:
        st.subheader(" Skills You Have at Required Level")
        for skill_data in skills_met:
            st.info(
                f"**{skill_data['skill']}**: You meet the required level of **{skill_data['required']}**."
            )
    
    # Skills that need improvement
    if skills_below:
        st.subheader(" Skills That Need Improvement")
        st.warning("These skills are in your resume, but you need to reach a higher level:")
        for skill_data in skills_below:
            st.warning(
                f"**{skill_data['skill']}**: Your level is **{skill_data['achieved']}**, "
                f"but this job requires **{skill_data['required']}**. "
                f"Consider studying to reach the required level."
            )
    
    # Skills that are missing
    if skills_missing:
        st.subheader(" Skills You Are Missing")
        st.error("These required skills were not found in your resume:")
        for skill_data in skills_missing:
            st.error(
                f"**{skill_data['skill']}** (Required level: **{skill_data['required']}**): "
                f"Not found in your resume. Consider adding this skill to your profile."
            )
    
    # Overall readiness score
    st.markdown("---")
    st.subheader(" Overall Readiness Score")
    
    # --- MODIFICATION: Use new proportional percentage ---
    readiness_percentage = (total_achieved_rank / total_required_rank * 100) if total_required_rank > 0 else 0
    # --- End Modification ---
    
    # Create columns for the chart and the message
    col_chart, col_message = st.columns([1, 2]) # Chart takes 1/3, message takes 2/3
    
    # --- Generate Ring Chart ---
    
    # Determine color based on readiness
    if readiness_percentage >= 80:
        slice_color = '#28a745'  # Success Green
    elif readiness_percentage >= 50:
        slice_color = '#17a2b8'  # Info Blue
    else:
        # This warning yellow/olive matches the user's screenshot
        slice_color = '#ffc107' 

    gap_color = '#383942'  # Dark grey for the gap (for dark theme)

    # Create figure and axis
    fig_ring, ax_ring = plt.subplots(figsize=(2, 2))
    
    # Set background to transparent
    fig_ring.patch.set_alpha(0.0)
    ax_ring.patch.set_alpha(0.0)

    # Draw the pie chart
    wedges, texts = ax_ring.pie(
        [readiness_percentage, 100 - readiness_percentage],
        colors=[slice_color, gap_color],
        startangle=90,
        counterclock=False,
        wedgeprops={'width': 0.3} # This width makes it a ring
    )

    # Add text in the center
    ax_ring.text(
        0, 0, 
        f"{readiness_percentage:.1f}%", 
        ha='center', 
        va='center', 
        fontsize=12,
        fontweight='bold',
        color='white' # Color for text
    )

    ax_ring.axis('equal')  # Equal aspect ratio ensures a circular pie
    
    # Display the Matplotlib figure in the first column
    with col_chart:
        st.pyplot(fig_ring)
    
    # --- End of Ring Chart ---
    
    # Display the message in the second column
    with col_message:
        if readiness_percentage >= 80:
            st.success(f"**You're {readiness_percentage:.1f}% ready!** You are well-prepared for this role!")
        elif readiness_percentage >= 50:
            st.info(f"**You're {readiness_percentage:.1f}% ready.** You have a good foundation. Focus on improving the gaps.")
        else:
            st.warning(f"**You're {readiness_percentage:.1f}% ready.** You have significant gaps to address. Consider focused learning.")
    
    # Recommendations
    st.markdown("---")
    st.subheader(" Recommendations & Learning Path")

    # Helper function to get resources
    def get_resources_for_skill(skill_name, target_level_str):
        resources = learning_resources_db.get(skill_name, [])
        if not resources:
            return

        target_rank = get_level_rank(target_level_str)

        st.markdown(f"**Learn {skill_name} (Target: {target_level_str})**")

        # Filter resources that are at or above the target level
        relevant_resources = [
            res for res in resources 
            if get_level_rank(res.get("level", "Basic")) >= target_rank
        ]

        # If no specific-level resources, show basic ones
        if not relevant_resources:
            relevant_resources = [
                res for res in resources
                if res.get("level", "Basic") == "Basic"
            ]

        if not relevant_resources:
            st.markdown(f"  - No specific resources found for this level.")
            return

        for res in relevant_resources:
            st.markdown(f"  - [{res['title']} ({res['level']})]({res['url']})")

    # --- End of helper function ---

    if skills_below or skills_missing:
        st.warning("**Priority Action Items:** Here are resources to help you fill the gaps.")

        # 1. Missing skills
        if skills_missing:
            st.markdown("#### 1. Learn These Missing Skills:")
            with st.expander("Click to see resources for missing skills"):
                for skill_data in skills_missing:
                    get_resources_for_skill(
                        skill_data['skill'], 
                        skill_data['required']
                    )
                    st.markdown("---")

        # 2. Skills to improve
        if skills_below:
            st.markdown("#### 2. Improve These Existing Skills:")
            with st.expander("Click to see resources for skills to improve"):
                for skill_data in skills_below:
                    get_resources_for_skill(
                        skill_data['skill'], 
                        skill_data['required']
                    )
                    st.markdown("---")

    else:
        st.success(" You meet all requirements! Consider applying for this position.")

def generate_skill_report(achieved_levels, target_job, job_skills_db):
    """
    Generate a text-based skill report.
    
    Args:
        achieved_levels (dict): User's achieved levels
        target_job (str): Target job role
        job_skills_db (dict): Job skills database
        
    Returns:
        str: Formatted report text
    """
    job_data = job_skills_db.get(target_job, {})
    required_skills = job_data.get('required_skills', [])
    
    report_lines = [
        f"SKILL GAP ANALYSIS REPORT",
        f"Target Position: {target_job}",
        f"=" * 50,
        ""
    ]
    
    for skill_info in required_skills:
        skill_name = skill_info['skill']
        required_level = skill_info['level']
        achieved_level = achieved_levels.get(skill_name, "None")
        
        comparison = compare_levels(achieved_level, required_level)
        
        if comparison == 'met' or comparison == 'exceeded':
            status = "✓ MET"
        else:
            status = "✗ GAP"
        
        report_lines.append(
            f"{status} | {skill_name}: Achieved={achieved_level}, Required={required_level}"
        )
    
    return "\n".join(report_lines)