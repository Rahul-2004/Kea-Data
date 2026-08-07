"use client";

import { QueryHistoryItem } from "@/types/query";
import { clearHistory } from "@/lib/storage/history";

interface QueryHistoryProps {
  history: QueryHistoryItem[];
  onSelect: (question: string) => void;
  onClear: () => void;
}

export function QueryHistory({ history, onSelect, onClear }: QueryHistoryProps) {
  if (history.length === 0) return null;

  const handleClear = () => {
    clearHistory();
    onClear();
  };

  return (
    <div className="flex flex-col gap-4 border-t pt-6 mt-8">
      <div className="flex justify-between items-center">
        <h2 className="text-lg font-semibold text-gray-800">Recent Queries</h2>
        <button
          onClick={handleClear}
          className="text-sm text-red-600 hover:text-red-700 hover:underline"
        >
          Clear History
        </button>
      </div>
      <div className="flex flex-col gap-2 max-h-64 overflow-y-auto pr-2">
        {history.map((item) => (
          <div
            key={item.id}
            onClick={() => onSelect(item.question)}
            className="p-3 border border-gray-200 rounded-lg hover:bg-blue-50 hover:border-blue-200 cursor-pointer transition-colors bg-white shadow-sm flex flex-col gap-1"
          >
            <div className="flex justify-between items-start gap-4">
              <span className="text-sm text-gray-800 font-medium truncate flex-1">
                {item.question}
              </span>
              <span className={`text-xs px-2 py-0.5 rounded-full capitalize font-medium
                ${item.status === 'success' ? 'bg-green-100 text-green-800' : 
                  item.status === 'blocked' ? 'bg-orange-100 text-orange-800' :
                  item.status === 'unresolved' ? 'bg-gray-100 text-gray-800' : 
                  'bg-red-100 text-red-800'}`}
              >
                {item.status}
              </span>
            </div>
            <div className="flex justify-between text-xs text-gray-500">
              <span>{new Date(item.timestamp).toLocaleString()}</span>
              {item.dataset && <span className="font-mono">{item.dataset}</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
