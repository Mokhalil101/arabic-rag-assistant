<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=220&section=header&text=Arabic%20RAG%20Assistant&fontSize=46&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Ask%20your%20Arabic%20documents.%20Get%20grounded%20answers.&descSize=18&descAlignY=60" alt="Arabic RAG Assistant banner" width="100%"/>

<a href="https://github.com/Mokhalil101/arabic-rag-assistant">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1200&color=58A6FF&center=true&vCenter=true&width=720&lines=Arabic-first+Retrieval-Augmented+Generation;Dense+%2B+BM25+%E2%86%92+RRF+%E2%86%92+Cross-Encoder+Reranking;Source-grounded+answers+with+citation+validation;Says+%22I+don't+know%22+instead+of+making+things+up" alt="Typing animation" />
</a>

<br/>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-DC244C?style=for-the-badge&logo=qdrant&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

![Last Commit](https://img.shields.io/github/last-commit/Mokhalil101/arabic-rag-assistant?style=flat-square&color=58A6FF)
![Repo Size](https://img.shields.io/github/repo-size/Mokhalil101/arabic-rag-assistant?style=flat-square&color=3FB950)
![Stars](https://img.shields.io/github/stars/Mokhalil101/arabic-rag-assistant?style=flat-square&color=F2CC60)
![Language](https://img.shields.io/badge/Language-Arabic%20%F0%9F%87%B8%F0%9F%87%A6-success?style=flat-square)

</div>

---

An Arabic-first **Retrieval-Augmented Generation (RAG)** system that lets users ask questions about Arabic documents and receive answers **grounded in retrieved passages**, with source references and citation validation.

It uses a **hybrid retrieval pipeline** (Dense Retrieval + BM25), merges results with **Reciprocal Rank Fusion (RRF)**, re-orders them with a **Cross-Encoder reranker**, and then generates the answer with an LLM. When the documents don't contain enough information, the system says so instead of generating an unsupported answer.

<!-- Replace the line below with your demo GIF after recording it, e.g. screenshots/demo.gif -->
<!-- <div align="center"><img src="screenshots/demo.gif" alt="Live demo" width="90%"/></div> -->

## 📑 Table of Contents

- [✨ Key Features](#-key-features)
- [🖼️ Screenshots](#️-screenshots)
- [🏗️ System Architecture](#️-system-architecture)
- [🧰 Technology Stack](#-technology-stack)
- [📁 Project Structure](#-project-structure)
- [🚀 Installation & Setup](#-installation--setup)
- [📊 Evaluation](#-evaluation)
- [🔒 Security & Reliability](#-security--reliability)
- [☁️ Deployment](#️-deployment)
- [🧠 Design Decisions](#-design-decisions)
- [🔮 Future Improvements](#-future-improvements)
- [👤 Author](#-author)

---

## ✨ Key Features

| | Feature | Description |
|---|---|---|
| 🇸🇦 | **Arabic Question Answering** | Ask in Arabic and retrieve relevant information from indexed documents. |
| 🔎 | **Hybrid Search** | Semantic dense retrieval combined with keyword-based BM25. |
| 🔀 | **Reciprocal Rank Fusion** | Merges rankings from multiple retrieval methods into one list. |
| 🎯 | **Cross-Encoder Reranking** | Reorders retrieved passages to improve relevance. |
| 📚 | **Source References** | Shows the retrieved passages and their source identifiers. |
| ✅ | **Citation Validation** | Checks generated citations against the retrieved context and removes invalid ones. |
| 🛑 | **Insufficient Information Handling** | Clearly says when the sources don't support a confident answer. |
| ↔️ | **Arabic RTL Interface** | Right-to-left UI built for Arabic users. |
| 📈 | **Evaluation Dashboard** | Retrieval and generation evaluation results in the UI. |
| 💾 | **Local Data Storage** | Qdrant for vector search, easy to run locally. |

---

## 🖼️ Screenshots

<table>
  <tr>
    <td align="center" width="50%">
      <b>✅ Successful answer with source references</b><br/><br/>
      <img src="screenshots/answer-found.webp" alt="Successful Answer" width="100%"/>
      <br/><sub>The assistant retrieves relevant passages and answers with supporting sources.</sub>
    </td>
    <td align="center" width="50%">
      <b>🛑 Insufficient information handling</b><br/><br/>
      <img src="screenshots/no-answer-found.webp" alt="Insufficient Information Handling" width="100%"/>
      <br/><sub>When sources are not enough, it says so instead of guessing.</sub>
    </td>
  </tr>
</table>

---

## 🏗️ System Architecture

The project follows a multi-stage RAG pipeline:

```mermaid
flowchart TD
    A([🧑 User Question]) --> B[Query Processing]
    B --> C[🧠 Dense Retrieval<br/>Multilingual E5]
    B --> D[🔤 BM25 Retrieval]
    C --> E[🔀 Reciprocal Rank Fusion]
    D --> E
    E --> F[🎯 Cross-Encoder Reranker<br/>BGE]
    F --> G[📄 Relevant Context Passages]
    G --> H[🤖 LLM Generation]
    H --> I[✅ Citation Validation]
    I --> J([💬 Final Answer + Sources])

    style A fill:#1f6feb,stroke:#58a6ff,color:#fff
    style J fill:#238636,stroke:#3fb950,color:#fff
    style E fill:#8957e5,stroke:#bc8cff,color:#fff
    style F fill:#bf8700,stroke:#f2cc60,color:#fff
```

### Pipeline Components

| Component | Responsibility |
|---|---|
| 🧠 Dense Retrieval | Finds semantically relevant passages using embeddings. |
| 🔤 BM25 Retrieval | Retrieves passages based on keyword relevance. |
| 🔀 RRF | Combines and merges retrieval rankings. |
| 🎯 Cross-Encoder Reranker | Re-ranks retrieved passages based on query relevance. |
| 🤖 LLM | Generates answers using the retrieved context. |
| ✅ Citation Validation | Checks generated source references against available context. |

---

## 🧰 Technology Stack

<div align="center">

<img src="https://skillicons.dev/icons?i=python,fastapi,react,vite,tailwind,js,docker,git,github,vercel&perline=10" alt="Tech stack icons"/>

</div>

| Layer | Technologies |
|---|---|
| **Backend** | Python, FastAPI, Uvicorn, Pydantic |
| **Frontend** | React, Vite, Tailwind CSS, JavaScript |
| **Retrieval & AI** | RAG, Multilingual E5 Embeddings, BM25, RRF, BGE Cross-Encoder Reranker, LLMs |
| **Database & Infra** | Qdrant Vector Database, Docker, Docker Compose |
| **Testing & Evaluation** | Pytest, Frontend Testing, Retrieval Metrics, Generation Evaluation |

---

## 📁 Project Structure

<details>
<summary><b>Click to expand the project tree</b></summary>

```text
arabic-rag-assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vercel.json
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── evaluation/
│
├── notebooks/
│
├── scripts/
│   ├── download_dataset.py
│   ├── prepare_dataset.py
│   ├── build_index.py
│   └── run_evaluation.py
│
├── screenshots/
│   ├── answer-found.webp
│   └── no-answer-found.webp
│
├── docker-compose.yml
├── sample_questions.txt
├── start.bat
├── .gitignore
└── README.md
```

</details>

---

## 🚀 Installation & Setup

### Prerequisites

![Python](https://img.shields.io/badge/Python-required-3776AB?style=flat-square&logo=python&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js_+_npm-required-339933?style=flat-square&logo=node.js&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Desktop-required-2496ED?style=flat-square&logo=docker&logoColor=white)
![Git](https://img.shields.io/badge/Git-required-F05032?style=flat-square&logo=git&logoColor=white)

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Mokhalil101/arabic-rag-assistant.git
cd arabic-rag-assistant
```

### 2️⃣ Start Qdrant

From the project root:

```bash
docker compose up -d qdrant
```

### 3️⃣ Set Up the Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

<table>
<tr>
<td><b>🪟 Windows</b></td>
<td><b>🐧 Linux / 🍎 macOS</b></td>
</tr>
<tr>
<td>

```cmd
.venv\Scripts\activate
```

</td>
<td>

```bash
source .venv/bin/activate
```

</td>
</tr>
</table>

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

<table>
<tr>
<td><b>🪟 Windows</b></td>
<td><b>🐧 Linux / 🍎 macOS</b></td>
</tr>
<tr>
<td>

```cmd
copy .env.example .env
```

</td>
<td>

```bash
cp .env.example .env
```

</td>
</tr>
</table>

> [!IMPORTANT]
> Configure the required variables in `.env`, including the **LLM configuration** and `INTERNAL_TOKEN`.

### 4️⃣ Download and Prepare the Dataset

Return to the project root:

```bash
cd ..
```

Inspect the dataset configuration:

```bash
python scripts/download_dataset.py --inspect
```

Download the **ArabicRAGB** dataset:

```bash
python scripts/download_dataset.py
```

Prepare the dataset:

```bash
python scripts/prepare_dataset.py --max-pairs 1000
```

<details>
<summary><b>Dataset uses different column names?</b></summary>

```bash
python scripts/prepare_dataset.py --max-pairs 1000 \
  --question-col QUESTION \
  --passage-col PASSAGE \
  --answer-col ANSWER \
  --variant-col VARIANT
```

Replace the column names with the actual dataset column names.

</details>

### 5️⃣ Build the Vector Index

Generate embeddings and build the Qdrant index:

```bash
python scripts/build_index.py
```

### 6️⃣ Run the Backend

```bash
cd backend
uvicorn app.main:app --reload
```

| Service | URL |
|---|---|
| Backend API | `http://localhost:8000` |
| API Docs (Swagger) | `http://localhost:8000/docs` |

### 7️⃣ Run the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: **`http://localhost:5173`** 🎉

---

## 📊 Evaluation

The project includes an evaluation pipeline for measuring retrieval performance and answer quality.

### Retrieval Evaluation

```bash
python scripts/run_evaluation.py --k 5
```

| Metric | Description |
|---|---|
| **Recall@K** | Share of relevant passages found in the top K. |
| **Precision@K** | Share of the top K that are relevant. |
| **MRR** | Mean Reciprocal Rank of the first relevant result. |
| **nDCG** | Normalized Discounted Cumulative Gain. |
| **Context Precision** | Relevance quality of the retrieved context. |
| **Context Recall** | Coverage of the information needed to answer. |

### Generation Evaluation

```bash
python scripts/run_evaluation.py --k 5 --with-generation
```

Additionally evaluates **Faithfulness** and **Answer Relevancy** using an LLM-based judge.

Results are saved to:

```text
data/evaluation/results.json
```

> [!NOTE]
> The frontend evaluation page displays available results. Results are **not** presented as measured performance unless an evaluation has actually been executed.

---

## 🔒 Security & Reliability

| 🛡️ Mechanism | Details |
|---|---|
| **Environment Variables** | Sensitive configuration and service credentials are stored in env vars. |
| **CORS Configuration** | Allowed frontend origins are controlled via `CORS_ORIGINS`. |
| **Rate Limiting** | The `/chat/ask` endpoint supports configurable rate limiting. |
| **Internal API Protection** | Internal endpoints require the `X-Internal-Token` header and are disabled when `INTERNAL_TOKEN` is not set. |
| **Citation Validation** | Generated source identifiers are checked against retrieved context; invalid citations are removed. |
| **Untrusted Context Handling** | Retrieved passages are treated as untrusted input. |
| **Reranker Fallback** | If reranking fails, the system falls back to the RRF ranking. |

---

## ☁️ Deployment

### Frontend — Vercel

![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?style=flat-square&logo=vercel&logoColor=white)

- **Root Directory:** `frontend`
- **Environment Variable:** `VITE_API_URL`

```env
VITE_API_URL=https://your-backend-domain.com/api/v1
```

The frontend includes `vercel.json` for SPA routing.

### Backend — Docker

Build the image from the project root:

```bash
docker build -f backend/Dockerfile .
```

Configure the required environment variables on your hosting platform. The backend requires access to:

- ✅ Qdrant
- ✅ Processed dataset files
- ✅ Required embedding and reranker models

After deployment, verify readiness at:

```text
/health/ready
```

> [!TIP]
> Make sure `CORS_ORIGINS` includes your deployed frontend domain.

---

## 🧠 Design Decisions

- 💾 Conversation history is stored in browser `localStorage`.
- 📄 Only **document passages** are indexed; evaluation questions and reference answers are not.
- 🧪 Evaluation data is separated from the retrieval index to reduce data leakage.
- 📉 Reranker scores are shown as raw scores in the technical view, not as probabilities.
- 🐞 The retrieval debugging endpoint is disabled by default and can be enabled via configuration.

---

## 🔮 Future Improvements

- [ ] Expand supported Arabic document formats
- [ ] Improve retrieval quality through additional experiments
- [ ] Support larger document collections
- [ ] Optimize inference and model deployment
- [ ] Add more comprehensive evaluation datasets
- [ ] Improve multilingual and dialect-aware question understanding

---

## 👤 Author

<div align="center">

**Mohamed Khalil**

AI & Data Science Student | Machine Learning Enthusiast

[![GitHub](https://img.shields.io/badge/GitHub-@Mokhalil101-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Mokhalil101)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/imohamedtaha3)

<br/>

⭐ **If you like this project, give it a star!** ⭐

**Built with Python, FastAPI, React, Qdrant, and Hybrid RAG.**

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=120&section=footer" alt="footer" width="100%"/>

</div>
