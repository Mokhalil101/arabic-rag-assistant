const steps = [
  ["معالجة السؤال", "تطبيع النص العربي وإزالة التشكيل."],
  ["استرجاع كثيف", "بحث دلالي عبر Embeddings في Qdrant."],
  ["استرجاع BM25", "مطابقة الكلمات المفتاحية والأسماء."],
  ["دمج RRF", "دمج الترتيبين وإزالة التكرار."],
  ["إعادة ترتيب", "Cross-Encoder يعيد ترتيب المقاطع المرشحة."],
  ["توليد الإجابة", "نموذج لغوي يجيب من المقاطع فقط."],
  ["التحقق من المصادر", "استبعاد أي مصدر غير موجود فعلاً."],
];

export default function Pipeline() {
  return (
    <ol className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      {steps.map(([t, d], i) => (
        <li key={t} className="rounded-xl border border-line bg-white p-4">
          <span className="mb-2 flex h-7 w-7 items-center justify-center rounded-full bg-forest text-sm font-bold text-white">{i + 1}</span>
          <h3 className="font-semibold text-forest">{t}</h3>
          <p className="text-sm text-muted">{d}</p>
        </li>
      ))}
    </ol>
  );
}
