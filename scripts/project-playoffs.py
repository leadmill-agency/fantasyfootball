#!/usr/bin/env python3
"""Project the 2026 playoff bracket (NFL Weeks 15-17) player by player.

Rameel asked for this on 2026-12-15: "run an analysis of the remaining nfl
schedule for players, try to predict how those players will perform due to
strength of schedule against their role, and then build out the scoring
projection from there."

Inputs (all captured 2026-12-15):
  LINEUPS  ESPN's Week 15 matchup pages for the four playoff games
           (Weekly Performance/Week 14/): each starter's season average (AVG)
           and ESPN's Week 15 projection (PROJ), in our half-PPR scoring.
  DVP      CBS Sports "Position vs. Defense", year-to-date average fantasy
           points allowed by each NFL team to QB/RB/WR/TE/K and to opposing
           D/STs (cbssports.com/fantasy/football/stats/posvsdef/<POS>/ALL/avg/standard).
  SCHED    CBS Sports NFL schedule, Weeks 15-17.

Method:
  matchup factor  f = 1 + 0.5 * (points allowed by opponent / league average - 1)
                  (half weight: defense-vs-position numbers are noisy)
  role baseline   base = 0.5 * AVG + 0.5 * PROJ / f15
                  (what he has produced, and what ESPN thinks his role is now)
  week w points   base * f_w        (so Week 15 = 0.5*PROJ + 0.5*AVG*f15)
  team score      sum of the nine starters ESPN lists for Week 15
  win probability normal CDF of the projected margin over SIGMA = 30
                  (teams' weekly scores have a standard deviation near 21)
  title odds      exact enumeration of the fixed bracket (1v8 and 4v5 winners
                  meet, 2v7 and 3v6 winners meet), using Week 16 and Week 17
                  projections for the later rounds.

Writes scripts/playoff-projection.json for build-week-14.py.
"""
import json, math, os, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIGMA = 30.0
DAMP = 0.5

def table(s):
    return {k.strip(): float(v) for k, v in (x.split(":") for x in s.split("|"))}

DVP = {
 "QB": table("DET:23.69|TEN:22.92|NYG:22.92|ARI:22.77|DAL:22.69|LV:22.31|PHI:22.23|WSH:20.69|NO:20.31|BAL:20.15|NYJ:19.92|MIA:19.62|ATL:19.46|CAR:19.46|IND:19.23|LAC:18.77|CIN:18.62|DEN:18.15|CHI:18.00|BUF:17.69|SF:17.62|NE:17.54|HOU:17.38|CLE:17.08|GB:16.54|JAX:16.15|LAR:15.85|TB:14.69|PIT:13.54|KC:12.08|SEA:11.31|MIN:9.92"),
 "RB": table("CAR:22.38|NO:22.15|GB:22.00|DAL:22.00|ATL:21.69|MIA:19.77|LAC:19.69|LV:19.46|ARI:18.69|NYJ:18.54|TEN:17.69|PHI:17.69|IND:17.62|NE:17.08|BUF:16.69|DEN:16.54|CHI:16.23|HOU:15.77|NYG:15.77|BAL:15.69|DET:15.54|PIT:15.31|CLE:14.85|WSH:14.69|CIN:14.54|KC:14.54|MIN:14.08|TB:13.85|LAR:13.46|SF:12.62|SEA:12.62|JAX:11.00"),
 "WR": table("TEN:26.92|DAL:24.69|PHI:24.08|NE:23.23|LV:23.08|NYG:21.85|BAL:21.08|HOU:21.08|ARI:20.92|LAC:20.92|WSH:20.54|CAR:20.46|BUF:20.31|GB:20.15|ATL:19.92|JAX:19.85|DET:19.85|SF:19.69|IND:19.69|TB:19.46|MIA:19.23|CHI:19.15|CIN:19.00|NO:18.77|CLE:18.15|NYJ:17.85|PIT:17.62|LAR:16.92|DEN:16.15|MIN:15.23|SEA:12.46|KC:11.38"),
 "TE": table("DET:11.92|WSH:11.62|NO:9.85|TB:9.54|DEN:9.54|LV:9.46|ARI:9.38|BAL:9.15|CIN:8.69|KC:8.62|CLE:8.54|MIA:8.38|IND:7.69|ATL:7.46|BUF:7.38|CAR:7.31|NYJ:7.31|TEN:7.08|DAL:6.77|NYG:6.46|SF:6.38|LAC:6.31|PIT:6.15|CHI:5.85|MIN:5.69|SEA:5.69|PHI:5.54|HOU:5.38|JAX:5.31|NE:5.23|LAR:5.08|GB:4.85"),
 "K": table("TEN:9.54|PHI:9.31|MIA:9.15|NO:9.00|BAL:9.00|LAC:8.85|DAL:8.85|LAR:8.46|PIT:8.38|IND:8.23|HOU:8.15|TB:7.92|ARI:7.92|WSH:7.85|CIN:7.77|BUF:7.62|DEN:7.62|SF:7.54|KC:7.54|CLE:7.31|LV:7.15|NE:7.08|JAX:7.00|ATL:7.00|CAR:6.92|NYJ:6.92|NYG:6.69|GB:6.23|CHI:6.00|SEA:5.77|MIN:5.62|DET:5.00"),
 "D/ST": table("IND:13.65|LAC:13.54|MIN:12.12|MIA:11.83|PHI:11.77|ATL:10.89|ARI:10.89|CLE:10.00|TB:9.28|PIT:9.14|NO:8.92|NYJ:8.91|SEA:8.58|DEN:8.51|TEN:8.38|NE:8.31|BAL:8.28|NYG:8.15|LV:8.05|LAR:7.14|GB:7.08|CAR:6.51|WSH:5.77|KC:5.68|CHI:5.54|HOU:5.38|BUF:5.00|CIN:4.75|DAL:4.45|JAX:3.85|SF:3.46|DET:3.38"),
}
for pos, t in DVP.items():
    assert len(t) == 32, pos
