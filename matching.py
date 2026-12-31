"""Rough answer scoring with TF-IDF and cosine similarity.

This measures how much of the model answer's vocabulary a typed answer uses.
It does NOT check whether the answer is correct: a wrong answer that reuses the
right words can score well, and a correct answer in different words can score low.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Cosine scores for short answers rarely reach 1.0, so the bands are set lower.
BANDS = [(0.45, "Good overlap"), (0.25, "Partial overlap"), (0.0, "Low overlap")]


def _vectorizer(corpus):
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, lowercase=True)
    vec.fit(corpus)
    return vec


def score_answer(answer, model_answer, corpus=None):
    """Return (score 0-100, label, missing_keywords).

    corpus: other texts (e.g. every model answer) used only to learn which words
    are common, so generic words count for less. The score compares `answer`
    with `model_answer`.
    """
    answer = (answer or "").strip()
    if not answer:
        return 0.0, BANDS[-1][1], []
    texts = list(corpus or []) + [model_answer, answer]
    vec = _vectorizer(texts)
    m, a = vec.transform([model_answer]), vec.transform([answer])
    sim = float(cosine_similarity(m, a)[0, 0])
    score = round(sim * 100, 1)
    label = next(name for cut, name in BANDS if sim >= cut)
    return score, label, missing_keywords(answer, model_answer, vec)


def missing_keywords(answer, model_answer, vec, top=6):
    """Highest-weighted single words of the model answer that the answer lacks."""
    terms = vec.get_feature_names_out()
    weights = vec.transform([model_answer]).toarray()[0]
    have = set(vec.build_analyzer()(answer))
    ranked = sorted(range(len(terms)), key=lambda i: -weights[i])
    out = []
    for i in ranked:
        if weights[i] <= 0:
            break
        t = terms[i]
        if " " in t or t in have:
            continue
        out.append(t)
        if len(out) == top:
            break
    return out
