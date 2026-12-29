import { DisclaimerBanner } from '../components/common/DisclaimerBanner';
import { PageHeader } from '../components/common/PageHeader';

const TEAM = [
  { name: 'Anubhav Singh', program: 'B.Tech CSE (AI & ML), 2026–27' },
  { name: 'Ashok Gangwar', program: 'B.Tech CSE (AI & ML), 2026–27' },
  { name: 'Amit Kumar Verma', program: 'B.Tech CSE (AI & ML), 2026–27' },
];

export function AboutPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="About MediSense AI"
        subtitle="Multimodal Clinical Assistant for Early Disease Detection using Medical Imaging, Lab Reports and RAG-based Chatbot."
      />

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Academic Context</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-600">
          MediSense AI is a B.Tech final-year research-oriented capstone project developed in the
          Department of Computer Science &amp; Engineering (Artificial Intelligence &amp; Machine
          Learning) at <strong>KIET Group of Institutions, Ghaziabad, Uttar Pradesh, India</strong>{' '}
          for Academic Year <strong>2026–27</strong>.
        </p>
      </section>

      <div className="grid gap-5 md:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900">Team Members</h2>
          <ul className="mt-3 divide-y divide-slate-100">
            {TEAM.map((member) => (
              <li key={member.name} className="py-2.5">
                <p className="text-sm font-medium text-slate-900">{member.name}</p>
                <p className="text-xs text-slate-500">{member.program}</p>
              </li>
            ))}
          </ul>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900">Faculty Supervisor</h2>
          <div className="mt-3 rounded-lg bg-slate-50 p-4">
            <p className="text-sm font-semibold text-slate-900">Dr. Akansha Chaudhary</p>
            <p className="mt-1 text-xs text-slate-600">
              Department of CSE (Artificial Intelligence &amp; Machine Learning)
              <br />
              KIET Group of Institutions, Ghaziabad, Uttar Pradesh, India
            </p>
          </div>
        </section>
      </div>

      <DisclaimerBanner />
    </div>
  );
}
