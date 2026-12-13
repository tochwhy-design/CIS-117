# Vocabulary Quest

Choose Spanish or Chinese and practice vocabulary on a topic you enter. The Tkinter window follows the class starter example with labels, entries, buttons, and a text box arranged using `grid()`.

## Run the app

You need Python 3.10 or newer with Tkinter and a [Gemini API key](https://aistudio.google.com/api-keys).

### macOS

1. Open Terminal and run this command to set your Gemini API key. When you see `Gemini API key:`, paste your key and press Return. Nothing will appear as you paste. This is normal.

   ```sh
   export GEMINI_API_KEY="$(python3 -c 'from getpass import getpass; print(getpass("Gemini API key: "))')"
   ```

2. Wait until the Terminal prompt shows `%` again. Then choose one way to start the app in that same tab.

**If `vocabulary quest` is on your Desktop**, run this command from any folder:

```sh
SSL_CERT_FILE=/etc/ssl/cert.pem python3 "$HOME/Desktop/vocabulary quest/vocabulary_quest.py"
```

**If you saved the project somewhere else**, type `cd` and a space, drag the project folder from Finder into Terminal, then press Return. Run this command once you are inside the project folder:

```sh
SSL_CERT_FILE=/etc/ssl/cert.pem python3 vocabulary_quest.py
```

### Linux

In the project folder, set the key using the command in macOS step 1, then run:

```sh
python3 vocabulary_quest.py
```

If Tkinter is missing, install your distribution's `python3-tk` package.

### Windows (PowerShell 7)

Open PowerShell in the project folder and run:

```powershell
$env:GEMINI_API_KEY = Read-Host -MaskInput "Gemini API key"
py vocabulary_quest.py
```

When the window opens, click **Generate 10 words** to start. Keep your API key out of GitHub.

## How to use it

1. Click **Spanish** or **Chinese**. Enter a topic such as Food, Travel, or School and click **Generate 10 words**. Each word includes an English meaning and an example sentence in both languages. Wait for the API request to finish before clicking another button.
2. Click **Start quiz** to see five multiple-choice questions. Type one number per question, separated by spaces, like `1 2 3 4 1`. Click **Submit answers** to see your final score and the correct answers.
3. Click **Show history** to read saved words and scores. Lessons are saved as soon as they are generated. If you haven't submitted the quiz yet, the score shows **Pending**.

SQLite saves progress in `vocabulary_quest.sqlite3` next to the script. You can view history without a Gemini API key.

## Demo video

[Download the Vocabulary Quest demo (MP4)](https://raw.githubusercontent.com/tochwhy-design/CIS-117/main/final%20project/vocabulary%20quest/demo.mp4). Open the downloaded file to play it.

This recording shows how to learn new words, take the quiz, and check the saved score in Vocabulary Quest.

## Reading the code

- `make_words()` asks Gemini for the vocabulary.
- `make_quiz()` sends those words back to Gemini to create five questions.
- `Window.submit_answers()` compares each selected answer with the answer key, then updates the score in SQLite.
