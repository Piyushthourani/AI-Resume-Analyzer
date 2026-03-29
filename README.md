# AI Resume Analyzer

AI Resume Analyzer is a Streamlit app powered by an AutoGen multi-agent workflow.
It analyzes resumes and returns:
- ATS score with section-wise breakdown
- Resume improvement feedback
- Internship recommendations

## Features
- Upload resume in PDF or DOCX
- Optional job description for JD-matched ATS scoring
- ATS + internship analysis in parallel for faster response
- Download ATS, feedback, and internship reports as Markdown

## Tech Stack
- Python
- Streamlit
- AutoGen AgentChat
- OpenRouter-compatible model API
- PyMuPDF and python-docx for resume text extraction

## Project Structure
- `app.py` - Streamlit UI and result rendering
- `agents/` - ATS, feedback, and internship agents
- `tools/` - Resume parsing and search tools
- `utils/runner.py` - Agent orchestration and async pipeline

## Prerequisites
- Python 3.10+
- OpenRouter API key

## Local Setup
1. Create and activate a virtual environment.
2. Install dependencies.
3. Create a `.env` file with your API key.
4. Run Streamlit.

### Windows PowerShell
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `.env` in project root:
```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

Run app:
```powershell
streamlit run app.py
```

## Deployment (Streamlit Community Cloud)
1. Push repository to GitHub.
2. Open Streamlit Community Cloud and create a new app.
3. Select your repo, branch, and set main file path to `app.py`.
4. Add secret in app settings:

```toml
OPENROUTER_API_KEY="your_openrouter_api_key_here"
```

5. Deploy.

## Notes
- Keep `.env` out of source control.
- If extracted resume text is too short, the PDF may be scanned/image-based.
