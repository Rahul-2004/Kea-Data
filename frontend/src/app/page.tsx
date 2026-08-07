"use client";

import { useState, useEffect } from "react";
import { QueryEditor } from "@/components/QueryEditor";
import { AnswerPanel } from "@/components/AnswerPanel";
import { QueryHistory } from "@/components/QueryHistory";
import { getHistory } from "@/lib/storage/history";
import { QueryHistoryItem, QueryResponse } from "@/types/query";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [isLoading, setLoading] = useState(false);
  const [history, setHistory] = useState<QueryHistoryItem[]>([]);

  const loadHistory = () => {
    setHistory(getHistory());
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleHistorySelect = (historicalQuestion: string) => {
    setQuestion(historicalQuestion);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <main className="min-h-screen bg-gray-50 text-gray-900 py-8 px-4 sm:px-6 lg:px-8 font-sans">
      <div className="max-w-7xl mx-auto space-y-8">
        
        <header className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 tracking-tight">Text-to-SQL Workspace</h1>
          <p className="text-gray-500 mt-2 text-sm">Query your relational database using natural language.</p>
        </header>

        <section className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
          <QueryEditor
            question={question}
            setQuestion={setQuestion}
            onResult={setResult}
            isLoading={isLoading}
            setLoading={setLoading}
            refreshHistory={loadHistory}
          />
        </section>

        <section aria-live="polite">
          <AnswerPanel result={result} />
        </section>

        <section>
          <QueryHistory
            history={history}
            onSelect={handleHistorySelect}
            onClear={loadHistory}
          />
        </section>

      </div>
    </main>
  );
}
