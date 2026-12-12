/** Splits an answer into text parts and citation parts like [S1]. */
export function splitAnswer(text = "") {
  const parts = [];
  const re = /\[S(\d+)\]/g;
  let last = 0;
  let m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) parts.push({ type: "text", value: text.slice(last, m.index) });
    parts.push({ type: "cite", value: `S${m[1]}`, n: Number(m[1]) });
    last = m.index + m[0].length;
  }
  if (last < text.length) parts.push({ type: "text", value: text.slice(last) });
  return parts;
}

export function plainAnswer(text = "") {
  return text.replace(/\s*\[S\d+\]/g, "").trim();
}
