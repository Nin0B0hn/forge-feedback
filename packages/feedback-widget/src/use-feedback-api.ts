// SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
// SPDX-License-Identifier: EUPL-1.2

'use client';

import { useCallback } from 'react';
import type {
  Classification,
  FeedbackCreateInput,
  FeedbackStatus,
  FeedbackTicket,
  FeedbackType,
  GetAuthToken,
} from './types';

export interface UseFeedbackApiOptions {
  apiUrl: string;
  getAuthToken: GetAuthToken;
}

export interface ListParams {
  status?: FeedbackStatus | '';
  type?: FeedbackType | '';
  project_id?: string;
  limit?: number;
}

export interface UpdatePayload {
  status?: FeedbackStatus;
  resolution_note?: string;
}

export interface CreateResponse {
  id: string;
  classification: Classification;
}

async function resolveToken(fn: GetAuthToken): Promise<string | null> {
  const result = fn();
  return result instanceof Promise ? await result : result;
}

/**
 * React hook exposing the feedback REST API as a small set of async
 * callbacks. Keeps the callers decoupled from fetch/auth details.
 */
export function useFeedbackApi({ apiUrl, getAuthToken }: UseFeedbackApiOptions) {
  const endpoint = `${apiUrl.replace(/\/$/, '')}/api/v1/feedback`;

  const createTicket = useCallback(
    async (input: FeedbackCreateInput): Promise<CreateResponse | null> => {
      const token = await resolveToken(getAuthToken);
      if (!token) return null;
      const resp = await fetch(endpoint, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(input),
      });
      if (!resp.ok) return null;
      return (await resp.json()) as CreateResponse;
    },
    [endpoint, getAuthToken]
  );

  const listTickets = useCallback(
    async (params: ListParams = {}): Promise<FeedbackTicket[]> => {
      const token = await resolveToken(getAuthToken);
      if (!token) return [];
      const qs = new URLSearchParams();
      if (params.status) qs.set('status', params.status);
      if (params.type) qs.set('type', params.type);
      if (params.project_id) qs.set('project_id', params.project_id);
      if (params.limit) qs.set('limit', String(params.limit));
      const resp = await fetch(`${endpoint}?${qs}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!resp.ok) return [];
      return (await resp.json()) as FeedbackTicket[];
    },
    [endpoint, getAuthToken]
  );

  const updateTicket = useCallback(
    async (ticketId: string, payload: UpdatePayload): Promise<boolean> => {
      const token = await resolveToken(getAuthToken);
      if (!token) return false;
      const resp = await fetch(`${endpoint}/${ticketId}`, {
        method: 'PATCH',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });
      return resp.ok;
    },
    [endpoint, getAuthToken]
  );

  return { createTicket, listTickets, updateTicket };
}
