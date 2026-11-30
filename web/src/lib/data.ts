import { getSourceHealthFreshness, reconcileSourceHealth } from '../../../src/source-health.js';
import fs from 'node:fs';
import path from 'node:path';
import { safeExternalUrl } from '../../../src/url-safety.js';

export interface CompetitionMetadata {
  administration?: string;
  grade?: string;
  diploma?: string;
  diploma_source?: string;
  diploma_evidence?: string;
  diploma_extraction_status?: string;
  diploma_pdf_text_chars?: number;
  specialty?: string;
  conditions?: string;
  age?: string;
  posts?: number | null;
  deadline?: string;
  deadline_date?: string | null;
  exam_date?: string;
  published_date?: string;
  code?: string;
  detail_url?: string | null;
  document_url?: string | null;
  matching?: {
    status: 'correspondance_forte' | 'a_verifier' | 'hors_profil';
    score: number;
    categories: string[];
    reasons: string[];
    profile: string;
    eligibility_certified: false;
  };
}

export interface PublicationItem {
  id: string;
  titre_original: string;
  collecte_le?: string;
  auteurs: string[];
  date_publication: string | null;
  date_anomalie?: boolean;
  date_statut?: string;
  langue_originale: string;
  source_id: string;
  source_nom: string;
  type_document: string;
  pole: string;
  confiance_classification: string;
  score_pertinence: number;
  url_publication: string | null;
  doi: string | null;
  pdf_direct: string | null;
  resume: string | null;
  justification_pertinence?: string;
  statut_lien?: string;
  concours?: CompetitionMetadata;
}

export interface SearchIndexPayload {
  updated_at: string | null;
  total: number;
  new_or_updated_this_run: number;
  items: PublicationItem[];
}

export { safeExternalUrl };

/**
 * Hide records whose publication date is explicitly anomalous or lies in the
 * future. The production Astro site uses this shared rule across every public
 * content surface so a bad upstream date cannot leak into cards or detail pages.
 */
export function isPubliclyVisibleItem(
  item: Pick<PublicationItem, 'date_publication' | 'date_anomalie' | 'date_statut'>,
  referenceDate?: string
): boolean {
  if (item.date_anomalie || item.date_statut === 'date_future_a_verifier') return false;

  const rawDate = String(item.date_publication || '').trim();
  const match = rawDate.match(/^(\\d{4})(?:-(\\d{2})(?:-(\\d{2}))?)?/);
  if (!match) return true;

  const [, year, month, day] = match;
  const numericYear = Number(year);
  const numericMonth = month ? Number(month) : 1;
  const numericDay = day ? Number(day) : 1;
  const parsed = new Date(Date.UTC(numericYear, numericMonth - 1, numericDay));
  if (
    !Number.isInteger(numericYear)
    || numericYear < 1
    || parsed.getUTCFullYear() !== numericYear
    || parsed.getUTCMonth() !== numericMonth - 1
    || parsed.getUTCDate() !== numericDay
  ) return true;

  const today = referenceDate || new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Africa/Casablanca',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  }).format(new Date());

  const precision = day ? 10 : month ? 7 : 4;
  return rawDate.slice(0, precision) <= today.slice(0, precision);
}


export interface SourceHealthRow {
  source_id: string;
  source_name: string;
  status: 'ok' | 'warning' | 'error' | 'unknown';
  stage: string;
  fetched: number;
  accepted: number;
  error: string | null;
  reported: boolean;
  checked_at?: string;
}

export interface SourceHealthSnapshot {
  updatedAt: string | null;
  freshness: 'fresh' | 'stale' | 'unknown';
  activeCount: number;
  reportCount: number;
  operationalCount: number;
  warningCount: number;
  errorCount: number;
  unverifiedCount: number;
  totalFetched: number;
  totalAccepted: number;
  sources: SourceHealthRow[];
}

function nonNegativeCount(value: unknown): number {
  const count = Number(value);
  return Number.isFinite(count) && count > 0 ? count : 0;
}

function resolveDataRoot(): string {
  const candidates = [
    path.resolve(process.cwd(), '..', 'data'),
    path.resolve(process.cwd(), 'data')
  ];
  for (const dir of candidates) {
    if (fs.existsSync(dir)) return dir;
  }
  return candidates[0];
}

