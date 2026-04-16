// SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
// SPDX-License-Identifier: EUPL-1.2

'use client';

import { useCallback, useEffect, useState } from 'react';
import {
  Bug,
  Lightbulb,
  HelpCircle,
  CheckCircle2,
  Clock,
  XCircle,
  Download,
  Filter,
  ChevronDown,
} from 'lucide-react';

import { cn } from './cn';
import { useFeedbackApi } from './use-feedback-api';
import type {
  FeedbackStatus,
  FeedbackTicket,
  FeedbackType,
  GetAuthToken,
} from './types';

const TYPE_ICONS: Record<FeedbackType, typeof Bug> = {
  bug: Bug,
  suggestion: Lightbulb,
  question: HelpCircle,
};

const TYPE_LABELS: Record<FeedbackType, string> = {
  bug: 'Bug',
  suggestion: 'Vorschlag',
  question: 'Frage',
};

const PRIORITY_COLORS: Record<string, string> = {
  critical: 'bg-red-500/10 text-red-500 border-red-500/30',
  high: 'bg-orange-500/10 text-orange-500 border-orange-500/30',
  medium: 'bg-yellow-500/10 text-yellow-500 border-yellow-500/30',
  low: 'bg-muted text-muted-foreground border-border',
};

const STATUS_CONFIG: Record<
  FeedbackStatus,
  { label: string; icon: typeof Clock; color: string }
> = {
  new: { label: 'Neu', icon: Clock, color: 'text-blue-400' },
  triaged: { label: 'Gesichtet', icon: Filter, color: 'text-yellow-500' },
  in_progress: { label: 'In Arbeit', icon: Clock, color: 'text-orange-500' },
  resolved: { label: 'Gelöst', icon: CheckCircle2, color: 'text-green-500' },
  closed: { label: 'Geschlossen', icon: XCircle, color: 'text-muted-foreground' },
  wont_fix: { label: 'Kein Fix', icon: XCircle, color: 'text-muted-foreground' },
};

const ACTION_STATUSES: FeedbackStatus[] = [
  'triaged',
  'in_progress',
  'resolved',
  'closed',
  'wont_fix',
];

export interface FeedbackAdminPageProps {
  apiUrl: string;
  getAuthToken: GetAuthToken;
  projectId?: string;
}

