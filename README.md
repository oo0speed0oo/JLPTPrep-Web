# JLPTPrep Web 🇯🇵

A Flask web app for studying JLPT N5 and N4: vocabulary, kanji, verbs and grammar quizzes with **2,725 questions**, score tracking and a wrong-answer log. It is the web version of my JLPT study app, which I also built for [iPhone](https://github.com/oo0speed0oo/JLPTPrep) and [desktop](https://github.com/oo0speed0oo/JLPTPrep-Desktop).

**▶ [Try a browser copy](https://212english.com/portfolio/jlptprep-demo.html)** (same screens and the same questions; scores are not saved there) · **[Portfolio page](https://212english.com/portfolio/recruiter.html)**

| Pick a quiz | Pick a chapter | Answer | See the right answer | Results |
|---|---|---|---|---|
| ![Quiz list](docs/screenshots/home.jpg) | ![Chapters](docs/screenshots/chapters.jpg) | ![A question](docs/screenshots/quiz.jpg) | ![A wrong answer in red, the right one in green](docs/screenshots/wrong.jpg) | ![Results](docs/screenshots/results.jpg) |

## Features

- **7 quiz files, 2,725 questions:** JLPT practice (535), N4 and N5 verbs (1,059), N4 grammar (812), N5 grammar (238), N5 adjectives (27), vocabulary review (19), kanji (35).
- **Filter by unit and chapter,** then choose how many questions to answer.
- **Instant feedback:** the wrong answer shows red and the right one green.
- **Score tracking:** every result is saved to a CSV file with the date and time.
- **Wrong-answer log:** every missed question is saved so I can review it.
- **CSV-driven:** drop a new CSV file in `data/` and it appears in the menu. No code changes.
- **Phone-friendly** layout.

## Run it

```bash
git clone https://github.com/oo0speed0oo/JLPTPrep-Web.git
cd JLPTPrep-Web
pip install -r requirements.txt
python app.py
```

Open http://localhost:8081.

Options (environment variables): `JLPTPREP_SECRET_KEY` sets the session key. If you don't set it, a random key is made once and saved in `data/.secret_key`. `FLASK_DEBUG=1` turns on Flask's debug mode (off by default).

Your scores and wrong answers are written to `data/quiz_scores.csv` and `data/wrong_answers.csv` when you use the app. Both files are in `.gitignore`, so your own study history never goes into git.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

14 tests with Flask's test client, with no server or browser needed:
- every quiz CSV is checked for an empty question, an answer that is not A to D, or an empty correct choice;
- unit, chapter and limit filtering;
- answer scoring;
- a full quiz from start to results;
- unknown or path-like file names (`../app.py`) return 404.

## How it works

```
app.py                   Flask routes: pick quiz → unit → chapter → count → quiz → answer → results
quiz_logic.py            filters and shuffles questions, checks answers, keeps the score
question_loader.py       reads a quiz CSV into a list of questions
score_manager.py         writes each result to data/quiz_scores.csv
wrong_answer_manager.py  writes each missed question to data/wrong_answers.csv
passenger_wsgi.py        entry point for shared hosting with Passenger
templates/               Jinja2 pages (base, index, units, chapters, setup, quiz, answer, results)
data/*.csv               the questions
tests/                   pytest tests
```

The quiz state (questions, position, score) lives in the Flask session. Only files that are really in `data/` can be opened, so a made-up file name in the address gives a 404.

### CSV format

```csv
question_number,unit_number,chapter_number,question,choice_a,choice_b,choice_c,choice_d,answer
1,1,1,彼女は毎日___を勉強します。,日本語,英語,数学,音楽,A
```

## Deploying on shared hosting (Passenger)

1. Upload the files with your host's file manager or FTP.
2. Install Flask in the app folder: `pip install flask --target=.`
3. Keep `passenger_wsgi.py` in the app root. Passenger finds `application` there.
4. Set `JLPTPREP_SECRET_KEY` in your host's environment settings, or let the app make its own key.

## Ideas for later

- User accounts and a leaderboard
- Spaced repetition for the wrong-answer log

## Author

**Michael Placido**, English teacher turned developer in Saitama, Japan. [GitHub](https://github.com/oo0speed0oo) · [Portfolio](https://212english.com/portfolio/recruiter.html) · mpfx01@gmail.com
