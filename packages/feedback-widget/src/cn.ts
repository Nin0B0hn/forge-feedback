// SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
// SPDX-License-Identifier: EUPL-1.2
//
// Minimal classnames helper — no external deps. Accepts strings, falsy
// values and nested arrays. Sufficient for the feedback widget/admin UI
// so the module does not have to depend on clsx or tailwind-merge.

type ClassValue = string | number | false | null | undefined | ClassValue[];

export function cn(...inputs: ClassValue[]): string {
  const out: string[] = [];
  for (const input of inputs) {
    if (!input) continue;
    if (typeof input === 'string' || typeof input === 'number') {
      out.push(String(input));
    } else if (Array.isArray(input)) {
      const nested = cn(...input);
      if (nested) out.push(nested);
    }
  }
  return out.join(' ');
}
