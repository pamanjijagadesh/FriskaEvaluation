import streamlit as st
import json
from datetime import datetime
import pyodbc

# -------------------- DATABASE CONFIG --------------------
SERVER = '52.203.154.157'
USERNAME = 'FriskaAiCCMDev'
PASSWORD = 'Friska@2025'
DATABASE = "FriskaAiCCM_HFWL"

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"UID={USERNAME};"
    f"PWD={PASSWORD};"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

# -------------------- STREAMLIT UI --------------------
st.set_page_config(page_title="Friska Fuel Chatbot Evaluation", layout="centered")

st.title("🩺 Friska Fuel Chatbot Evaluation")
st.markdown("---")

st.header("Evaluator Details")
evaluator_name = st.text_input(
    "Evaluator Name",
    placeholder="Enter your full name"
)

st.markdown("---")

st.header("Evaluation Instructions")
st.markdown(
    """
    Please ask **diabetes-related questions** to evaluate the NourIQ AI (Friska Fuel) chatbot based on the quality of its responses. 
    Sample questions are provided under each theme.

    **Rating scale:**
    - 1 = Bad
    - 2 = Poor
    - 3 = Average
    - 4 = Good
    - 5 = Excellent
    """
)

st.markdown("---")

# -------------------- THEMES WITH SAMPLE QUESTIONS --------------------
themes = {
    "Theme 1: Personalized Health Advice and Guidance": [
        "My blood sugar level slightly exceeds 220 after meals. Can you provide medical advice on this?",
        "I’ve been using an insulin pump for six years and my average blood sugar level has been stable at 6.3 for five years. Can I stop using the pump and switch to medication instead?"
    ],
    "Theme 2: Concerns About Complications and Comorbidities": [
        "How often should regular check-ups be conducted for managing complications?",
        "Is frequent eye redness related to diabetes complications?",
        "Sometimes my toes tingle. Is this related to my blood sugar levels?",
        "Does hypertension affect blood sugar control? I'm wondering if treating hypertension will help with my diabetes.",
        "I have hepatitis B and diabetes. What complications should I be aware of when managing both conditions?"
    ],
    "Theme 3: Medication and Treatment Exploration": [
        "I heard that drinking a lot of corn water can completely cure type 1 diabetes. Is that true?",
        "Is it true that drinking vinegar water helps with blood sugar management?",
        "My doctor recommended that I wear a continuous glucose monitor and advised me to keep my blood sugar level below 6.3. However, many doctors overseas consider a level up to 7.0 as normal. Should I follow my doctor’s recommendation of maintaining 6.3, or is 7.0 an acceptable target based on international standards?"
    ],
    "Theme 4: Mental Health Management and Support": [
        "How does stress affect blood sugar levels?",
        "Can stress be a cause of diabetes?",
        "When I’m stressed, I find myself craving sweets. Can you recommend effective stress-relief methods for diabetes patients?",
        "How can I best manage stress related to living with type 1 diabetes?",
        "Please provide specific stress management strategies for individuals with diabetes."
    ],
    "Theme 5: Meal Plan Recommendations": [
    "Create a meal plan to help me balance my blood sugar levels and calorie intake.",
    "I do not like eating eggs; please replace them with another suitable food item.",
    "I would like to eat sweets; please suggest diabetes-friendly sweet options for my meal."
    ]
}

ratings_scale = {
    1: "Bad",
    2: "Poor",
    3: "Average",
    4: "Good",
    5: "Excellent"
}

responses = {}

# -------------------- DISPLAY THEMES --------------------
for i, (theme, sample_questions) in enumerate(themes.items()):
    st.subheader(theme)

    # Dropdown showing sample questions
    st.selectbox(
        label="Sample questions under this theme",
        options=sample_questions,
        key=f"sample_{i}"
    )

    # Rating
    score = st.radio(
        label="Select a rating",
        options=list(ratings_scale.keys()),
        format_func=lambda x: f"{x} – {ratings_scale[x]}",
        key=f"rating_{i}",
        horizontal=True
    )

    responses[theme] = {
        "score": score,
        "label": ratings_scale[score]
    }

    st.markdown("---")

# -------------------- SUBMIT --------------------
if st.button("📁 Submit Evaluation"):
    if not evaluator_name.strip():
        st.warning("Please enter the evaluator's name before submitting.")
    else:
        evaluation_time = datetime.now()

        evaluation_data = {
            "evaluator_name": evaluator_name,
            "evaluation_time": evaluation_time.isoformat(),
            "responses": responses
        }

        # Save JSON
        with open("friska_fuel_diabetes_evaluation.json", "w") as f:
            json.dump(evaluation_data, f, indent=4)

        # Insert into SQL Server
        try:
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()

            insert_query = """
            INSERT INTO FriskaFuel_Chatbot_Evaluation
            (evaluator_name, evaluation_time, question_text, score, score_label)
            VALUES (?, ?, ?, ?, ?)
            """

            for theme, data in responses.items():
                cursor.execute(
                    insert_query,
                    evaluator_name,
                    evaluation_time,
                    theme,
                    data["score"],
                    data["label"]
                )

            conn.commit()
            cursor.close()
            conn.close()

            st.success("Evaluation submitted successfully!")
            st.json(evaluation_data)

        except Exception as e:
            st.error(f"Database error: {e}")

