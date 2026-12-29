import { useState, type FormEvent } from 'react';
import { ExternalLink, Send, Trash2 } from 'lucide-react';
import { DisclaimerBanner } from '../components/common/DisclaimerBanner';
import { ErrorAlert } from '../components/common/ErrorAlert';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { PageHeader } from '../components/common/PageHeader';
import { StatusBadge } from '../components/common/StatusBadge';
import { useSessionActivity } from '../context/SessionActivityContext';
import { useSystemStatus } from '../context/SystemStatusContext';
import { extractApiErrorMessage } from '../services/api';
import { queryMedicalChatbot } from '../services/chatbotService';
import type { ChatMessage, ChatbotQueryResponse, LanguageCode } from '../types/api';

interface ThreadEntry {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  meta?: ChatbotQueryResponse;
}

const SUGGESTED_QUESTIONS: Record<'en' | 'hi', string[]> = {
  en: [
    'What does a hemoglobin blood test measure?',
    'What are common causes of elevated fasting blood glucose?',
    'When should someone consult a doctor for a persistent cough?',
  ],
  hi: [
    'हीमोग्लोबिन जांच क्या मापती है?',
    'लगातार खांसी होने पर डॉक्टर से कब मिलना चाहिए?',
    'एनीमिया के सामान्य लक्षण क्या हैं?',
  ],
};

