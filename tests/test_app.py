"""Tests for JLPTPrep-Web. Run from the project folder:  pytest
They use Flask's test client, so no server or browser is needed."""
import csv
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from app import app, get_quiz_files  # noqa: E402
from question_loader import load_questions  # noqa: E402
from quiz_logic import QuizLogic  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_quiz_files_are_found():
    files = get_quiz_files()
    assert len(files) >= 1
    assert "wrong_answers.csv" not in files and "quiz_scores.csv" not in files


@pytest.mark.parametrize("name", get_quiz_files())
def test_every_quiz_file_is_well_formed(name):
    questions = load_questions(os.path.join("data", name))
    assert questions, f"{name} has no questions"
    for i, q in enumerate(questions, start=2):  # row 1 is the header
        assert q["question"], f"{name} row {i}: empty question"
        assert q["answer"] in ("A", "B", "C", "D"), f"{name} row {i}: bad answer {q['answer']!r}"
        letter = "choice_" + q["answer"].lower()
        assert q[letter], f"{name} row {i}: the correct choice is empty"


def test_filtering_by_chapter_and_limit():
    name = get_quiz_files()[0]
    path = os.path.join("data", name)
    everything = QuizLogic(path)
    assert everything.total_questions == len(load_questions(path))
    assert QuizLogic(path, limit=3).total_questions == min(3, everything.total_questions)


def test_check_answer_scores_only_correct_answers():
    logic = QuizLogic(os.path.join("data", get_quiz_files()[0]), limit=2)
    correct = logic.get_current_question()["answer"]
    ok, _ = logic.check_answer(correct)
    assert ok and logic.score == 1
    wrong = "A" if correct != "A" else "B"
    ok, _ = logic.check_answer(wrong)
    assert not ok and logic.score == 1


def test_home_page_lists_the_quizzes(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"JLPTPrep" in r.data


def test_unknown_or_path_like_file_names_are_refused(client):
    assert client.get("/units/nope.csv").status_code == 404
    assert client.get("/setup/..%2Fapp.py").status_code == 404


def test_full_quiz_flow(client, tmp_path, monkeypatch):
    import score_manager, wrong_answer_manager
    monkeypatch.setattr(score_manager, "SCORE_FILENAME", str(tmp_path / "scores.csv"))
    monkeypatch.setattr(wrong_answer_manager, "WRONG_ANSWER_FILE", str(tmp_path / "wrong.csv"))
    monkeypatch.setattr(wrong_answer_manager.WrongAnswerManager.__init__, "__defaults__", (str(tmp_path / "wrong.csv"),))
    name = get_quiz_files()[0]
    r = client.post("/quiz/start", data={"filename": name, "limit": "2"})
    assert r.status_code == 302
    for _ in range(2):
        page = client.get("/quiz")
        assert page.status_code == 200
        client.post("/quiz/answer", data={"choice": "A"})
    results = client.get("/results")
    assert results.status_code == 200
    assert (tmp_path / "scores.csv").exists()


def test_bad_limit_does_not_crash(client):
    name = get_quiz_files()[0]
    assert client.post("/quiz/start", data={"filename": name, "limit": "abc"}).status_code == 302
