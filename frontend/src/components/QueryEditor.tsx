"use client";

import { useState } from "react";
import { runQuery } from "@/lib/api/query";
import { QueryRequest, QueryResponse } from "@/types/query";
import { saveHistoryItem } from "@/lib/storage/history";

interface QueryEditorProps {
  onResult: (result: QueryResponse | null) => void;
  setLoading: (loading: boolean) => void;
  isLoading: boolean;
  question: string;
  setQuestion: (q: string) => void;
  refreshHistory: () => void;
}

export function QueryEditor({
  onResult,
  setLoading,
  isLoading,
  question,
  setQuestion,
  refreshHistory,
}: QueryEditorProps) {
  const handleSubmit = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!question.trim() || isLoading) return;

    setLoading(true);
    onResult(null); // clear previous results
    
    const request: QueryRequest = { question };
    const response = await runQuery(request);
    
    onResult(response);
    setLoading(false);

    // Save to history
    saveHistoryItem({
      id: crypto.randomUUID(),
      question,
      status: response.status,
      timestamp: new Date().toISOString(),
      dataset: response.status === "success" ? response.dataset : undefined,
    });
    refreshHistory();
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <label htmlFor="question" className="text-sm font-medium text-gray-700">
        Ask a question
      </label>
      <textarea
        id="question"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        onKeyDown={handleKeyDown}
        className="w-full min-h-[120px] p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-sans text-base resize-y"
        placeholder="e.g. How many carriers do we have?"
        disabled={isLoading}
      />
      <div className="flex justify-end">
        <button
          type="submit"
          disabled={!question.trim() || isLoading}
          className="px-6 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? (
            <span className="flex items-center gap-2">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Running query…
            </span>
          ) : (
            "Run Query"
          )}
        </button>
      </div>
    </form>
  );
}
