# =========================================================
# ollama_engine.py
# Communicates with local Ollama server to generate questions
# and evaluate candidate answers using structured prompt.
# =========================================================

import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"

# =========================================================
# Function Name : generate_question
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Send a prompt to Ollama and return the generated text.
# Input         : prompt (str)
# Output        : generated response (str)
# =========================================================
def generate_question(prompt):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.7}
    }
    response = requests.post(OLLAMA_URL, json=payload)
    if response.status_code == 200:
        data = response.json()
        return data["response"].strip()
    else:
        return "Sorry, I couldn't generate a response."

# =========================================================
# Function Name : generate_first_question
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Generate the first interview question based on resume.
# Input         : resume_text (str)
# Output        : first question (str)
# =========================================================
def generate_first_question(resume_text):
    prompt = f"""You are an expert technical interviewer from Marvellous Infosystems.
Based on the following resume, ask the first interview question.
Keep it professional and job‑related. Only output the question, no extra text.

Resume:
{resume_text}

Question:"""
    return generate_question(prompt)

# =========================================================
# Function Name : generate_next_question
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Generate a follow‑up question based on resume and past Q&A.
# Input         : resume_text (str), conversation_history (list of dict)
# Output        : next question (str)
# =========================================================
def generate_next_question(resume_text, conversation_history):
    history_text = ""
    for turn in conversation_history:
        history_text += f"Interviewer: {turn['question']}\nCandidate: {turn['answer']}\n"
    
    prompt = f"""You are an expert technical interviewer from Marvellous Infosystems.
Continue the interview based on the resume below and the conversation so far.
Ask the next relevant question. Only output the question, no extra words.

Resume:
{resume_text}

Conversation:
{history_text}

Next question:"""
    return generate_question(prompt)

# =========================================================
# Function Name : evaluate_answer
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Evaluates the candidate's answer using structured prompt.
# Input         : resume_text (str), question (str), answer (str)
# Output        : dict with keys: score, evaluation, missing_points,
#                 improved_answer, interview_suggestion
# =========================================================
def evaluate_answer(resume_text, question, answer):
    # Extract candidate name from resume (first line or default)
    first_line = resume_text.strip().split('\n')[0]
    student_name = first_line[:50] if first_line else "Candidate"
    
    # Try to infer a topic from the question (simple fallback)
    topic = "Technical Interview"
    if "python" in question.lower():
        topic = "Python Programming"
    elif "java" in question.lower():
        topic = "Java Programming"
    elif "project" in question.lower():
        topic = "Project Experience"
    
    prompt = f"""
You are an expert technical interviewer from Marvellous Infosystems.

Evaluate the student's answer carefully.

Student Name: {student_name}
Topic: {topic}
Question: {question}
Student Answer: {answer}

Give response strictly in this format:

Score: <number out of 10>

Evaluation:
Write whether the answer is correct, partially correct, or incorrect.

Missing Points:
Mention important technical points missing in the answer.

Improved Answer:
Write a better answer in simple student-friendly language.

Interview Suggestion:
Give one practical suggestion to improve interview performance.
"""
    response = generate_question(prompt)
    
    # Parse the response (simple extraction)
    result = {
        "score": "N/A",
        "evaluation": "",
        "missing_points": "",
        "improved_answer": "",
        "interview_suggestion": ""
    }
    
    lines = response.split('\n')
    current_key = None
    for line in lines:
        line_lower = line.lower()
        if line_lower.startswith("score:"):
            result["score"] = line.split(":", 1)[1].strip()
        elif line_lower.startswith("evaluation:"):
            current_key = "evaluation"
            result["evaluation"] = line.split(":", 1)[1].strip() if ":" in line else ""
        elif line_lower.startswith("missing points:"):
            current_key = "missing_points"
            result["missing_points"] = line.split(":", 1)[1].strip() if ":" in line else ""
        elif line_lower.startswith("improved answer:"):
            current_key = "improved_answer"
            result["improved_answer"] = line.split(":", 1)[1].strip() if ":" in line else ""
        elif line_lower.startswith("interview suggestion:"):
            current_key = "interview_suggestion"
            result["interview_suggestion"] = line.split(":", 1)[1].strip() if ":" in line else ""
        else:
            if current_key and line.strip():
                result[current_key] += " " + line.strip()
    return result