import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Methodology",
  description:
    "How the power scores, title odds, and draft grades are made. No invented numbers, ever.",
};

export default function MethodologyPage() {
  return (
    <div className="pt-10 sm:pt-14 pb-8 max-w-[760px]">
      <div className="eyebrow text-accent">Methodology</div>
      <h1 className="font-display text-5xl sm:text-7xl leading-[0.92] mt-3">
        How the Numbers Work
      </h1>
      <p className="font-condensed font-medium mt-5 text-xl sm:text-2xl text-ink-soft leading-snug">
        Every number on this site has a source. Here they all are.
      </p>

      <Section id="power-score" title="Power Score">
        <p>
          The 0–100 rating behind the Power Rankings, answering one question:{" "}
          <em>who has the strongest team right now?</em> It is not the
          standings. A lucky 5–1 team can sit below an unlucky 3–3 team.
        </p>
        <p>
          From Week 3 on, the score is about 70% results and 30% structure.
          Results are what actually happened: the record, the all-play record
          (every score against all eleven other teams, every week), and points
          scored. Structure is what the roster looks like going forward:
          trades, waiver pickups, injuries, role changes, and the schedule
          ahead. Weeks 1 and 2 leaned the other way, mostly on the preseason
          analysis, because two games aren&apos;t enough evidence. The
          preseason board is the post-draft analysis of roster strength,
          ceiling, and construction, before any games existed to score.
        </p>
        <p>
          During the playoffs, teams still alive for the title rank ahead of
          teams that have been knocked out, whatever their records were. The
          records and points on the board stay frozen at the end of the
          regular season.
        </p>
        <p>
          The rankings are authored, not just computed. When the columnist
          disagrees with a mechanical ordering, the column says so and says
          why.
        </p>
      </Section>

      <Section id="title-odds" title="Title Odds">
        <p>
          A different question: <em>who actually wins this thing?</em> Twelve
          probabilities that always sum to exactly 100%. Because eight of
          twelve teams make the playoffs and every playoff round is a one-week,
          single-elimination matchup, the market stays compressed — no
          preseason roster earns some absurd 30% share. The American-style
          odds are a conversion for entertainment. This is not a sportsbook.
        </p>
        <p>
          Once the bracket is set (Week 14 on), the odds stop coming from the
          power score and come from the bracket itself: each team&apos;s
          chance of winning three straight one-week games against the
          opponents actually in its path. Eliminated teams show 0% and
          &quot;OUT.&quot; That is why a team can rank second on the board and
          fourth in the market. The board rates the roster. The market prices
          the road.
        </p>
      </Section>

      <Section id="bracket" title="Projected Bracket">
        <p>
          A player-by-player projection of the playoffs, NFL Weeks 15 through
          17. For every starter ESPN lists in a playoff lineup we take two
          numbers from ESPN&apos;s matchup page: his season average and
          ESPN&apos;s own Week 15 projection. The average is what he has
          produced. The projection is what his role looks like right now
          (injuries, a new job, a lost job). We blend the two into a baseline.
        </p>
        <p>
          Then the schedule. For each of the three weeks we look up his NFL
          opponent and how many fantasy points that defense has allowed to his
          position this season (CBS Sports, position vs. defense, year to
          date). A defense that allows 20% more than average moves the
          projection up 10%; we use half the gap because those numbers are
          noisy. Kickers and team defenses get the same treatment.
        </p>
        <p>
          Nine starters add up to a team score. The chance of winning a game
          comes from the projected margin, using the fact that a
          team&apos;s weekly score swings by about 21 points around its
          average. Title odds are every possible bracket, weighted by those
          chances. The picture on the odds page shows the single most likely
          path, with the favorite advancing each round.
        </p>
        <p>
          After each round we run it again for the teams still alive: the
          lineups they used, ESPN&apos;s latest projections, and season
          averages that count the new game. It stops at the end of the
          finished round, so nothing from a week in progress is in it. Old
          picks stay on the page, graded.
        </p>
        <p>
          The projected champion and the title favorite can be different
          teams. The bracket advances the favorite in each game, even at 51%.
          Title odds count every path, so a team with an easier semifinal can
          have the better odds.
        </p>
        <p>
          What it can&apos;t see: lineup changes after Tuesday, a player ruled
          out on Friday, or a manager benching the right quarterback. Treat it
          as a forecast, not a promise.
        </p>
      </Section>

      <Section id="draft-grades" title="Draft Grades">
        <p>
          A frozen artifact, graded with information available on August 29,
          2026, and never revised. The components: value vs ADP (30%),
          starting lineup (25%), championship ceiling (20%), roster
          construction (15%), and bench optionality (10%).
        </p>
        <p>
          Two recorded ADP sources exist, and they are used for different
          things. The per-pick prices shown across the site come from ESPN
          Live Draft Results (retrieved August 29, 2026) — the platform this
          league drafts on, which makes it the market the room actually faced.
          The frozen team grades were computed before that correction, against
          Fantasy Football Calculator's 12-team half-PPR data (3,302 drafts,
          August 24–29). Per the immutability rule, the grades stay as
          computed; the Corrections Dept. on the rankings page tells the full
          story. Players outside a source are shown without ADP — an unknown
          stays unknown.
        </p>
        <p>
          The grades and the power board are allowed to disagree, and they do.
          A C+ draft can be the fourth-best team. An A- draft can rank
          seventh. The columns explain the gaps.
        </p>
      </Section>

      <Section id="data-integrity" title="Data Integrity">
        <p>
          Nothing is invented: no fabricated ADP, statistics, scores,
          injuries, or transactions. Historical snapshots are immutable — once
          a week publishes, it stays exactly as it was believed at the time,
          wrong takes included. That is the point.
        </p>
      </Section>

      <div className="mt-10 flex gap-6">
        <Link
          href="/"
          className="font-condensed font-bold uppercase tracking-[0.06em] text-sm text-accent hover:underline underline-offset-4"
        >
          Back to Power Rankings →
        </Link>
      </div>
    </div>
  );
}

function Section({
  id,
  title,
  children,
}: {
  id: string;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section id={id} className="mt-12 border-t-2 border-rule-strong pt-6 scroll-mt-24">
      <h2 className="font-display text-2xl sm:text-3xl mb-4">{title}</h2>
      <div className="prose-editorial space-y-4 [&_p]:text-[15px]">{children}</div>
    </section>
  );
}
