export interface QueryRequest {
  question: string;
}

export interface BaseResponse {
  question: string;
}

export interface SuccessResponse extends BaseResponse {
  status: "success";
  dataset: string;
  tables: string[];
  sql: string;
  rows: Record<string, any>[];
  columns: string[];
  generator_mode: string;
  cited_tables: string[];
  cited_columns: string[];
  validationMessages: string[];
  answer: string | null;
}

export interface UnresolvedResponse extends BaseResponse {
  status: "unresolved";
  reason: string;
}

export interface BlockedResponse extends BaseResponse {
  status: "blocked";
  reason: string;
  validationMessages: string[];
}

export interface ErrorResponse extends BaseResponse {
  status: "error";
  reason: string;
}

export type QueryResponse =
  | SuccessResponse
  | UnresolvedResponse
  | BlockedResponse
  | ErrorResponse;

export interface QueryHistoryItem {
  id: string;
  question: string;
  status: "success" | "unresolved" | "blocked" | "error";
  timestamp: string;
  dataset?: string;
}
