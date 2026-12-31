import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import db  # noqa: E402
import matching  # noqa: E402
from questions_data import QUESTIONS  # noqa: E402


@pytest.fixture()
def path(tmp_path):
    p = str(tmp_path / "t.db")
    db.init_db(p)
    return p


def test_bank_loads_three_topics_and_is_idempotent(path):
    db.init_db(path)  # second run must not duplicate
    assert len(db.get_questions(path=path)) == len(QUESTIONS)
    assert db.topics(path) == ["HR", "Python", "SQL"]


def test_every_question_has_text_and_unique_question(path):
    qs = [q[2] for q in QUESTIONS]
    assert len(qs) == len(set(qs))
    assert all(q[3].strip() and q[0] in ("SQL", "Python", "HR") for q in QUESTIONS)


def test_filtering(path):
    assert all(q["topic"] == "SQL" for q in db.get_questions("SQL", path=path))
    assert all(q["difficulty"] == "Easy" for q in db.get_questions(difficulty="Easy", path=path))


def test_signup_and_login(path):
    assert db.create_user("dhanush", "secret1", path)[0]
    assert db.check_login("dhanush", "secret1", path) is not None
    assert db.check_login("dhanush", "wrong", path) is None
    assert db.check_login("nobody", "secret1", path) is None


def test_signup_rules(path):
    assert not db.create_user("ab", "secret1", path)[0]
    assert not db.create_user("good_name", "123", path)[0]
    assert db.create_user("same", "secret1", path)[0]
    assert not db.create_user("same", "other12", path)[0]


def test_password_is_not_stored_in_plain_text(path):
    db.create_user("dhanush", "secret1", path)
    with db.connect(path) as c:
        row = c.execute("SELECT * FROM users").fetchone()
    assert "secret1" not in tuple(row)


def test_attempts_saved_and_listed(path):
    db.create_user("user1", "secret1", path)
    uid = db.check_login("user1", "secret1", path)
    q = db.get_questions(path=path)[0]
    db.save_attempt(uid, q["id"], "my answer", 42.0, path)
    rows = db.recent_attempts(uid, path=path)
    assert len(rows) == 1 and rows[0]["score"] == 42.0


def test_model_answer_scores_near_top_and_empty_scores_zero():
    q = QUESTIONS[0]
    corpus = [x[3] for x in QUESTIONS]
    top, _, _ = matching.score_answer(q[3], q[3], corpus)
    assert top > 95
    assert matching.score_answer("", q[3], corpus)[0] == 0


def test_relevant_answer_beats_unrelated_answer():
    q = QUESTIONS[0]  # WHERE vs HAVING
    corpus = [x[3] for x in QUESTIONS]
    good, _, _ = matching.score_answer(
        "WHERE filters rows before grouping, HAVING filters groups after GROUP BY and can use aggregates like COUNT.",
        q[3], corpus)
    off, _, _ = matching.score_answer("I like cricket and long walks on the beach.", q[3], corpus)
    assert good > off + 20


def test_missing_keywords_lists_unused_terms():
    q = QUESTIONS[0]
    corpus = [x[3] for x in QUESTIONS]
    _, _, missing = matching.score_answer("WHERE filters rows.", q[3], corpus)
    assert missing and "where" not in missing


def test_known_limit_same_words_wrong_meaning_still_scores_high():
    """Documents the limitation: overlap is not correctness."""
    q = QUESTIONS[0]
    corpus = [x[3] for x in QUESTIONS]
    swapped = ("HAVING filters individual rows before grouping happens. WHERE filters groups after GROUP BY, "
               "so WHERE can use aggregate functions such as COUNT, SUM or AVG.")
    score, _, _ = matching.score_answer(swapped, q[3], corpus)
    assert score > 50
