import { useState } from "react";
import { AlertTriangle, Check, Copy, Loader2, Info } from "lucide-react";
import SourceCard from "../citations/SourceCard.jsx";
import { plainAnswer, splitAnswer } from "../../utils/answer.js";

export default function AssistantMessage({ msg }) {
  const [openIds, setOpenIds] = useState(() => new Set());
  const [copied, setCopied] = useState(false);
  const [technical, setTechnical] = useState(false);

  if (msg.status === "loading")
    return (
      <div role="status" aria-live="polite" className="flex items-center gap-2 rounded-2xl border border-line bg-white p-4 text-muted">
        <Loader2 className="h-5 w-5 animate-spin text-forest" aria-hidden /> جارٍ البحث وتوليد الإجابة…
      </div>
    );

  if (msg.status === "error")
    return (
      <div role="alert" className="flex items-start gap-2 rounded-2xl border border-sand bg-sand/20 p-4 text-forest">
        <AlertTriangle className="mt-1 h-5 w-5 shrink-0" aria-hidden /> <p>{msg.content}</p>
      </div>
    );

  const sources = msg.sources || [];
  const cited = sources.filter((s) => s.cited);
  const toggle = (label) =>
    setOpenIds((prev) => {
      const n = new Set(prev);
      n.has(label) ? n.delete(label) : n.add(label);
      return n;
    });
  const jump = (label) => {
    setOpenIds((p) => new Set(p).add(label));
    setTimeout(() => document.getElementById(`src-${msg.id}-${label}`)?.scrollIntoView({ behavior: "smooth", block: "nearest" }), 50);
  };
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(plainAnswer(msg.content));
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch { /* clipboard unavailable */ }
  };
  const fallbacks = msg.pipeline?.fallbacks || [];

  return (
    <article className="rounded-2xl border border-line bg-white p-4 shadow-sm">
      {msg.status === "insufficient_context" && (
        <p className="mb-2 flex items-center gap-2 text-sm text-forest">
          <Info className="h-4 w-4" aria-hidden /> المصادر المتاحة لا تكفي للإجابة بثقة.
        </p>
      )}
      <p className="answer-text">
        {splitAnswer(msg.content).map((p, i) =>
          p.type === "text" ? (
            <span key={i}>{p.value}</span>
          ) : (
            <button
              key={i}
              type="button"
              onClick={() => jump(p.value)}
              aria-label={`المصدر ${p.n}`}
              className="mx-0.5 inline-flex h-5 min-w-5 items-center justify-center rounded bg-sand/50 px-1 align-middle text-xs font-bold text-forest hover:bg-sand"
            >
              {p.n}
            </button>
          )
        )}
      </p>

      <div className="mt-3 flex flex-wrap items-center gap-3 border-t border-line pt-3 text-sm">
        <button type="button" onClick={copy} className="flex items-center gap-1 rounded-lg px-2 py-1 text-forest hover:bg-sand/20">
          {copied ? <Check className="h-4 w-4" aria-hidden /> : <Copy className="h-4 w-4" aria-hidden />}
          {copied ? "تم النسخ" : "نسخ الإجابة"}
        </button>
        {sources.length > 0 && (
          <span className="text-muted">
            {cited.length > 0 ? `${cited.length} مصدر مستشهد به` : "لا استشهادات"} · {sources.length} مقاطع مسترجعة
          </span>
        )}
        {sources.length > 0 && (
          <label className="ms-auto flex cursor-pointer items-center gap-1 text-xs text-muted">
            <input type="checkbox" checked={technical} onChange={(e) => setTechnical(e.target.checked)} /> عرض تقني
          </label>
        )}
      </div>

      {technical && (
        <div className="ltr mt-2 rounded bg-sand/20 p-2 text-xs text-forest">
          timings(ms): {JSON.stringify(msg.pipeline?.timings_ms || {})}
          {fallbacks.length > 0 && <div>fallbacks: {fallbacks.join(", ")}</div>}
          <div>reranker scores are raw relevance scores, not probabilities.</div>
        </div>
      )}
      {fallbacks.length > 0 && !technical && (
        <p className="mt-2 text-xs text-muted">ملاحظة: تم استخدام ترتيب بديل بسبب عدم توفر خدمة إعادة الترتيب مؤقتاً.</p>
      )}

      {sources.length > 0 && (
        <div className="mt-3 space-y-2" aria-label="المصادر">
          {sources.map((s) => (
            <SourceCard
              key={s.label}
              source={s}
              open={openIds.has(s.label)}
              onToggle={() => toggle(s.label)}
              technical={technical}
              anchorId={`src-${msg.id}-${s.label}`}
            />
          ))}
        </div>
      )}
    </article>
  );
}
