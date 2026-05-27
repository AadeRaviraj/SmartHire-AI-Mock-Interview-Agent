# # =========================================================
# # app.py
# # Complete offline voice‑based AI interview system.
# # Features: resume upload, duration, voice Q&A, evaluation with
# # score & feedback, local Ollama, local Whisper, SQLite.
# # =========================================================

# import streamlit as st
# import time
# import tempfile
# import os
# from database import init_db, save_interview
# from voice import transcribe_audio, speak_text
# from ollama_engine import generate_first_question, generate_next_question, evaluate_answer
# import PyPDF2

# init_db()

# # Session state
# if "interview_active" not in st.session_state:
#     st.session_state.interview_active = False
#     st.session_state.start_time = None
#     st.session_state.duration_seconds = None
#     st.session_state.qa_pairs = []
#     st.session_state.resume_text = ""
#     st.session_state.current_question = ""
#     st.session_state.last_evaluation = None   # store latest evaluation

# # =========================================================
# # Function Name : extract_text_from_pdf
# # Author        : Raviraj Shankar Aade
# # Date          : 22/05/2026
# # Description   : Extracts text from uploaded PDF.
# # Input         : pdf_file (UploadedFile)
# # Output        : extracted text (str)
# # =========================================================


# def extract_text_from_pdf(pdf_file):
#     reader = PyPDF2.PdfReader(pdf_file)
#     text = ""
#     for page in reader.pages:
#         text += page.extract_text()
#     return text



# # =========================================================
# # Function Name : end_interview
# # Author        : Raviraj Shankar Aade
# # Date          : 22/05/2026
# # Description   : Ends interview, saves to DB, resets session.
# # Input         : None
# # Output        : None
# # =========================================================
# def end_interview():
#     if st.session_state.qa_pairs:
#         save_interview(
#             resume_text=st.session_state.resume_text,
#             duration_minutes=st.session_state.duration_seconds // 60,
#             qa_pairs_list=st.session_state.qa_pairs,
#             completed=True
#         )
#     st.session_state.interview_active = False
#     st.success(" Interview completed and saved locally!")

# # =========================================================
# # Function Name : check_time_limit
# # Author        : Raviraj Shankar Aade
# # Date          : 22/05/2026
# # Description   : Checks if interview duration has expired.
# # Input         : None
# # Output        : None
# # =========================================================
# def check_time_limit():
#     if st.session_state.interview_active and st.session_state.start_time:
#         elapsed = time.time() - st.session_state.start_time
#         if elapsed >= st.session_state.duration_seconds:
#             st.warning(" Time's up! Interview will end now.")
#             end_interview()
#             st.rerun()

# # ------------------------- SIDEBAR SETUP -------------------------
# st.sidebar.title(" Interview Setup")

# uploaded_file = st.sidebar.file_uploader("Upload your Resume (PDF or TXT)", type=["pdf", "txt"])
# if uploaded_file is not None:
#     if uploaded_file.type == "application/pdf":
#         resume_text = extract_text_from_pdf(uploaded_file)
#     else:
#         resume_text = uploaded_file.read().decode("utf-8")
#     st.session_state.resume_text = resume_text
#     st.sidebar.success("Resume loaded ")
# else:
#     st.sidebar.info("Please upload your resume to begin.")

# duration_option = st.sidebar.selectbox("Interview Duration", ["15 minutes", "30 minutes", "1 hour"])
# duration_map = {"15 minutes": 15*60, "30 minutes": 30*60, "1 hour": 60*60}
# st.session_state.duration_seconds = duration_map[duration_option]

# if st.sidebar.button(" Start Interview", disabled=st.session_state.interview_active):
#     if not st.session_state.resume_text:
#         st.sidebar.error("Please upload your resume first.")
#     else:
#         st.session_state.interview_active = True
#         st.session_state.start_time = time.time()
#         st.session_state.qa_pairs = []
#         st.session_state.last_evaluation = None
#         with st.spinner(" Generating first question using Ollama..."):
#             first_q = generate_first_question(st.session_state.resume_text)
#         st.session_state.current_question = first_q
#         st.rerun()

# # ------------------------- MAIN INTERFACE -------------------------
# st.title("Offline Voice AI Interview with Evaluation")
# st.markdown("Answer using **microphone** – AI will give score and feedback after each answer.")

# if st.session_state.interview_active:
#     elapsed = time.time() - st.session_state.start_time
#     remaining = max(0, st.session_state.duration_seconds - elapsed)
#     st.info(f" Time remaining: {int(remaining//60)} min {int(remaining%60)} sec")

