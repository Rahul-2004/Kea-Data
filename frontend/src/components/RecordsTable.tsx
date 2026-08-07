"use client";

interface RecordsTableProps {
  columns: string[];
  rows: Record<string, any>[];
}

export function RecordsTable({ columns, rows }: RecordsTableProps) {
  if (columns.length === 0) {
    return (
      <div className="p-4 border rounded-lg bg-gray-50 text-gray-600 text-sm">
        No records to display.
      </div>
    );
  }

  return (
    <div className="w-full overflow-x-auto border border-gray-200 rounded-lg shadow-sm bg-white max-h-[500px] overflow-y-auto">
      <table className="w-full text-sm text-left whitespace-nowrap">
        <thead className="text-xs text-gray-700 uppercase bg-gray-100 sticky top-0">
          <tr>
            {columns.map((col, i) => (
              <th key={i} className="px-6 py-3 font-semibold text-gray-900 border-b">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 ? (
            <tr>
              <td
                colSpan={columns.length}
                className="px-6 py-4 text-center text-gray-500 italic"
              >
                Query succeeded. No rows returned.
              </td>
            </tr>
          ) : (
            rows.map((row, i) => (
              <tr
                key={i}
                className="bg-white border-b hover:bg-gray-50 transition-colors"
              >
                {columns.map((col, j) => {
                  const val = row[col];
                  const isNull = val === null || val === undefined;
                  const isNumber = typeof val === "number";
                  return (
                    <td
                      key={j}
                      className={`px-6 py-3 ${
                        isNull ? "text-gray-400 italic" : "text-gray-800"
                      } ${isNumber ? "font-mono" : ""}`}
                    >
                      {isNull ? "NULL" : String(val)}
                    </td>
                  );
                })}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
