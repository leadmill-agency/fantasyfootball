#!/usr/bin/env python3
"""Re-project the bracket after Round 1 (semifinals = NFL Week 16, final = Week 17).

Same method as project-playoffs.py, with three updates:
  - lineups are the nine starters each survivor used in Round 1 (NFL Week 15)
  - ROLE uses ESPN's Week 15 projection from the Round 1 box scores
  - each season average counts Round 1 as one more game: (13*AVG + W15) / 14
    (13 games is the assumption for everyone; AVG was captured 2026-12-15).
    Players with no captured AVG (picked up or benched on 12/15) use ESPN's
    projection in its place.
Defense-vs-position numbers are CBS Sports through Week 14 (captured 2026-12-15).

CUTOFF: nothing from NFL Week 16 is used. The package was built on the night of
2026-12-25, after three or four Week 16 games had started, so the cutoff is
stated on the page. Bucky Irving (out, Week 16) is not in DEDDYBABA's lineup:
he did not start Round 1 either.

Writes scripts/playoff-projection-r2.json for build-week-15.py.
"""
import json, math, os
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

# (name, position, NFL team, AVG on 12/15 or None, ESPN Week 15 PROJ, Week 15 actual)
LINEUPS = {
 "chief-sheikh": [("Jordan Love","QB","GB",19.8,20.3,27.3),("Jaylen Warren","RB","PIT",12.5,14.3,3.9),("Blake Corum","RB","LAR",12.3,18.3,22.4),("Amon-Ra St. Brown","WR","DET",16.2,13.9,4.9),("Justin Jefferson","WR","MIN",13.3,16.6,15.4),("Trey McBride","TE","ARI",13.1,12.1,10.1),("Braelon Allen","RB","NYJ",None,10.4,19.1),("Buccaneers D/ST","D/ST","TB",8.3,7.8,5.0),("Spencer Shrader","K","IND",10.3,11.5,2.0)],
 "deddybaba": [("Brock Purdy","QB","SF",22.8,23.0,22.58),("Bhayshul Tuten","RB","JAX",None,13.6,13.4),("Raheim Sanders","RB","CLE",None,11.6,11.2),("Caleb Douglas","WR","MIA",None,9.0,3.1),("Pat Bryant","WR","DEN",10.6,9.7,17.9),("Juwan Johnson","TE","NO",None,5.3,8.5),("RJ Harvey","RB","DEN",10.2,10.0,8.7),("Broncos D/ST","D/ST","DEN",6.8,7.6,5.0),("Ka'imi Fairbairn","K","HOU",10.8,10.3,6.0)],
 "gang-green": [("Bryce Young","QB","CAR",18.4,17.0,30.5),("Ashton Jeanty","RB","LV",13.5,13.2,20.5),("Chuba Hubbard","RB","CAR",21.8,20.6,24.5),("Garrett Wilson","WR","NYJ",10.5,11.0,15.7),("Tetairoa McMillan","WR","CAR",13.0,12.3,31.6),("Harold Fannin Jr.","TE","CLE",9.7,9.5,14.9),("Luther Burden III","WR","CHI",10.7,10.1,18.2),("Jets D/ST","D/ST","NYJ",5.3,7.5,10.0),("Cam Little","K","JAX",10.6,9.7,12.0)],
 "team-noor": [("Josh Allen","QB","BUF",22.7,21.5,32.54),("Breece Hall","RB","NYJ",10.9,12.4,5.4),("Aaron Jones Sr.","RB","MIN",10.3,9.3,7.3),("Ja'Marr Chase","WR","CIN",15.7,17.8,22.6),("Christian Watson","WR","GB",15.7,14.0,14.6),("George Kittle","TE","SF",12.1,11.9,11.8),("Kyren Williams","RB","LAR",12.7,12.9,12.4),("49ers D/ST","D/ST","SF",8.8,8.9,8.0),("Evan McPherson","K","CIN",9.5,8.8,10.0)],
}
TOTAL15 = {"chief-sheikh": 110.1, "deddybaba": 96.38, "gang-green": 177.9, "team-noor": 124.64}
SEED = {"chief-sheikh": 2, "deddybaba": 3, "gang-green": 5, "team-noor": 8}
for t, L in LINEUPS.items():
    assert abs(sum(p[5] for p in L) - TOTAL15[t]) < 0.005, t

