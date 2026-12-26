import fs from "fs";
import path from "path";
import { PlayoffRoundSchema, type PlayoffRound } from "./schemas";

/**
 * Playoff results live in data/playoffs/, apart from data/results/, so they
 * never touch regular-season records, all-play, points or schedule luck.
 */
const DIR = path.join(process.cwd(), "data", "playoffs");

/** The finished playoff round played in a given NFL week, if there is one. */
export function getPlayoffRound(nflWeek: number): PlayoffRound | undefined {
  const file = path.join(DIR, `round-${nflWeek - 14}.json`);
  if (nflWeek < 15 || !fs.existsSync(file)) return undefined;
  return PlayoffRoundSchema.parse(JSON.parse(fs.readFileSync(file, "utf8")));
}

/** Every (teamId, score) pair from a finished playoff round. */
export function getPlayoffScores(nflWeek: number) {
  return (getPlayoffRound(nflWeek)?.games ?? []).flatMap((g) => [
    { teamId: g.aTeamId, score: g.aScore },
    { teamId: g.bTeamId, score: g.bScore },
  ]);
}
