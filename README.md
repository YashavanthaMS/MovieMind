# QA & Chatbot System

A beginner-friendly QA/chatbot prototype for VS Code demonstrating:

- IR-based factoid question answering
- TF-IDF passage retrieval
- Basic answer extraction
- Structured knowledge-base queries
- Simple dialogue management and context
- Streamlit web interface
- Basic Exact Match evaluation

## 1. Requirements

Install:

- Python 3.10, 3.11, or 3.12
- VS Code
- Python extension for VS Code

Python 3.11 is recommended.

## 2. Open the project

Extract the ZIP file and open the `qa_chatbot_project` folder in VS Code.

## 3. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
python -m venv .venv
.venv\Scripts\activate
```

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

The application works without spaCy's model, but installing the small English model improves NER-based extraction:

```bash
python -m spacy download en_core_web_sm
```

## 5. Run the chatbot

```bash
streamlit run app.py
```

The terminal will show a local URL, normally:

```text
http://localhost:8501
```

Open that address in your browser.

## 6. Run evaluation

From the project root:

```bash
python evaluation/evaluate.py
```

This prints the Exact Match score for the sample QA dataset.

## 7. Example questions

Try:

```text
Who directed Inception?
Who is the lead actor in Interstellar?
When was The Dark Knight released?
Who played the Joker in The Dark Knight?
Who directed The Prestige?
What is The Dark Knight about?
Hello
Thank you
```

For a simple context-aware exchange:

```text
Who directed Inception?
What is it about?
```

## 8. Project architecture

```text
User
 |
 v
Streamlit
 |
 v
Intent Detection
 |
 +--> Knowledge Base Query
 |
 +--> TF-IDF Retrieval --> Answer Extraction
 |
 +--> Dialogue Context
 |
 v
Answer
```

## 9. Main project folders

```text
data/          Sample documents and structured data
retrieval/     TF-IDF information retrieval
extraction/    Factoid answer extraction
knowledge/     JSON knowledge base
dialogue/      Intent and dialogue management
evaluation/    Evaluation script
utils/         Text utilities
app.py         Streamlit interface
```

## 10. Important note

This is an academic prototype. It is intentionally simple and transparent so that each QA component can be explained during a project demonstration.

You can later extend it with:

- BM25
- Hugging Face QA models
- sentence-transformer embeddings
- a real knowledge graph
- Rasa
- an LLM API
- multilingual support
- better coreference resolution
- answer confidence calibration
- Precision/Recall/F1 evaluation
