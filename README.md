# MindBridge — Local-First CBT Journal & AI Mental Wellness Assistant

MindBridge is a local-first mental wellness application that combines CBT-inspired self-reflection, journaling, mood and sleep tracking, and conversational AI powered by Ollama.

The project explores how locally run language models, knowledge retrieval, and structured wellness tools can work together to support personal reflection and mental wellness.

This repository contains my modifications to an existing CBT assistant project. My contributions focus on application improvements, local model configuration, data handling, reporting, data-quality analysis, exploratory data analysis, and project documentation.

---

## Project Overview

MindBridge brings together conversational AI and structured self-reflection in one application.

It provides tools for users to:
- Explore thoughts and alternative perspectives.
- Record and review mood and sleep information.
- Engage with CBT-inspired exercises.
- Interact with a locally configured AI assistant.
- Retrieve relevant information from a local knowledge base.
- Export available application records for reporting and analysis.

Alongside application development, the project includes a separate data-quality and exploratory analytics workflow using the CACTUS CBT conversation dataset.

The research workflow examines cognitive distortion labels, CBT techniques, attitude categories, text characteristics, and data consistency.

## Key Features

### 1. AI-Powered Conversational Assistant
- Conversational support through a locally running Ollama model.
- Configurable language-model settings.
- Retrieval-augmented generation (RAG) using local knowledge resources where enabled.
- Context-aware conversational experience.

### 2. CBT-Inspired Self-Reflection
- Thought diary for recording situations and automatic thoughts.
- Structured examination of thought patterns.
- Alternative perspectives and reflection exercises.
- CBT-inspired activities.

### 3. Mood and Sleep Tracking
- Mood logging and available progress views.
- Sleep journal for recording sleep and wake times.
- Sleep-quality and interruption tracking.
- Persistent storage of supported records.

### 4. Assessment and Activity History
- Supported assessment-result storage.
- Activity tracking.
- Session-associated records where supported.

### 5. Excel Data Export
MindBridge includes an Excel reporting feature that exports available application data into a multi-sheet workbook.

The workbook contains 14 worksheets:

| Worksheet | Description |
|---|---|
| Overview | Export summary |
| Sessions | Session records |
| Chat History | Stored messages |
| Mood Tracking | Mood records |
| Thought Diary | Thought records |
| Sleep Journal | Sleep records |
| Assessments | Assessment history |
| Activities | Activity records |
| Session Summaries | Stored summaries |
| Session Profiles | Session profiles |
| Browser Assessments | Browser-side assessment data |
| Browser Mood | Browser-side mood data |
| Browser Sleep | Browser-side sleep data |
| Browser Activities | Browser-side activity data |

The export supports data review, reporting, and application-level data inspection. Empty categories are retained as worksheets when no records are available.

---

## Technology Stack

| Area | Technology | Purpose |
|---|---|---|
| Programming language | Python | Backend and data-processing logic |
| AI inference | Ollama | Local language-model execution |
| Language model | Qwen 3.5 4B | Conversational AI |
| Backend framework | FastAPI | API and application backend |
| Frontend | HTML, CSS, JavaScript | User interface |
| Database | SQLite | Local application data persistence |
| Knowledge retrieval | RAG and local knowledge resources | Context retrieval |
| Data parsing | ijson | Streaming JSON processing |
| Data visualisation | Matplotlib | Exploratory data analysis |
| Reporting | Excel workbook generation | Multi-sheet data export |
| Version control | Git and GitHub | Source-code management |

---

## Application Preview

![MindBridge application screenshot](docs/img/screenshot.png)

---

## Data Cleaning and Exploratory Data Analysis

A separate research workflow was developed using the **CACTUS CBT conversation dataset**.

