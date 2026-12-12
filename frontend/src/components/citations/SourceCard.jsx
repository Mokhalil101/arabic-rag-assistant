import { ChevronDown } from "lucide-react";

export default function SourceCard({ source, open, onToggle, technical, anchorId }) {
  const variant = source.metadata?.language_variant;
  return (
    <div id={anchorId} className={`rounded-lg border bg-white ${source.cited ? "border-sand" : "border-line"}`}>
      <button
        type="button"
        onClick={onToggle}
        aria-expanded={open}
        className="flex w-full items-center justify-between gap-2 p-3 text-start"
      >
        <span className="flex flex-wrap items-center gap-2 text-sm">
          <span className="rounded bg-sand/40 px-2 py-0.5 font-semibold text-forest">{source.label}</span>
          <span className="ltr text-muted">{source.passage_id}</span>
          {variant && <span className="rounded-full bg-sand/20 px-2 text-xs text-forest">{variant}</span>}
          {!source.cited && <span className="text-xs text-muted">(استُرجع ولم يُستشهد به)</span>}
        </span>
        <ChevronDown className={`h-4 w-4 shrink-0 transition ${open ? "rotate-180" : ""}`} aria-hidden />
      </button>
      {open && (
        <div className="border-t border-line p-3 text-sm">
          <p className="answer-text">{source.content}</p>
          <dl className="ltr mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
            <div><dt className="inline">source: </dt><dd className="inline">{source.source}</dd></div>
            {source.document_id && <div><dt className="inline">document: </dt><dd className="inline">{source.document_id}</dd></div>}
            <div><dt className="inline">rank: </dt><dd className="inline">{source.rank}</dd></div>
            {technical && source.reranker_score != null && (
              <div><dt className="inline">reranker score (raw): </dt><dd className="inline">{source.reranker_score.toFixed(3)}</dd></div>
            )}
          </dl>
        </div>
      )}
    </div>
  );
}
