import { z } from "zod";

export const SuccessResponseSchema = z.object({
  status: z.literal("success"),
  question: z.string(),
  dataset: z.string(),
  tables: z.array(z.string()),
  sql: z.string(),
  rows: z.array(z.record(z.string(), z.any())),
  columns: z.array(z.string()),
  generator_mode: z.string(),
  cited_tables: z.array(z.string()),
  cited_columns: z.array(z.string()),
  validationMessages: z.array(z.string()),
  answer: z.string().nullable(),
});

export const UnresolvedResponseSchema = z.object({
  status: z.literal("unresolved"),
  question: z.string(),
  reason: z.string(),
});

export const BlockedResponseSchema = z.object({
  status: z.literal("blocked"),
  question: z.string(),
  reason: z.string(),
  validationMessages: z.array(z.string()),
});

export const ErrorResponseSchema = z.object({
  status: z.literal("error"),
  question: z.string(),
  reason: z.string(),
});

export const QueryResponseSchema = z.discriminatedUnion("status", [
  SuccessResponseSchema,
  UnresolvedResponseSchema,
  BlockedResponseSchema,
  ErrorResponseSchema,
]);
