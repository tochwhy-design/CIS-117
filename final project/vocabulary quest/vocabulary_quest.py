#!/usr/bin/env python3
# Vocabulary Quest
# Learn Spanish or Chinese, take a quiz, and save your results.

from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tkinter as tk
from urllib.error import HTTPError
from urllib.request import Request, urlopen


DATABASE = Path(__file__).with_name("vocabulary_quest.sqlite3")
MODEL = "gemini-3.5-flash-lite"


def ask_gemini(prompt, count):
    """Send a prompt to Gemini and return the list in its JSON reply."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise ValueError("Set GEMINI_API_KEY in your terminal, then reopen the app.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    request = Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )

    try:
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
    except HTTPError as error:
        code = error.code
        error.close()
        if code == 503:
            raise ValueError("Gemini is busy. Click the button again in a few minutes.") from None
        raise ValueError(f"Gemini returned HTTP {code}. Check your API key and model access.") from None
    except OSError:
        raise ValueError("Could not reach Gemini. Check your connection and try again.") from None

    parts = data["candidates"][0]["content"]["parts"]
    reply = ""
    for part in parts:
        if not part.get("thought"):
            reply += part.get("text", "")
    items = json.loads(reply)["items"]
    if not isinstance(items, list) or len(items) != count:
        raise ValueError(f"Gemini should return {count} items. Try again.")
    return items


def make_words(language, topic):
    """Ask for ten words with English meanings and example sentences."""
    target = "Mandarin Chinese using simplified characters" if language == "Chinese" else language
    prompt = (
        f"Write 10 different beginner words in {target} on the topic {json.dumps(topic)}. "
        'Return JSON as {"items": [...]} with 10 word objects. Each object needs four text '
        "fields: word, translation, sentence, sentence_translation. Write word and sentence "
        "in the target language. Use the word in the sentence. Write both translations in English."
    )
    words = ask_gemini(prompt, 10)
    for entry in words:
        for field in ("word", "translation", "sentence", "sentence_translation"):
            if not isinstance(entry[field], str) or not entry[field].strip():
                raise ValueError("Gemini returned an incomplete word. Try again.")
    return words


def make_quiz(language, words):
    """Ask Gemini for five multiple-choice questions from the lesson."""
    prompt = (
        f"Write five multiple-choice questions in English for this {language} lesson. "
        'Return JSON as {"items": [...]} with five question objects. Each object needs '
        "word, prompt, choices and answer_index. Copy the tested word from the lesson. "
        "Use translation or fill-in-the-blank questions. Give four choices and give "
        f"answer_index as 0, 1, 2 or 3. Lesson: {json.dumps(words, ensure_ascii=False)}"
    )
    questions = ask_gemini(prompt, 5)
    lesson_words = [entry["word"] for entry in words]
    for question in questions:
        choices = question["choices"]
        index = question["answer_index"]
        if question["word"] not in lesson_words or not isinstance(choices, list) or len(choices) != 4:
            raise ValueError("Gemini returned a question that does not match the lesson. Try again.")
        if type(index) is not int or index not in (0, 1, 2, 3):
            raise ValueError("Gemini returned an invalid answer. Try again.")
    return questions


def open_database(path):
    """Open SQLite and create the sessions table on the first run."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            language TEXT NOT NULL,
            topic TEXT NOT NULL,
            words TEXT NOT NULL,
            score INTEGER,
            total INTEGER,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    return db


def format_words(words):
    """Make readable text from a list of vocabulary dictionaries."""
    lines = []
    for number, entry in enumerate(words, 1):
        lines.append(f'{number}. {entry["word"]} — {entry["translation"]}')
        lines.append(entry["sentence"])
        lines.append(entry["sentence_translation"])
        lines.append("")
    return "\n".join(lines)


