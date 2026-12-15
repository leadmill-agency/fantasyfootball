import Link from "next/link";
import type { Bracket } from "@/lib/schemas";

type Side = Bracket["rounds"][number]["games"][number]["a"];

function Row({
  side,
  picked,
  name,
}: {
  side: Side;
  picked: boolean;
  name: string;
}) {
  return (
    <div
      className={`grid grid-cols-[1.5rem_minmax(0,1fr)_auto_3.25rem] items-baseline gap-2 px-3 py-2.5 ${
        picked ? "" : "text-ink-faint"
      }`}
    >
      <span className="font-data text-xs">{side.seed}</span>
      <Link
        href={`/team/${side.teamId}`}
        className={`font-display text-lg sm:text-xl leading-none truncate hover:text-accent transition-colors ${
          picked ? "" : "text-ink-faint"
        }`}
      >
        {name}
      </Link>
      <span className="font-data text-sm tabular-nums">
        {side.projected.toFixed(1)}
      </span>
      <span
        className={`font-data text-xs tabular-nums text-right ${
          picked ? "text-accent font-semibold" : ""
        }`}
      >
        {Math.round(side.winProb)}%
      </span>
    </div>
  );
}

export default function ProjectedBracket({
  bracket,
  nameOf,
}: {
  bracket: Bracket;
  nameOf: (teamId: string) => string;
}) {
  const playoffTeams = Object.entries(bracket.advance).sort(
    (x, y) => y[1].title - x[1].title,
  );
  return (
    <section className="mb-10" aria-labelledby="projected-bracket">
      <div className="border-t-4 border-rule-strong pt-4 flex flex-wrap items-end justify-between gap-x-8 gap-y-2">
        <div>
          <div className="eyebrow text-accent">The Desk&apos;s Call</div>
          <h2
            id="projected-bracket"
            className="font-display text-4xl sm:text-5xl leading-[0.95] mt-2"
          >
            The Projected Bracket
          </h2>
        </div>
        <div className="text-right">
          <div className="eyebrow text-ink-faint">Projected champion</div>
          <div className="font-display text-3xl sm:text-4xl leading-none mt-1 text-accent">
            {nameOf(bracket.champion)}
          </div>
        </div>
      </div>
      <p className="font-data text-xs text-ink-faint mt-3 mb-5 max-w-[760px]">
        Every starter projected for NFL Weeks 15–17 from his season average,
        his current role, and what each opponent allows to his position. Team
        score, then the chance to win that game. Later rounds assume the
        favorite advanced.{" "}
        <Link href="/methodology#bracket" className="underline hover:text-accent">
          How it works
        </Link>
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-x-6 gap-y-6">
        {bracket.rounds.map((round) => (
          <div key={round.name} className="flex flex-col">
            <div className="eyebrow text-ink-faint border-b-2 border-rule-strong pb-1.5 mb-3">
              {round.name} · NFL Week {round.nflWeek}
            </div>
            <div className="flex flex-col justify-around gap-3 grow">
              {round.games.map((g) => (
                <div
                  key={`${g.a.teamId}-${g.b.teamId}`}
                  className="border-2 border-rule-strong bg-surface divide-y-2 divide-rule"
                >
                  <Row side={g.a} picked={g.pick === g.a.teamId} name={nameOf(g.a.teamId)} />
                  <Row side={g.b} picked={g.pick === g.b.teamId} name={nameOf(g.b.teamId)} />
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 overflow-x-auto">
        <table className="w-full font-data text-sm tabular-nums">
          <thead>
            <tr className="eyebrow text-ink-faint text-left border-b-2 border-rule-strong">
              <th className="py-1.5 pr-3 font-normal">Chance to</th>
              <th className="py-1.5 px-3 font-normal text-right">Win Round 1</th>
              <th className="py-1.5 px-3 font-normal text-right">Reach final</th>
              <th className="py-1.5 pl-3 font-normal text-right">Win title</th>
            </tr>
          </thead>
          <tbody>
            {playoffTeams.map(([teamId, a]) => (
              <tr key={teamId} className="border-b border-rule/60">
                <td className="py-1.5 pr-3 font-condensed font-semibold uppercase tracking-wide">
                  {nameOf(teamId)}
                </td>
                <td className="py-1.5 px-3 text-right">{a.semis.toFixed(1)}%</td>
                <td className="py-1.5 px-3 text-right">{a.final.toFixed(1)}%</td>
                <td className="py-1.5 pl-3 text-right font-semibold">{a.title.toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
