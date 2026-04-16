// SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
// SPDX-License-Identifier: EUPL-1.2
//
// Public entry for the reusable feedback module. Consumers should import
// exclusively from this barrel so the internal file layout can evolve
// without breaking downstream projects.

export { FeedbackWidget } from './feedback-widget';
export type { FeedbackWidgetProps } from './feedback-widget';

export { FeedbackAdminPage } from './feedback-admin-page';
export type { FeedbackAdminPageProps } from './feedback-admin-page';

export { useFeedbackApi } from './use-feedback-api';
export type {
  UseFeedbackApiOptions,
  ListParams,
  UpdatePayload,
  CreateResponse,
} from './use-feedback-api';

export { cn } from './cn';

export type {
  FeedbackType,
  FeedbackStatus,
  FeedbackPriority,
  FeedbackTicket,
  FeedbackCreateInput,
  Classification,
  GetAuthToken,
} from './types';