AVGDVP = {pos: sum(t.values()) / 32 for pos, t in DVP.items()}

GAMES = {
 15: "SF@LAC SEA@PHI CHI@BUF BAL@PIT ATL@WSH CIN@CAR CLE@NYG IND@TEN JAX@HOU MIA@GB NO@TB NYJ@ARI DAL@LAR DEN@LV DET@MIN NE@KC",
 16: "HOU@PHI GB@CHI BUF@DEN LAR@SEA CIN@IND WSH@MIN ARI@NO CAR@PIT CLE@BAL LAC@MIA NE@NYJ TB@ATL TEN@LV SF@KC JAX@DAL NYG@DET",
 17: "BAL@CIN KC@LAC DEN@NE LAR@TB WSH@JAX BUF@MIA IND@CLE MIN@NYJ NO@ATL NYG@DAL PIT@TEN SEA@CAR LV@ARI DET@CHI PHI@SF HOU@GB",
}
OPP = {}
for wk, s in GAMES.items():
    OPP[wk] = {}
    for g in s.split():
        a, h = g.split("@"); OPP[wk][a] = h; OPP[wk][h] = a
    assert len(OPP[wk]) == 32, wk

# (name, position, NFL team, season AVG, ESPN Week 15 PROJ, note)
LINEUPS = {
 "hnfnr-aint-busy": [("Joe Burrow","QB","CIN",22.8,21.9),("Tony Pollard","RB","TEN",14.3,18.5),("Jonah Coleman","RB","DEN",14.1,17.5),("Jaxon Smith-Njigba","WR","SEA",22.3,18.0),("Zay Flowers","WR","BAL",13.6,11.0),("Brock Bowers","TE","LV",14.6,11.0),("Derrick Henry","RB","BAL",14.4,12.2),("Steelers D/ST","D/ST","PIT",8.5,7.4),("Jason Myers","K","SEA",8.0,8.8)],
 "team-noor": [("Josh Allen","QB","BUF",22.7,21.5),("Breece Hall","RB","NYJ",10.9,12.4),("Kyren Williams","RB","LAR",12.7,12.9),("Ja'Marr Chase","WR","CIN",15.7,17.8),("Christian Watson","WR","GB",15.7,14.0),("George Kittle","TE","SF",12.1,11.9),("Aaron Jones Sr.","RB","MIN",10.3,9.3),("49ers D/ST","D/ST","SF",8.8,8.9),("Evan McPherson","K","CIN",9.5,8.8)],
 "chief-sheikh": [("Jordan Love","QB","GB",19.8,20.3),("Jaylen Warren","RB","PIT",12.5,14.3),("Blake Corum","RB","LAR",12.3,18.3),("Amon-Ra St. Brown","WR","DET",16.2,14.0),("Justin Jefferson","WR","MIN",13.3,16.6),("Trey McBride","TE","ARI",13.1,12.1),("Parker Washington","WR","JAX",13.4,12.6),("Buccaneers D/ST","D/ST","TB",8.3,7.9),("Spencer Shrader","K","IND",10.3,11.5)],
 "bizzy": [("Baker Mayfield","QB","TB",13.2,18.0),("Kenneth Walker III","RB","KC",21.0,21.0),("Chase Brown","RB","CIN",11.0,12.9),("Nico Collins","WR","HOU",12.6,9.8),("CeeDee Lamb","WR","DAL",18.7,16.7),("AJ Barner","TE","SEA",5.8,7.1),("Deebo Samuel Sr.","WR","SF",12.0,12.3),("Packers D/ST","D/ST","GB",6.4,6.9),("Jason Sanders","K","NYJ",10.8,13.2)],
 "deddybaba": [("Brock Purdy","QB","SF",22.8,23.0),("RJ Harvey","RB","DEN",10.2,10.0),("Bucky Irving","RB","TB",17.0,20.4),("Rashee Rice","WR","KC",7.9,7.7),("Josh Downs","WR","KC",6.9,8.1),("Dalton Schultz","TE","HOU",6.1,4.6),("Pat Bryant","WR","DEN",10.6,9.7),("Broncos D/ST","D/ST","DEN",6.8,7.6),("Ka'imi Fairbairn","K","HOU",10.8,10.3)],
 "rambam": [("C.J. Stroud","QB","HOU",19.6,15.3),("Travis Etienne Jr.","RB","NO",9.2,11.5),("Jonathan Taylor","RB","IND",16.1,18.1),("Rome Odunze","WR","CHI",10.7,10.8),("Matthew Golden","WR","GB",15.2,15.4),("Tyler Warren","TE","IND",7.6,8.2),("Emeka Egbuka","WR","TB",8.8,10.0),("Browns D/ST","D/ST","CLE",6.5,7.5),("Tyler Bass","K","BUF",10.5,9.5)],
 "team-mbk": [("Bo Nix","QB","DEN",14.1,18.9),("Jahmyr Gibbs","RB","DET",27.1,19.9),("Josh Jacobs","RB","GB",12.8,16.1),("Drake London","WR","ATL",13.0,12.2),("Tee Higgins","WR","CIN",14.8,12.3),("Sam LaPorta","TE","DET",8.1,7.7),("KC Concepcion","WR","CLE",9.0,9.7),("Seahawks D/ST","D/ST","SEA",9.4,9.3),("Will Reichard","K","MIN",9.8,10.2)],
 "gang-green": [("Bryce Young","QB","CAR",18.4,17.0),("Ashton Jeanty","RB","LV",13.5,13.2),("Chuba Hubbard","RB","CAR",21.8,20.5),("Garrett Wilson","WR","NYJ",10.5,11.0),("Tetairoa McMillan","WR","CAR",13.0,12.2),("Harold Fannin Jr.","TE","CLE",9.7,9.3),("Luther Burden III","WR","CHI",10.7,10.1),("Jets D/ST","D/ST","NYJ",5.3,7.6),("Cam Little","K","JAX",10.6,10.2)],
}
SEED = {"hnfnr-aint-busy": 1, "chief-sheikh": 2, "deddybaba": 3, "team-mbk": 4, "gang-green": 5, "rambam": 6, "bizzy": 7, "team-noor": 8}
ESPN15 = {"hnfnr-aint-busy": 126.3, "team-noor": 117.3, "chief-sheikh": 127.5, "bizzy": 118.0, "deddybaba": 101.3, "rambam": 106.3, "team-mbk": 116.3, "gang-green": 111.1}

