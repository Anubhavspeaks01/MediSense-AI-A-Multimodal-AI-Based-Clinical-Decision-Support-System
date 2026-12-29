import { Link } from 'react-router-dom';
import {
  Activity,
  ArrowRight,
  FileText,
  MessageSquareText,
  ScanLine,
  ShieldCheck,
} from 'lucide-react';
import { DisclaimerBanner } from '../components/common/DisclaimerBanner';

const MODULES = [
  {
    title: 'Chest X-ray Analysis',
    desc: 'DenseNet121 multi-label thoracic abnormality classification with Grad-CAM approximate visual explanations.',
    to: '/xray',
    icon: ScanLine,
  },
  {
    title: 'Laboratory Report Intelligence',
    desc: 'PDF and scanned report extraction using PyMuPDF, PaddleOCR/EasyOCR interfaces, and printed reference-interval comparison.',
    to: '/laboratory',
    icon: FileText,
  },
  {
    title: 'Bilingual Medical RAG Chatbot',
    desc: 'Hindi and English medical Q&A grounded strictly in curated WHO, MedlinePlus, NHS, and ICMR sources with citations.',
    to: '/chatbot',
    icon: MessageSquareText,
  },
];

export function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-clinical-700 text-white">
              <Activity className="h-4 w-4" aria-hidden="true" />
            </div>
            <span className="text-base font-bold tracking-tight">MediSense AI</span>
          </div>
          <nav className="flex items-center gap-4 text-sm">
            <Link to="/research" className="text-slate-600 hover:text-slate-900">
              Research
            </Link>
            <Link to="/about" className="text-slate-600 hover:text-slate-900">
              About
            </Link>
            <Link
              to="/dashboard"
              className="rounded-lg bg-clinical-700 px-3.5 py-2 font-medium text-white hover:bg-clinical-800"
            >
              Open Dashboard
            </Link>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-16 sm:px-6 lg:py-20">
        <div className="max-w-3xl">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-clinical-50 px-3 py-1 text-xs font-medium text-clinical-800 ring-1 ring-inset ring-clinical-200">
            <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
            B.Tech CSE (AI & ML) Capstone · 2026–27
          </span>
          <h1 className="mt-5 text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
            Multimodal Clinical Decision-Support Research Prototype
          </h1>
          <p className="mt-4 text-lg leading-relaxed text-slate-600">
            MediSense AI integrates chest radiograph analysis, structured laboratory report
            intelligence, and a bilingual (Hindi &amp; English) citation-backed medical RAG
            assistant in a modular, privacy-conscious web platform.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-2 rounded-lg bg-clinical-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-clinical-800"
            >
              Launch Dashboard
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
            <Link
              to="/settings"
              className="inline-flex items-center rounded-lg border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            >
              Inspect System Readiness
            </Link>
          </div>
        </div>

        <section className="mt-14 grid gap-6 md:grid-cols-3" aria-label="Core AI modules">
          {MODULES.map(({ title, desc, to, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className="group rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-clinical-300 hover:shadow-md"
            >
              <div className="inline-flex rounded-lg bg-clinical-50 p-2.5 text-clinical-700">
                <Icon className="h-5 w-5" aria-hidden="true" />
              </div>
              <h2 className="mt-4 text-base font-semibold text-slate-900 group-hover:text-clinical-800">
                {title}
              </h2>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">{desc}</p>
            </Link>
          ))}
        </section>

        <div className="mt-12">
          <DisclaimerBanner />
        </div>
      </main>

      <footer className="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-500">
        KIET Group of Institutions, Ghaziabad, Uttar Pradesh, India · Supervised by Dr. Akansha
        Chaudhary
      </footer>
    </div>
  );
}
