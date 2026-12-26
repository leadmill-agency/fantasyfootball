#!/usr/bin/env python3
"""Build data/weeks/week-15.json - the Playoff Round 1 package (NFL Week 15).

Shape approved by Rameel 2026-12-15 ("yes thats what i meant"): a playoff
column leads the homepage, the twelve-team board stays underneath with a
two-line verdict per team, eliminated and consolation teams get one line each.
Published on his go, 2026-12-25 ("build and publish the round 1 column now").

Board rule for the playoffs: teams alive for the title rank first, in the
desk's order; everyone else follows. Records and points are frozen at Week 14
(playoff results live in data/playoffs/, never in data/results/).
Odds: scripts/project-playoffs-r2.py (nothing from NFL Week 16 is used).
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda p: json.load(open(f"{ROOT}/{p}"))
grades = {t["teamId"]: t["grade"] for t in load("data/draft-grades.json")["teams"]}
editorial = load("scripts/editorial-week-15.json")
prev = {t["teamId"]: t for t in load("data/weeks/week-14.json")["teams"]}
old, new = load("scripts/playoff-projection.json"), load("scripts/playoff-projection-r2.json")
round1 = load("data/playoffs/round-1.json")

# rank, teamId, powerScore, tier, ceilingRank
BOARD = [
    (1, "chief-sheikh", 90.0, "Semifinalist", 1),
    (2, "gang-green", 88.4, "Semifinalist", 3),
    (3, "team-noor", 87.0, "Semifinalist", 2),
    (4, "deddybaba", 83.4, "Semifinalist", 4),
    (5, "hnfnr-aint-busy", 82.0, "Out in Round 1", 5),
    (6, "team-mbk", 80.2, "Out in Round 1", 6),
    (7, "bizzy", 72.6, "Out in Round 1", 7),
    (8, "rambam", 71.4, "Out in Round 1", 8),
    (9, "ivaafay", 70.2, "Consolation", 9),
    (10, "mustafas-magnificent-team", 67.6, "Consolation", 10),
    (11, "i-eat-ass", 66.6, "Consolation", 11),
    (12, "bazan", 65.0, "Consolation", 12),
]
MOVEMENT = {
  "chief-sheikh": [(2.6, "Beat Bizzy 110.10-80.98 and reached the semifinals"), (1.6, "Best title odds left, 44.3%")],
  "gang-green": [(5.0, "177.90, the best score of the season, and a 64.16-point win over the 4 seed")],
  "team-noor": [(5.8, "Knocked out the 1 seed 124.64-113.48"), (2.0, "Allen over 30 in back-to-back weeks")],
  "deddybaba": [(3.4, "Beat RamBam 96.38-77.60 to reach the semifinals"), (-1.0, "Irving ruled out for a second straight week")],
  "hnfnr-aint-busy": [(-9.6, "Eliminated in Round 1 as the 1 seed, 113.48-124.64")],
  "team-mbk": [(-6.2, "Eliminated in Round 1, 113.74-177.90")],
  "bizzy": [(-4.4, "Eliminated in Round 1, 80.98-110.10; fourth straight loss")],
  "rambam": [(-4.6, "Eliminated in Round 1, 77.60-96.38")],
  "ivaafay": [(1.2, "Beat RN 105.54-67.06 in the consolation bracket")],
  "mustafas-magnificent-team": [(-3.2, "67.06, his lowest score of the season")],
  "i-eat-ass": [(2.0, "114.58, third-best score of the round; ended a five-game losing streak")],
  "bazan": [(-0.6, "Lost to I Eat Ass 101.36-114.58 in the consolation bracket")],
}
STOCK = {
  "chief-sheikh": ("Braelon Allen", "Amon-Ra St. Brown"), "gang-green": ("Tetairoa McMillan", None),
  "team-noor": ("Josh Allen", "Breece Hall"), "deddybaba": ("Pat Bryant", "Bucky Irving"),
  "hnfnr-aint-busy": ("Sean Tucker", "Jacory Croskey-Merritt"), "team-mbk": ("Jahmyr Gibbs", "Drake London"),
  "bizzy": ("Kenneth Walker III", "Baker Mayfield"), "rambam": ("Hunter Henry", "Jonathan Taylor"),
  "ivaafay": ("Caleb Williams", None), "mustafas-magnificent-team": ("DJ Moore", None),
  "i-eat-ass": ("Christian McCaffrey", None), "bazan": ("Malik Nabers", None),
}
NEXT = {
  "chief-sheikh": "vs DEDDYBABA (semifinal)", "deddybaba": "vs Chief sheikh (semifinal)",
  "gang-green": "vs Team Noor (semifinal)", "team-noor": "vs Gang Green (semifinal)",
  "hnfnr-aint-busy": "vs Team MBK (consolation)", "team-mbk": "vs HNFNR AIN'T BUSY (consolation)",
  "bizzy": "vs RamBam (consolation)", "rambam": "vs Bizzy (consolation)",
  "ivaafay": "vs I Eat Ass (consolation)", "i-eat-ass": "vs IVaafay (consolation)",
  "bazan": "vs RN (consolation)", "mustafas-magnificent-team": "vs Bazan (consolation)",
}
ARCHETYPE = {"team-noor": "The Complete Team", "bizzy": "The RB Machine", "team-mbk": "The Floor Monster",
             "bazan": "The Nuclear Core", "rambam": "The Venture Portfolio",
             "mustafas-magnificent-team": "The Deep Bench", "hnfnr-aint-busy": "The Stars Up Top",
             "i-eat-ass": "The Volatility Bet", "chief-sheikh": "The WR Superteam",
             "gang-green": "The Moonshot", "ivaafay": "The Bijan Build", "deddybaba": "The No-RB Experiment"}


SLOTS = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "D/ST", "K"]
def P(s):
    name, pos, nfl = s.split("|")
    return {"player": name, "position": pos, "nflTeam": nfl}
# Round 1 lineups as played, from the four ESPN box scores.
LINEUPS = {
 "hnfnr-aint-busy": ("Joe Burrow|QB|CIN;Tony Pollard|RB|TEN;Jacory Croskey-Merritt|RB|WSH;Jaxon Smith-Njigba|WR|SEA;Zay Flowers|WR|BAL;Brock Bowers|TE|LV;Jonah Coleman|RB|DEN;Steelers D/ST|D/ST|PIT;Jason Myers|K|SEA",
   "Derrick Henry|RB|BAL;Rhamondre Stevenson|RB|NE;Tyler Allgeier|RB|ARI;Dalton Kincaid|TE|BUF;Denzel Boston|WR|CLE;Sean Tucker|RB|TB;Ted Hurst III|WR|TB;Malik Washington (IR)|WR|MIA"),
 "team-noor": ("Josh Allen|QB|BUF;Breece Hall|RB|NYJ;Aaron Jones Sr.|RB|MIN;Ja'Marr Chase|WR|CIN;Christian Watson|WR|GB;George Kittle|TE|SF;Kyren Williams|RB|LAR;49ers D/ST|D/ST|SF;Evan McPherson|K|CIN",
   "Jaylen Waddle|WR|DEN;J.K. Dobbins|RB|JAX;Jared Goff|QB|DET;Tre Tucker|WR|LV;Xavier Hutchinson|WR|HOU;Tyrone Tracy Jr.|RB|NYG;Darren Waller|TE|CAR"),
 "team-mbk": ("Dak Prescott|QB|DAL;Jahmyr Gibbs|RB|DET;Josh Jacobs|RB|GB;Drake London|WR|ATL;Tee Higgins|WR|CIN;Sam LaPorta|TE|DET;KC Concepcion|WR|CLE;Seahawks D/ST|D/ST|SEA;Will Reichard|K|MIN",
   "Rico Dowdle|RB|PIT;Sione Vaki|RB|DET;Isiah Pacheco|RB|DET;Audric Estime|RB|NO;Bo Nix|QB|DEN;Josh Williams|RB|TB;Browns D/ST|D/ST|CLE;Quinshon Judkins (IR)|RB|CLE"),
 "gang-green": ("Bryce Young|QB|CAR;Ashton Jeanty|RB|LV;Chuba Hubbard|RB|CAR;Garrett Wilson|WR|NYJ;Tetairoa McMillan|WR|CAR;Harold Fannin Jr.|TE|CLE;Luther Burden III|WR|CHI;Jets D/ST|D/ST|NYJ;Cam Little|K|JAX",
   "Stefon Diggs|WR|WSH;Mike Washington Jr.|RB|LV;Trevor Lawrence|QB|JAX;Jordyn Tyson|WR|NO;Justice Hill|RB|BAL;Jonathon Brooks|RB|CAR;Keaton Mitchell|RB|LAC"),
 "chief-sheikh": ("Jordan Love|QB|GB;Jaylen Warren|RB|PIT;Blake Corum|RB|LAR;Amon-Ra St. Brown|WR|DET;Justin Jefferson|WR|MIN;Trey McBride|TE|ARI;Braelon Allen|RB|NYJ;Buccaneers D/ST|D/ST|TB;Spencer Shrader|K|IND",
   "Cam Skattebo|RB|NYG;Parker Washington|WR|JAX;Brandon Aubrey|K|DAL;Brandon Aiyuk|WR|FA;Dylan Sampson|RB|CLE;Harrison Wallace III|WR|ARI;Quentin Johnston|WR|LAC"),
 "bizzy": ("Baker Mayfield|QB|TB;Kenneth Walker III|RB|KC;Chase Brown|RB|CIN;Nico Collins|WR|HOU;CeeDee Lamb|WR|DAL;Pat Freiermuth|TE|PIT;Deebo Samuel Sr.|WR|SF;Packers D/ST|D/ST|GB;Jason Sanders|K|NYJ",
   "Drake Maye|QB|NE;Emmett Johnson|RB|KC;Keenan Allen|WR|SF;Samaje Perine|RB|CIN;Shedeur Sanders|QB|CLE;Tommy Tremble|TE|CAR;Colston Loveland (IR)|TE|CHI"),
 "deddybaba": ("Brock Purdy|QB|SF;Bhayshul Tuten|RB|JAX;Raheim Sanders|RB|CLE;Caleb Douglas|WR|MIA;Pat Bryant|WR|DEN;Juwan Johnson|TE|NO;RJ Harvey|RB|DEN;Broncos D/ST|D/ST|DEN;Ka'imi Fairbairn|K|HOU",
   "Rashee Rice|WR|KC;Josh Downs|WR|KC;Ollie Gordon II|RB|MIA;Bucky Irving|RB|TB;Jaguars D/ST|D/ST|JAX;Anthony Richardson Sr.|QB|IND;Dalton Schultz|TE|HOU;Kenny Gainwell (IR)|RB|TB"),
 "rambam": ("C.J. Stroud|QB|HOU;Travis Etienne Jr.|RB|NO;Jonathan Taylor|RB|IND;Rome Odunze|WR|CHI;Matthew Golden|WR|GB;Tyler Warren|TE|IND;Emeka Egbuka|WR|TB;Commanders D/ST|D/ST|WSH;Tyler Bass|K|BUF",
   "Jayden Daniels|QB|WSH;Kaelon Black|RB|SF;Ryan Flournoy|WR|DAL;Seth McGowan|RB|IND;Omar Cooper Jr.|WR|NYJ;Austin Ekeler|RB|WSH;Hunter Henry|TE|NE;TreVeyon Henderson (IR)|RB|NE"),
}

# title odds: the four survivors only, summing to 100.0
odds = {t: 0.0 for t in prev}
odds.update({t: v["advance"]["title"] for t, v in new["teams"].items()})
fav = max(odds, key=odds.get)
odds[fav] = round(odds[fav] + round(100.0 - sum(odds.values()), 1), 1)
def american(p):
    if p <= 0:
        return "OUT"
    if p > 50:
        return f"-{round(p / (100 - p) * 100 / 5) * 5}"
    return f"+{round((100 - p) / p * 100 / 5) * 5}"

# bracket: Round 1 exactly as projected on 12/15 plus the finals, then the new semifinals and final
r1 = json.loads(json.dumps(old["rounds"][0]))
for g in r1["games"]:
    f = next(x for x in round1["games"] if x["aTeamId"] == g["a"]["teamId"] and x["bTeamId"] == g["b"]["teamId"])
    g["result"] = {"aScore": f["aScore"], "bScore": f["bScore"], "winner": f["aTeamId"] if f["aScore"] > f["bScore"] else f["bTeamId"]}
winners = {g["result"]["winner"] for g in r1["games"]}
assert winners == set(new["teams"]) == {t for _, t, *_ in BOARD[:4]}
bracket = {
    "asOf": "2026-12-25",
    "note": "Round 1 shows the final scores and how our picks did. The semifinals and final are a fresh projection for the four teams left, using Round 1 lineups and nothing from NFL Week 16, which is already under way. The final assumes both favorites win, so the projected champion and the best title odds can be different teams.",
    "rounds": [r1] + new["rounds"], "champion": new["champion"],
    "advance": {t: {"semis": 100.0, "final": v["advance"]["final"], "title": odds[t]} for t, v in new["teams"].items()},
}

out = {"week": 15, "publishedAt": "2026-12-25", "deck": editorial["deck"], "bracket": bracket,
       "playoffColumn": editorial["column"], "teams": []}
for rank, tid, score, tier, ceiling in BOARD:
    p, e, (up, down) = prev[tid], editorial["teams"][tid], STOCK[tid]
    row = {"teamId": tid, "powerRank": rank, "previousPowerRank": p["powerRank"], "powerScore": score,
           "titleOdds": odds[tid], "titleOddsAmerican": american(odds[tid]), "playoffOdds": p["playoffOdds"],
           "draftGrade": grades[tid], "tier": tier, "archetype": ARCHETYPE[tid], "ceilingRank": ceiling,
           "record": p["record"], "pointsFor": p["pointsFor"], "stockUp": up}
    if down: row["stockDown"] = down
    row |= {"nextMatchup": NEXT[tid], "movementReasons": [{"delta": d, "reason": r} for d, r in MOVEMENT[tid]],
            "headline": e["headline"], "verdict": e["verdict"], "analysis": ""}
    if tid in LINEUPS:
        st, bn = ([P(x) for x in s.split(";")] for s in LINEUPS[tid])
        assert len(st) == 9
        row["roster"] = {"starters": [{"slot": s, **x} for s, x in zip(SLOTS, st)], "bench": bn}
    else:
        row["roster"] = p["roster"]
        row["rosterNote"] = "Week 14 lineup. The Round 1 consolation box score wasn't captured."
    out["teams"].append(row)
json.dump(out, open(f"{ROOT}/data/weeks/week-15.json", "w"), indent=2, ensure_ascii=False)
for t in out["teams"]:
    print(t["powerRank"], t["teamId"], t["previousPowerRank"], t["powerScore"], round(t["powerScore"] - prev[t["teamId"]]["powerScore"], 1), t["titleOdds"], t["titleOddsAmerican"])
