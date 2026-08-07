"use client";

import { QueryResponse } from "@/types/query";
import { RecordsTable } from "./RecordsTable";
import { SqlPanel } from "./SqlPanel";
import { TracePanel } from "./TracePanel";
import { ValidationPanel } from "./ValidationPanel";

interface AnswerPanelProps {
  result: QueryResponse | null;
}

export function AnswerPanel({ result }: AnswerPanelProps) {
  if (!result) return null;

  if (result.status === "error") {
    return (
      <div className="bg-red-50 border border-red-200 text-red-800 p-6 rounded-lg mt-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-2">Error</h2>
        <p className="text-sm">{result.reason}</p>
      </div>
    );
  }

  if (result.status === "unresolved") {
    return (
      <div className="bg-gray-100 border border-gray-300 text-gray-800 p-6 rounded-lg mt-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-2">Unable to answer from the available schema</h2>
        <p className="text-sm text-gray-700 font-medium">{result.reason}</p>
      </div>
    );
  }

  if (result.status === "blocked") {
    return (
      <div className="bg-orange-50 border border-orange-200 text-orange-900 p-6 rounded-lg mt-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Query blocked before execution</h2>
        <p className="text-sm mb-4">The query did not pass the backend&apos;s validation requirements.</p>
        <p className="text-sm font-semibold mb-2">Reason:</p>
        <p className="text-sm text-orange-800 bg-white p-3 rounded border border-orange-100 mb-4">
          {result.reason}
        </p>
        <ValidationPanel messages={result.validationMessages} />
        <p className="text-sm mt-4 font-semibold italic text-orange-800">
          No SQL was executed.
        </p>
      </div>
    );
  }

  // Success Response
  return (
    <div className="flex flex-col lg:flex-row gap-6 mt-6">
      {/* Left Column: Answer / Records */}
      <div className="flex-1 flex flex-col gap-6">
        <div className="bg-white border rounded-lg shadow-sm p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4 border-b pb-2">Results</h2>
          {result.answer && (
            <div className="mb-6 p-4 bg-green-50 text-green-900 rounded-lg border border-green-200 shadow-sm text-lg font-medium">
              {result.answer}
            </div>
          )}
          <RecordsTable columns={result.columns} rows={result.rows} />
        </div>
      </div>

      {/* Right Column: Query Details */}
      <div className="lg:w-1/3 flex flex-col gap-6">
        <div className="bg-white border rounded-lg shadow-sm p-6 flex flex-col gap-6">
          <h2 className="text-lg font-semibold text-gray-800 border-b pb-2">Query Details</h2>
          
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-gray-600">Status:</span>
            <span className="text-xs px-2 py-1 bg-green-100 text-green-800 rounded-full font-bold uppercase tracking-wide">
              Success
            </span>
          </div>

          <TracePanel 
            dataset={result.dataset} 
            tables={result.tables} 
            cited_tables={result.cited_tables}
            generator_mode={result.generator_mode}
          />
          
          <SqlPanel sql={result.sql} />

          <ValidationPanel messages={result.validationMessages} />
        </div>
      </div>
    </div>
  );
}
