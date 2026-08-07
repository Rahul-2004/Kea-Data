"use client";

import { useState } from "react";

interface SqlPanelProps {
  sql: string;
}

export function SqlPanel({ sql }: SqlPanelProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(sql);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-700">Generated SQL</h3>
        <button
          onClick={handleCopy}
          className="text-xs px-3 py-1 bg-gray-200 hover:bg-gray-300 text-gray-700 rounded transition-colors font-medium"
        >
          {copied ? "Copied!" : "Copy SQL"}
        </button>
      </div>
      <div className="relative border border-gray-200 rounded-lg bg-gray-50 overflow-hidden">
        <pre className="p-4 text-sm text-gray-800 font-mono overflow-x-auto whitespace-pre">
          {sql}
        </pre>
      </div>
    </div>
  );
}
