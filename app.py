import streamlit as st
from groq import Groq
import json
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
import io

st.set_page_config(
    page_title="AI Flashcard Generator",
    page_icon="🃏",
    layout="centered"
)

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp { 
        background: linear-gradient(135deg, #0f1117 0%, #1a1a2e 50%, #16213e 100%);
        font-family: 'Inter', sans-serif;
    }
    
    h1 { 
        background: linear-gradient(90deg, #00d4ff, #7b2ff7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-size: 2.5em !important;
        font-weight: 700 !important;
    }
    
    p { color: #888; text-align: center; }
    
    .flashcard {
        background: linear-gradient(135deg, #1e1e2e, #2a2a3e);
        border-radius: 20px;
        padding: 35px;
        margin: 8px 0;
        border: 1px solid rgba(0, 212, 255, 0.3);
        min-height: 160px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0, 212, 255, 0.1);
        transition: all 0.3s ease;
        animation: slideIn 0.5s ease forwards;
    }
    
    .flashcard:hover {
        border-color: rgba(0, 212, 255, 0.8);
        box-shadow: 0 12px 40px rgba(0, 212, 255, 0.2);
        transform: translateY(-3px);
    }
    
    .flashcard-answer {
        background: linear-gradient(135deg, #1e2e1e, #2a3e2a);
        border-radius: 20px;
        padding: 35px;
        margin: 8px 0;
        border: 1px solid rgba(166, 227, 161, 0.4);
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        box-shadow: 0 8px 32px rgba(166, 227, 161, 0.1);
        animation: fadeIn 0.4s ease forwards;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: scale(0.95); }
        to { opacity: 1; transform: scale(1); }
    }
    
    .card-number {
        color: #00d4ff;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 12px;
    }
    
    .question-text {
        color: #ffffff;
        font-size: 17px;
        font-weight: 500;
        line-height: 1.6;
    }
    
    .answer-text {
        color: #a6e3a1;
        font-size: 15px;
        font-weight: 400;
        line-height: 1.6;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, #00d4ff, #7b2ff7);
        height: 4px;
        border-radius: 2px;
        margin: 10px 0;
    }
    
    .stats-box {
        background: linear-gradient(135deg, #1e1e2e, #2a2a3e);
        border-radius: 16px;
        padding: 20px;
        border: 1px solid rgba(0, 212, 255, 0.2);
        text-align: center;
        margin: 10px 0;
    }
    
    .stButton button {
        border-radius: 12px !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1>🃏 AI Flashcard Generator</h1>", unsafe_allow_html=True)
st.markdown("<p style='font-size:16px'>Enter any topic — AI generates beautiful flashcards for quick study</p>", unsafe_allow_html=True)
st.divider()

api_key = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=api_key)

def generate_pdf(flashcards, topic):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                           rightMargin=20*mm, leftMargin=20*mm,
                           topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'],
                                fontSize=18, textColor=colors.HexColor('#00d4ff'),
                                spaceAfter=10)
    question_style = ParagraphStyle('Question', parent=styles['Normal'],
                                   fontSize=11, textColor=colors.black,
                                   spaceAfter=4, fontName='Helvetica-Bold')
    answer_style = ParagraphStyle('Answer', parent=styles['Normal'],
                                 fontSize=10, textColor=colors.HexColor('#2d8a2d'),
                                 spaceAfter=8)
    story = []
    story.append(Paragraph(f"Flashcards: {topic}", title_style))
    story.append(Spacer(1, 6*mm))
    for i, card in enumerate(flashcards):
        story.append(Paragraph(f"Q{i+1}: {card['question']}", question_style))
        story.append(Paragraph(f"A: {card['answer']}", answer_style))
        story.append(Spacer(1, 3*mm))
    doc.build(story)
    buffer.seek(0)
    return buffer

col1, col2 = st.columns([3, 1])
with col1:
    topic = st.text_input("📚 Enter a topic:", placeholder="e.g. Python Functions, Machine Learning, Newton's Laws")
with col2:
    num_cards = st.selectbox("Cards:", [5, 10, 15])

if st.button("🎴 Generate Flashcards", use_container_width=True):
    if topic:
        with st.spinner("✨ Creating your flashcards..."):
            prompt = f"""Generate {num_cards} flashcards about "{topic}".

Return ONLY a JSON array with no extra text, no markdown, no backticks.
Format exactly like this:
[
  {{"question": "What is X?", "answer": "X is..."}},
  {{"question": "What is Y?", "answer": "Y is..."}}
]

Make questions clear and answers concise (1-2 sentences max)."""

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a flashcard generator. Return only valid JSON arrays, nothing else."},
                    {"role": "user", "content": prompt}
                ]
            )

            raw = response.choices[0].message.content.strip()
            raw = raw.replace("```json", "").replace("```", "").strip()

            try:
                flashcards = json.loads(raw)
                st.session_state.flashcards = flashcards
                st.session_state.revealed = [False] * len(flashcards)
                st.session_state.topic = topic
            except:
                st.error("Error generating flashcards. Please try again!")
    else:
        st.warning("Please enter a topic first!")

if "flashcards" in st.session_state:
    total = len(st.session_state.flashcards)
    revealed_count = sum(st.session_state.revealed)

    st.markdown(f"""
    <div class="stats-box">
        <p style="color:#00d4ff; font-size:18px; font-weight:600; margin:0">
            🃏 {total} Flashcards • Topic: {st.session_state.topic}
        </p>
        <p style="color:#888; font-size:13px; margin:5px 0 10px">
            {revealed_count} of {total} revealed
        </p>
        <div style="background:#2a2a3e; border-radius:4px; height:6px;">
            <div class="progress-bar" style="width:{int(revealed_count/total*100)}%"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("👁️ Reveal All", use_container_width=True):
            st.session_state.revealed = [True] * total
            st.rerun()
    with col2:
        if st.button("🔄 Hide All", use_container_width=True):
            st.session_state.revealed = [False] * total
            st.rerun()

    st.divider()

    for i, card in enumerate(st.session_state.flashcards):
        st.markdown(f"""
        <div class="flashcard">
            <div class="card-number">Card {i+1} of {total}</div>
            <div class="question-text">❓ {card['question']}</div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(
                "👁️ Reveal" if not st.session_state.revealed[i] else "🙈 Hide",
                key=f"reveal_{i}",
                use_container_width=True
            ):
                st.session_state.revealed[i] = not st.session_state.revealed[i]
                st.rerun()

        if st.session_state.revealed[i]:
            st.markdown(f"""
            <div class="flashcard-answer">
                <div class="answer-text">✅ {card['answer']}</div>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

    pdf = generate_pdf(st.session_state.flashcards, st.session_state.topic)
    st.download_button(
        label="📥 Download Flashcards as PDF",
        data=pdf,
        file_name=f"{st.session_state.topic}_flashcards.pdf",
        mime="application/pdf",
        use_container_width=True
    )

st.markdown("<p style='margin-top:20px'>Built by Rohit • Powered by Groq + Llama 3</p>", unsafe_allow_html=True)
