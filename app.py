# CELL 2: Write the app to app.py

%%writefile app.py

import streamlit as st
from transformers import pipeline

# Set page config
st.set_page_config(page_title="Mental Health Assistant", page_icon="🧠")

# Title
st.title("🧠 Mental Health Risk Forecaster + Empathy Assistant")
st.write("Answer two short questionnaires to assess your mood and anxiety. Get supportive feedback.")

# Load empathy model
@st.cache_resource
def load_empathy_model():
    return pipeline("text-generation", model="facebook/blenderbot-400M-distill")

empathy_pipe = load_empathy_model()

# ===========================
# PHQ-9: Depression Screening
# ===========================
st.subheader("📝 PHQ-9: Depression Assessment")
st.write("How often have you been bothered by the following in the past 2 weeks?")

phq_questions = [
    "Little interest or pleasure in doing things",
    "Feeling down, depressed, or hopeless",
    "Trouble falling or staying asleep, or sleeping too much",
    "Feeling tired or having little energy",
    "Poor appetite or overeating",
    "Feeling bad about yourself or that you are a failure",
    "Trouble concentrating on things",
    "Moving or speaking slowly or being restless",
    "Thoughts that you would be better off dead or hurting yourself"
]

options = ["Not at all (0)", "Several days (1)", "More than half the days (2)", "Nearly every day (3)"]
phq_scores = []

for i, q in enumerate(phq_questions):
    score = st.radio(f"{i+1}. {q}", options, index=0, key=f"phq{i}")
    phq_scores.append(int(score.split(" ")[-1].strip("()")))

phq_total = sum(phq_scores)

# PHQ Risk Level
if phq_total < 5:
    phq_level = "Low"
    phq_explain = "Minimal depression symptoms."
elif phq_total < 10:
    phq_level = "Mild"
    phq_explain = "You may have mild depression. Support can help."
elif phq_total < 15:
    phq_level = "Moderate"
    phq_explain = "Moderate depression. Consider talking to a professional."
elif phq_total < 20:
    phq_level = "Moderately Severe"
    phq_explain = "Moderately severe depression. Professional help is recommended."
else:
    phq_level = "Severe"
    phq_explain = "Severe depression. Please seek professional support."

# Show PHQ Result
st.markdown("---")
st.subheader("📊 Depression Result")
st.write(f"**Score:** {phq_total}/27 → **{phq_level} Risk**")
st.write(f"**Explanation:** {phq_explain}")


# ===========================
# GAD-7: Anxiety Screening
# ===========================
st.markdown("---")
st.subheader("📝 GAD-7: Anxiety Assessment")
st.write("How often have you been bothered by the following in the past 2 weeks?")

gad_questions = [
    "Feeling nervous, anxious, or on edge",
    "Not being able to stop or control worrying",
    "Worrying too much about different things",
    "Trouble relaxing",
    "Being so restless that it's hard to sit still",
    "Becoming easily annoyed or irritable",
    "Feeling afraid as if something awful might happen"
]

gad_scores = []
for i, q in enumerate(gad_questions):
    score = st.radio(f"GAD-{i+1}. {q}", options, index=0, key=f"gad{i}")
    gad_scores.append(int(score.split(" ")[-1].strip("()")))

gad_total = sum(gad_scores)

# GAD Risk Level
if gad_total < 5:
    gad_level = "Low"
    gad_explain = "Minimal anxiety symptoms."
elif gad_total < 10:
    gad_level = "Mild"
    gad_explain = "Mild anxiety. Support can help reduce worry."
elif gad_total < 15:
    gad_level = "Moderate"
    gad_explain = "Moderate anxiety. Professional support is recommended."
else:
    gad_level = "Severe"
    gad_explain = "Severe anxiety. Strongly consider seeking help."

# Show GAD Result
st.subheader("🧠 Anxiety Result")
st.write(f"**Score:** {gad_total}/21 → **{gad_level} Risk**")
st.write(f"**Explanation:** {gad_explain}")


# ===========================
# Safety Alert (Suicidal Thoughts)
# ===========================
st.markdown("---")
if phq_scores[8] >= 2:
    st.error("⚠️ If you're having thoughts of hurting yourself, please reach out for help now.")
    st.write("📞 **Call or text 988** (US) | 📱 **Text HOME to 741741**")


# ===========================
# Empathy Assistant (Fixed!)
# ===========================
st.subheader("💬 Empathy Assistant")

# Create message based on scores
if phq_total < 10 and gad_total < 10:
    user_msg = "I've been feeling okay, but a bit stressed lately."
elif phq_total < 20 and gad_total < 20:
    user_msg = "I've been feeling down and anxious. It's hard to focus and relax."
else:
    user_msg = "I'm really struggling. I feel hopeless, anxious, and tired all the time."

# Generate response
response = empathy_pipe(
    f"User: {user_msg}\nAssistant:",
    max_length=150,
    num_return_sequences=1,
    pad_token_id=50256
)
bot_reply = response[0]['generated_text'].split("Assistant:")[-1].strip()

st.write(f"**Assistant:** {bot_reply}")


# ===========================
# Download Results
# ===========================
st.markdown("---")
if st.button("💾 Download My Results"):
    from datetime import datetime
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    results = f"""
    Mental Health Self-Assessment
    =============================
    
    Date: {now}
    
    PHQ-9 Depression Score: {phq_total}/27 → {phq_level}
    {phq_explain}

    GAD-7 Anxiety Score: {gad_total}/21 → {gad_level}
    {gad_explain}

    AI Message: {bot_reply}

    Disclaimer: This is not a medical diagnosis. Please consult a licensed mental health provider.
    """
    st.download_button(
        label="Click here to download",
        data=results,
        file_name="mental_health_results.txt",
        mime="text/plain"
    )


# ===========================
# Crisis Resources & Disclaimer
# ===========================
st.markdown("---")
st.subheader("🆘 Need Help?")
st.write("""
- **988 Suicide & Crisis Lifeline**: Call or text 988 (US)
- **Crisis Text Line**: Text HOME to 741741
- **International Help**: [Find a helpline](https://www.iasp.info/resources/Crisis_Centres/)
""")

st.markdown("---")
st.caption("""
⚠️ **Disclaimer**: This tool is for educational and supportive purposes only.  
It does not replace professional diagnosis or treatment. Always consult a licensed mental health provider.
""")