def factor(pos, nfl, wk):
    opp = OPP[wk][nfl]
    return 1 + DAMP * (DVP[pos][opp] / AVGDVP[pos] - 1), opp

proj, players = {t: {} for t in LINEUPS}, {t: [] for t in LINEUPS}
for t, L in LINEUPS.items():
    for name, pos, nfl, avg, p15, act in L:
        f15, _ = factor(pos, nfl, 15)
        season = round(((13 * avg if avg is not None else 13 * p15) + act) / 14, 2)
        base = 0.5 * season + 0.5 * p15 / f15
        row = {"player": name, "position": pos, "nflTeam": nfl, "season": season, "espn15": p15, "actual15": act, "weeks": {}}
        for wk in (16, 17):
            f, o = factor(pos, nfl, wk)
            row["weeks"][str(wk)] = {"opp": o, "factor": round(f, 3), "points": round(base * f, 1)}
        players[t].append(row)
    for wk in (16, 17):
        proj[t][wk] = round(sum(r["weeks"][str(wk)]["points"] for r in players[t]), 1)

def pwin(a, b, wk):
    return 0.5 * (1 + math.erf((proj[a][wk] - proj[b][wk]) / (SIGMA * math.sqrt(2))))

SEMIS = [("gang-green", "team-noor"), ("chief-sheikh", "deddybaba")]
final = {}
for a, b in SEMIS:
    final[a] = pwin(a, b, 16); final[b] = 1 - final[a]
title = {}
for i, pair in enumerate(SEMIS):
    for t in pair:
        title[t] = final[t] * sum(final[o] * pwin(t, o, 17) for o in SEMIS[1 - i])

def game(a, b, wk):
    p = pwin(a, b, wk)
    return {"week": wk, "a": {"teamId": a, "seed": SEED[a], "projected": proj[a][wk], "winProb": round(100 * p, 1)},
            "b": {"teamId": b, "seed": SEED[b], "projected": proj[b][wk], "winProb": round(100 * (1 - p), 1)},
            "pick": a if p >= 0.5 else b}
sf = [game(a, b, 16) for a, b in SEMIS]
fin = game(sf[0]["pick"], sf[1]["pick"], 17)
out = {"cutoff": "End of NFL Week 15", "teams": {t: {"seed": SEED[t], "projected": {str(w): proj[t][w] for w in (16, 17)},
        "advance": {"final": round(100 * final[t], 1), "title": round(100 * title[t], 1)}, "players": players[t]} for t in LINEUPS},
       "rounds": [{"name": "Semifinals", "nflWeek": 16, "games": sf}, {"name": "Championship", "nflWeek": 17, "games": [fin]}],
       "champion": fin["pick"]}
json.dump(out, open(os.path.join(ROOT, "scripts", "playoff-projection-r2.json"), "w"), indent=1)
for t in LINEUPS:
    print(f"{SEED[t]} {t:14} W16 {proj[t][16]:6} W17 {proj[t][17]:6} final {100*final[t]:5.1f} title {100*title[t]:5.1f}")
    if os.environ.get("VERBOSE"):
        for r in players[t]:
            print("    ", f"{r['player']:20} szn {r['season']:5} | " + " | ".join(f"W{w} {r['weeks'][w]['opp']:3} x{r['weeks'][w]['factor']:.2f} = {r['weeks'][w]['points']}" for w in ("16", "17")))
for a, b in (("gang-green","chief-sheikh"),("gang-green","deddybaba"),("team-noor","chief-sheikh"),("team-noor","deddybaba")):
    print("final if", a, "v", b, round(100 * pwin(a, b, 17), 1))
print("title sum", round(100 * sum(title.values()), 2), "| champion", out["champion"])