#     # Show evaluation of previous answer if available
#     if st.session_state.last_evaluation:
#         ev = st.session_state.last_evaluation
#         st.subheader(" Evaluation of Your Last Answer")
#         st.markdown(f"**Score:** {ev['score']}/10")
#         st.markdown(f"**Evaluation:** {ev['evaluation']}")
#         st.markdown(f"**Missing Points:** {ev['missing_points']}")
#         with st.expander(" Improved Answer"):
#             st.write(ev['improved_answer'])
#         with st.expander(" Interview Suggestion"):
#             st.write(ev['interview_suggestion'])
#         st.markdown("---")

#     # Current question
#     if st.session_state.current_question:
#         st.subheader(" AI Question:")
#         st.write(st.session_state.current_question)

#         # Speak question
#         with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_audio:
#             audio_path = tmp_audio.name
#         speak_text(st.session_state.current_question, audio_path)
#         st.audio(audio_path, format="audio/wav", autoplay=True)
#         os.unlink(audio_path)

#         # Microphone input
#         st.markdown("###  Your Answer (speak now)")
#         audio_value = st.audio_input("Record your answer by clicking the mic button")
#         if audio_value:
#             with st.spinner(" Transcribing your answer (Whisper)..."):
#                 transcribed_text = transcribe_audio(audio_value.getvalue())
#             st.write(f"**You said:** {transcribed_text}")

#             # 1. Evaluate the answer using the structured prompt
#             with st.spinner(" Evaluating your answer (Ollama)..."):
#                 evaluation = evaluate_answer(
#                     st.session_state.resume_text,
#                     st.session_state.current_question,
#                     transcribed_text
#                 )
#             st.session_state.last_evaluation = evaluation

#             # 2. Save Q&A pair
#             st.session_state.qa_pairs.append({
#                 "question": st.session_state.current_question,
#                 "answer": transcribed_text
#             })

#             # 3. Generate next question
#             with st.spinner(" Generating next question..."):
#                 next_q = generate_next_question(st.session_state.resume_text, st.session_state.qa_pairs)
#             st.session_state.current_question = next_q

#             # 4. Check time limit
#             check_time_limit()
#             st.rerun()

#     if st.button(" End Interview Early"):
#         end_interview()
#         st.rerun()
# else:
#     st.info(" **Step 1:** Upload resume & choose duration.\n\n"
#             "**Step 2:** Click 'Start Interview' – AI will ask questions.\n\n"
#             "**Step 3:** Answer each question by microphone – AI will give score + feedback.\n\n"
#             "**Step 4:** Interview is saved locally in storage.db")
    
#     st.markdown("---")
#     st.subheader(" Camera permission (required for some browsers)")
#     dummy_camera = st.camera_input("Click here to allow camera access (no photo is saved)")
#     if dummy_camera:
#         st.success("Camera permission granted ")

# check_time_limit()



# =========================================================
# app.py
# Complete offline voice-based AI interview system.
# Fixed: microphone resets after each answer (no infinite loop)
# =========================================================

import streamlit as st
import time
import tempfile
import os
from database import init_db, save_interview
from voice import transcribe_audio, speak_text
from ollama_engine import generate_first_question, generate_next_question, evaluate_answer
import PyPDF2

init_db()

# Session state
if "interview_active" not in st.session_state:
    st.session_state.interview_active = False
    st.session_state.start_time = None
    st.session_state.duration_seconds = None
    st.session_state.qa_pairs = []
    st.session_state.resume_text = ""
    st.session_state.current_question = ""
    st.session_state.last_evaluation = None
    st.session_state.audio_key_counter = 0   # for resetting microphone

