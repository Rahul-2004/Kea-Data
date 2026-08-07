"use client";

interface TracePanelProps {
  dataset: string;
  tables: string[];
  cited_tables?: string[];
  generator_mode?: string;
}

export function TracePanel({ dataset, tables, cited_tables, generator_mode }: TracePanelProps) {
  return (
    <div className="flex flex-col gap-4 text-sm bg-gray-50 border border-gray-200 p-4 rounded-lg">
      <div>
        <span className="font-semibold text-gray-700">Dataset: </span>
        <span className="font-mono text-gray-800 bg-white px-1.5 py-0.5 rounded border">{dataset}</span>
      </div>
      
      {generator_mode && (
        <div>
          <span className="font-semibold text-gray-700">Generator Mode: </span>
          <span className="font-mono text-gray-800 bg-white px-1.5 py-0.5 rounded border">{generator_mode}</span>
        </div>
      )}

      {tables.length > 0 && (
        <div>
          <span className="font-semibold text-gray-700 block mb-1">Retrieved Tables:</span>
          <div className="flex flex-wrap gap-2 mt-1">
            {tables.map(t => (
              <span key={t} className="font-mono text-xs text-gray-700 bg-white px-2 py-1 rounded border shadow-sm">
                {t}
              </span>
            ))}
          </div>
        </div>
      )}

      {cited_tables && cited_tables.length > 0 && (
        <div>
          <span className="font-semibold text-gray-700 block mb-1">Cited Tables (SQL):</span>
          <div className="flex flex-wrap gap-2 mt-1">
            {cited_tables.map(t => (
              <span key={t} className="font-mono text-xs text-blue-800 bg-blue-50 px-2 py-1 rounded border border-blue-200 shadow-sm">
                {t}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