def factor(pos, nfl, wk):
    opp = OPP[wk][nfl]
    return 1 + DAMP * (DVP[pos][opp] / AVGDVP[pos] - 1), opp

proj = {t: {} for t in LINEUPS}; players = {t: [] for t in LINEUPS}
for t, lineup in LINEUPS.items():
    for name, pos, nfl, avg, p15 in lineup:
        f15, o15 = factor(pos, nfl, 15)
        base = 0.5 * avg + 0.5 * p15 / f15
        row = {"player": name, "position": pos, "nflTeam": nfl, "avg": avg, "espn15": p15, "weeks": {}}
        for wk in (15, 16, 17):
            f, o = factor(pos, nfl, wk)
            row["weeks"][str(wk)] = {"opp": o, "factor": round(f, 3), "points": round(base * f, 1)}
        players[t].append(row)
    for wk in (15, 16, 17):
        proj[t][wk] = round(sum(r["weeks"][str(wk)]["points"] for r in players[t]), 1)

def pwin(a, b, wk):
    return 0.5 * (1 + math.erf((proj[a][wk] - proj[b][wk]) / (SIGMA * math.sqrt(2))))

R1 = [("hnfnr-aint-busy", "team-noor"), ("team-mbk", "gang-green"), ("chief-sheikh", "bizzy"), ("deddybaba", "rambam")]
# semis: winner(R1[0]) v winner(R1[1]); winner(R1[2]) v winner(R1[3])
adv = {t: {"semis": 0.0, "final": 0.0, "title": 0.0} for t in LINEUPS}
for picks in itertools.product((0, 1), repeat=4):
    p1 = 1.0; w = []
    for (a, b), k in zip(R1, picks):
        w.append((a, b)[k]); p1 *= pwin(a, b, 15) if k == 0 else 1 - pwin(a, b, 15)
    for t in w: adv[t]["semis"] += p1
    for s1 in (0, 1):
        for s2 in (0, 1):
            f1 = (w[0], w[1])[s1]; f2 = (w[2], w[3])[s2]
            p2 = p1 * (pwin(w[0], w[1], 16) if s1 == 0 else 1 - pwin(w[0], w[1], 16)) * (pwin(w[2], w[3], 16) if s2 == 0 else 1 - pwin(w[2], w[3], 16))
            adv[f1]["final"] += p2; adv[f2]["final"] += p2
            pf = pwin(f1, f2, 17)
            adv[f1]["title"] += p2 * pf; adv[f2]["title"] += p2 * (1 - pf)