def extract_text_from_pdf(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def end_interview():
    if st.session_state.qa_pairs:
        save_interview(
            resume_text=st.session_state.resume_text,
            duration_minutes=st.session_state.duration_seconds // 60,
            qa_pairs_list=st.session_state.qa_pairs,
            completed=True
        )
    st.session_state.interview_active = False
    st.success("Interview completed and saved locally!")

def check_time_limit():
    if st.session_state.interview_active and st.session_state.start_time:
        elapsed = time.time() - st.session_state.start_time
        if elapsed >= st.session_state.duration_seconds:
            st.warning("Time's up! Interview will end now.")
            end_interview()
            st.rerun()

# ------------------------- SIDEBAR SETUP -------------------------
st.sidebar.title("Interview Setup")

uploaded_file = st.sidebar.file_uploader("Upload your Resume (PDF or TXT)", type=["pdf", "txt"])
if uploaded_file is not None:
    if uploaded_file.type == "application/pdf":
        resume_text = extract_text_from_pdf(uploaded_file)
    else:
        resume_text = uploaded_file.read().decode("utf-8")
    st.session_state.resume_text = resume_text
    st.sidebar.success("Resume loaded")
else:
    st.sidebar.info("Please upload your resume to begin.")

duration_option = st.sidebar.selectbox("Interview Duration", ["15 minutes", "30 minutes", "1 hour"])
duration_map = {"15 minutes": 15*60, "30 minutes": 30*60, "1 hour": 60*60}
st.session_state.duration_seconds = duration_map[duration_option]

if st.sidebar.button("Start Interview", disabled=st.session_state.interview_active):
    if not st.session_state.resume_text:
        st.sidebar.error("Please upload your resume first.")
    else:
        st.session_state.interview_active = True
        st.session_state.start_time = time.time()
        st.session_state.qa_pairs = []
        st.session_state.last_evaluation = None
        st.session_state.audio_key_counter = 0
        with st.spinner("Generating first question using Ollama..."):
            first_q = generate_first_question(st.session_state.resume_text)
        st.session_state.current_question = first_q
        st.rerun()

# ------------------------- MAIN INTERFACE -------------------------
st.title("Offline Voice AI Interview with Evaluation")
st.markdown("Answer using microphone – AI will give score and feedback after each answer.")

if st.session_state.interview_active:
    elapsed = time.time() - st.session_state.start_time
    remaining = max(0, st.session_state.duration_seconds - elapsed)
    st.info(f"Time remaining: {int(remaining//60)} min {int(remaining%60)} sec")

    # Show evaluation of previous answer if available
    if st.session_state.last_evaluation:
        ev = st.session_state.last_evaluation
        st.subheader("Evaluation of Your Last Answer")
        st.markdown(f"Score: {ev['score']}/10")
        st.markdown(f"Evaluation: {ev['evaluation']}")
        st.markdown(f"Missing Points: {ev['missing_points']}")
        with st.expander("Improved Answer"):
            st.write(ev['improved_answer'])
        with st.expander("Interview Suggestion"):
            st.write(ev['interview_suggestion'])
        st.markdown("---")

    # Current question
    if st.session_state.current_question:
        st.subheader("AI Question:")
        st.write(st.session_state.current_question)

        # Speak question
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_audio:
            audio_path = tmp_audio.name
        speak_text(st.session_state.current_question, audio_path)
        st.audio(audio_path, format="audio/wav", autoplay=True)
        os.unlink(audio_path)

        # Microphone input with dynamic key (resets after each answer)
        mic_key = f"mic_{st.session_state.audio_key_counter}"
        st.markdown("### Your Answer (speak now)")
        audio_value = st.audio_input("Record your answer by clicking the mic button", key=mic_key)
        
        if audio_value:
            with st.spinner("Transcribing your answer (Whisper)..."):
                transcribed_text = transcribe_audio(audio_value.getvalue())
            st.write(f"You said: {transcribed_text}")

            # 1. Evaluate the answer
            with st.spinner("Evaluating your answer (Ollama)..."):
                evaluation = evaluate_answer(
                    st.session_state.resume_text,
                    st.session_state.current_question,
                    transcribed_text
                )
            st.session_state.last_evaluation = evaluation

            # 2. Save Q&A pair
            st.session_state.qa_pairs.append({
                "question": st.session_state.current_question,
                "answer": transcribed_text
            })

            # 3. Generate next question
            with st.spinner("Generating next question..."):
                next_q = generate_next_question(st.session_state.resume_text, st.session_state.qa_pairs)
            st.session_state.current_question = next_q

            # 4. Increment audio key counter (so microphone widget resets)
            st.session_state.audio_key_counter += 1

            # 5. Check time limit
            check_time_limit()
            st.rerun()

    if st.button("End Interview Early"):
        end_interview()
        st.rerun()
else:
    st.info("Step 1: Upload resume & choose duration.\n\n"
            "Step 2: Click 'Start Interview' – AI will ask questions.\n\n"
            "Step 3: Answer each question by microphone – AI will give score + feedback.\n\n"
            "Step 4: Interview is saved locally in storage.db")
    
    st.markdown("---")
    st.subheader("Camera permission (required for some browsers)")
    dummy_camera = st.camera_input("Click here to allow camera access (no photo is saved)")
    if dummy_camera:
        st.success("Camera permission granted")

check_time_limit()