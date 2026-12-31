"""Placement Prep Assistant: practise interview questions and get a rough overlap score."""
import random

import streamlit as st

import db
import matching

st.set_page_config(page_title="Placement Prep Assistant", page_icon="🎯", layout="centered")
db.init_db()


def login_screen():
    st.title("🎯 Placement Prep Assistant")
    st.caption("Practise SQL, Python and HR questions. Scores are a rough word-overlap check, not a grade.")
    tab_in, tab_up = st.tabs(["Log in", "Create account"])
    with tab_in:
        with st.form("login"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("Log in"):
                uid = db.check_login(u, p)
                if uid:
                    st.session_state.update(user_id=uid, username=u.strip())
                    st.rerun()
                st.error("Wrong username or password.")
    with tab_up:
        with st.form("signup"):
            u = st.text_input("Choose a username")
            p = st.text_input("Choose a password (6+ characters)", type="password")
            if st.form_submit_button("Create account"):
                ok, msg = db.create_user(u, p)
                (st.success if ok else st.error)(msg + (" Now log in." if ok else ""))


def pick_question(topic, difficulty):
    pool = db.get_questions(topic, difficulty)
    if not pool:
        return None
    seen = st.session_state.get("seen", set())
    fresh = [q for q in pool if q["id"] not in seen] or pool
    return random.choice(fresh)


def quiz_screen():
    with st.sidebar:
        st.write(f"Signed in as **{st.session_state.username}**")
        topic = st.selectbox("Topic", ["All"] + db.topics())
        difficulty = st.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"])
        if st.button("Log out"):
            st.session_state.clear()
            st.rerun()

    st.title("Practice")
    filt = (topic, difficulty)
    if st.session_state.get("filter") != filt:
        st.session_state.update(filter=filt, q=pick_question(*filt), result=None)

    q = st.session_state.get("q")
    if q is None:
        st.info("No questions match this filter.")
        return

    st.caption(f"{q['topic']} · {q['difficulty']}")
    st.subheader(q["question"])
    answer = st.text_area("Your answer", height=160, key=f"ans_{q['id']}")

    if st.button("Check my answer", type="primary"):
        if not answer.strip():
            st.warning("Type an answer first.")
        else:
            score, label, missing = matching.score_answer(answer, q["model_answer"], db.all_model_answers())
            db.save_attempt(st.session_state.user_id, q["id"], answer, score)
            st.session_state.result = (score, label, missing)
            st.session_state.setdefault("seen", set()).add(q["id"])

    if st.session_state.get("result"):
        score, label, missing = st.session_state.result
        st.metric("Rough overlap score", f"{score:.0f} / 100", label)
        st.caption(
            "This only measures how many of the model answer's words you used. "
            "It cannot tell whether your answer is correct."
        )
        if missing:
            st.write("Key terms in the model answer that you did not use: " + ", ".join(f"`{m}`" for m in missing))
        with st.expander("Show model answer"):
            st.write(q["model_answer"])
        if st.button("Next question"):
            st.session_state.update(q=pick_question(*filt), result=None)
            st.rerun()

    recent = db.recent_attempts(st.session_state.user_id, 5)
    if recent:
        st.divider()
        st.write("**Your last attempts**")
        for r in recent:
            st.write(f"- {r['topic']}: {r['question'][:60]}... — {r['score']:.0f}")


if "user_id" in st.session_state:
    quiz_screen()
else:
    login_screen()
