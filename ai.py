import streamlit as st
import pandas as pd
import numpy as np
import json
import time
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO
import base64


# Add TTS functionality
def text_to_speech_demo(text):
    """Simulate TTS with audio element"""
    # Create a simple TTS simulation
    st.audio(
        "data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUX",
        format='audio/wav')
    st.success(f"🔊 AI Speaking: '{text[:50]}{'...' if len(text) > 50 else ''}'")


def speech_to_text_demo():
    """Simulate speech recognition"""
    sample_responses = [
        "I have experience in customer service and team collaboration. I worked on several projects where I had to coordinate with different departments.",
        "My greatest strength is problem-solving. I enjoy analyzing complex situations and finding creative solutions that benefit everyone involved.",
        "I faced a challenging deadline once where our team had to deliver a project in half the usual time. I organized daily check-ins and redistributed tasks.",
        "In five years, I see myself in a leadership role where I can mentor others and contribute to strategic decision-making in the organization.",
        "You should hire me because I bring a combination of technical skills, strong communication abilities, and a genuine passion for continuous learning."
    ]
    return np.random.choice(sample_responses)


# Set page configuration
st.set_page_config(
    page_title="AI-Based Interviewer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .interview-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
    }
    .score-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin: 0.5rem 0;
    }
    .question-box {
        background-color: #f8f9fa;
        border-left: 5px solid #2E86AB;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
        color: #333;
    }
    .feedback-box {
        background-color: #e8f5e8;
        border: 1px solid #28a745;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        color: #333;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        color: #333;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .audio-controls {
        background-color: #f0f8ff;
        border: 1px solid #4CAF50;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .voice-section {
        background-color: #fafafa;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        border-left: 4px solid #FF6B6B;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'page' not in st.session_state:
    st.session_state['page'] = 'home'
if 'interview_config' not in st.session_state:
    st.session_state['interview_config'] = {}
if 'current_question' not in st.session_state:
    st.session_state['current_question'] = 0
if 'questions' not in st.session_state:
    st.session_state['questions'] = []
if 'answers' not in st.session_state:
    st.session_state['answers'] = []
if 'scores' not in st.session_state:
    st.session_state['scores'] = []
if 'interview_started' not in st.session_state:
    st.session_state['interview_started'] = False

# Question Banks
QUESTION_BANKS = {
    "HR": {
        "Entry-Level": [
            "Tell me about yourself and why you're interested in this role.",
            "What are your greatest strengths and weaknesses?",
            "Describe a challenging situation you faced and how you handled it.",
            "Where do you see yourself in 5 years?",
            "Why should we hire you over other candidates?"
        ],
        "Intermediate": [
            "Describe a time when you had to work with a difficult team member.",
            "How do you handle stress and pressure at work?",
            "Tell me about a project where you showed leadership.",
            "How do you prioritize tasks when everything seems urgent?",
            "Describe a time you had to adapt to significant changes."
        ],
        "Senior": [
            "How would you handle a situation where your team is underperforming?",
            "Describe your management philosophy and leadership style.",
            "How do you foster innovation within your team?",
            "Tell me about a time you had to make a difficult business decision.",
            "How do you handle conflict resolution between team members?"
        ]
    },
    "Technical": {
        "Entry-Level": [
            "Explain the difference between HTTP and HTTPS.",
            "What is the time complexity of binary search?",
            "Describe what happens when you type a URL in a browser.",
            "What are the main principles of Object-Oriented Programming?",
            "Explain the difference between SQL and NoSQL databases."
        ],
        "Intermediate": [
            "How would you optimize a slow-running SQL query?",
            "Explain microservices architecture and its benefits.",
            "What are design patterns and can you name a few?",
            "How do you ensure code quality in your projects?",
            "Describe the CI/CD pipeline and its importance."
        ],
        "Senior": [
            "How would you design a scalable system for millions of users?",
            "Explain distributed systems and CAP theorem.",
            "How do you approach technical debt in legacy systems?",
            "Describe your experience with cloud architecture.",
            "How do you evaluate and adopt new technologies?"
        ]
    },
    "Managerial": {
        "Entry-Level": [
            "How do you motivate team members?",
            "Describe your approach to giving feedback.",
            "How do you handle underperforming employees?",
            "What's your experience with project management?",
            "How do you ensure effective communication in teams?"
        ],
        "Intermediate": [
            "How do you manage competing priorities across projects?",
            "Describe a time you had to implement significant organizational change.",
            "How do you build and maintain stakeholder relationships?",
            "What's your approach to budget management and resource allocation?",
            "How do you measure team performance and success?"
        ],
        "Senior": [
            "How do you develop and execute strategic initiatives?",
            "Describe your experience with organizational transformation.",
            "How do you build high-performing, cross-functional teams?",
            "What's your approach to risk management and mitigation?",
            "How do you drive cultural change within an organization?"
        ]
    }
}


# AI Response Simulator (Mock Gemini LLM)
def generate_ai_response(question, answer, interview_type, level):
    """Simulate AI-based evaluation and follow-up questions"""

    # Mock scoring based on answer length and keywords
    content_score = min(10, len(answer.split()) / 3)  # Basic length-based scoring

    # Mock keyword analysis
    positive_keywords = ['experience', 'challenge', 'solution', 'team', 'leadership', 'project', 'success']
    keyword_count = sum(1 for word in positive_keywords if word.lower() in answer.lower())

    confidence_score = min(10, 5 + keyword_count)
    clarity_score = min(10, 8 - answer.count('um') - answer.count('uh'))

    overall_score = (content_score + confidence_score + clarity_score) / 3

    # Generate feedback
    feedback = []
    if content_score < 5:
        feedback.append("Consider providing more detailed examples and specific instances.")
    if confidence_score < 6:
        feedback.append("Try to include more relevant keywords and demonstrate your expertise.")
    if clarity_score < 7:
        feedback.append("Work on reducing filler words and speaking more clearly.")

    if overall_score >= 8:
        feedback.append("Excellent response! You demonstrated strong knowledge and communication skills.")
    elif overall_score >= 6:
        feedback.append("Good response with room for improvement in specific areas.")
    else:
        feedback.append("Consider practicing more to improve your response quality.")

    return {
        'overall_score': round(overall_score, 1),
        'content_score': round(content_score, 1),
        'confidence_score': round(confidence_score, 1),
        'clarity_score': round(clarity_score, 1),
        'feedback': feedback
    }


def generate_follow_up_question(original_question, answer, interview_type):
    """Generate contextual follow-up questions"""
    follow_ups = {
        "HR": [
            "Can you provide a specific example of that?",
            "How did that experience impact your professional growth?",
            "What would you do differently if faced with a similar situation?",
            "How did your team members react to your approach?",
            "What lessons did you learn from that experience?"
        ],
        "Technical": [
            "Can you walk me through the implementation details?",
            "What are the potential drawbacks of this approach?",
            "How would you scale this solution for larger datasets?",
            "What alternatives did you consider?",
            "How would you optimize this for better performance?"
        ],
        "Managerial": [
            "How did you measure the success of this initiative?",
            "What challenges did you face during implementation?",
            "How did you communicate this change to stakeholders?",
            "What was the impact on team morale?",
            "How would you improve this process in the future?"
        ]
    }

    return np.random.choice(follow_ups.get(interview_type, follow_ups["HR"]))


# Main Application Pages
def home_page():
    st.markdown('<h1 class="main-header">🧠 AI-Based Interviewer</h1>', unsafe_allow_html=True)

    st.markdown("""
    <div class="interview-card">
        <h2>🎯 Welcome to Your AI Interview Coach</h2>
        <p>Practice interviews with our intelligent AI system that adapts to your responses, 
        provides real-time feedback, and helps you improve your interview skills across various domains.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1rem;">
            <h3>🔊 Voice Interactive</h3>
            <p>Practice speaking naturally with voice-to-voice interaction</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem;">
            <h3>🧠 AI-Powered</h3>
            <p>Advanced AI analyzes your responses and provides personalized feedback</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1rem;">
            <h3>📊 Detailed Reports</h3>
            <p>Get comprehensive scorecards and improvement suggestions</p>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🚀 Start Your Interview Practice", key="start_interview"):
        st.session_state['page'] = 'config'
        st.rerun()


def config_page():
    st.markdown('<h1 class="main-header">⚙ Interview Configuration</h1>', unsafe_allow_html=True)

    with st.form("interview_setup_form"):
        st.subheader("Step 1: Choose Interview Type")
        interview_type = st.selectbox(
            "Select Interview Domain:",
            ["HR", "Technical", "Managerial"]
        )

        st.subheader("Step 2: Select Experience Level")
        level = st.selectbox(
            "Choose your experience level:",
            ["Entry-Level", "Intermediate", "Senior"]
        )

        st.subheader("Step 3: Interaction Mode")
        interaction_mode = st.selectbox(
            "Select interaction mode:",
            ["💬 Text-to-Voice (Recommended for demo)", "🔊 Voice-to-Voice (Coming Soon)"]
        )

        st.subheader("Step 4: Additional Information (Optional)")
        col1, col2 = st.columns(2)

        with col1:
            job_role = st.text_input("Target Job Role:", placeholder="e.g., Software Engineer, Product Manager")
            company = st.text_input("Target Company (Optional):", placeholder="e.g., Google, Microsoft")

        with col2:
            experience_years = st.number_input("Years of Experience:", min_value=0, max_value=50, value=2)
            language = st.selectbox("Preferred Language:", ["English", "Hindi", "Telugu"])

        resume_upload = st.file_uploader("Upload Resume (Optional)", type=['pdf', 'docx'])

        submitted = st.form_submit_button("🎯 Start Interview", use_container_width=True)

        if submitted:
            # Store configuration in session state
            st.session_state['interview_config'] = {
                'interview_type': interview_type,
                'level': level,
                'interaction_mode': interaction_mode,
                'job_role': job_role,
                'company': company,
                'experience_years': experience_years,
                'language': language,
                'resume_uploaded': resume_upload is not None
            }

            # Load questions based on configuration
            st.session_state['questions'] = QUESTION_BANKS[interview_type][level].copy()
            st.session_state['current_question'] = 0
            st.session_state['answers'] = []
            st.session_state['scores'] = []
            st.session_state['interview_started'] = True
            st.session_state['page'] = 'interview'
            st.rerun()

    if st.button("← Back to Home"):
        st.session_state['page'] = 'home'
        st.rerun()


def interview_page():
    config = st.session_state['interview_config']
    questions = st.session_state['questions']
    current_q = st.session_state['current_question']

    st.markdown('<h1 class="main-header">🎤 Live Interview Session</h1>', unsafe_allow_html=True)

    # Interview Progress
    progress = (current_q + 1) / len(questions)
    st.progress(progress)
    st.write(f"Question {current_q + 1} of {len(questions)}")

    # Interview Info Bar
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Interview Type", config['interview_type'])
    with col2:
        st.metric("Level", config['level'])
    with col3:
        st.metric("Mode", "Text Input")

    if current_q < len(questions):
        # Current Question
        st.markdown(f"""
        <div class="question-box">
            <h3>🤖 AI Interviewer:</h3>
            <p style="font-size: 1.1em; font-weight: 500;">{questions[current_q]}</p>
        </div>
        """, unsafe_allow_html=True)

        # TTS Simulation
        if st.button("🔊 Play Question Audio"):
            st.info("🎵 Audio playback simulation: The AI would speak this question aloud.")
            st.audio(
                "data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUXrTp66hVFApGn+DyvmAbBjiS1/LNeSsFJHfH8N2QQAoUX",
                format='audio/wav')

        # Voice Input Simulation Section
        st.markdown("""
        <div class="voice-section">
            <h4>🎤 Voice Input (Demo)</h4>
            <p>Click the button below to simulate voice recording:</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🎤 Start Voice Recording", key=f"voice_record_{current_q}"):
                with st.spinner("🎙 Recording... (Demo simulation)"):
                    time.sleep(2)  # Simulate recording time

                # Generate a simulated voice response
                voice_answer = speech_to_text_demo()
                st.session_state[f"voice_answer_{current_q}"] = voice_answer
                st.success("✅ Voice recording completed!")
                st.info(f"🎯 Recognized: '{voice_answer[:100]}{'...' if len(voice_answer) > 100 else ''}'")

        with col2:
            if st.button("⏹ Stop Recording", key=f"stop_record_{current_q}"):
                st.info("Recording stopped (Demo)")

        # Get the default text for the text area
        default_text = st.session_state.get(f"voice_answer_{current_q}", "")

        # Answer Input
        with st.form(f"answer_form_{current_q}"):
            answer = st.text_area(
                "Type your answer or use voice recording above:",
                height=150,
                placeholder="Speak naturally and provide detailed examples...",
                key=f"answer_{current_q}",
                value=default_text
            )

            col1, col2 = st.columns([1, 1])
            with col1:
                submit_answer = st.form_submit_button("📝 Submit Answer", use_container_width=True)
            with col2:
                clear_answer = st.form_submit_button("🗑 Clear Answer", use_container_width=True)

        if clear_answer:
            if f"voice_answer_{current_q}" in st.session_state:
                del st.session_state[f"voice_answer_{current_q}"]
            st.rerun()

        if submit_answer and answer.strip():
            # AI Analysis (Mock)
            with st.spinner("🧠 AI is analyzing your response..."):
                time.sleep(2)  # Simulate processing time

                analysis = generate_ai_response(
                    questions[current_q],
                    answer,
                    config['interview_type'],
                    config['level']
                )

            # Store answer and score
            st.session_state['answers'].append(answer)
            st.session_state['scores'].append(analysis)

            # Display immediate feedback
            st.markdown(f"""
            <div class="feedback-box">
                <h4 style="color: #28a745;">🎯 Immediate Feedback</h4>
                <p style="color: #333;"><strong>Overall Score:</strong> {analysis['overall_score']}/10</p>
                <ul style="color: #333;">
            """, unsafe_allow_html=True)

            for feedback_item in analysis['feedback']:
                st.markdown(f"<li style='color: #333;'>{feedback_item}</li>", unsafe_allow_html=True)

            st.markdown("</ul></div>", unsafe_allow_html=True)

            # AI speaks the feedback
            feedback_text = f"Your overall score is {analysis['overall_score']} out of 10. {analysis['feedback'][0] if analysis['feedback'] else 'Good job!'}"

            if st.button("🔊 Hear Feedback", key=f"feedback_audio_{current_q}"):
                text_to_speech_demo(feedback_text)

            # Generate follow-up question
            if np.random.random() > 0.3:  # 70% chance of follow-up
                follow_up = generate_follow_up_question(
                    questions[current_q],
                    answer,
                    config['interview_type']
                )

                st.markdown(f"""
                <div class="question-box">
                    <h4 style="color: #2E86AB;">🔄 Follow-up Question:</h4>
                    <p style="color: #333;">{follow_up}</p>
                </div>
                """, unsafe_allow_html=True)

                # Speak follow-up question
                if st.button("🔊 Speak Follow-up", key=f"speak_followup_{current_q}"):
                    text_to_speech_demo(follow_up)

                follow_up_answer = st.text_area(
                    "Follow-up Answer:",
                    height=100,
                    key=f"followup_{current_q}"
                )

                if st.button("Submit Follow-up") and follow_up_answer.strip():
                    st.success("✅ Follow-up answer recorded!")

            # Next question button
            if st.button("➡ Next Question", key=f"next_{current_q}"):
                st.session_state['current_question'] += 1
                st.rerun()

    else:
        # Interview completed
        st.success("🎉 Interview Completed!")
        if st.button("📊 View Results"):
            st.session_state['page'] = 'results'
            st.rerun()


def results_page():
    st.markdown('<h1 class="main-header">📊 Interview Results & Analysis</h1>', unsafe_allow_html=True)

    config = st.session_state['interview_config']
    scores = st.session_state['scores']
    answers = st.session_state['answers']
    questions = st.session_state['questions']

    if not scores:
        st.warning("No interview data found. Please complete an interview first.")
        return

    # Overall Statistics
    st.subheader("🎯 Overall Performance")

    # Calculate averages
    avg_overall = np.mean([score['overall_score'] for score in scores])
    avg_content = np.mean([score['content_score'] for score in scores])
    avg_confidence = np.mean([score['confidence_score'] for score in scores])
    avg_clarity = np.mean([score['clarity_score'] for score in scores])

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="score-card">
            <h3>{avg_overall:.1f}/10</h3>
            <p>Overall Score</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="score-card" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
            <h3>{avg_content:.1f}/10</h3>
            <p>Content Knowledge</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="score-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <h3>{avg_confidence:.1f}/10</h3>
            <p>Confidence</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="score-card" style="background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%); color: #333;">
            <h3>{avg_clarity:.1f}/10</h3>
            <p>Communication Clarity</p>
        </div>
        """, unsafe_allow_html=True)

    # Performance Chart
    st.subheader("📈 Question-wise Performance")

    fig = go.Figure()
    question_numbers = list(range(1, len(scores) + 1))

    fig.add_trace(go.Scatter(
        x=question_numbers,
        y=[score['overall_score'] for score in scores],
        mode='lines+markers',
        name='Overall Score',
        line=dict(color='#667eea', width=3),
        marker=dict(size=8)
    ))

    fig.add_trace(go.Scatter(
        x=question_numbers,
        y=[score['content_score'] for score in scores],
        mode='lines+markers',
        name='Content',
        line=dict(color='#11998e', width=2)
    ))

    fig.add_trace(go.Scatter(
        x=question_numbers,
        y=[score['confidence_score'] for score in scores],
        mode='lines+markers',
        name='Confidence',
        line=dict(color='#764ba2', width=2)
    ))

    fig.update_layout(
        title="Performance Across Questions",
        xaxis_title="Question Number",
        yaxis_title="Score (out of 10)",
        yaxis=dict(range=[0, 10]),
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)

    # Detailed Question Analysis
    st.subheader("📝 Question-by-Question Analysis")

    for i, (question, answer, score) in enumerate(zip(questions[:len(answers)], answers, scores)):
        with st.expander(f"Question {i + 1}: {question[:60]}..."):
            st.write("*Question:*", question)
            st.write("*Your Answer:*", answer)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Overall Score", f"{score['overall_score']}/10")
                st.metric("Confidence", f"{score['confidence_score']}/10")
            with col2:
                st.metric("Content", f"{score['content_score']}/10")
                st.metric("Clarity", f"{score['clarity_score']}/10")

            st.write("*Feedback:*")
            for feedback in score['feedback']:
                st.write(f"• {feedback}")

    # Recommendations
    st.subheader("💡 Personalized Recommendations")

    recommendations = []

    if avg_content < 6:
        recommendations.append(
            "📚 *Improve Domain Knowledge*: Study more about your field and practice explaining concepts clearly with examples.")

    if avg_confidence < 6:
        recommendations.append(
            "💪 *Build Confidence*: Practice speaking about your experiences and achievements. Use the STAR method (Situation, Task, Action, Result).")

    if avg_clarity < 6:
        recommendations.append(
            "🗣 *Enhance Communication*: Work on reducing filler words, speaking at an appropriate pace, and structuring your answers logically.")

    if avg_overall >= 8:
        recommendations.append(
            "🌟 *Excellent Performance*: You're interview-ready! Continue practicing to maintain this level.")
    elif avg_overall >= 6:
        recommendations.append(
            "👍 *Good Foundation*: Focus on the specific areas mentioned above to excel in your interviews.")
    else:
        recommendations.append(
            "📈 *Keep Practicing*: Regular mock interviews will help you improve significantly. Focus on preparation and confidence building.")

    for rec in recommendations:
        st.markdown(f"""
        <div style="background-color: #e8f4fd; padding: 1rem; margin: 0.5rem 0; border-radius: 8px; border-left: 4px solid #2E86AB;">
            {rec}
        </div>
        """, unsafe_allow_html=True)

    # Generate Report
    st.subheader("📄 Download Report")

    if st.button("📄 Generate PDF Report"):
        # Create a simple text report (in a real app, you'd use libraries like reportlab)
        report_data = {
            "Interview Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Interview Type": config['interview_type'],
            "Level": config['level'],
            "Overall Score": f"{avg_overall:.1f}/10",
            "Content Score": f"{avg_content:.1f}/10",
            "Confidence Score": f"{avg_confidence:.1f}/10",
            "Clarity Score": f"{avg_clarity:.1f}/10",
            "Questions Answered": len(answers),
            "Recommendations": recommendations
        }

        # Convert to JSON for download
        report_json = json.dumps(report_data, indent=2)

        st.download_button(
            label="📥 Download Report (JSON)",
            data=report_json,
            file_name=f"interview_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

        st.success("✅ Report generated successfully!")

    # Navigation
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Take Another Interview"):
            # Reset session state
            for key in ['current_question', 'questions', 'answers', 'scores', 'interview_started']:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state['page'] = 'config'
            st.rerun()

    with col2:
        if st.button("🏠 Back to Home"):
            st.session_state['page'] = 'home'
            st.rerun()


# Main Application Router
def main():
    # Sidebar Navigation
    st.sidebar.title("🧠 AI Interviewer")
    st.sidebar.markdown("---")

    # Display current configuration if available
    if 'interview_config' in st.session_state and st.session_state['interview_config']:
        config = st.session_state['interview_config']
        st.sidebar.subheader("Current Session")
        st.sidebar.write(f"*Type:* {config.get('interview_type', 'N/A')}")
        st.sidebar.write(f"*Level:* {config.get('level', 'N/A')}")
        if 'current_question' in st.session_state:
            st.sidebar.write(
                f"*Progress:* {st.session_state['current_question'] + 1}/{len(st.session_state['questions']) if st.session_state['questions'] else 0}")

    st.sidebar.markdown("---")

    # Manual navigation (for testing)
    st.sidebar.subheader("Navigation")
    if st.sidebar.button("🏠 Home"):
        st.session_state['page'] = 'home'
        st.rerun()

    if st.sidebar.button("⚙ Configure"):
        st.session_state['page'] = 'config'
        st.rerun()

    if st.session_state.get('interview_started', False):
        if st.sidebar.button("🎤 Interview"):
            st.session_state['page'] = 'interview'
            st.rerun()

        if st.session_state.get('scores', []):
            if st.sidebar.button("📊 Results"):
                st.session_state['page'] = 'results'
                st.rerun()

    # Route to appropriate page
    if st.session_state['page'] == 'home':
        home_page()
    elif st.session_state['page'] == 'config':
        config_page()
    elif st.session_state['page'] == 'interview':
        interview_page()
    elif st.session_state['page'] == 'results':
        results_page()

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    *Features:*
    - 🎯 Adaptive Questioning
    - 🧠 AI-Powered Analysis
    - 📊 Real-time Feedback
    - 🎤 Voice Interaction (Demo)
    - 📄 Detailed Reports
    """)

    st.sidebar.info(
        "💡 *Tip:* Practice regularly to improve your interview skills. "
        "The AI adapts to your responses and provides personalized feedback."
    )


if __name__ == "__main__":
    main()
#ai.py
