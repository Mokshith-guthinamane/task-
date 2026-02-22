from flask import Flask, render_template, request, jsonify, session, send_file, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import random
import traceback
from datetime import datetime
from database import (init_db, save_report, get_all_reports, get_report_by_id, 
                    create_user, get_user_by_username, get_user_by_email, get_reports_by_user)
from report_generator import generate_interview_report

app = Flask(__name__)
app.secret_key = 'thaiyari_super_secret_key' # In production, use environment variable

# Disable caching so browsers always get fresh HTML
@app.after_request
def add_no_cache(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# Initialize database on startup
init_db()

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'All fields are required'}), 400

    if get_user_by_username(username):
        return jsonify({'error': 'Username already exists'}), 400
    
    if get_user_by_email(email):
        return jsonify({'error': 'Email already exists'}), 400

    password_hash = generate_password_hash(password)
    user_id = create_user(username, email, password_hash)

    if user_id:
        session['user_id'] = user_id
        session['username'] = username
        return jsonify({'message': 'Registration successful', 'user': username})
    
    return jsonify({'error': 'Registration failed'}), 500

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    user = get_user_by_username(username)
    if user and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['id']
        session['username'] = user['username']
        return jsonify({'message': 'Login successful', 'user': username})
    
    return jsonify({'error': 'Invalid username or password'}), 401

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/api/user_status')
def user_status():
    if 'user_id' in session:
        return jsonify({
            'logged_in': True,
            'username': session['username']
        })
    return jsonify({'logged_in': False})

# Load questions from JSON
def load_questions():
    with open(os.path.join('data', 'questions.json'), 'r') as f:
        return json.load(f)

