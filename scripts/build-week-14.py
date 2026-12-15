#!/usr/bin/env python3
"""Build data/weeks/week-14.json — the final regular-season snapshot.

Board: Version B formula (results = 20% win% + 40% all-play% + 40% scoring vs
league average; blend 70/30 with structure). Rameel approved the recommended
board on 2026-12-15: HNFNR, MBK (formula 2nd), Chief, GG, DEDDY (formula 7th),
Noor, Bizzy (formula 5th), RamBam, then the four eliminated teams in standings
order (RN, IVaafay, Bazan, IEA).
Editorial (all four of his picks): first-round scouting reports for the eight
playoff teams, one award per column, the August report card, and exit
interviews for the four eliminated teams.
Odds: the bracket is set, so playoff odds are 100 or 0 and title odds come
from scripts/project-playoffs.py (player-by-player projections for NFL Weeks
15-17, enumerated over the fixed bracket). The projected bracket ships on the
snapshot as `bracket`. Run project-playoffs.py first.
Rosters: Week 14 lineups as played, from the ESPN box scores (final, 2026-12-15).
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
grades = {t["teamId"]: t["grade"] for t in json.load(open(f"{ROOT}/data/draft-grades.json"))["teams"]}
teams_meta = {t["teamId"]: t for t in json.load(open(f"{ROOT}/data/teams.json"))["teams"]}
editorial = json.load(open(f"{ROOT}/scripts/editorial-week-14.json"))
schedule = json.load(open(f"{ROOT}/data/schedule.json"))

PRE_RANK = {"hnfnr-aint-busy": 1, "chief-sheikh": 2, "team-mbk": 3, "deddybaba": 4, "gang-green": 5,
            "bizzy": 6, "rambam": 7, "team-noor": 8, "ivaafay": 9, "mustafas-magnificent-team": 10,
            "i-eat-ass": 11, "bazan": 12}

# rank, teamId, powerScore, tier, ceilingRank
BOARD = [
    (1, "hnfnr-aint-busy", 91.6, "Favorite", 1),
    (2, "team-mbk", 86.4, "Contender", 3),
    (3, "chief-sheikh", 85.8, "Contender", 2),
    (4, "gang-green", 83.4, "Contender", 4),
    (5, "deddybaba", 81.0, "Playoff-caliber", 8),
    (6, "team-noor", 79.2, "Playoff-caliber", 5),
    (7, "bizzy", 77.0, "Playoff-caliber", 6),
    (8, "rambam", 76.0, "Playoff-caliber", 7),
    (9, "mustafas-magnificent-team", 70.8, "Fringe contender", 9),
    (10, "ivaafay", 69.0, "Fringe contender", 10),
    (11, "bazan", 65.6, "Fragile", 11),
    (12, "i-eat-ass", 64.6, "Fragile", 12),
]

# Final regular-season standings (ESPN): eight in, four out.
PLAYOFF = {"hnfnr-aint-busy", "chief-sheikh", "deddybaba", "team-mbk", "gang-green", "rambam", "bizzy", "team-noor"}
# Round 1 (NFL Week 15) and the consolation ladder, as ESPN lists them.
NEXT = {
    "hnfnr-aint-busy": "vs Team Noor (Round 1)", "team-noor": "vs HNFNR AIN'T BUSY (Round 1)",
    "chief-sheikh": "vs Bizzy (Round 1)", "bizzy": "vs Chief sheikh (Round 1)",
    "deddybaba": "vs RamBam (Round 1)", "rambam": "vs DEDDYBABA (Round 1)",
    "team-mbk": "vs Gang Green (Round 1)", "gang-green": "vs Team MBK (Round 1)",
    "ivaafay": "vs RN (consolation)", "mustafas-magnificent-team": "vs IVaafay (consolation)",
    "i-eat-ass": "vs Bazan (consolation)", "bazan": "vs I Eat Ass (consolation)",
}

ARCHETYPE = {"team-noor": "The Complete Team", "bizzy": "The RB Machine", "team-mbk": "The Floor Monster",
             "bazan": "The Nuclear Core", "rambam": "The Venture Portfolio",
             "mustafas-magnificent-team": "The Deep Bench", "hnfnr-aint-busy": "The Stars Up Top",
             "i-eat-ass": "The Volatility Bet", "chief-sheikh": "The WR Superteam",
             "gang-green": "The Moonshot", "ivaafay": "The Bijan Build", "deddybaba": "The No-RB Experiment"}

MOVEMENT = {
  "hnfnr-aint-busy": [(0.8, "130.38, third-best score of the week; 11-3 and the top seed, 88.46 points clear of the league")],
  "team-mbk": [(1.4, "Beat Chief 95.96–82.56; 8-6, the 4 seed, second in points"), (-0.6, "Gibbs inactive, Judkins a late scratch; Vaki and Estime started for 6.2 combined")],
  "chief-sheikh": [(-2.2, "82.56 with Milton's 1.96 at quarterback and Love's 29.28 on the bench; the 2 seed either way")],
  "gang-green": [(2.0, "139.48, the weekly high and a season high; 8-6, the 5 seed"), (0.6, "Started Bryce Young (28.18) next to Hubbard (38.5)")],
  "deddybaba": [(-2.2, "84.08, lost by 55.40; three straight weeks at 101.82 or lower"), (-1.0, "Tucker Kraft out for the season (MCL)")],
  "team-noor": [(2.4, "115.74 in a win-or-out game; 6-8 and the 8 seed"), (1.0, "Allen 35.14; two straight weeks above 113")],
  "bizzy": [(-2.6, "80.80, the week's low, in a 57.14-point loss to an eliminated team; third straight loss, in at 6-8 on points")],
  "rambam": [(-1.4, "103.16, lost to HNFNR by 27.22; 7-7 and the 6 seed, tenth in points")],
  "mustafas-magnificent-team": [(1.4, "110.82, a fifth straight week above 107; 6-8 and out on points")],
  "ivaafay": [(-1.6, "86.38, lost the elimination game; 5-9")],
  "bazan": [(3.2, "137.94, a season high with Ward finally starting; 5-9")],
  "i-eat-ass": [(-1.4, "Fifth straight loss, with the win on the bench; 4-10, last")],
}

STOCK = {
  "hnfnr-aint-busy": ("Jaxon Smith-Njigba", "Derrick Henry"),
  "team-mbk": ("Drake London", "Jahmyr Gibbs"),
  "chief-sheikh": ("Jordan Love", "Joe Milton III"),
  "deddybaba": ("Anthony Richardson Sr.", "Tucker Kraft"),
  "gang-green": ("Chuba Hubbard", "Trevor Lawrence"),
  "bizzy": ("Baker Mayfield", "AJ Barner"),
  "rambam": ("Matthew Golden", "Tyler Warren"),
  "team-noor": ("Josh Allen", "Kyren Williams"),
  "mustafas-magnificent-team": ("Travis Kelce", "DeVonta Smith"),
  "ivaafay": ("Khalil Shakir", "Bears D/ST"),
  "i-eat-ass": ("Jameson Williams", "Mike Evans"),
  "bazan": ("Cam Ward", "D'Andre Swift"),
}

DEVELOPMENT = {
  "hnfnr-aint-busy": "11-3 and the 1 seed a year after finishing last. Projected to win the title; plays the defending champion first.",
  "team-mbk": "The 4 seed, second in points, with Gibbs uncertain for Round 1. Outscored opponents by 0.40 over 14 weeks.",
  "chief-sheikh": "Started Joe Milton over Jordan Love and lost. Still the 2 seed, and the second favorite in the bracket.",
  "deddybaba": "The 3 seed has the lowest projection in the field. Kraft is out for the year; three straight scores of 101.82 or less.",
  "gang-green": "First weekly high of the season, won on a Monday kicker. The Panthers' next three: Cincinnati, at Pittsburgh, Seattle.",
  "bizzy": "Backed in at 6-8 after three straight losses. Seventh, ahead of Haroon by 15.80 points, so he gets Kashir and not Arfan.",
  "rambam": "The 6 seed and the bracket's only projected upset, 103.5 to 102.5 over Asim. Tenth in points.",
  "team-noor": "First defending champion on record to make the playoffs. Third-highest Round 1 projection in the field.",
  "mustafas-magnificent-team": "Won, finished 6-8, and missed on points. Needed Ivan to beat Haroon; Ivan left the win on his bench.",
  "ivaafay": "Lost the elimination game with Pickens and Javonte Williams on bye. 5-9, tenth.",
  "i-eat-ass": "Started Mike Evans (2.3) over Jakobi Meyers (19.3) and lost by 10.10, which put Haroon in and Mustafa out.",
  "bazan": "Season-high 137.94 with zero roster moves all week. The Bengals defense on his bench was worth the $100.",
}

S = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "D/ST", "K"]
def P(name, pos, nfl): return {"player": name, "position": pos, "nflTeam": nfl}
ROSTERS = {
 "hnfnr-aint-busy": {
   "starters": [P("Joe Burrow","QB","CIN"),P("Tony Pollard","RB","TEN"),P("Jonah Coleman","RB","DEN"),P("Jaxon Smith-Njigba","WR","SEA"),P("Zay Flowers","WR","BAL"),P("Brock Bowers","TE","LV"),P("Derrick Henry","RB","BAL"),P("Steelers D/ST","D/ST","PIT"),P("Jason Myers","K","SEA")],
   "bench": [P("Rhamondre Stevenson","RB","NE"),P("Brian Thomas Jr.","WR","JAX"),P("Jacory Croskey-Merritt","RB","WSH"),P("Tyler Allgeier","RB","ARI"),P("Dalton Kincaid","TE","BUF"),P("Cameron Dicker","K","LAC"),P("Denzel Boston","WR","CLE"),P("Malik Washington (IR)","WR","MIA")]},
 "rambam": {
   "starters": [P("C.J. Stroud","QB","HOU"),P("Travis Etienne Jr.","RB","NO"),P("Jonathan Taylor","RB","IND"),P("Rome Odunze","WR","CHI"),P("Matthew Golden","WR","GB"),P("Tyler Warren","TE","IND"),P("Emeka Egbuka","WR","TB"),P("Browns D/ST","D/ST","CLE"),P("Tyler Bass","K","BUF")],
   "bench": [P("Jayden Daniels","QB","WSH"),P("Kaelon Black","RB","SF"),P("Ryan Flournoy","WR","DAL"),P("Seth McGowan","RB","IND"),P("Omar Cooper Jr.","WR","NYJ"),P("Austin Ekeler","RB","WSH"),P("Hunter Henry","TE","NE"),P("TreVeyon Henderson (IR)","RB","NE")]},
 "bazan": {
   "starters": [P("Cam Ward","QB","TEN"),P("James Cook III","RB","BUF"),P("Kyle Monangai","RB","CHI"),P("Malik Nabers","WR","NYG"),P("Carnell Tate","WR","TEN"),P("Cade Otton","TE","TB"),P("Konata Mumpfield","WR","LAR"),P("Ravens D/ST","D/ST","BAL"),P("Justin Tucker","K","KC")],
   "bench": [P("D'Andre Swift","RB","CHI"),P("Jalen Coker","WR","CAR"),P("Ray Davis","RB","BUF"),P("Adonai Mitchell","WR","NYJ"),P("Chiefs D/ST","D/ST","KC"),P("Ameer Abdullah","RB","JAX"),P("Bengals D/ST","D/ST","CIN"),P("Lamar Jackson (IR)","QB","BAL")]},
 "bizzy": {
   "starters": [P("Shedeur Sanders","QB","CLE"),P("Kenneth Walker III","RB","KC"),P("Emmett Johnson","RB","KC"),P("Nico Collins","WR","HOU"),P("Keenan Allen","WR","SF"),P("AJ Barner","TE","SEA"),P("Chase Brown","RB","CIN"),P("Raiders D/ST","D/ST","LV"),P("Jason Sanders","K","NYJ")],
   "bench": [P("Colston Loveland","TE","CHI"),P("Deebo Samuel Sr.","WR","SF"),P("CeeDee Lamb","WR","DAL"),P("Samaje Perine","RB","CIN"),P("Packers D/ST","D/ST","GB"),P("Baker Mayfield","QB","TB"),P("Malachi Fields","WR","NYG"),P("Drake Maye (IR)","QB","NE")]},
 "team-noor": {
   "starters": [P("Josh Allen","QB","BUF"),P("Breece Hall","RB","NYJ"),P("Kyren Williams","RB","LAR"),P("Ja'Marr Chase","WR","CIN"),P("Christian Watson","WR","GB"),P("George Kittle","TE","SF"),P("Aaron Jones Sr.","RB","MIN"),P("49ers D/ST","D/ST","SF"),P("Evan McPherson","K","CIN")],
   "bench": [P("Jaylen Waddle","WR","DEN"),P("J.K. Dobbins","RB","JAX"),P("Jared Goff","QB","DET"),P("Tre Tucker","WR","LV"),P("Xavier Hutchinson","WR","HOU"),P("Darren Waller","TE","CAR"),P("Tyrone Tracy Jr. (IR)","RB","NYG")]},
 "i-eat-ass": {
   "starters": [P("Fernando Mendoza","QB","LV"),P("Christian McCaffrey","RB","SF"),P("Woody Marks","RB","HOU"),P("Chris Olave","WR","NO"),P("Jameson Williams","WR","DET"),P("T.J. Hockenson","TE","MIN"),P("Mike Evans","WR","SF"),P("Panthers D/ST","D/ST","CAR"),P("Andre Szmyt","K","CLE")],
   "bench": [P("Jeremiyah Love","RB","ARI"),P("Devaughn Vele","WR","NO"),P("Kirk Cousins","QB","MIN"),P("Jakobi Meyers","WR","JAX"),P("Chris Rodriguez Jr.","RB","JAX"),P("Mike Gesicki","TE","CIN"),P("Jaylen Wright","RB","MIA"),P("A.J. Brown (IR)","WR","NE")]},
 "deddybaba": {
   "starters": [P("Brock Purdy","QB","SF"),P("RJ Harvey","RB","DEN"),P("Bucky Irving","RB","TB"),P("Rashee Rice","WR","KC"),P("Josh Downs","WR","KC"),P("Dalton Schultz","TE","HOU"),P("Pat Bryant","WR","DEN"),P("Broncos D/ST","D/ST","DEN"),P("Ka'imi Fairbairn","K","HOU")],
   "bench": [P("Bhayshul Tuten","RB","JAX"),P("Tucker Kraft","TE","GB"),P("Ollie Gordon II","RB","MIA"),P("Jaguars D/ST","D/ST","JAX"),P("Caleb Douglas","WR","MIA"),P("Anthony Richardson Sr.","QB","IND"),P("Sam Roush","TE","CHI"),P("Kenny Gainwell (IR)","RB","TB")]},
 "gang-green": {
   "starters": [P("Bryce Young","QB","CAR"),P("Ashton Jeanty","RB","LV"),P("Chuba Hubbard","RB","CAR"),P("Garrett Wilson","WR","NYJ"),P("Tetairoa McMillan","WR","CAR"),P("Harold Fannin Jr.","TE","CLE"),P("Luther Burden III","WR","CHI"),P("Jets D/ST","D/ST","NYJ"),P("Cam Little","K","JAX")],
   "bench": [P("Stefon Diggs","WR","WSH"),P("Mike Washington Jr.","RB","LV"),P("Trevor Lawrence","QB","JAX"),P("Jordyn Tyson","WR","NO"),P("Justice Hill","RB","BAL"),P("Jonathon Brooks","RB","CAR"),P("Keaton Mitchell","RB","LAC")]},
 "ivaafay": {
   "starters": [P("Caleb Williams","QB","CHI"),P("Bijan Robinson","RB","ATL"),P("Jordan Mason","RB","MIN"),P("DK Metcalf","WR","PIT"),P("Khalil Shakir","WR","BUF"),P("Chig Okonkwo","TE","WSH"),P("Jordan Addison","WR","MIN"),P("Bears D/ST","D/ST","CHI"),P("Jake Bates","K","DET")],
   "bench": [P("George Pickens","WR","DAL"),P("Javonte Williams","RB","DAL"),P("Kyle Pitts Sr.","TE","ATL"),P("Alvin Kamara","RB","NO"),P("Courtland Sutton","WR","DEN"),P("Eagles D/ST","D/ST","PHI"),P("Darius Cooper","WR","PHI"),P("Davante Adams (IR)","WR","LAR")]},
 "mustafas-magnificent-team": {
   "starters": [P("Patrick Mahomes","QB","KC"),P("Saquon Barkley","RB","PHI"),P("Zach Charbonnet","RB","SEA"),P("DeVonta Smith","WR","PHI"),P("DJ Moore","WR","BUF"),P("Travis Kelce","TE","KC"),P("Omarion Hampton","RB","LAC"),P("Vikings D/ST","D/ST","MIN"),P("Cairo Santos","K","CHI")],
   "bench": [P("Ladd McConkey","WR","LAC"),P("Isaiah Likely","TE","NYG"),P("Makai Lemon","WR","PHI"),P("Kimani Vidal","RB","LAC"),P("Will Shipley","RB","PHI"),P("Marvin Harrison Jr.","WR","HOU"),P("Emanuel Wilson","RB","SEA"),P("Tank Bigsby (IR)","RB","PHI")]},
 "team-mbk": {
   "starters": [P("Bo Nix","QB","DEN"),P("Josh Jacobs","RB","GB"),P("Sione Vaki","RB","DET"),P("Drake London","WR","ATL"),P("Tee Higgins","WR","CIN"),P("Sam LaPorta","TE","DET"),P("Audric Estime","RB","NO"),P("Seahawks D/ST","D/ST","SEA"),P("Will Reichard","K","MIN")],
   "bench": [P("Jahmyr Gibbs","RB","DET"),P("Dak Prescott","QB","DAL"),P("Rico Dowdle","RB","PIT"),P("Matthew Stafford","QB","LAR"),P("KC Concepcion","WR","CLE"),P("Isiah Pacheco","RB","DET"),P("Bills D/ST","D/ST","BUF"),P("Quinshon Judkins (IR)","RB","CLE")]},
 "chief-sheikh": {
   "starters": [P("Joe Milton III","QB","PHI"),P("Jaylen Warren","RB","PIT"),P("Blake Corum","RB","LAR"),P("Amon-Ra St. Brown","WR","DET"),P("Justin Jefferson","WR","MIN"),P("Brenton Strange","TE","JAX"),P("Dylan Sampson","RB","CLE"),P("Buccaneers D/ST","D/ST","TB"),P("Spencer Shrader","K","IND")],
   "bench": [P("Trey McBride","TE","ARI"),P("Cam Skattebo","RB","NYG"),P("Brandon Aubrey","K","DAL"),P("Braelon Allen","RB","NYJ"),P("Jordan Love","QB","GB"),P("Brandon Aiyuk","WR","FA"),P("Harrison Wallace III","WR","ARI"),P("Parker Washington (IR)","WR","JAX")]},
}
for tid, r in ROSTERS.items():
    slots = [{"slot": s, **p} for s, p in zip(S, r["starters"])]
    ROSTERS[tid] = {"starters": slots, "bench": r["bench"]}

# cumulative records + PF from all results through week 5
rec = {t: {"wins": 0, "losses": 0} for t in PRE_RANK}
pf = {t: 0.0 for t in PRE_RANK}
for wk in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14):
    results = json.load(open(f"{ROOT}/data/results/week-{wk}.json"))
    for m in results["matchups"]:
        hw = m["homeScore"] > m["awayScore"]
        rec[m["homeTeamId"]]["wins" if hw else "losses"] += 1
        rec[m["awayTeamId"]]["losses" if hw else "wins"] += 1
        pf[m["homeTeamId"]] = round(pf[m["homeTeamId"]] + m["homeScore"], 2)
        pf[m["awayTeamId"]] = round(pf[m["awayTeamId"]] + m["awayScore"], 2)

scores = {tid: s for _, tid, s, _, _ in BOARD}
# The field is set: playoff odds are 100 or 0, and title odds come from the bracket projection.
projection = json.load(open(f"{ROOT}/scripts/playoff-projection.json"))
assert set(projection["teams"]) == PLAYOFF
playoff = {t: 100.0 if t in PLAYOFF else 0.0 for t in scores}
assert round(sum(playoff.values()), 1) == 800.0
odds = {t: projection["teams"][t]["advance"]["title"] if t in PLAYOFF else 0.0 for t in scores}
drift = round(100.0 - sum(odds.values()), 1)
fav = max(odds, key=odds.get)
odds[fav] = round(odds[fav] + drift, 1)
bracket = {
    "asOf": projection["asOf"],
    "rounds": projection["rounds"],
    "champion": projection["champion"],
    "advance": {t: {**projection["teams"][t]["advance"], "title": odds[t]} for t in sorted(PLAYOFF, key=lambda t: projection["teams"][t]["seed"])},
}

def american(p):
    if p <= 0:
        return "OUT"
    return f"+{round((1 - p/100) / (p/100) * 100 / 5) * 5}"

nxt = NEXT

out = {"week": 14, "publishedAt": "2026-12-15", "deck": editorial["deck"], "bracket": bracket, "teams": []}
for rank, tid, score, tier, ceiling in BOARD:
    e = editorial["teams"][tid]
    up, down = STOCK[tid]
    out["teams"].append({
        "teamId": tid, "powerRank": rank, "previousPowerRank": PRE_RANK[tid],
        "powerScore": score, "titleOdds": odds[tid], "titleOddsAmerican": american(odds[tid]),
        "playoffOdds": playoff[tid], "draftGrade": grades[tid], "tier": tier,
        "archetype": ARCHETYPE[tid], "ceilingRank": ceiling,
        "record": rec[tid], "pointsFor": pf[tid],
        "stockUp": up, "stockDown": down, "biggestDevelopment": DEVELOPMENT[tid],
        "nextMatchup": nxt[tid],
        "movementReasons": [{"delta": d, "reason": r} for d, r in MOVEMENT[tid]],
        "headline": e["headline"], "verdict": e["verdict"], "analysis": e["analysis"],
        "roster": ROSTERS[tid],
    })

json.dump(out, open(f"{ROOT}/data/weeks/week-14.json", "w"), indent=2)
print("odds sum:", round(sum(t["titleOdds"] for t in out["teams"]), 1))
for t in out["teams"]:
    mv = PRE_RANK[t["teamId"]] - t["powerRank"]
    delta_sum = round(sum(m["delta"] for m in t["movementReasons"]), 1)
    print(f'#{t["powerRank"]:>2} {t["teamId"]:<28} {"↑" + str(mv) if mv > 0 else "↓" + str(-mv) if mv < 0 else "—":>3}  {t["powerScore"]:>5}  {t["titleOdds"]:>4}%  {t["record"]["wins"]}-{t["record"]["losses"]}  PF {t["pointsFor"]:>6}  Δreasons {delta_sum}')
