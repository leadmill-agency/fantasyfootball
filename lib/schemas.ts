import { z } from "zod";

export const RosterPlayerSchema = z.object({
  player: z.string(),
  position: z.string(),
  nflTeam: z.string(),
});

export const StarterSchema = RosterPlayerSchema.extend({
  slot: z.string(),
});

export const WeeklyTeamSnapshotSchema = z.object({
  teamId: z.string(),
  powerRank: z.number(),
  previousPowerRank: z.number().optional(),
  powerScore: z.number(),
  titleOdds: z.number(),
  titleOddsAmerican: z.string(),
  playoffOdds: z.number(),
  draftGrade: z.string(),
  tier: z.string().optional(),
  archetype: z.string().optional(),
  ceilingRank: z.number().optional(),
  record: z.object({ wins: z.number(), losses: z.number() }).optional(),
  pointsFor: z.number().optional(),
  headline: z.string(),
  verdict: z.string(),
  /** Empty in playoff weeks, when the long write-ups move to the playoff column. */
  analysis: z.string(),
  stockUp: z.string().optional(),
  stockDown: z.string().optional(),
  biggestDevelopment: z.string().optional(),
  nextMatchup: z.string().optional(),
  movementReasons: z
    .array(z.object({ delta: z.number(), reason: z.string() }))
    .optional(),
  roster: z
    .object({
      starters: z.array(StarterSchema),
      bench: z.array(RosterPlayerSchema),
    })
    .optional(),
  rosterNote: z.string().optional(),
});

const BracketSideSchema = z.object({
  teamId: z.string(),
  seed: z.number(),
  projected: z.number(),
  winProb: z.number(),
});

/** Projected playoff bracket, built by scripts/project-playoffs.py. */
export const BracketSchema = z.object({
  asOf: z.string(),
  /** Replaces the default explainer under the bracket title. */
  note: z.string().optional(),
  rounds: z.array(
    z.object({
      name: z.string(),
      nflWeek: z.number(),
      games: z.array(
        z.object({
          week: z.number(),
          a: BracketSideSchema,
          b: BracketSideSchema,
          pick: z.string(),
          /** Final score once played. projected/winProb/pick stay as published. */
          result: z
            .object({ aScore: z.number(), bScore: z.number(), winner: z.string() })
            .optional(),
        }),
      ),
    }),
  ),
  champion: z.string(),
  /** Percent chance each playoff team reaches the semifinals, the final, and wins it. */
  advance: z.record(
    z.string(),
    z.object({ semis: z.number(), final: z.number(), title: z.number() }),
  ),
});
export type Bracket = z.infer<typeof BracketSchema>;

export const PlayoffRoundSchema = z.object({
  round: z.number(),
  name: z.string(),
  nflWeek: z.number(),
  finalizedAt: z.string(),
  source: z.string(),
  games: z.array(
    z.object({
      bracket: z.enum(["winners", "consolation"]),
      aTeamId: z.string(),
      bTeamId: z.string(),
      aScore: z.number(),
      bScore: z.number(),
    }),
  ),
});
export type PlayoffRound = z.infer<typeof PlayoffRoundSchema>;

/**
 * The playoff column: one written piece per round that leads the homepage.
 * Scores, picks and projections are read from the snapshot's bracket.
 */
export const PlayoffColumnSchema = z.object({
  headline: z.string(),
  gamesTitle: z.string(),
  games: z.array(
    z.object({ teamIds: z.tuple([z.string(), z.string()]), title: z.string(), body: z.string() }),
  ),
  previewTitle: z.string(),
  preview: z.array(
    z.object({ teamIds: z.tuple([z.string(), z.string()]), title: z.string(), body: z.string() }),
  ),
  closing: z.object({ title: z.string(), body: z.string() }),
  outTitle: z.string(),
  out: z.array(z.object({ teamId: z.string(), line: z.string() })),
});
export type PlayoffColumn = z.infer<typeof PlayoffColumnSchema>;

export const WeeklySnapshotSchema = z.object({
  week: z.union([z.number(), z.literal("preseason")]),
  publishedAt: z.string(),
  deck: z.string(),
  corrections: z.string().optional(),
  bracket: BracketSchema.optional(),
  playoffColumn: PlayoffColumnSchema.optional(),
  teams: z.array(WeeklyTeamSnapshotSchema),
});

export const TeamSchema = z.object({
  teamId: z.string(),
  teamName: z.string(),
  manager: z.string(),
  draftSlot: z.number(),
  championships: z.array(z.number()).optional(),
  runnerUp: z.array(z.number()).optional(),
  role: z.string().optional(),
  assets: z
    .object({ headshot: z.string(), portrait: z.string() })
    .optional(),
});

export const TeamsFileSchema = z.object({
  season: z.number(),
  league: z.string(),
  teams: z.array(TeamSchema.loose()),
});

export const DraftPickSchema = z.object({
  overall: z.number(),
  round: z.number(),
  pickInRound: z.number(),
  player: z.string(),
  nflTeam: z.string(),
  position: z.string(),
  teamId: z.string(),
  teamName: z.string(),
});

export const DraftFileSchema = z.object({
  season: z.number(),
  draftDate: z.string(),
  type: z.string(),
  rounds: z.number(),
  draftOrder: z.array(z.string()),
  picks: z.array(DraftPickSchema),
});

export const GradedPickSchema = z.object({
  round: z.number(),
  pickInRound: z.number(),
  overall: z.number(),
  player: z.string(),
  position: z.string(),
  nflTeam: z.string(),
  adp: z.number().nullable(),
  adpDiff: z.number().nullable(),
  grade: z.string().nullable(),
  comment: z.string().optional(),
});

export const TeamGradeSchema = z.object({
  teamId: z.string(),
  rank: z.number(),
  grade: z.string(),
  score: z.number(),
  components: z.object({
    valueVsAdp: z.number(),
    starters: z.number(),
    ceiling: z.number(),
    construction: z.number(),
    bench: z.number(),
  }),
  constructionNotes: z.array(z.string()),
  verdict: z.string(),
  picks: z.array(GradedPickSchema),
});

export const DraftGradesFileSchema = z.object({
  season: z.number(),
  gradedAsOf: z.string(),
  teams: z.array(TeamGradeSchema),
});

export type WeeklySnapshot = z.infer<typeof WeeklySnapshotSchema>;
export type WeeklyTeamSnapshot = z.infer<typeof WeeklyTeamSnapshotSchema>;
export type Team = z.infer<typeof TeamSchema>;
export type DraftPick = z.infer<typeof DraftPickSchema>;
export type TeamGrade = z.infer<typeof TeamGradeSchema>;
export type GradedPick = z.infer<typeof GradedPickSchema>;
export type WeekId = number | "preseason";