def game(a, b, wk):
    p = pwin(a, b, wk)
    return {"week": wk, "a": {"teamId": a, "seed": SEED[a], "projected": proj[a][wk], "winProb": round(100 * p, 1)},
            "b": {"teamId": b, "seed": SEED[b], "projected": proj[b][wk], "winProb": round(100 * (1 - p), 1)},
            "pick": a if p >= 0.5 else b}
r1 = [game(a, b, 15) for a, b in R1]
sf = [game(r1[0]["pick"], r1[1]["pick"], 16), game(r1[2]["pick"], r1[3]["pick"], 16)]
fin = game(sf[0]["pick"], sf[1]["pick"], 17)
out = {"asOf": "2026-12-15", "sigma": SIGMA, "damp": DAMP,
       "teams": {t: {"seed": SEED[t], "espnWeek15": ESPN15[t], "projected": {str(w): proj[t][w] for w in (15, 16, 17)},
                     "advance": {k: round(100 * v, 1) for k, v in adv[t].items()}, "players": players[t]} for t in LINEUPS},
       "rounds": [{"name": "Round 1", "nflWeek": 15, "games": r1}, {"name": "Semifinals", "nflWeek": 16, "games": sf}, {"name": "Championship", "nflWeek": 17, "games": [fin]}],
       "champion": fin["pick"]}
json.dump(out, open(os.path.join(ROOT, "scripts", "playoff-projection.json"), "w"), indent=1)

for t in sorted(LINEUPS, key=SEED.get):
    a = adv[t]
    print(f"{SEED[t]} {t:18} ESPN15 {ESPN15[t]:6}  W15 {proj[t][15]:6}  W16 {proj[t][16]:6}  W17 {proj[t][17]:6}   semis {100*a['semis']:5.1f}  final {100*a['final']:5.1f}  title {100*a['title']:5.1f}")
print("title sum", round(sum(100 * a["title"] for a in adv.values()), 2))
for rnd in out["rounds"]:
    for g in rnd["games"]:
        print(rnd["name"], f"({g['a']['seed']}) {g['a']['teamId']} {g['a']['projected']} [{g['a']['winProb']}%] v ({g['b']['seed']}) {g['b']['teamId']} {g['b']['projected']} -> {g['pick']}")
if os.environ.get("VERBOSE"):
    for t in LINEUPS:
        print(t)
        for r in players[t]:
            print("   ", f"{r['player']:22} {r['position']:4} avg {r['avg']:5} espn {r['espn15']:5} | " + " | ".join(f"W{w} {r['weeks'][w]['opp']:3} x{r['weeks'][w]['factor']:.2f} = {r['weeks'][w]['points']:5}" for w in ("15","16","17")))