QUESTIONS_DATA = load_questions()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/start_interview', methods=['POST'])
def start_interview():
    try:
        data = request.json
        job_field = data.get('job_field')
        
        print(f"[DEBUG] start_interview called with job_field={repr(job_field)}")
        print(f"[DEBUG] Available keys: {list(QUESTIONS_DATA.keys())}")
        
        if not job_field or job_field not in QUESTIONS_DATA:
            print(f"[DEBUG] Invalid job field: {repr(job_field)}")
            return jsonify({'error': f'Invalid job field: {repr(job_field)}. Available: {list(QUESTIONS_DATA.keys())}'}), 400

        # Select 10 random questions (or all if < 10)
        all_questions = QUESTIONS_DATA[job_field]
        num_questions = min(len(all_questions), 10)
        selected_questions = random.sample(all_questions, num_questions)
        
        session['job_field'] = job_field
        session['questions'] = selected_questions
        session['current_question_index'] = 0
        session['score'] = 0
        session['history'] = [] # To store Q&A and feedback
        
        return jsonify({'message': 'Interview started', 'first_message': "Hello! Please introduce yourself."})
    except Exception as e:
        print(f"[ERROR] start_interview: {traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get('message')
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400

        # Retrieve session data
        job_field = session.get('job_field')
        current_index = session.get('current_question_index', 0)
        questions = session.get('questions', [])
        score = session.get('score', 0)
        history = session.get('history', [])
        
        response_data = {}

        # 1. Handle "Tell me about yourself" (Initial state)
        if current_index == 0 and not history: # Check if history is empty for initial intro
            # Analyze introduction
            intro_score, feedback = analyze_introduction(user_message)
            score += intro_score
            history.append({
                'type': 'intro',
                'user_input': user_message,
                'score': intro_score,
                'feedback': feedback
            })
            
            # Update session
            session['score'] = score
            session['history'] = history

            # Move to first question
            if questions:
                 response_data['message'] = f"Thank you. {feedback} Now, let's start with the technical questions. {questions[0]['question']}"
                 response_data['next_step'] = 'question'
            else:
                 response_data['message'] = "Thank you. No questions available for this field yet."
                 response_data['next_step'] = 'end'

            return jsonify(response_data)

        # 2. Handle Answer to a Question
        # The user just sent an answer to questions[current_index]
        if current_index < len(questions):
            current_question = questions[current_index]
            
            # Analyze answer
            answer_score, feedback = analyze_answer(user_message, current_question)
            
            # Update history and score
            score += answer_score
            history.append({
                'type': 'question',
                'question': current_question['question'],
                'user_answer': user_message,
                'model_answer': current_question.get('answer', current_question.get('model_answer', 'N/A')),
                'score': answer_score,
                'feedback': feedback
            })
            
            # Move to next question
            next_index = current_index + 1
            
            # Update session
            session['score'] = score
            session['history'] = history
            session['current_question_index'] = next_index
            
            if next_index < len(questions):
                response_data['message'] = f"{feedback} Next question: {questions[next_index]['question']}"
                response_data['next_step'] = 'question'
            else:
                response_data['message'] = f"{feedback} That was the last question. Let's see your results."
                response_data['next_step'] = 'end'
                # Calculate final results
                total_possible_score = (len(questions) + 1) * 10 # +1 for intro
                final_score = score
                
                # Generate and save report
                report_data = {
                    'user_id': session.get('user_id'),
                    'job_field': job_field,
                    'total_score': final_score,
                    'max_score': total_possible_score,
                    'percentage': (final_score / total_possible_score) * 100 if total_possible_score > 0 else 0,
                    'history': history,
                    'created_at': datetime.now()
                }
                
                # Generate PDF
                pdf_path = generate_interview_report(report_data)
                
                # Save to database
                report_id = save_report({
                    **report_data,
                    'report_path': pdf_path
                })
                
                response_data['results'] = {
                    'score': final_score,
                    'total': total_possible_score,
                    'history': history,
                    'report_id': report_id,
                    'report_available': True
                }

            return jsonify(response_data)
            
        return jsonify({'message': 'Interview ended.'})

    except Exception as e:
        print(f"[ERROR] chat: {traceback.format_exc()}") # Full traceback
        return jsonify({'error': str(e)}), 500

def analyze_introduction(text):
    # Simple heuristic analysis
    score = 0
    feedback = []
    
    words = text.split()
    if len(words) < 20:
        feedback.append("Your introduction is a bit short. Try to elaborate on your background.")
        score += 3
    elif len(words) > 100:
        feedback.append("Good logic, but try to be more concise.")
        score += 8
    else:
        feedback.append("Good length for an introduction.")
        score += 9

    # Check for basic keywords (very simple matching)
    keywords = ['experience', 'project', 'skill', 'background', 'graduated', 'interest']
    caught_keywords = [k for k in keywords if k in text.lower()]
    
    if len(caught_keywords) >= 2:
        score += 1
        feedback.append("You mentioned key aspects of your background.")
    else:
        feedback.append("Consider mentioning your projects or key skills.")
        
    return min(score, 10), " ".join(feedback)

def analyze_answer(user_answer, question_data):
    # Simple keyword matching analysis
    model_keywords = question_data.get('keywords', [])
    
    # If no keywords defined, extract from the answer text
    if not model_keywords:
        model_answer = question_data.get('answer', question_data.get('model_answer', ''))
        model_keywords = [w for w in model_answer.lower().split() if len(w) > 4]
    
    match_count = sum(1 for k in model_keywords if k in user_answer.lower())
    total_keywords = len(model_keywords)
    
    score = 0
    feedback = ""
    
    if total_keywords > 0:
        ratio = match_count / total_keywords
        if ratio > 0.7:
            score = 10
            feedback = "Excellent answer! You covered the key points."
        elif ratio > 0.4:
            score = 7
            feedback = "Good answer, but you missed some details."
        elif ratio > 0.1:
            score = 4
            feedback = "Fair attempt, but please review the concept."
        else:
            score = 2
            feedback = "That doesn't seem quite right."
    else:
        # Fallback if no keywords defined
        if len(user_answer) > 20:
            score = 7
            feedback = "Thanks for your answer."
        else:
            score = 4
            feedback = "Please elaborate more."

    return score, feedback

@app.route('/download_report/<int:report_id>')
def download_report(report_id):
    """Download a specific interview report as PDF."""
    report = get_report_by_id(report_id)
    if not report:
        return "Report not found", 404
    
    if not os.path.exists(report['report_path']):
        return "Report file not found", 404
    
    return send_file(report['report_path'], 
                    as_attachment=True,
                    download_name=f"Interview_Report_{report_id}.pdf")

@app.route('/reports')
def reports_page():
    """Display page with all interview reports."""
    return render_template('reports.html')

@app.route('/api/reports')
def api_reports():
    """API endpoint to get all reports as JSON for the current user."""
    user_id = session.get('user_id')
    reports = get_reports_by_user(user_id)
    return jsonify(reports)

@app.route('/view_report/<int:report_id>')
def view_report(report_id):
    """Display detailed view of a specific report."""
    report = get_report_by_id(report_id)
    if not report:
        return "Report not found", 404
    
    return render_template('report_view.html', report=report)

if __name__ == '__main__':
    app.run(debug=True)
