import time, json
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from skillbridge.services.question_service import get_questions, generate_with_ai, load_bank
from skillbridge.services.storage_service import save_result, leaderboard, read_results
from skillbridge.utils.helpers import score_answers, topic_summary
from skillbridge.services.career_service import recommend_careers

st.set_page_config(page_title="SkillBridge AI | MCQ Lab", page_icon="🎓", layout="wide")
st.markdown("""
<style>
.stApp {background:#f5f7fb}
.block-container {max-width:1180px;padding-top:1.5rem}
[data-testid="stMetric"] {background:white;border:1px solid #e5eaf2;padding:14px;border-radius:14px}
div.stButton>button,div.stDownloadButton>button {border-radius:10px;font-weight:600}
.skill-card {background:white;border:1px solid #e7ebf2;border-radius:14px;padding:16px}
</style>
""", unsafe_allow_html=True)

BANK = load_bank()
TOPICS = ["All topics"] + sorted({q["topic"] for q in BANK})
LEVELS = ["Easy", "Medium", "Hard"]
if "quiz_state" not in st.session_state:
    st.session_state.quiz_state = "setup"
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "quiz_result" not in st.session_state:
    st.session_state.quiz_result = None
if "quiz_deadline" not in st.session_state:
    st.session_state.quiz_deadline = None
if "quiz_config" not in st.session_state:
    st.session_state.quiz_config = {}
if "student_name" not in st.session_state:
    st.session_state.student_name = "Learner"

def begin_quiz(questions, config):
    st.session_state.quiz_questions = questions
    st.session_state.quiz_answers = {}
    st.session_state.quiz_result = None
    st.session_state.quiz_config = config
    st.session_state.quiz_deadline = time.time() + config["minutes"]*60 if config["timed"] else None
    st.session_state.quiz_state = "exam"

def finish_quiz(timeout=False):
    result = score_answers(st.session_state.quiz_questions, st.session_state.quiz_answers)
    result["topics"] = topic_summary(result["rows"])
    result["timeout"] = timeout
    result["mode"] = st.session_state.quiz_config.get("mode","Practice")
    result["source"] = st.session_state.quiz_config.get("source","Predefined")
    result["name"] = st.session_state.student_name or "Learner"
    result["topic_filter"] = st.session_state.quiz_config.get("topic","All topics")
    st.session_state.quiz_result = result
    st.session_state.quiz_state = "result"
    save_result({k:v for k,v in result.items() if k != "rows"})

with st.sidebar:
    st.title("🎓 SkillBridge AI")
    st.caption("MCQ Practice & Exam Center")
    page = st.radio("Navigation", ["Overview", "Take an MCQ", "Performance", "Leaderboard", "Question Bank", "Career Recommendation"])
    st.divider()
    st.session_state.student_name = st.text_input("Learner name", st.session_state.student_name, max_chars=40)
    st.caption("No database. Quiz history and leaderboard are stored in local JSON files.")

st.title("SkillBridge AI")
st.caption("Practice smarter · Test your knowledge · Track your progress")
if page == "Overview":
    results = read_results()
    attempts = len(results)
    avg = round(sum(r.get("percentage",0) for r in results)/attempts,1) if attempts else 0
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Question bank",len(BANK))
    c2.metric("Topics",len(set(q["topic"] for q in BANK)))
    c3.metric("Saved attempts",attempts)
    c4.metric("Average score",f"{avg}%")
    st.subheader("Your learning workflow")
    a,b,c = st.columns(3)
    with a:
        st.markdown("### 1 · Practice")
        st.write("Choose a topic and difficulty. Practise without a timer and learn from explanations.")
    with b:
        st.markdown("### 2 · Exam")
        st.write("Start a timed test with randomized questions and answer choices.")
    with c:
        st.markdown("### 3 · Improve")
        st.write("Review accuracy, topic performance, attempt history and leaderboard.")
    st.info("AI question generation is optional and requires an OPENAI_API_KEY. Predefined questions work without an API key.")

