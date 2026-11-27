# SkillBridge AI — MCQ Practice & Exam Center

An advanced Streamlit learning app for IT skill practice. Includes a predefined question bank and optional AI-generated MCQs.

## Features
- Predefined MCQs across Python, SQL, Web Development, Data Structures and Machine Learning
- Easy, Medium and Hard levels
- Optional AI question generation using the OpenAI API
- Practice mode and timed exam mode
- Randomized questions and answer choices
- Automatic scoring, answer review and explanations
- Topic-wise accuracy and performance trends
- Retake flow and local leaderboard
- CSV export of attempt history and JSON export of the question bank
- Career recommendation based on selected skills, interests, and saved MCQ topic accuracy
- Local JSON persistence — **no database**

## Project structure

```text
SkillBridge_AI/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
└── skillbridge/
    ├── __init__.py
    ├── data/
    │   ├── question_bank.json
    │   └── results.json        # created after first attempt; ignored by Git
    ├── services/
    │   ├── question_service.py
    │   └── storage_service.py
    └── utils/
        └── helpers.py
```

## Windows setup

1. Extract the ZIP.
2. Open the extracted folder in VS Code.
3. Open Terminal → New Terminal.
4. Run:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens in your browser at the local Streamlit address.

## Enable AI-generated MCQs (optional)

Predefined questions work without an API key. To enable AI question generation:

1. Copy `.env.example` to `.env`.
2. Add your own API key to `.env`.
3. Set the environment variables in your terminal before starting Streamlit.

PowerShell example:

```powershell
$env:OPENAI_API_KEY="your_api_key_here"
$env:OPENAI_MODEL="gpt-4o-mini"
python -m streamlit run app.py
```

The `.env` file is not automatically loaded; set the variables in your environment or use Streamlit secrets. Never upload or commit your API key. AI-generated questions require internet access and may incur API charges.

## No database / local data
Quiz results are saved in `skillbridge/data/results.json` on the machine running the app. The leaderboard is local to that installation and is not a public, multi-user leaderboard. Delete that JSON file to clear local history. Deployments with ephemeral filesystems may lose saved results on restart.

## Important
This is an educational project. AI-generated questions can contain errors; review explanations and verify important learning material.
