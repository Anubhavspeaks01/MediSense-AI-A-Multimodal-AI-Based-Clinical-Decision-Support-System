import { PageHeader } from '../components/common/PageHeader';

const BENCHMARK_ROWS = [
  {
    module: 'Module 1: Chest X-ray (DenseNet121 + Grad-CAM)',
    metrics: 'Accuracy, Precision, Recall, F1-score, Macro ROC-AUC',
    status: 'Evaluation pending',
  },
  {
    module: 'Module 2: Lab Reports (EasyOCR vs. PaddleOCR)',
    metrics: 'CER, WER, Field Extraction Accuracy, Out-of-Range Accuracy',
    status: 'Evaluation pending',
  },
  {
    module: 'Module 3: Bilingual Medical RAG (English & Hindi)',
    metrics: 'Precision@k, Recall@k, MRR, Faithfulness, Citation Validity',
    status: 'Evaluation pending',
  },
];

const REFERENCES = [
  'Huang et al. (2017) — Densely Connected Convolutional Networks (CVPR, arXiv:1608.06993)',
  'Selvaraju et al. (2017) — Grad-CAM: Visual Explanations from Deep Networks (ICCV, arXiv:1610.02391)',
  'Wang et al. (2017) — ChestX-ray8/14 Dataset (CVPR, arXiv:1705.02315)',
  'Rajpurkar et al. (2017) — CheXNet (arXiv:1711.05225)',
  'Irvin et al. (2019) — CheXpert (arXiv:1901.07031)',
  'Du et al. (2020) — PP-OCR: A Practical Ultra Lightweight OCR System (arXiv:2009.09941)',
  'Johnson et al. (2017) — FAISS Billion-Scale Similarity Search (arXiv:1702.08734)',
  'Reimers & Gurevych (2019) — Sentence-BERT (arXiv:1908.10084)',
  'Lewis et al. (2020) — Retrieval-Augmented Generation (NeurIPS, arXiv:2005.11401)',
  'Chen et al. (2024) — BGE M3-Embedding (arXiv:2402.03216)',
  'Es et al. (2023) — RAGAS Automated RAG Evaluation (arXiv:2309.15217)',
];

export function ResearchPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Research & Methodology"
        subtitle="Evaluation protocol, reproducibility principles, and foundational literature behind MediSense AI."
      />

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Benchmark Status</h2>
        <p className="mt-1 text-sm text-slate-600">
          Experimental metrics are only recorded after reproducible evaluations complete. No
          synthetic or placeholder accuracy figures are published.
        </p>
        <div className="mt-4 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-2.5">Module</th>
                <th className="px-4 py-2.5">Planned Evaluation Metrics</th>
                <th className="px-4 py-2.5">Verified Results</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {BENCHMARK_ROWS.map((row) => (
                <tr key={row.module}>
                  <td className="px-4 py-3 font-medium text-slate-900">{row.module}</td>
                  <td className="px-4 py-3 text-slate-600">{row.metrics}</td>
                  <td className="px-4 py-3 font-medium text-amber-700">{row.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="grid gap-5 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Reproducibility &amp; Data Hygiene</h3>
          <ul className="mt-2.5 list-disc space-y-1.5 pl-5 text-sm text-slate-600">
            <li>Patient-level GroupShuffleSplit prevents data leakage across radiograph splits.</li>
            <li>Original lab units and printed reference intervals are preserved without defaults.</li>
            <li>RAG answers require inline citations verified against retrieved passage indices.</li>
            <li>Explicit abstention triggers whenever similarity falls below configured thresholds.</li>
          </ul>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Ethical &amp; Regulatory Awareness</h3>
          <ul className="mt-2.5 list-disc space-y-1.5 pl-5 text-sm text-slate-600">
            <li>Stateless ephemeral processing with zero persistence of uploaded documents.</li>
            <li>PHI/secret redaction in structured JSON request logs.</li>
            <li>Designed with awareness of India&apos;s DPDP Act, 2023 principles.</li>
            <li>Intended strictly for academic evaluation and human-in-the-loop review.</li>
          </ul>
        </div>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Foundational References</h2>
        <ol className="mt-3 list-decimal space-y-1.5 pl-5 text-sm text-slate-700">
          {REFERENCES.map((ref) => (
            <li key={ref}>{ref}</li>
          ))}
        </ol>
      </section>
    </div>
  );
}
