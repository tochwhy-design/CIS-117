# Vocabulary Quest

Choose Spanish or Chinese and practice vocabulary on a topic you enter. The Tkinter window follows the class starter example with labels, entries, buttons, and a text box arranged using `grid()`.

## Run the app

You need Python 3.10 or newer with Tkinter and a [Gemini API key](https://aistudio.google.com/api-keys). Open a terminal in the folder that contains `vocabulary_quest.py`.

### macOS

1. In Terminal, type `cd` and a space. Drag the project folder from Finder into Terminal, then press Return.
2. Run this command. When you see `Gemini API key:`, paste your key. Nothing will appear on the screen after you paste it. This is normal. Press Return to continue.

   ```sh
   export GEMINI_API_KEY="$(python3 -c 'from getpass import getpass; print(getpass("Gemini API key: "))')"
   ```

3. Run the app in the same Terminal tab.

   ```sh
   SSL_CERT_FILE=/etc/ssl/cert.pem python3 vocabulary_quest.py
   ```

### Linux

Set the key using the command in step 2 above, then run:

```sh
python3 vocabulary_quest.py
```

If Tkinter is missing, install your distribution's `python3-tk` package.

### Windows (PowerShell 7)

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

[Watch or download the Vocabulary Quest walkthrough](demo.mp4).

The walkthrough shows the running Tkinter app with sample Gemini responses for Spanish food vocabulary. It demonstrates the quiz and shows that the saved lesson and score are still available after restarting the app. Live generation requires your own Gemini API key.

## Reading the code

- `make_words()` asks Gemini for the vocabulary.
- `make_quiz()` sends those words back to Gemini to create five questions.
- `Window.submit_answers()` compares each selected answer with the answer key, then updates the score in SQLite.