export function loadSearchIndex(): SearchIndexPayload {
  const dataRoot = resolveDataRoot();
  const indexPath = path.join(dataRoot, 'index', 'search-index.json');
  const fullRecordsMap = new Map<string, Record<string, unknown>>();

  const pubsDir = path.join(dataRoot, 'publications');
  if (fs.existsSync(pubsDir)) {
    for (const file of fs.readdirSync(pubsDir).filter((f) => f.endsWith('.json'))) {
      try {
        const raw = JSON.parse(fs.readFileSync(path.join(pubsDir, file), 'utf-8'));
        if (Array.isArray(raw)) {
          for (const rec of raw) {
            if (rec && typeof rec.id === 'string') {
              fullRecordsMap.set(rec.id, rec);
            }
          }
        }
      } catch {
        // Ignore malformed monthly archive
      }
    }
  }

  if (!fs.existsSync(indexPath)) {
    return { updated_at: null, total: 0, new_or_updated_this_run: 0, items: [] };
  }

  let parsed: Record<string, unknown>;
  try {
    const value = JSON.parse(fs.readFileSync(indexPath, 'utf-8'));
    if (!value || typeof value !== 'object' || Array.isArray(value)) {
      return { updated_at: null, total: 0, new_or_updated_this_run: 0, items: [] };
    }
    parsed = value as Record<string, unknown>;
  } catch {
    // A damaged index must not prevent the entire Astro site from building.
    return { updated_at: null, total: 0, new_or_updated_this_run: 0, items: [] };
  }
  const rawItems: PublicationItem[] = Array.isArray(parsed.items)
    ? parsed.items.filter((item): item is PublicationItem =>
        Boolean(item && typeof item === 'object' && !Array.isArray(item) && typeof (item as PublicationItem).id === 'string')
      )
    : [];

  const enrichedItems = rawItems.map((item) => {
    const full = fullRecordsMap.get(item.id) || {};
    const pert = (full.pertinence_maroc || {}) as Record<string, unknown>;
    const verif = (full.verification_liens || {}) as Record<string, unknown>;
    return {
      ...item,
      url_publication: safeExternalUrl(item.url_publication),
      pdf_direct: safeExternalUrl(item.pdf_direct),
      resume: typeof full.resume === 'string' && full.resume.trim() ? full.resume : item.resume,
      collecte_le: typeof full.collecte_le === 'string' ? full.collecte_le : item.collecte_le,
      concours:
        full.concours && typeof full.concours === 'object' && !Array.isArray(full.concours)
          ? (full.concours as CompetitionMetadata)
          : item.concours,
      justification_pertinence:
        typeof pert.justification === 'string' ? pert.justification : undefined,
      statut_lien: typeof verif.url_statut === 'string' ? verif.url_statut : undefined
    };
  });

  const updatedAt =
    typeof parsed.updated_at === 'string'
      ? parsed.updated_at
      : typeof parsed.generated_at === 'string'
        ? parsed.generated_at
        : null;
  const addedInRun =
    typeof parsed.added_in_run === 'number' && Number.isFinite(parsed.added_in_run)
      ? Math.max(0, parsed.added_in_run)
      : 0;
  const updatedInRun =
    typeof parsed.updated_in_run === 'number' && Number.isFinite(parsed.updated_in_run)
      ? Math.max(0, parsed.updated_in_run)
      : 0;

  return {
    updated_at: updatedAt,
    // The complete index is present in this file; its actual array length is
    // the reliable count if a stale or malformed metadata total disagrees.
    total: enrichedItems.length,
    // Support both the legacy field and the current collector schema.
    new_or_updated_this_run:
      typeof parsed.new_or_updated_this_run === 'number' &&
      Number.isFinite(parsed.new_or_updated_this_run) &&
      parsed.new_or_updated_this_run >= 0
        ? parsed.new_or_updated_this_run
        : Math.max(0, addedInRun) + Math.max(0, updatedInRun),
    items: enrichedItems
  };
}

export function loadSourcesHealth(): SourceHealthSnapshot {
  const dataRoot = resolveDataRoot();
  let configuredSources: Record<string, unknown>[] = [];
  let report: Record<string, unknown> = {};

  try {
    const parsed = JSON.parse(fs.readFileSync(path.join(dataRoot, 'sources.json'), 'utf-8'));
    if (Array.isArray(parsed)) configuredSources = parsed.filter((item) => item && typeof item === 'object');
  } catch {
    configuredSources = [];
  }

  try {
    const parsed = JSON.parse(fs.readFileSync(path.join(dataRoot, 'sources-health.json'), 'utf-8'));
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) report = parsed;
  } catch {
    report = {};
  }

  const reportRows = Array.isArray(report.sources) ? report.sources : [];
  const updatedAt = typeof report.updated_at === 'string' ? report.updated_at : null;
  const freshness = getSourceHealthFreshness(updatedAt);
  const reconciledSources = reconcileSourceHealth(configuredSources, reportRows) as SourceHealthRow[];
  // The Astro site is the directory served by Wrangler. Apply the same freshness
  // rule here as in the Vite application: a stale report cannot certify a source.
  const sources = reconciledSources.map((source) => ({
    ...source,
    status: source.status === 'ok' && freshness !== 'fresh' ? 'unknown' as const : source.status
  }));
  return {
    updatedAt,
    freshness,
    activeCount: sources.length,
    reportCount: reportRows.length,
    operationalCount: sources.filter((source) => source.status === 'ok').length,
    warningCount: sources.filter((source) => source.status === 'warning').length,
    errorCount: sources.filter((source) => source.status === 'error').length,
    unverifiedCount: sources.filter((source) => source.status === 'unknown').length,
    totalFetched: nonNegativeCount(report.total_fetched),
    totalAccepted: nonNegativeCount(report.total_accepted),
    sources
  };
}

export function loadSourcesCount(): number {
  const dataRoot = resolveDataRoot();
  const sourcesPath = path.join(dataRoot, 'sources.json');
  if (!fs.existsSync(sourcesPath)) return 3;
  try {
    const parsed = JSON.parse(fs.readFileSync(sourcesPath, 'utf-8'));
    return Array.isArray(parsed) ? parsed.filter((s) => s && s.enabled !== false).length : 3;
  } catch {
    return 3;
  }
}
