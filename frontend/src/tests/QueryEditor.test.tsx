import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { QueryEditor } from "../components/QueryEditor";

describe("QueryEditor", () => {
  it("prevents blank submission", () => {
    const onResult = vi.fn();
    const setLoading = vi.fn();
    const setQuestion = vi.fn();
    const refreshHistory = vi.fn();

    render(
      <QueryEditor
        onResult={onResult}
        setLoading={setLoading}
        isLoading={false}
        question="   "
        setQuestion={setQuestion}
        refreshHistory={refreshHistory}
      />
    );

    const button = screen.getByRole("button", { name: /Run Query/i });
    expect(button).toHaveProperty("disabled", true);
  });

  it("submits valid question", () => {
    const onResult = vi.fn();
    const setLoading = vi.fn();
    const setQuestion = vi.fn();
    const refreshHistory = vi.fn();

    render(
      <QueryEditor
        onResult={onResult}
        setLoading={setLoading}
        isLoading={false}
        question="Show me carriers"
        setQuestion={setQuestion}
        refreshHistory={refreshHistory}
      />
    );

    const button = screen.getByRole("button", { name: /Run Query/i });
    expect(button).toHaveProperty("disabled", false);
  });

  it("disables submission when loading", () => {
    const onResult = vi.fn();
    const setLoading = vi.fn();
    const setQuestion = vi.fn();
    const refreshHistory = vi.fn();

    render(
      <QueryEditor
        onResult={onResult}
        setLoading={setLoading}
        isLoading={true}
        question="Show me carriers"
        setQuestion={setQuestion}
        refreshHistory={refreshHistory}
      />
    );

    const button = screen.getByRole("button", { name: /Running query/i });
    expect(button).toHaveProperty("disabled", true);
  });
});
