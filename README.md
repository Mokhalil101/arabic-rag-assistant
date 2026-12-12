# Arabic Document Question Answering Assistant

RAG عربي كامل: **Dense + BM25 → RRF → Cross-Encoder Reranker → LLM → Citation Validation**
Frontend: React + Vite + Tailwind (RTL، 50/30/20) · Backend: FastAPI · Vector DB: Qdrant

## التشغيل المحلي (خطوة بخطوة)

```bash
# 1) Qdrant
docker compose up -d qdrant

# 2) Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # ضع LLM_API_KEY و INTERNAL_TOKEN
cd ..

# 3) البيانات (من جذر المشروع)
python scripts/download_dataset.py --inspect     # افحص الـ configs والأعمدة أولاً
python scripts/download_dataset.py               # نزّل ArabicRAGB
python scripts/prepare_dataset.py --max-pairs 1000
#   لو الأعمدة مختلفة: --question-col X --passage-col Y --answer-col Z --variant-col V
python scripts/build_index.py                    # embeddings + Qdrant

# 4) شغّل الـ API
cd backend && uvicorn app.main:app --reload      # http://localhost:8000/docs

# 5) Frontend
cd frontend && npm install && npm run dev        # http://localhost:5173
```

## التقييم
```bash
python scripts/run_evaluation.py --k 5                    # Recall/Precision/MRR/nDCG + Context P/R
python scripts/run_evaluation.py --k 5 --with-generation  # + Faithfulness / Answer Relevancy (LLM-judge)
```
النتائج تُكتب في `data/evaluation/results.json` وتظهر في صفحة **التقييم**. لا توجد أرقام وهمية: لو لم يُشغَّل التقييم تظهر رسالة "لم تُنشر نتائج".

## الاختبارات
```bash
cd backend && pytest          # preprocessing, RRF, citations, metrics, API
cd frontend && npm test
```

## الأمان والإعدادات
- مفاتيح LLM وQdrant في متغيرات البيئة فقط. CORS من `CORS_ORIGINS`.
- Rate limiting على `/chat/ask` (`RATE_LIMIT_PER_MINUTE`)؛ هو in-memory لكل instance.
- `/internal/*` محمية بالهيدر `X-Internal-Token` وتُغلق تماماً لو `INTERNAL_TOKEN` فارغ.
- نص المقاطع يُعامل كبيانات غير موثوقة، وأي استشهاد `[S#]` غير موجود في السياق يُحذف قبل الإرجاع.
- لو فشل الـ reranker يُستخدم ترتيب RRF **ويُسجَّل** في `pipeline.fallbacks` (عطّله بـ `RERANKER_FALLBACK=false`).

## النشر
- **Frontend (Vercel):** root=`frontend`، متغير `VITE_API_URL=https://<backend>/api/v1`. ملف `vercel.json` يغطي SPA routing.
- **Backend:** `docker build -f backend/Dockerfile .` من جذر المشروع، مع `backend/.env` أو متغيرات المنصة. يحتاج الـ API وصولاً لـ Qdrant وملفات `data/processed/` (مثبّتة كـ volume أو مبنية داخل الصورة بعد التحضير). النماذج (E5 + bge-reranker) تحتاج RAM كافٍ أو GPU.
- أضف `CORS_ORIGINS` بدومين الـ frontend. افحص `/health/ready` بعد النشر.

## قرارات تصميمية
- المحادثات محفوظة في **المتصفح (localStorage)** فقط (الخيار البديل المسموح في SRS 8.2)، فلا توجد endpoints للمحادثات ولا حاجة لـ PostgreSQL. خدمة Postgres في `docker-compose.yml` اختيارية للتوسع لاحقاً.
- منع التسريب: الأسئلة والإجابات المرجعية **لا تُفهرس أبداً**؛ فقط المقاطع. أسئلة التقييم (`split=eval`) تُختار بـ hash ثابت.
- درجات الـ reranker تُعرض في "العرض التقني" فقط كدرجات خام وليست احتمالات.
- `/chat/retrieve` للتصحيح ومعطّل افتراضياً (`ENABLE_RETRIEVE_ENDPOINT=true`).

## هيكل المشروع
`frontend/` · `backend/app/{api,core,schemas,services}` · `scripts/` · `data/{raw,processed,evaluation}` · `notebooks/`
