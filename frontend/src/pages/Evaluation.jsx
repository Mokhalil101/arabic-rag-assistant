import { useEffect, useState } from "react";
import PageShell from "../components/layout/PageShell.jsx";
import MetricsTable from "../components/evaluation/MetricsTable.jsx";
import { getEvaluation } from "../services/api.js";

export default function Evaluation() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getEvaluation().then(setData).catch((e) => setError(e.message));
  }, []);

  return (
    <PageShell>
      <div className="mx-auto max-w-5xl px-4 py-12">
        <h1 className="mb-2 text-3xl font-bold text-forest">نتائج التقييم</h1>
        <p className="mb-8 text-muted">
          مقارنة بين Dense وHybrid وHybrid + Reranking. تُعرض النتائج المقاسة فعلياً فقط.
        </p>
        {error && <p role="alert" className="rounded-lg bg-sand/30 p-4 text-forest">{error}</p>}
        {!data && !error && <p aria-live="polite" className="text-muted">جارٍ التحميل…</p>}
        {data && !data.available && (
          <p className="rounded-lg bg-sand/30 p-4 text-forest">لم تُنشر نتائج تقييم بعد. شغّل <span className="ltr">scripts/run_evaluation.py</span> من جهة المطوّر.</p>
        )}
        {data?.available && (
          <>
            <p className="mb-4 text-sm text-muted">
              عدد الأسئلة: {data.num_queries} · K = {data.k} · آخر تحديث: {new Date(data.generated_at).toLocaleString("ar-EG")}
            </p>
            <MetricsTable data={data} />
          </>
        )}
      </div>
    </PageShell>
  );
}
