// SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
// SPDX-License-Identifier: EUPL-1.2
//
// Shared types for the feedback module — framework-agnostic.

export type FeedbackType = 'bug' | 'suggestion' | 'question';

export type FeedbackStatus =
  | 'new'
  | 'triaged'
  | 'in_progress'
  | 'resolved'
  | 'closed'
  | 'wont_fix';

export type FeedbackPriority = 'low' | 'medium' | 'high' | 'critical';

export interface Classification {
  category: string;
  priority: FeedbackPriority;
  tags: string[] | null;
  affected_component: string | null;
  reproduction_steps: string | null;
}

export interface FeedbackTicket {
  id: string;
  type: FeedbackType;
  title: string;
  description: string;
  category: string | null;
  priority: FeedbackPriority;
  tags: string[] | null;
  affected_component: string | null;
  status: FeedbackStatus;
  created_at: string;
  author_name: string | null;
}

export interface FeedbackCreateInput {
  type: FeedbackType;
  title: string;
  description: string;
  screenshot_url?: string;
  project_id?: string;
}

/**
 * Resolves the current bearer token for the API call. Return ``null`` to
 * abort the request (e.g. when the user is logged out). Implementations
 * may be async so they can refresh tokens on the fly.
 */
export type GetAuthToken = () => string | null | Promise<string | null>;