class Window:
    """Make the Tkinter window and connect each button to a function."""

    def __init__(self, window, db):
        """Lay out the labels, entries, buttons, and output box with grid."""
        self.window = window
        self.db = db
        self.language = "Spanish"
        self.words = []
        self.questions = []
        self.quiz_result = ""
        window.title("Vocabulary Quest")
        window.columnconfigure(2, weight=1)
        window.rowconfigure(5, weight=1)

        self.language_label = tk.Label(window, text="Language: Spanish")
        self.language_label.grid(row=0, column=0, columnspan=3, sticky="w", padx=12, pady=(12, 0))
        tk.Button(window, text="Spanish", command=self.choose_spanish).grid(
            row=1, column=0, sticky="w", padx=12,
        )
        tk.Button(window, text="Chinese", command=self.choose_chinese).grid(
            row=1, column=1, sticky="w",
        )
        tk.Label(window, text="Enter a topic (Food, Travel, School…)").grid(
            row=2, column=0, columnspan=3, sticky="w", padx=12, pady=(10, 0),
        )
        self.topic_entry = tk.Entry(window, width=28)
        self.topic_entry.insert(0, "Food")
        self.topic_entry.grid(row=3, column=0, columnspan=2, sticky="w", padx=12)

        tk.Button(window, text="Generate 10 words", command=self.handle_click).grid(
            row=4, column=0, sticky="w", padx=12, pady=8,
        )
        self.quiz_button = tk.Button(window, text="Start quiz", command=self.start_quiz, state="disabled")
        self.quiz_button.grid(row=4, column=1, sticky="w")
        tk.Button(window, text="Show history", command=self.show_history).grid(
            row=4, column=2, sticky="w", padx=8,
        )
        self.output = tk.Text(window, width=78, height=24, wrap="word", state="disabled")
        self.output.grid(row=5, column=0, columnspan=3, sticky="nsew", padx=12)

        tk.Label(window, text="Quiz answers (e.g. 1 2 3 4 1)").grid(
            row=6, column=0, columnspan=3, sticky="w", padx=12, pady=(8, 0),
        )
        self.answer_entry = tk.Entry(window, width=23, state="disabled")
        self.answer_entry.grid(row=7, column=0, sticky="w", padx=12)
        self.submit_button = tk.Button(
            window, text="Submit answers", command=self.submit_answers, state="disabled",
        )
        self.submit_button.grid(row=7, column=1, sticky="w")
        self.status = tk.Label(window, text="Choose a language and enter a topic.", anchor="w", wraplength=560)
        self.status.grid(row=8, column=0, columnspan=3, sticky="ew", padx=12, pady=8)

    def choose_spanish(self):
        """Select Spanish for the next lesson."""
        self.language = "Spanish"
        self.language_label.config(text="Language: Spanish")

    def choose_chinese(self):
        """Select Chinese for the next lesson."""
        self.language = "Chinese"
        self.language_label.config(text="Language: Chinese")

    def show_text(self, text):
        """Replace the contents of the output box."""
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.config(state="disabled")
        self.output.see("1.0")

    def handle_click(self):
        """Generate a lesson, save it in SQLite, and display its words."""
        language = self.language
        topic = self.topic_entry.get().strip()
        if not topic:
            self.status.config(text="Enter a topic.")
            return
        self.status.config(text="Waiting for Gemini…")
        self.window.update_idletasks()
        try:
            words = make_words(language, topic)
            with self.db:
                record = self.db.execute(
                    "INSERT INTO sessions (language, topic, words) VALUES (?, ?, ?)",
                    (language, topic, json.dumps(words, ensure_ascii=False)),
                )
        except ValueError as error:
            self.status.config(text=str(error))
            return
        except (KeyError, TypeError, IndexError, AttributeError):
            self.status.config(text="Gemini returned incomplete vocabulary. Try again.")
            return
        except sqlite3.Error:
            self.status.config(text="Could not save the lesson.")
            return

        self.words = words
        self.lesson_language = language
        self.session_id = record.lastrowid
        self.questions = []
        self.quiz_result = ""
        self.quiz_button.config(state="normal")
        self.answer_entry.config(state="normal")
        self.answer_entry.delete(0, "end")
        self.answer_entry.config(state="disabled")
        self.submit_button.config(state="disabled")
        self.show_text(f"{language} / {topic}\n\n{format_words(words)}")
        self.status.config(text="Vocabulary saved. Review the words, then click Start quiz.")

    def start_quiz(self):
        """Ask Gemini for five questions and display their numbered choices."""
        if self.quiz_result:
            self.show_text(self.quiz_result)
            return
        if not self.questions:
            self.status.config(text="Waiting for Gemini…")
            self.window.update_idletasks()
            try:
                self.questions = make_quiz(self.lesson_language, self.words)
            except ValueError as error:
                self.status.config(text=str(error))
                return
            except (KeyError, TypeError, IndexError, AttributeError):
                self.status.config(text="Gemini returned an incomplete quiz. Try again.")
                return

        lines = []
        for number, question in enumerate(self.questions, 1):
            lines.append(f'{number}. {question["prompt"]}')
            choices = []
            for index, choice in enumerate(question["choices"], 1):
                choices.append(f"{index}) {choice}")
            lines.append("    " + "     ".join(choices))
            lines.append("")
        self.show_text("\n".join(lines))
        self.answer_entry.config(state="normal")
        self.submit_button.config(state="normal")
        self.status.config(text="Enter one number per question, separated by spaces.")

    def submit_answers(self):
        """Compare answers, save the score, and show the correct choices."""
        answers = self.answer_entry.get().split()
        if len(answers) != len(self.questions) or any(answer not in ("1", "2", "3", "4") for answer in answers):
            self.status.config(text="Enter five numbers from 1 to 4, separated by spaces.")
            return

        score = 0
        review = []
        for number, question in enumerate(self.questions, 1):
            selected = int(answers[number - 1]) - 1
            correct = question["answer_index"]
            if selected == correct:
                score += 1
            choices = question["choices"]
            review.append(f'{number}. {question["prompt"]}')
            review.append(f"Your answer: {choices[selected]}   Correct answer: {choices[correct]}\n")

        total = len(self.questions)
        try:
            with self.db:
                self.db.execute(
                    "UPDATE sessions SET score = ?, total = ? WHERE id = ?",
                    (score, total, self.session_id),
                )
        except sqlite3.Error:
            self.status.config(text="Could not save the score. Try submitting again.")
            return
        self.quiz_result = f"Final score: {score}/{total}\n\n" + "\n".join(review)
        self.show_text(self.quiz_result)
        self.answer_entry.config(state="disabled")
        self.submit_button.config(state="disabled")
        self.status.config(text="Quiz score saved.")

    def show_history(self):
        """Read saved lessons and their scores from SQLite."""
        try:
            records = self.db.execute("""
                SELECT *, datetime(created_at, 'localtime') AS date
                FROM sessions ORDER BY id DESC
            """).fetchall()
        except sqlite3.Error:
            self.status.config(text="Could not load saved lessons.")
            return
        lessons = []
        for row in records:
            score = "Pending" if row["score"] is None else f'{row["score"]}/{row["total"]}'
            words = json.loads(row["words"])
            lessons.append(
                f'{row["date"]}   {row["language"]} / {row["topic"]}   Quiz score: {score}\n'
                f'{format_words(words)}'
            )
        self.show_text("\n".join(lessons) if lessons else "No saved lessons yet.")
        self.status.config(text="Saved lessons appear newest first.")


def main():
    """Open the database and run the app."""
    window = tk.Tk()
    try:
        db = open_database(DATABASE)
    except sqlite3.Error:
        tk.Label(window, text="Could not open the local database.").grid(padx=12, pady=12)
        window.mainloop()
        return
    with closing(db):
        Window(window, db)
        window.mainloop()


if __name__ == "__main__":
    main()