Dataset source: [CACTUS — Hugging Face](https://huggingface.co/datasets/LangAGI-Lab/cactus)

The dataset contains 31,577 structured CBT conversation records. It includes thought descriptions, cognitive-pattern labels, CBT techniques, plans, attitudes, and dialogue content.

**Important:** CACTUS is an external synthetic dataset used for research and analytical demonstrations. It is not MindBridge's production user database, and the analysis does not establish clinical effectiveness or real-world mental-health prevalence.

### Data Quality Audit

The initial audit examined:
- Total record count.
- Duplicate records.
- Missing and empty fields.
- Expected field types.
- Malformed records.
- Cognitive-pattern and CBT-technique label consistency.

**Audit results:**

| Validation | Result |
|---|---:|
| Total records | 31,577 |
| Unique records | 31,577 |
| Exact duplicate records | 0 |
| Malformed records | 0 |
| Missing or empty expected fields | 0 |
| Unexpected field types | 0 |

### Data Cleaning

The cleaning workflow:
- Preserved the original raw dataset.
- Standardised confirmed CBT-technique naming inconsistencies.
- Corrected confirmed spelling and capitalisation variations.
- Generated a separate cleaned dataset.
- Recorded corrections in a cleaning log.
- Verified the cleaned output by parsing and checking its record count.

A total of **23 technique-label corrections** were applied.

The cleaning process intentionally avoided automatically merging ambiguous technique names where equivalence could not be established confidently.

### Exploratory Data Analysis

Six visualisations were generated using the cleaned dataset.

**1. Cognitive Distortion Distribution**

![Cognitive distortion distribution](research/cactus/reports/eda/01_cognitive_distortions.png)

**2. CBT Technique Distribution**

![CBT technique distribution](research/cactus/reports/eda/02_cbt_techniques.png)

**3. Attitude Distribution**

![Attitude distribution](research/cactus/reports/eda/03_attitude_distribution.png)

**4. Thought Length Distribution**

![Thought length distribution](research/cactus/reports/eda/04_thought_length.png)

**5. Dialogue Length Distribution**

![Dialogue length distribution](research/cactus/reports/eda/05_dialogue_length.png)

**6. Cognitive Patterns per Record**

![Patterns per record](research/cactus/reports/eda/06_patterns_per_record.png)

### Key EDA Findings

| Analysis | Finding |
|---|---|
| Records analysed | 31,577 |
| Most frequent cognitive distortion | Overgeneralization — 20,353 occurrences |
| Second most frequent distortion | Fortune-telling — 14,969 occurrences |
| Most frequent CBT technique | Alternative Perspective — 8,923 records |
| Second most frequent technique | Reality Testing — 7,792 records |
| Positive attitude | 11,226 records |
| Neutral attitude | 10,882 records |
| Negative attitude | 9,469 records |
| Average thought length | 89.19 characters |
| Average dialogue length | 4,783.75 characters |
| Most common number of patterns per record | 4 patterns — 8,876 records |

Cognitive distortion frequencies represent label occurrences, not unique records, because an individual record can contain multiple patterns.

### Business and Product Insights

The exploratory analysis provides several potential product considerations:

1. **Structured thought reflection:** The frequent representation of multiple cognitive patterns supports exploring interfaces that allow users to examine more than one thought pattern within a reflection.
2. **Alternative-perspective exercises:** Alternative Perspective and Reality Testing are frequently represented techniques and may inform the organisation of CBT-inspired exercise categories.
3. **Flexible text handling:** The variation in thought and dialogue lengths highlights the importance of designing input areas and conversation interfaces that accommodate both short reflections and longer exchanges.
4. **Categorisation and reporting:** Consistent labels can improve analytical reporting and the organisation of cognitive patterns and CBT techniques.

These are design considerations derived from the dataset, not evidence that any technique produces better mental-health outcomes.

### Research Files

The research scripts and aggregated outputs are organised under `research/cactus/`.

| File | Purpose |
|---|---|
| `audit_cactus.py` | Dataset structure and quality audit |
| `audit_cactus_consistency.py` | Label and consistency analysis |
| `clean_cactus.py` | Data cleaning and standardisation |
| `run_eda.py` | Exploratory analysis and chart generation |
| `cactus_data_quality_audit.json` | Data-quality audit results |
| `cactus_consistency_audit.json` | Consistency audit results |
| `cactus_cleaning_log.json` | Cleaning operation log |
| `eda/eda_summary.json` | Aggregated EDA statistics |
| `eda/*.png` | Six generated visualisations |

The original raw dataset and processed dataset are intentionally excluded from version control. They should not be uploaded to GitHub.

---

## Data Quality and Application Validation

In addition to the external CACTUS research workflow, MindBridge has undergone application-level data-quality checks using its local SQLite database and functional UI testing.

The audit scope includes:

- Chat messages and session references.
- Mood logs.
- Thought diary records.
- Sleep journal records.
- Assessment results.
- Activities.
- Session summaries and profiles.

The work also identified areas requiring further verification:

- Consistency between session references and associated records.
- Cross-session access isolation.
- Synchronisation between browser-side and backend records.
- Consistency between stored values and their presentation in the UI.
- Persistence and error handling across application workflows.

The local database is a development dataset, not a representative research sample. Application-level validation findings should not be interpreted as clinical or population-level results.

---

## Project Structure

```text
mindbridge-local-ai/
│
├── backend/
│   └── server.py
│
├── frontend/
│   ├── index.html
│   ├── js/
│   └── ...
│
├── src/
│   └── utils/
│       └── excel_export.py
│
├── config/
│   └── model_config.yaml
│
├── data/
│
├── research/
│   └── cactus/
│       ├── audit_cactus.py
│       ├── audit_cactus_consistency.py
│       ├── clean_cactus.py
│       ├── run_eda.py
│       └── reports/
│           └── eda/
│
├── docs/
│   ├── img/
│   ├── portfolio/
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT.md
│   └── PRIVACY_AND_SAFETY.md
│
├── requirements.txt
├── README.md
└── LICENSE
```

The structure above highlights the principal application, documentation, and research components; additional project files and modules are present in the repository.

---

## Installation and Setup

### Requirements

- Python.
- Ollama.
- Git.
- Dependencies listed in `requirements.txt`.
- Sufficient memory and disk space for the selected language and embedding models.

### 1. Clone the Repository

```bash
git clone https://github.com/ErrorByNight2004/mindbridge-local-ai.git
cd mindbridge-local-ai
```

### 2. Create a Virtual Environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Ollama

Pull the configured language model:

```bash
ollama pull qwen3.5:4b
```

Ensure Ollama is running before starting the application.

### 4. Start the Backend

From the project root:

```bash
python -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

### 5. Open MindBridge

Visit:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## Configuration

Model configuration is maintained in:

```text
config/model_config.yaml
```

Review the configured model, generation parameters, and local data directories before running the application.

The application may also use separate local embedding or retrieval models depending on its configuration.

---

## Limitations and Future Improvements

The following areas remain candidates for further development:

- More comprehensive session-isolation testing.
- Improved synchronisation and retrieval of journal and activity records.
- Stronger validation of data persistence and error handling.
- Improved traceability of knowledge-base citations.
- More comprehensive privacy controls.
- Additional testing of optional external integrations.
- Expanded application analytics and reporting.
- Further evaluation of model responses and retrieval quality.

The CACTUS EDA is descriptive. It does not evaluate the clinical effectiveness of CBT techniques or establish the accuracy of MindBridge's AI responses.

---

## Privacy and Safety

MindBridge is intended for self-reflection and general wellness support.

It is not:
- A therapist or mental-health professional.
- A medical device.
- An emergency service.
- A substitute for professional mental-health care.

Local model inference does not automatically mean every feature operates offline. Optional voice, media, or other integrations may use external services.

Review the application's configuration and privacy documentation before entering sensitive information.

The application uses local storage components such as SQLite. Local deployment alone does not guarantee encryption, authentication, multi-user isolation, or protection against access by other users of the same machine.

Do not expose the local server to untrusted networks without addressing authentication, CORS, and other security requirements.

For more information, see [Privacy and Safety](docs/PRIVACY_AND_SAFETY.md).

---

## Project Documentation

Additional technical and portfolio documentation:

- [Architecture](docs/ARCHITECTURE.md)
- [Development Guide](docs/DEVELOPMENT.md)
- [Privacy and Safety](docs/PRIVACY_AND_SAFETY.md)
- [Product Analytics Case Study](docs/portfolio/MindBridge_Data_Quality_Product_Analytics_Case_Study.docx)
- [Data Quality Audit Workbook](docs/portfolio/MindBridge_Data_Audit.xlsx)
- [Audit Infographic](docs/portfolio/MindBridge%20Data%20Quality%20Audit%20Infographic.png)

---

## Maintainer

**Nishanth S Reddy**

- GitHub: [ErrorByNight2004](https://github.com/ErrorByNight2004)
- Repository: [mindbridge-local-ai](https://github.com/ErrorByNight2004/mindbridge-local-ai)

---

## Development and Contributions

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance.

Please report security vulnerabilities through the process described in [SECURITY.md](SECURITY.md), rather than through public issues.

---

## Original Project and License

This repository is based on an existing project originally attributed to **KazKozDev**.

The original MIT License and required copyright notices must be preserved. My work represents modifications and additions to the existing project; original authorship and third-party attributions remain acknowledged.

The CACTUS dataset is a separate third-party research resource. Its source attribution and applicable dataset license must be respected independently of this repository's license.

See [LICENSE](LICENSE) for the applicable project license terms.