export function ChatbotPage() {
  const { status: sysStatus } = useSystemStatus();
  const { recordActivity } = useSessionActivity();

  const [language, setLanguage] = useState<LanguageCode>('auto');
  const [input, setInput] = useState('');
  const [thread, setThread] = useState<ThreadEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendQuery = async (queryText: string) => {
    const trimmed = queryText.trim();
    if (trimmed.length < 2 || loading) return;

    const history: ChatMessage[] = thread
      .slice(-8)
      .map((entry) => ({ role: entry.role, content: entry.content }));

    const userEntry: ThreadEntry = {
      id: `u-${Date.now()}`,
      role: 'user',
      content: trimmed,
    };
    setThread((prev) => [...prev, userEntry]);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      const response = await queryMedicalChatbot({
        query: trimmed,
        language,
        conversation_history: history,
      });
      setThread((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          content: response.answer,
          meta: response,
        },
      ]);
      recordActivity({
        module: 'chatbot',
        action: `RAG Query (${response.detected_language.toUpperCase()})`,
        outcome: response.status,
      });
    } catch (err) {
      setError(extractApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    void sendQuery(input);
  };

  const activeSuggestions = language === 'hi' ? SUGGESTED_QUESTIONS.hi : SUGGESTED_QUESTIONS.en;

  return (
    <div className="space-y-5">
      <PageHeader
        title="Bilingual Medical RAG Chatbot"
        subtitle="Hindi and English medical Q&A grounded strictly in curated authoritative sources with explicit citations."
        badge={sysStatus ? <StatusBadge variant={sysStatus.modules.chatbot.status} /> : undefined}
        actions={
          <div className="flex items-center gap-2">
            <label htmlFor="chat-lang" className="text-xs font-medium text-slate-600">
              Language
            </label>
            <select
              id="chat-lang"
              value={language}
              onChange={(e) => setLanguage(e.target.value as LanguageCode)}
              className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-800"
            >
              <option value="auto">Auto Detect</option>
              <option value="en">English</option>
              <option value="hi">हिंदी (Hindi)</option>
            </select>
            {thread.length > 0 && (
              <button
                type="button"
                onClick={() => setThread([])}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-600 hover:bg-slate-50"
              >
                <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                Clear
              </button>
            )}
          </div>
        }
      />

      <DisclaimerBanner compact />

      <div className="flex min-h-[28rem] flex-col rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex-1 space-y-4 overflow-y-auto p-5">
          {thread.length === 0 ? (
            <div className="py-8 text-center">
              <p className="text-sm font-medium text-slate-700">
                Ask a general educational medical question in English or Hindi.
              </p>
              <p className="mt-1 text-xs text-slate-500">
                The assistant abstains when supporting evidence is unavailable and never prescribes
                medications or dosages.
              </p>
              <div className="mx-auto mt-5 grid max-w-2xl gap-2 sm:grid-cols-3">
                {activeSuggestions.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() => void sendQuery(prompt)}
                    className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-left text-xs text-slate-700 transition hover:border-clinical-300 hover:bg-clinical-50"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            thread.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-2xl rounded-xl px-4 py-3 text-sm leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-clinical-700 text-white'
                      : 'border border-slate-200 bg-slate-50 text-slate-900'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>

                  {msg.meta && (
                    <div className="mt-3 space-y-2 border-t border-slate-200 pt-2.5 text-xs">
                      <div className="flex flex-wrap items-center gap-2">
                        <StatusBadge
                          variant={
                            msg.meta.status === 'answered'
                              ? 'ready'
                              : msg.meta.status === 'retrieval_only'
                                ? 'partial'
                                : 'not_configured'
                          }
                          label={msg.meta.status.replace(/_/g, ' ')}
                        />
                        <span className="text-slate-500">
                          Language: {msg.meta.detected_language.toUpperCase()}
                        </span>
                        {msg.meta.llm_provider_used && (
                          <span className="text-slate-500">
                            Provider: {msg.meta.llm_provider_used}
                          </span>
                        )}
                      </div>

                      {msg.meta.setup_instructions.length > 0 && (
                        <ul className="space-y-1 rounded-lg bg-white p-2.5 font-mono text-[11px] text-slate-600 ring-1 ring-slate-200">
                          {msg.meta.setup_instructions.map((step, idx) => (
                            <li key={idx}>{step}</li>
                          ))}
                        </ul>
                      )}

                      {msg.meta.citations.length > 0 && (
                        <div className="space-y-1.5 pt-1">
                          <p className="font-semibold text-slate-700">Sources</p>
                          {msg.meta.citations.map((cite) => (
                            <div
                              key={cite.citation_id}
                              className="rounded-lg bg-white p-2.5 ring-1 ring-slate-200"
                            >
                              <div className="flex items-start justify-between gap-2">
                                <span className="font-medium text-slate-900">
                                  [{cite.citation_id}] {cite.source_org} — {cite.document_title}
                                </span>
                                <span className="shrink-0 text-[11px] text-slate-500">
                                  {(cite.similarity_score * 100).toFixed(0)}%
                                </span>
                              </div>
                              <p className="mt-1 text-[11px] text-slate-600">{cite.excerpt}</p>
                              {cite.url && (
                                <a
                                  href={cite.url}
                                  target="_blank"
                                  rel="noreferrer"
                                  className="mt-1 inline-flex items-center gap-1 text-[11px] font-medium text-clinical-700 hover:underline"
                                >
                                  View source
                                  <ExternalLink className="h-3 w-3" aria-hidden="true" />
                                </a>
                              )}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}

          {loading && (
            <div className="flex justify-start">
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
                <LoadingSpinner label="Searching authoritative sources..." />
              </div>
            </div>
          )}

          {error && <ErrorAlert title="Chatbot request failed" message={error} />}
        </div>

        <form onSubmit={handleSubmit} className="border-t border-slate-200 p-4">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                language === 'hi'
                  ? 'अपना सामान्य चिकित्सा प्रश्न यहाँ लिखें...'
                  : 'Ask a general medical question in English or Hindi...'
              }
              disabled={loading}
              aria-label="Medical question input"
              className="flex-1 rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-clinical-600 focus:outline-none"
            />
            <button
              type="submit"
              disabled={loading || input.trim().length < 2}
              className="inline-flex items-center gap-2 rounded-lg bg-clinical-700 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-clinical-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Send className="h-4 w-4" aria-hidden="true" />
              Send
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
