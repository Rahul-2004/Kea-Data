import { QueryHistoryItem } from "@/types/query";

const HISTORY_KEY = "text_to_sql_history";
const MAX_HISTORY = 50;

export function getHistory(): QueryHistoryItem[] {
  if (typeof window === "undefined") return [];
  try {
    const data = localStorage.getItem(HISTORY_KEY);
    return data ? JSON.parse(data) : [];
  } catch (err) {
    console.error("Failed to read history", err);
    return [];
  }
}

export function saveHistoryItem(item: QueryHistoryItem) {
  if (typeof window === "undefined") return;
  try {
    const history = getHistory();
    history.unshift(item);
    if (history.length > MAX_HISTORY) {
      history.length = MAX_HISTORY;
    }
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
  } catch (err) {
    console.error("Failed to save history item", err);
  }
}

export function clearHistory() {
  if (typeof window === "undefined") return;
  localStorage.removeItem(HISTORY_KEY);
}
