const NAMES = { dense: "Dense Retrieval", hybrid: "Hybrid Retrieval", hybrid_rerank: "Hybrid + Reranking" };
const pct = (v) => (v == null ? "—" : v.toFixed(3));

export default function MetricsTable({ data }) {
  const cfgs = Object.keys(NAMES).filter((k) => data.configs?.[k]);
  const retrievalKeys = Object.keys(data.configs[cfgs[0]].retrieval);
  const hasGen = cfgs.some((c) => data.configs[c].generation);
  const rows = [
    ...retrievalKeys.map((k) => ({ k, get: (c) => data.configs[c].retrieval[k] })),
    ...(hasGen
      ? ["faithfulness", "answer_relevancy"].map((k) => ({ k, get: (c) => data.configs[c].generation?.[k] }))
      : []),
  ];
  const best = (row) => Math.max(...cfgs.map((c) => row.get(c) ?? -1));

  return (
    <>
      <div className="overflow-x-auto rounded-xl border border-line">
        <table className="w-full min-w-[520px] text-sm">
          <thead className="bg-forest text-white">
            <tr>
              <th className="p-3 text-start">المقياس</th>
              {cfgs.map((c) => <th key={c} className="ltr p-3">{NAMES[c]}</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.k} className="border-t border-line">
                <td className="ltr p-3 text-start font-medium">{r.k}</td>
                {cfgs.map((c) => (
                  <td key={c} className={`p-3 text-center ${r.get(c) === best(r) ? "bg-sand/30 font-bold text-forest" : ""}`}>
                    {pct(r.get(c))}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="mt-8 grid gap-6 sm:grid-cols-2">
        {rows.slice(0, 4).map((r) => (
          <figure key={r.k} className="rounded-xl border border-line p-4">
            <figcaption className="ltr mb-3 text-sm font-semibold text-forest">{r.k}</figcaption>
            {cfgs.map((c) => (
              <div key={c} className="mb-2 flex items-center gap-2 text-xs">
                <span className="ltr w-28 shrink-0 text-muted">{NAMES[c]}</span>
                <div className="h-3 flex-1 rounded bg-sand/20">
                  <div className="h-3 rounded bg-forest" style={{ width: `${Math.round((r.get(c) || 0) * 100)}%` }} />
                </div>
                <span className="w-10 text-end">{pct(r.get(c))}</span>
              </div>
            ))}
          </figure>
        ))}
      </div>
    </>
  );
}