export function FeedbackAdminPage({
  apiUrl,
  getAuthToken,
  projectId,
}: FeedbackAdminPageProps) {
  const { listTickets, updateTicket } = useFeedbackApi({ apiUrl, getAuthToken });

  const [tickets, setTickets] = useState<FeedbackTicket[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState<FeedbackStatus | ''>('');
  const [typeFilter, setTypeFilter] = useState<FeedbackType | ''>('');
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const loadTickets = useCallback(async () => {
    setLoading(true);
    const data = await listTickets({
      status: statusFilter || undefined,
      type: typeFilter || undefined,
      project_id: projectId,
    });
    setTickets(data);
    setLoading(false);
  }, [listTickets, statusFilter, typeFilter, projectId]);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  async function changeStatus(ticketId: string, newStatus: FeedbackStatus) {
    const ok = await updateTicket(ticketId, { status: newStatus });
    if (ok) await loadTickets();
  }

  function exportCSV() {
    const headers = [
      'ID', 'Typ', 'Titel', 'Beschreibung', 'Kategorie', 'Priorität',
      'Tags', 'Status', 'Autor', 'Erstellt',
    ];
    const rows = tickets.map((t) => [
      t.id, t.type, t.title, t.description, t.category ?? '', t.priority,
      (t.tags ?? []).join('; '), t.status, t.author_name ?? '',
      new Date(t.created_at).toLocaleString('de-DE'),
    ]);
    const csv = [headers, ...rows]
      .map((r) => r.map((c) => `"${String(c).replace(/"/g, '""')}"`).join(','))
      .join('\n');
    const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `feedback-export-${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const selected = tickets.find((t) => t.id === selectedId);
  const stats = {
    total: tickets.length,
    new: tickets.filter((t) => t.status === 'new').length,
    bugs: tickets.filter((t) => t.type === 'bug').length,
    critical: tickets.filter((t) => t.priority === 'critical' || t.priority === 'high').length,
  };

  return (
    <div className="flex h-full flex-col bg-background">
      <div className="border-b border-border px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold text-foreground">Feedback-Verwaltung</h1>
            <p className="text-xs text-muted-foreground mt-0.5">
              {stats.total} Tickets · {stats.new} neu · {stats.bugs} Bugs · {stats.critical} dringend
            </p>
          </div>
          <button
            type="button"
            onClick={exportCSV}
            className="flex items-center rounded-md border border-border bg-transparent px-3 py-1.5 text-xs font-medium text-foreground hover:bg-muted"
          >
            <Download className="size-3.5 mr-1.5" /> CSV Export
          </button>
        </div>

        <div className="flex gap-2 mt-3">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as FeedbackStatus | '')}
            className="rounded-md border border-border bg-muted/50 px-2 py-1 text-xs text-foreground"
          >
            <option value="">Alle Status</option>
            {Object.entries(STATUS_CONFIG).map(([k, v]) => (
              <option key={k} value={k}>{v.label}</option>
            ))}
          </select>
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value as FeedbackType | '')}
            className="rounded-md border border-border bg-muted/50 px-2 py-1 text-xs text-foreground"
          >
            <option value="">Alle Typen</option>
            <option value="bug">Bug</option>
            <option value="suggestion">Vorschlag</option>
            <option value="question">Frage</option>
          </select>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        <div className="flex-1 overflow-y-auto border-r border-border">
          {loading ? (
            <p className="p-6 text-center text-sm text-muted-foreground">Laden...</p>
          ) : tickets.length === 0 ? (
            <p className="p-6 text-center text-sm text-muted-foreground">Keine Tickets gefunden</p>
          ) : (
            <ul className="divide-y divide-border">
              {tickets.map((t) => {
                const TypeIcon = TYPE_ICONS[t.type] ?? HelpCircle;
                const statusCfg = STATUS_CONFIG[t.status] ?? STATUS_CONFIG.new;
                const StatusIcon = statusCfg.icon;
                const priColor = PRIORITY_COLORS[t.priority] ?? PRIORITY_COLORS.medium;

                return (
                  <li
                    key={t.id}
                    onClick={() => setSelectedId(t.id)}
                    className={cn(
                      'px-4 py-3 cursor-pointer transition-colors hover:bg-muted/30',
                      selectedId === t.id && 'bg-primary/5 border-l-2 border-primary'
                    )}
                  >
                    <div className="flex items-start gap-2">
                      <TypeIcon className="size-4 shrink-0 mt-0.5 text-muted-foreground" />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-foreground truncate">{t.title}</p>
                        <div className="flex items-center gap-2 mt-1 text-[10px] text-muted-foreground">
                          <span className={cn(statusCfg.color, 'flex items-center gap-0.5')}>
                            <StatusIcon className="size-2.5" />
                            {statusCfg.label}
                          </span>
                          <span className={cn('rounded-full border px-1.5 py-0.5', priColor)}>
                            {t.priority}
                          </span>
                          {t.category && <span>{t.category}</span>}
                          {t.author_name && <span>{t.author_name}</span>}
                          <span>{new Date(t.created_at).toLocaleDateString('de-DE')}</span>
                        </div>
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        <div className="w-96 shrink-0 overflow-y-auto p-4">
          {selected ? (
            <div className="space-y-4">
              <div>
                <div className="flex items-center gap-2">
                  {(() => {
                    const I = TYPE_ICONS[selected.type] ?? HelpCircle;
                    return <I className="size-5 text-muted-foreground" />;
                  })()}
                  <span className="rounded-md border border-border px-2 py-0.5 text-[10px]">
                    {TYPE_LABELS[selected.type] ?? selected.type}
                  </span>
                  <span
                    className={cn(
                      'rounded-md border px-2 py-0.5 text-[10px]',
                      PRIORITY_COLORS[selected.priority]
                    )}
                  >
                    {selected.priority}
                  </span>
                </div>
                <h2 className="text-base font-semibold text-foreground mt-2">{selected.title}</h2>
                <p className="text-xs text-muted-foreground mt-1">
                  von {selected.author_name ?? '—'} · {new Date(selected.created_at).toLocaleString('de-DE')}
                </p>
              </div>

              <div className="rounded-md border border-border p-3">
                <p className="text-xs text-foreground whitespace-pre-wrap">{selected.description}</p>
              </div>

              <div className="space-y-1.5 text-xs">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Kategorie</span>
                  <span className="font-medium">{selected.category ?? '—'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Komponente</span>
                  <span className="font-medium">{selected.affected_component ?? '—'}</span>
                </div>
                {selected.tags && selected.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-1">
                    {selected.tags.map((t) => (
                      <span key={t} className="rounded-full bg-muted px-2 py-0.5 text-[10px]">
                        {t}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <div className="space-y-1.5">
                <p className="text-[10px] font-medium text-muted-foreground uppercase">Status ändern</p>
                <div className="flex flex-wrap gap-1">
                  {ACTION_STATUSES.map((s) => {
                    const cfg = STATUS_CONFIG[s];
                    const isCurrent = selected.status === s;
                    return (
                      <button
                        key={s}
                        type="button"
                        disabled={isCurrent}
                        onClick={() => changeStatus(selected.id, s)}
                        className={cn(
                          'rounded-md border px-2 py-1 text-[10px] font-medium transition-colors',
                          isCurrent
                            ? 'border-primary bg-primary text-primary-foreground cursor-default'
                            : 'border-border bg-transparent text-foreground hover:bg-muted'
                        )}
                      >
                        {cfg.label}
                      </button>
                    );
                  })}
                </div>
              </div>

              <p className="text-[9px] text-muted-foreground font-mono">{selected.id}</p>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <ChevronDown className="size-8 text-muted-foreground/30 mb-2" />
              <p className="text-xs text-muted-foreground">Ticket auswählen</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
