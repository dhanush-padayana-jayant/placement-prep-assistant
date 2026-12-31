# Placement Prep Assistant

A small web app for practising placement-interview questions. You log in, get a SQL, Python or HR question, type your answer, and see a **rough word-overlap score** against a model answer.

Built with Python, Streamlit, SQLite and scikit-learn. It grows out of an earlier chatbot project (MegaBot).

**Live demo:** https://placement-prep-assistant.onrender.com

> It runs on Render's free tier. After a period of inactivity it sleeps, and the first load can take about a minute. The database is stored on the instance's own disk, which is wiped whenever the service restarts or redeploys, so **accounts and attempts do not persist**. Use a throwaway username and password. A persistent database is planned.

## What works now (stages 1 and 2)

- **Question bank in SQLite:** 34 questions (12 SQL, 12 Python, 10 HR) with easy/medium/hard labels and a short model answer for each. Loaded on first run; adding questions to `questions_data.py` adds them on the next start.
- **Accounts:** sign up and log in. Passwords are salted and hashed (PBKDF2-SHA256), never stored as text.
- **Quiz screen:** filter by topic and difficulty, answer, see the score, the key terms you left out, and the model answer. Every attempt is saved for the progress dashboard planned in stage 3.
- **Answer matching:** TF-IDF (unigrams and bigrams, English stop words removed) plus cosine similarity between your answer and the model answer.

## Read this before trusting a score

The score measures **how many of the model answer's words you used**. It does **not** check whether your answer is correct.

- A wrong answer that reuses the right words can score well. `test_known_limit_same_words_wrong_meaning_still_scores_high` in the tests shows this on purpose.
- A correct answer in different words can score low.
- The bands (Good / Partial / Low overlap) are rough cut-offs I picked by trying answers, not a validated scale.

Treat it as a nudge to check which key terms you forgot, then read the model answer yourself.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q        # 11 tests
```

The database file `prep.db` is created next to `app.py` (set `PREP_DB` to change the path).

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit screens: login, sign-up, quiz |
| `db.py` | SQLite schema, users, questions, attempts |
| `matching.py` | TF-IDF / cosine scoring and missing-keyword list |
| `questions_data.py` | The question bank |
| `test_app_logic.py` | Tests for storage, login and scoring |

## Roadmap

1. ~~Question bank, login, quiz screen~~
2. ~~Answer matching~~
3. Progress dashboard: scores by topic and weak areas (SQL joins and `GROUP BY`)
4. Resume matcher: compare a resume with a job description and list missing keywords
5. ~~Deploy online~~ (done on Render free tier; persistent storage still to do)

## Limitations

- Model answers are my own short summaries. They are good for revision, not the only valid answers.
- The live demo has no persistent storage (see the note at the top), so data resets on restart.
- `render.yaml` describes the free Render service. The live one was created from the dashboard using the same commands.
- Accounts are for personal practice. There is no password reset, email check or rate limiting, so do not reuse a real password.
