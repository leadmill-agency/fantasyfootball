import Link from "next/link";
import type { Bracket, PlayoffColumn as Column } from "@/lib/schemas";
import ManagerPortrait from "@/components/teams/ManagerPortrait";
import PickGrade from "@/components/odds/PickGrade";
import RichText from "@/components/RichText";

type Game = Bracket["rounds"][number]["games"][number];
type NameOf = (teamId: string) => string;

function findGame(bracket: Bracket, [x, y]: [string, string]): Game | undefined {
  return bracket.rounds
    .flatMap((r) => r.games)
    .find((g) => [g.a.teamId, g.b.teamId].includes(x) && [g.a.teamId, g.b.teamId].includes(y));
}

/** The matchup strip above each game: final score if played, projection if not. */
function Strip({ game, nameOf }: { game: Game; nameOf: NameOf }) {
  const { result } = game;
  const lead = result?.winner ?? game.pick;
  const sides = [
    { side: game.a, score: result?.aScore },
    { side: game.b, score: result?.bScore },
  ];
  return (
    <div className="border-2 border-rule-strong bg-surface divide-y-2 divide-rule mb-5">
      {sides.map(({ side, score }) => {
        const on = side.teamId === lead;
        return (
          <div
            key={side.teamId}
            className="grid grid-cols-[44px_minmax(0,1fr)_auto] items-center gap-3 px-3 py-2.5"
          >
            <ManagerPortrait teamId={side.teamId} teamName={nameOf(side.teamId)} size="sm" />
            <div className="min-w-0">
              <Link
                href={`/team/${side.teamId}`}
                className={`font-display text-xl sm:text-2xl leading-none hover:text-accent transition-colors ${
                  on ? "" : "text-ink-soft"
                }`}
              >
                {nameOf(side.teamId)}
              </Link>
              <div className="font-data text-xs text-ink-soft mt-1">
                {side.seed} seed
                {score === undefined && ` · ${side.winProb.toFixed(1)}% to win`}
              </div>
            </div>
            <div className="text-right">
              <div className={`font-display text-2xl sm:text-3xl leading-none ${on ? "" : "text-ink-soft"}`}>
                {score !== undefined ? score.toFixed(2) : side.projected.toFixed(1)}
              </div>
              {score === undefined && (
                <div className="font-data text-xs text-ink-soft mt-1">projected</div>
              )}
            </div>
          </div>
        );
      })}
      {result && (
        <PickGrade
          right={game.pick === result.winner}
          text={`${nameOf(game.pick)}, ${Math.round(
            game.pick === game.a.teamId ? game.a.winProb : game.b.winProb,
          )}%`}
        />
      )}
    </div>
  );
}

function Prose({ text }: { text: string }) {
  return (
    <div className="prose-editorial">
      {text.split("\n\n").map((p, i) => (
        <p key={i}>
          <RichText text={p} />
        </p>
      ))}
    </div>
  );
}

function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <h2 className="font-display text-3xl sm:text-5xl leading-[0.95] border-t-4 border-rule-strong pt-4 mb-6">
      {children}
    </h2>
  );
}

export default function PlayoffColumn({
  column,
  bracket,
  nameOf,
}: {
  column: Column;
  bracket: Bracket;
  nameOf: NameOf;
}) {
  const block = (entry: Column["games"][number]) => {
    const game = findGame(bracket, entry.teamIds);
    return (
      <article key={entry.title}>
        {game && <Strip game={game} nameOf={nameOf} />}
        <h3 className="font-display text-2xl sm:text-3xl leading-none text-accent mb-3">
          {entry.title}
        </h3>
        <Prose text={entry.body} />
      </article>
    );
  };

  return (
    <div className="space-y-14 mb-14">
      <section>
        <SectionTitle>{column.gamesTitle}</SectionTitle>
        <div className="grid gap-x-12 gap-y-12 min-[900px]:grid-cols-2">
          {column.games.map(block)}
        </div>
      </section>

      <section>
        <SectionTitle>{column.previewTitle}</SectionTitle>
        <div className="grid gap-x-12 gap-y-12 min-[900px]:grid-cols-2">
          {column.preview.map(block)}
        </div>
      </section>

      <section className="grid gap-x-12 gap-y-12 min-[900px]:grid-cols-2">
        <div>
          <SectionTitle>{column.closing.title}</SectionTitle>
          <Prose text={column.closing.body} />
          <Link
            href="/odds"
            className="eyebrow text-accent mt-6 inline-block hover:underline underline-offset-4"
          >
            Full bracket and title odds →
          </Link>
        </div>
        <div>
          <SectionTitle>{column.outTitle}</SectionTitle>
          <ul>
            {column.out.map(({ teamId, line }) => (
              <li
                key={teamId}
                className="grid grid-cols-[44px_minmax(0,1fr)] gap-3 border-t border-rule first:border-t-0 first:pt-0 py-3"
              >
                <ManagerPortrait teamId={teamId} teamName={nameOf(teamId)} size="sm" />
                <p className="text-[15px] leading-snug">
                  <Link
                    href={`/team/${teamId}`}
                    className="font-bold hover:text-accent transition-colors"
                  >
                    {nameOf(teamId)}.
                  </Link>{" "}
                  {line}
                </p>
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}
