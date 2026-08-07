import { QueryRequest, QueryResponse } from "@/types/query";
import { QueryResponseSchema } from "./schemas";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function runQuery(request: QueryRequest): Promise<QueryResponse> {
  try {
    const res = await fetch(`${API_BASE_URL}/api/query`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });

    if (!res.ok) {
      return {
        status: "error",
        question: request.question,
        reason: `Server returned ${res.status} ${res.statusText}`,
      };
    }

    const data = await res.json();
    const validatedData = QueryResponseSchema.parse(data);
    return validatedData;
  } catch (err: any) {
    if (err.name === "ZodError") {
      console.error("Validation error:", err);
      return {
        status: "error",
        question: request.question,
        reason: "Invalid response format from server.",
      };
    }
    return {
      status: "error",
      question: request.question,
      reason: err.message || "Failed to reach backend.",
    };
  }
}
