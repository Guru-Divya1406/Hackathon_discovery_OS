# 🚀 DiscoveryOS - AI Product Discovery Intelligence Platform

DiscoveryOS is an AI-powered product discovery intelligence system that transforms unstructured customer research into actionable product insights.

It analyzes customer interviews, surveys, support tickets, and feedback documents using an autonomous AI agent to identify recurring pain points, discover themes, prioritize opportunities, and generate evidence-backed product strategy reports.

---

## ✨ Features

- 📄 **Multi-format Research Ingestion**
  - Supports PDF, DOCX, CSV, and TXT files
  - Automatically extracts and processes customer research data

- 🔍 **Semantic Search Engine**
  - Uses local HuggingFace sentence-transformer embeddings
  - Stores and retrieves knowledge using Qdrant vector database
  - Enables context-aware research discovery

- 🤖 **Autonomous Deep Agent Analysis**
  - Built using LangChain Deep Agents
  - Agent independently plans multiple searches
  - Investigates pain points across different segments and topics

- 📊 **AI-powered Prioritization**
  - Identifies recurring customer problems
  - Groups issues into meaningful themes
  - Ranks opportunities based on:
    - Frequency
    - Customer segment impact
    - Business value

- 📝 **Evidence-backed Reports**
  - Generates structured Markdown reports
  - Includes:
    - Executive summary
    - Prioritized themes
    - User segment analysis
    - Roadmap recommendations
    - Supporting evidence

- 🌐 **Enterprise LLM Gateway**
  - Integrated with Portkey AI Gateway
  - Supports:
    - Model routing
    - Fallback strategies
    - Retry handling
    - Caching
    - Metadata tracking

---

---

# 🔄 Data Flow

## 1. Upload Research Data

Users upload customer research files through the Streamlit interface.

Supported formats:

- PDF
- DOCX
- CSV
- TXT


Files are stored locally and passed to the ingestion pipeline.

---

## 2. Document Processing

The ingestion pipeline:

1. Extracts text from uploaded files
2. Splits documents into smaller chunks
3. Generates embeddings using:


sentence-transformers/all-MiniLM-L6-v2

- Stores vectors in Qdrant

### 3. AI Analysis

The Deep Agent:

- Searches research data using semantic retrieval
- Finds recurring customer problems
- Groups problems into themes
- Evaluates business impact
- Creates prioritized recommendations

### 4. Generate Report

The system produces a structured report containing:

- Executive Summary
- Prioritized Themes
- User Segment Analysis
- Roadmap Recommendations
- Supporting Evidence

---

## 🛠️ Tech Stack

### Frontend
- Streamlit

### AI Framework
- LangChain
- DeepAgents

### LLM Gateway
- Portkey AI Gateway

### Vector Database
- Qdrant

### Embeddings
- HuggingFace Sentence Transformers

### Language
- Python 3.11+

---
## Environment Variables
### Create a .env file:

PORTKEY_API_KEY=your_api_key

PORTKEY_CONFIG_ID=your_config_id

OPENAI_SLUG=model_slug

QDRANT_PATH=./qdrant_data

QDRANT_COLLECTION=discoveryos

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

UPLOAD_DIR=uploads

## Run Application

```bash
streamlit run streamlit_app.py
```

OPEN

```bash
http://localhost:8501
```