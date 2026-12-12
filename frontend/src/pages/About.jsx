import PageShell from "../components/layout/PageShell.jsx";
import Pipeline from "../components/common/Pipeline.jsx";

const sections = [
  ["أهداف المشروع", "بناء موقع عربي أولاً للإجابة عن الأسئلة اعتماداً على مستندات محددة، مع إظهار المصادر وقياس الجودة فعلياً."],
  ["مجموعة البيانات ArabicRAGB", "مجموعة أسئلة ومقاطع بعدة لهجات: الفصحى، المصرية، الخليجية، الشامية، المغاربية. تُفصل مقاطع المعرفة عن أسئلة التقييم لتجنّب التسريب."],
  ["Retrieval-Augmented Generation", "يُسترجع السياق أولاً ثم يُمرَّر للنموذج اللغوي ليجيب منه فقط، فتقلّ الهلوسة وتصبح الإجابة قابلة للتحقق."],
  ["الاسترجاع الهجين", "البحث الدلالي يلتقط المعنى، وBM25 يلتقط الكلمات والأسماء الدقيقة، ويُدمجان بطريقة Reciprocal Rank Fusion."],
  ["إعادة الترتيب بـ Cross-Encoder", "نموذج مدرّب مسبقاً (bge-reranker-v2-m3) يقرأ السؤال والمقطع معاً ويعيد ترتيب المرشحين. درجاته نسبية وليست احتمالات معايَرة."],
  ["النموذج اللغوي", "نموذج مدرّب مسبقاً عبر مزوّد قابل للضبط، بلا أي تدريب أو ضبط دقيق. يُعامل نص المقاطع كبيانات غير موثوقة (حماية من Prompt Injection)."],
  ["التقنيات", "React + Vite + Tailwind للواجهة، FastAPI للخلفية، Qdrant للمتجهات، Hugging Face Transformers للنماذج."],
];

export default function About() {
  return (
    <PageShell>
      <div className="mx-auto max-w-4xl px-4 py-12">
        <h1 className="mb-8 text-3xl font-bold text-forest">عن المشروع</h1>
        <div className="space-y-4">
          {sections.map(([t, d]) => (
            <section key={t} className="rounded-xl border border-line border-s-4 border-s-sand bg-white p-5">
              <h2 className="mb-1 text-lg font-semibold text-forest">{t}</h2>
              <p className="text-muted">{d}</p>
            </section>
          ))}
        </div>
        <h2 className="mb-4 mt-12 text-2xl font-bold text-forest">مسار المعالجة</h2>
        <Pipeline />
      </div>
    </PageShell>
  );
}