elif page == "Take an MCQ":
    st.header("MCQ Practice & Examination")
    if st.session_state.quiz_state == "exam":
        questions = st.session_state.quiz_questions
        config = st.session_state.quiz_config
        if config.get("timed") and st.session_state.quiz_deadline:
            remaining = max(0, int(st.session_state.quiz_deadline-time.time()))
            mm,ss = divmod(remaining,60)
            st.warning(f"Time remaining: **{mm:02d}:{ss:02d}**")
            try:
                from streamlit_autorefresh import st_autorefresh
                st_autorefresh(interval=1000, key="exam_timer_refresh")
            except ImportError:
                st.caption("Install streamlit-autorefresh for a live countdown refresh.")
            if remaining <= 0:
                finish_quiz(timeout=True)
                st.rerun()
        st.write(f"**{config.get('mode')}** · {len(questions)} questions · {config.get('difficulty')} · {config.get('topic')}")
        with st.form("quiz_answer_form"):
            for idx,q in enumerate(questions,1):
                st.markdown(f"#### Q{idx}. {q['question']}")
                current = st.session_state.quiz_answers.get(q["id"])
                options = ["— Select an answer —"] + q["options"]
                selected = st.radio("Choose one", options, index=options.index(current) if current in options else 0,
                                   key="answer_"+q["id"], label_visibility="collapsed")
                if selected != options[0]:
                    st.session_state.quiz_answers[q["id"]] = selected
                else:
                    st.session_state.quiz_answers.pop(q["id"],None)
                st.divider()
            submitted = st.form_submit_button("Submit examination" if config.get("mode")=="Exam" else "Finish practice", type="primary")
        if submitted:
            finish_quiz(timeout=False)
            st.rerun()
        if st.button("Cancel and return to setup"):
            st.session_state.quiz_state="setup"
            st.rerun()
    elif st.session_state.quiz_state == "result":
        r = st.session_state.quiz_result
        st.subheader("Your result")
        c1,c2,c3 = st.columns(3)
        c1.metric("Score",f"{r['score']} / {r['total']}")
        c2.metric("Accuracy",f"{r['percentage']}%")
        c3.metric("Correct answers",r["score"])
        if r.get("timeout"):
            st.warning("Time expired. Your answers were submitted automatically.")
        if r["percentage"] >= 80: st.success("Great work! Review any missed questions to reinforce learning.")
        elif r["percentage"] >= 50: st.info("Good progress. Review explanations and practise weaker topics.")
        else: st.warning("Keep practising. Focus on the explanations and repeat this topic.")
        st.subheader("Answer review")
        for idx,row in enumerate(r["rows"],1):
            with st.expander(f"{'✅' if row['is_correct'] else '❌'} Q{idx}. {row['question']}"):
                st.write("**Your answer:**",row["chosen"] or "Not answered")
                st.write("**Correct answer:**",row["answer"])
                st.write("**Explanation:**",row["explanation"])
        st.subheader("Topic accuracy")
        topic_df = pd.DataFrame([{"Topic":t,"Accuracy":v["accuracy"],"Correct":v["correct"],"Total":v["total"]} for t,v in r["topics"].items()])
        if not topic_df.empty:
            st.dataframe(topic_df,use_container_width=True,hide_index=True)
        if st.button("Retake / new quiz",type="primary"):
            st.session_state.quiz_state="setup"
            st.rerun()
    else:
        st.session_state.student_name = st.text_input("Name for local score history",st.session_state.student_name,max_chars=40)
        topic = st.selectbox("Topic",TOPICS)
        difficulty = st.selectbox("Difficulty",["All levels"]+LEVELS)
        mode = st.radio("Mode",["Practice","Exam"],horizontal=True)
        source = st.radio("Question source",["Predefined","AI-generated"],horizontal=True)
        count = st.slider("Number of questions",min_value=5,max_value=20,value=10,step=5)
        timed = mode=="Exam"
        minutes = st.slider("Time limit (minutes)",min_value=1,max_value=60,value=max(5,count),disabled=not timed)
        st.caption("Questions and answer options are shuffled each attempt. Exam timer begins when you start.")
        if source=="AI-generated":
            st.caption("AI generation requires OPENAI_API_KEY and the optional OpenAI package.")
        if st.button("Start quiz",type="primary",use_container_width=True):
            try:
                if source=="AI-generated":
                    ai_topic = topic if topic!="All topics" else "general programming and IT fundamentals"
                    ai_level = difficulty if difficulty!="All levels" else "Medium"
                    questions = generate_with_ai(ai_topic,ai_level,count)
                else:
                    questions = get_questions(topic,difficulty,count,source)
                if len(questions)<5:
                    st.error(f"Only {len(questions)} questions match. Choose another topic or difficulty.")
                else:
                    begin_quiz(questions,{"mode":mode,"source":source,"topic":topic,"difficulty":difficulty,
                                         "timed":timed,"minutes":minutes})
                    st.rerun()
            except Exception as exc:
                st.error(str(exc))

elif page == "Performance":
    st.header("Performance Analytics")
    records = read_results()
    if not records:
        st.info("No saved quiz attempts yet. Complete a quiz to see your analytics.")
    else:
        df = pd.DataFrame([{"Attempt":i+1,"Date":r.get("saved_at","")[:10],"Score %":r.get("percentage",0),
                            "Correct":r.get("score",0),"Questions":r.get("total",0),"Topic":r.get("topic_filter","All topics"),
                            "Mode":r.get("mode","Practice")} for i,r in enumerate(records)])
        c1,c2,c3 = st.columns(3)
        c1.metric("Attempts",len(df))
        c2.metric("Best score",f"{df['Score %'].max()}%")
        c3.metric("Latest score",f"{df['Score %'].iloc[-1]}%")
        st.plotly_chart(px.line(df,x="Attempt",y="Score %",markers=True,title="Score trend"),use_container_width=True)
        st.dataframe(df.iloc[::-1],use_container_width=True,hide_index=True)
        st.download_button("Export attempt history (CSV)",df.to_csv(index=False),"skillbridge_attempt_history.csv","text/csv")

