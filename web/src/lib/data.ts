import { getSourceHealthFreshness, reconcileSourceHealth } from '../../../src/source-health.js';
import fs from 'node:fs';
import path from 'node:path';
import { safeExternalUrl } from '../../../src/url-safety.js';

export interface CompetitionMetadata {
  administration?: string;
  grade?: string;
  diploma?: string;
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
  auteurs: string[];
  date_publication: string | null;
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

export interface SourceHealthRow {
  source_id: string;
  source_name: string;
  status: 'ok' | 'warning' | 'error' | 'unknown';
  stage: string;
  fetched: number;
  accepted: number;
  error: string | null;
  reported: boolean;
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

export interface AcademyModule {
  id: string;
  level: string;
  pole: string;
  duration: string;
  fr: {
    title: string;
    summary: string;
    keyPoints: string[];
  };
  ar: {
    title: string;
    summary: string;
    keyPoints: string[];
  };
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

export function loadAcademyModules(): AcademyModule[] {
  const dataRoot = resolveDataRoot();
  const academyPath = path.join(dataRoot, 'academy', 'academy.json');
  if (!fs.existsSync(academyPath)) return [];
  try {
    const parsed = JSON.parse(fs.readFileSync(academyPath, 'utf-8')) as {
      modules?: AcademyModule[];
      tracks?: { fr?: Record<string, unknown>[]; ar?: Record<string, unknown>[] };
    };

    // Keep compatibility with the former module catalogue while adapting the
    // current bilingual tracks schema used by the Vite Academy.
    if (Array.isArray(parsed.modules)) return parsed.modules;
    const frenchTracks = Array.isArray(parsed.tracks?.fr) ? parsed.tracks.fr : [];
    const arabicTracks = Array.isArray(parsed.tracks?.ar) ? parsed.tracks.ar : [];
    const arabicById = new Map(
      arabicTracks
        .filter((track) => typeof track.id === 'string')
        .map((track) => [String(track.id), track])
    );
    const poleByTrack: Record<string, string> = {
      dgsn: 'securite_affaires_interieures',
      irat: 'institutions_gouvernance',
      admin: 'economie_finances_publiques'
    };
    const asText = (value: unknown): string => typeof value === 'string' ? value : '';
    const asTextList = (value: unknown): string[] =>
      Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string' && Boolean(item.trim())) : [];

    return frenchTracks
      .filter((track) => typeof track.id === 'string')
      .map((track) => {
        const id = String(track.id);
        const arabic = arabicById.get(id) || track;
        const frenchObjectives = asTextList(track.learning_objectives);
        const arabicObjectives = asTextList(arabic.learning_objectives);
        const lessonCount = Array.isArray(track.lessons) ? track.lessons.length : 0;
        const questionCount = Array.isArray(track.questions) ? track.questions.length : 0;
        return {
          id,
          level: asText(track.level) || '—',
          pole: poleByTrack[id] || 'institutions_gouvernance',
          duration: `${lessonCount} leçons · ${questionCount} questions`,
          fr: {
            title: asText(track.title) || asText(track.label) || id,
            summary: asText(track.sheet) || asText(track.methodology),
            keyPoints: frenchObjectives
          },
          ar: {
            title: asText(arabic.title) || asText(arabic.label) || asText(track.title) || id,
            summary: asText(arabic.sheet) || asText(arabic.methodology) || asText(track.sheet),
            keyPoints: arabicObjectives.length ? arabicObjectives : frenchObjectives
          }
        };
      });
  } catch {
    return [];
  }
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
