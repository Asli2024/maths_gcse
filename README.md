# GCSE Maths Practice App

An interactive GCSE Maths revision tool powered by **Claude (claude-sonnet-4-6)** via **AWS Bedrock**. It generates exam-style questions tailored to your target grade (1–9), marks your answers with detailed feedback, and produces a personalised analysis at the end of each session.

---

## Features

- 🎯 Target grade selection (1–9, Edexcel 9-1)
- 📝 AI-generated questions across three difficulty tiers (low / mid / high)
- ✅ Automatic marking with worked solutions and feedback
- 📊 End-of-session performance analysis and topic strengths
- 💬 Motivational quotes to keep you going

---

## Prerequisites

- Python 3.9+
- AWS account with Bedrock access (Claude `us.anthropic.claude-sonnet-4-6` enabled in `us-east-1`)
- AWS credentials configured (`~/.aws/credentials` or environment variables)

---

## Project Structure

```
gsce_maths/
├── GSCE_Maths/
│   ├── app.py           # Flask web app & API routes
│   ├── gsce_maths.py    # Claude/Bedrock logic, topic bank, marking
│   ├── static/
│   │   ├── app.js
│   │   └── style.css
│   └── templates/
│       └── index.html
├── .venv/               # Virtual environment (not committed)
├── .gitignore
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd maths_gsce
```

### 2. Create and activate the virtual environment

A virtual environment keeps the project's dependencies isolated from your system Python, so packages installed here won't affect other projects.

```bash
# Create the virtual environment
python3 -m venv .venv
```

```bash
# Activate it (macOS / Linux)
source .venv/bin/activate
```

```bash
# Activate it (Windows)
.venv\Scripts\activate
```

You'll see `(.venv)` at the start of your terminal prompt when it's active.

### 3. Install dependencies

```bash
pip install flask boto3
```

### 4. Configure AWS credentials

Make sure your AWS credentials are set up with Bedrock permissions:

```bash
aws configure
```

Or set environment variables:

```bash
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1
```

---

## Running the App

From the `gsce_maths` root folder (with `.venv` active):

```bash
.venv/bin/python -m GSCE_Maths.app
```

Then open your browser at: **http://127.0.0.1:5000**

---

## Virtual Environment Notes

| File / Folder | Description |
|---|---|
| `.venv/` | Created by `python3 -m venv .venv`. Contains the Python interpreter and all installed packages. **Never commit this folder** — it is listed in `.gitignore`. |
| `.venv/bin/activate` | Shell script to activate the environment on macOS/Linux. |
| `.venv/bin/python` | The Python executable used when the venv is active. |
| `.venv/bin/pip` | The pip used to install packages into the venv. |

To deactivate the virtual environment at any time, run:

```bash
deactivate
```

To recreate it from scratch (e.g. after cloning on a new machine):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flask boto3
```