elif page == "Leaderboard":
    st.header("Local Leaderboard")
    board = leaderboard()
    if not board:
        st.info("Leaderboard will appear after the first quiz attempt.")
    else:
        table = pd.DataFrame([{"Rank":i+1,"Learner":r.get("name","Learner"),"Best accuracy":f"{r.get('percentage',0)}%",
                               "Score":f"{r.get('score',0)}/{r.get('total',0)}","Mode":r.get("mode","")} for i,r in enumerate(board)])
        st.dataframe(table,use_container_width=True,hide_index=True)
        st.caption("Scores are stored on this computer in a JSON file. This is not a secure multi-user leaderboard.")

elif page == "Question Bank":
    st.header("Predefined Question Bank")
    bank_df = pd.DataFrame([{"Topic":q["topic"],"Difficulty":q["difficulty"],"Question":q["question"]} for q in BANK])
    f1,f2 = st.columns(2)
    topic_filter = f1.selectbox("Filter topic",TOPICS)
    level_filter = f2.selectbox("Filter difficulty",["All levels"]+LEVELS)
    if topic_filter!="All topics": bank_df=bank_df[bank_df["Topic"]==topic_filter]
    if level_filter!="All levels": bank_df=bank_df[bank_df["Difficulty"]==level_filter]
    st.dataframe(bank_df,use_container_width=True,hide_index=True)
    st.download_button("Download question bank (JSON)",json.dumps(BANK,indent=2),"question_bank.json","application/json")


elif page == "Career Recommendation":
    st.header("Career Recommendation")
    st.write("Choose the skills you already have and the work you enjoy. SkillBridge AI will rank career pathways using your choices and saved MCQ topic performance.")
    skill_options = ["Python", "Java", "SQL", "HTML", "CSS", "JavaScript", "Data structures", "Problem solving", "Statistics", "Data visualization", "Machine learning", "Excel", "Git", "Debugging", "Database design", "Testing", "Attention to detail", "UI/UX", "Creativity", "Communication", "User research", "Data analysis", "Data modelling"]
    interest_options = ["Coding", "Building applications", "Building websites", "Working with data", "Problem solving", "Research", "AI and machine learning", "Designing user experiences", "Creativity", "Communication", "Finding and fixing issues", "Testing software", "Organizing information"]
    with st.form("career_assessment_form"):
        chosen_skills = st.multiselect("Skills you have or are learning", skill_options, help="Select all that apply. You can select beginner-level skills too.")
        chosen_interests = st.multiselect("What kind of work interests you?", interest_options)
        submitted_career = st.form_submit_button("Find suitable careers", type="primary")
    if submitted_career:
        records = read_results()
        topic_accuracy = {}
        for record in records:
            for topic_name, topic_data in (record.get("topics") or {}).items():
                topic_accuracy.setdefault(topic_name, {"correct": 0, "total": 0})
                topic_accuracy[topic_name]["correct"] += topic_data.get("correct", 0)
                topic_accuracy[topic_name]["total"] += topic_data.get("total", 0)
        for topic_name, values in topic_accuracy.items():
            values["accuracy"] = round(values["correct"] / values["total"] * 100, 1) if values["total"] else 0
        recommendations = recommend_careers(chosen_skills, chosen_interests, topic_accuracy)
        st.session_state.career_recommendations = recommendations
        st.session_state.career_assessed = True
    if st.session_state.get("career_assessed"):
        recommendations = st.session_state.get("career_recommendations", [])
        st.subheader("Your career matches")
        st.caption("These are learning suggestions, not a guaranteed job or professional career assessment.")
        for rank, career in enumerate(recommendations[:5], 1):
            with st.expander(f"{rank}. {career['title']} — {career['match']}% match", expanded=(rank == 1)):
                st.write(career["description"])
                st.progress(career["match"] / 100, text=f"Estimated match: {career['match']}%")
                st.caption("Recommendation basis: " + career["basis"])
                if career["matched_skills"]:
                    st.write("**Skills you selected that match:** " + ", ".join(career["matched_skills"]))
                if career["skills_to_build"]:
                    st.write("**Skills to develop:** " + ", ".join(career["skills_to_build"]))
                st.write("**Suggested beginner roadmap**")
                for step_num, step in enumerate(career["roadmap"], 1):
                    st.write(f"{step_num}. {step}")
        if not read_results():
            st.info("Complete MCQ quizzes in Python, SQL, Web Development, Data Structures or Machine Learning to include your topic performance in future recommendations.")

st.divider()
st.caption("SkillBridge AI · Local JSON storage · No database · Educational practice tool")
