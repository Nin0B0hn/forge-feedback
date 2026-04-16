// SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
// SPDX-License-Identifier: EUPL-1.2

'use client';

import { useState } from 'react';
import {
  MessageSquarePlus,
  Bug,
  Lightbulb,
  HelpCircle,
  Send,
  X,
} from 'lucide-react';

import { cn } from './cn';
import { useFeedbackApi } from './use-feedback-api';
import type {
  Classification,
  FeedbackType,
  GetAuthToken,
} from './types';

const TYPES = [
  { key: 'bug', label: 'Bug melden', icon: Bug, color: 'text-red-500' },
  { key: 'suggestion', label: 'Vorschlag', icon: Lightbulb, color: 'text-yellow-500' },
  { key: 'question', label: 'Frage', icon: HelpCircle, color: 'text-blue-400' },
] as const satisfies ReadonlyArray<{ key: FeedbackType; label: string; icon: typeof Bug; color: string }>;

export interface FeedbackWidgetProps {
  /** Base URL of the host API (without trailing /api/v1). */
  apiUrl: string;
  /** Callback that returns the current bearer token (sync or async). */
  getAuthToken: GetAuthToken;
  /** Optional hook invoked after a successful submission. */
  onSubmitted?: (result: { id: string; classification: Classification }) => void;
  /** Optional project scope to attach to every ticket. */
  projectId?: string;
  /** Override the default FAB label shown in the hover tooltip. */
  tooltipLabel?: string;
  /** data-testid for the floating button (default: ``feedback-fab``). */
  testId?: string;
}

export function FeedbackWidget({
  apiUrl,
  getAuthToken,
  onSubmitted,
  projectId,
  tooltipLabel = 'Feedback',
  testId = 'feedback-fab',
}: FeedbackWidgetProps) {
  const [open, setOpen] = useState(false);
  const [type, setType] = useState<FeedbackType>('suggestion');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [result, setResult] = useState<Classification | null>(null);

  const { createTicket } = useFeedbackApi({ apiUrl, getAuthToken });

  async function handleSubmit() {
    if (!title.trim() || !description.trim()) return;
    setSubmitting(true);
    try {
      const data = await createTicket({
        type,
        title: title.trim(),
        description: description.trim(),
        project_id: projectId,
      });
      if (data) {
        setResult(data.classification);
        setSubmitted(true);
        onSubmitted?.(data);
      }
    } finally {
      setSubmitting(false);
    }
  }

  function handleClose() {
    setOpen(false);
    setSubmitted(false);
    setTitle('');
    setDescription('');
    setResult(null);
  }

  return (
    <>
      {/* Floating button */}
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className={cn(
          'group fixed bottom-4 right-4 z-40 flex size-10 items-center justify-center rounded-full shadow-md transition-all',
          'bg-primary/90 text-primary-foreground hover:bg-primary hover:shadow-lg',
          'opacity-70 hover:opacity-100',
          open && 'scale-0 opacity-0'
        )}
        aria-label="Feedback geben"
        data-testid={testId}
      >
        <MessageSquarePlus className="size-4" />
        <span
          className="pointer-events-none absolute right-full mr-2 whitespace-nowrap rounded-md border border-border bg-popover px-2 py-1 text-[11px] font-medium text-popover-foreground opacity-0 shadow-md transition-opacity group-hover:opacity-100"
          role="tooltip"
        >
          {tooltipLabel}
        </span>
      </button>

      {open && (
        <div
          className="fixed bottom-4 right-4 z-50 w-80 rounded-xl border border-border bg-background shadow-2xl"
          data-testid="feedback-panel"
        >
          <div className="flex items-center justify-between border-b border-border px-4 py-3">
            <span className="text-sm font-semibold text-foreground">Feedback geben</span>
            <button
              type="button"
              onClick={handleClose}
              className="text-muted-foreground hover:text-foreground"
              aria-label="Schliessen"
            >
              <X className="size-4" />
            </button>
          </div>

          {submitted ? (
            <div className="p-4 text-center space-y-3">
              <div className="mx-auto flex size-12 items-center justify-center rounded-full bg-green-500/10">
                <MessageSquarePlus className="size-6 text-green-500" />
              </div>
              <p className="text-sm font-medium text-foreground">Danke fuer dein Feedback!</p>
              <p className="text-xs text-muted-foreground">Dein Ticket wurde automatisch klassifiziert:</p>
              {result && (
                <div className="rounded-md border border-border p-2 text-left text-[11px] space-y-1">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Kategorie</span>
                    <span className="font-medium">{result.category}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Prioritaet</span>
                    <span
                      className={cn(
                        'font-medium',
                        result.priority === 'critical' && 'text-red-500',
                        result.priority === 'high' && 'text-orange-500',
                        result.priority === 'medium' && 'text-yellow-500',
                        result.priority === 'low' && 'text-muted-foreground'
                      )}
                    >
                      {result.priority}
                    </span>
                  </div>
                  {result.tags && result.tags.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-1">
                      {result.tags.map((t) => (
                        <span key={t} className="rounded-full bg-muted px-1.5 py-0.5 text-[9px] text-muted-foreground">
                          {t}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              )}
              <button
                type="button"
                onClick={handleClose}
                className="w-full rounded-md border border-border bg-transparent py-1.5 text-xs font-medium text-foreground hover:bg-muted"
              >
                Schliessen
              </button>
            </div>
          ) : (
            <div className="p-4 space-y-3">
              <div className="flex gap-1">
                {TYPES.map(({ key, label, icon: Icon, color }) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => setType(key)}
                    className={cn(
                      'flex flex-1 flex-col items-center gap-1 rounded-lg border p-2 text-[10px] font-medium transition-colors',
                      type === key
                        ? 'border-primary bg-primary/5 text-primary'
                        : 'border-border text-muted-foreground hover:text-foreground'
                    )}
                  >
                    <Icon className={cn('size-4', type === key ? 'text-primary' : color)} />
                    {label}
                  </button>
                ))}
              </div>

              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder={
                  type === 'bug'
                    ? 'Was funktioniert nicht?'
                    : type === 'suggestion'
                    ? 'Was könnte besser sein?'
                    : 'Was möchtest du wissen?'
                }
                className="w-full rounded-md border border-border bg-muted/50 px-3 py-2 text-xs text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
                maxLength={200}
              />

              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder={
                  type === 'bug'
                    ? 'Beschreibe den Fehler. Was hast du gemacht? Was ist passiert?'
                    : 'Beschreibe deine Idee oder Frage...'
                }
                className="w-full rounded-md border border-border bg-muted/50 px-3 py-2 text-xs text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
                rows={4}
              />

              <button
                type="button"
                disabled={!title.trim() || !description.trim() || submitting}
                onClick={handleSubmit}
                className={cn(
                  'flex w-full items-center justify-center rounded-md px-3 py-1.5 text-xs font-medium shadow-sm transition-colors',
                  'bg-primary text-primary-foreground hover:bg-primary/90',
                  'disabled:opacity-50 disabled:cursor-not-allowed'
                )}
              >
                {submitting ? (
                  'Wird gesendet...'
                ) : (
                  <>
                    <Send className="size-3.5 mr-1.5" /> Feedback senden
                  </>
                )}
              </button>
            </div>
          )}
        </div>
      )}
    </>
  );
}
