#!/usr/bin/env python3
"""Build data/weeks/week-13.json — the thirteenth in-season power snapshot.

Board: Version B formula (results = 20% win% + 40% all-play% + 40% scoring vs
league average; blend 70/30 with structure). Rameel approved the recommended
board on 2026-12-09: Chief 2nd (formula 2nd), MBK 3rd, DEDDYBABA 4th (formula
6th), GG 5th (formula 7th), Bizzy 6th (formula 4th), RamBam 7th (formula 8th),
Noor 8th (formula 5th), IVaafay 9th, RN 10th (formula 11th), IEA 11th, Bazan 12th.
Editorial: his picks for the week were the kingmaker (clinch math, Ivan decides
the last seat), the lineup audit, and trade court (final verdicts on all five
trades), with the champions' curse folded into Haroon's column.
Odds: two teams are eliminated and six have clinched, so this week the playoff
odds come from the clinch math (clinched 100, eliminated 0, the four bubble
teams authored to sum to 200) and title odds are the usual T=24 softmax weighted
by each team's playoff probability.
Rosters: Week 13 lineups as played, from the ESPN box scores (final, 2026-12-09).
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
grades = {t["teamId"]: t["grade"] for t in json.load(open(f"{ROOT}/data/draft-grades.json"))["teams"]}
teams_meta = {t["teamId"]: t for t in json.load(open(f"{ROOT}/data/teams.json"))["teams"]}
editorial = json.load(open(f"{ROOT}/scripts/editorial-week-13.json"))
schedule = json.load(open(f"{ROOT}/data/schedule.json"))

PRE_RANK = {"hnfnr-aint-busy": 1, "team-mbk": 2, "chief-sheikh": 3, "deddybaba": 4, "gang-green": 5,
            "bizzy": 6, "rambam": 7, "team-noor": 8, "mustafas-magnificent-team": 9, "ivaafay": 10,
            "i-eat-ass": 11, "bazan": 12}

# rank, teamId, powerScore, tier, ceilingRank
BOARD = [
    (1, "hnfnr-aint-busy", 90.8, "Favorite", 1),
    (2, "chief-sheikh", 88.0, "Favorite", 2),
    (3, "team-mbk", 85.6, "Contender", 3),
    (4, "deddybaba", 84.2, "Contender", 7),
    (5, "gang-green", 80.8, "Contender", 4),
    (6, "bizzy", 79.6, "Playoff-caliber", 6),
    (7, "rambam", 77.4, "Playoff-caliber", 5),
    (8, "team-noor", 75.8, "Playoff-caliber", 8),
    (9, "ivaafay", 70.6, "Fringe contender", 9),
    (10, "mustafas-magnificent-team", 69.4, "Fringe contender", 10),
    (11, "i-eat-ass", 66.0, "Fragile", 11),
    (12, "bazan", 62.4, "Fragile", 12),
]

# Playoff picture after Week 13 (ESPN standings page): six clinched, two eliminated.
CLINCHED = {"hnfnr-aint-busy", "chief-sheikh", "deddybaba", "team-mbk", "gang-green", "rambam"}
ELIMINATED = {"i-eat-ass", "bazan"}
# Bubble: two seats for four teams. Authored from the clinch math; sums to 200.
# (ESPN's own numbers: Bizzy 99, Noor 50, RN 30, IVaafay 22.)
BUBBLE = {"bizzy": 99.0, "team-noor": 55.0, "mustafas-magnificent-team": 25.0, "ivaafay": 21.0}

ARCHETYPE = {"team-noor": "The Complete Team", "bizzy": "The RB Machine", "team-mbk": "The Floor Monster",
             "bazan": "The Nuclear Core", "rambam": "The Venture Portfolio",
             "mustafas-magnificent-team": "The Deep Bench", "hnfnr-aint-busy": "The Stars Up Top",
             "i-eat-ass": "The Volatility Bet", "chief-sheikh": "The WR Superteam",
             "gang-green": "The Moonshot", "ivaafay": "The Bijan Build", "deddybaba": "The No-RB Experiment"}

MOVEMENT = {
  "hnfnr-aint-busy": [(0.8, "90.54 with Henry, Bowers and Flowers on bye; 10-3, one win from the top seed"), (-0.4, "Seventh-best score of the week; Ivan's bench had the win by 0.64")],
  "chief-sheikh": [(1.2, "125.96, the weekly high and a second $100; 9-4"), (0.4, "Jefferson 34.4 on 219 yards; Love back at quarterback with 23.76")],
  "team-mbk": [(-0.8, "102.92, lost to RamBam; 7-6"), (-0.8, "Gibbs' low-ankle sprain, day to day; Higgins inactive again, Goedert dropped")],
  "deddybaba": [(0.4, "Won by 0.40 with the eighth-best score of the week; 9-4"), (0.2, "Purdy back with four touchdowns, 29.32; Bryant 27.5 on the bench")],
  "gang-green": [(-1.6, "70.06, the week's low and a season low, with five bench players on bye")],
  "bizzy": [(-1.4, "93.08, lost to Noor with 122.56 available; 6-7 and not clinched"), (-0.6, "Darnold 6.28 and released; Shedeur Sanders in; Loveland and Maye still out")],
  "rambam": [(1.8, "114.42, second-best score of the week; clinched at 7-6"), (0.6, "7-3 since Week 4; Odunze 27.4, Golden 22.6")],
  "team-noor": [(2.2, "113.38, first top-three score since Week 5; in with one more win")],
  "ivaafay": [(0.8, "Third straight win, at 79.86; alive at 5-8 but needs a win and help")],
  "mustafas-magnificent-team": [(-1.2, "Lost to Chief with 132.10 on the roster; 5-8, needs a win and help")],
  "i-eat-ass": [(-2.0, "Fourth straight loss; eliminated at 4-9. Montgomery out for the year")],
  "bazan": [(-0.8, "Lost by 0.40 with Ward's 26.1 on the bench; eliminated at 4-9")],
}

STOCK = {
  "hnfnr-aint-busy": ("Jonah Coleman", "Jaxon Smith-Njigba"),
  "team-mbk": ("Drake London", "Jahmyr Gibbs"),
  "chief-sheikh": ("Justin Jefferson", "Amon-Ra St. Brown"),
  "deddybaba": ("Brock Purdy", "Ollie Gordon II"),
  "gang-green": ("Tetairoa McMillan", "Chuba Hubbard"),
  "bizzy": ("AJ Barner", "Sam Darnold"),
  "rambam": ("Rome Odunze", "Jayden Daniels"),
  "team-noor": ("Ja'Marr Chase", "Kyren Williams"),
  "mustafas-magnificent-team": ("Zach Charbonnet", "Travis Kelce"),
  "ivaafay": ("Caleb Williams", "George Pickens"),
  "i-eat-ass": ("Kirk Cousins", "Chris Olave"),
  "bazan": ("Carnell Tate", "J.J. McCarthy"),
}

DEVELOPMENT = {
  "hnfnr-aint-busy": "10-3 a year after finishing last. One win, or a Chief loss, locks the top seed.",
  "team-mbk": "Signed Pacheco on Saturday; Gibbs sprained his ankle on Sunday. Best possible lineup fell 0.08 short.",
  "chief-sheikh": "Weekly high on Jefferson's 219 yards, a month after putting him on the trade block.",
  "deddybaba": "9-4 with a 64-79 all-play record; luck +3.18, the highest on record. Allen trade ledger: +186.16.",
  "gang-green": "Season-low 70.06 on a bye-heavy week. Young for Lawrence and Tyson for Diggs wins it by 0.14.",
  "bizzy": "Mayfield and Keenan Allen on the bench were the clinch. In with a win over Bazan; ESPN has him at 99%.",
  "rambam": "Clinched. Started Stroud over Daniels, who left hurt with 0.4. Asim's pick to win the title.",
  "team-noor": "The 2025 champion is in with a win at Ivan's. Defending champions here are a combined 14-27.",
  "mustafas-magnificent-team": "Likely, McConkey and Wilson on the bench made 132.10: the win and the weekly high.",
  "ivaafay": "Second-lowest winning score of the season. Must beat Mustafa and have Ivan beat Haroon.",
  "i-eat-ass": "Eliminated with the eighth-most points and the most points against. His game with Haroon decides the last seat.",
  "bazan": "Eliminated. Four bench players would each have flipped a 0.40 loss. Leads the Tate trade by 54.90.",
}

S = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "D/ST", "K"]
def P(name, pos, nfl): return {"player": name, "position": pos, "nflTeam": nfl}
ROSTERS = {
 "mustafas-magnificent-team": {
   "starters": [P("Patrick Mahomes","QB","KC"),P("Omarion Hampton","RB","LAC"),P("Saquon Barkley","RB","PHI"),P("DeVonta Smith","WR","PHI"),P("DJ Moore","WR","BUF"),P("Travis Kelce","TE","KC"),P("Zach Charbonnet","RB","SEA"),P("Vikings D/ST","D/ST","MIN"),P("Drew Stevens","K","WSH")],
   "bench": [P("Ladd McConkey","WR","LAC"),P("Isaiah Likely","TE","NYG"),P("Makai Lemon","WR","PHI"),P("Kimani Vidal","RB","LAC"),P("Will Shipley","RB","PHI"),P("Marvin Harrison Jr.","WR","HOU"),P("Emanuel Wilson","RB","SEA"),P("Tank Bigsby (IR)","RB","PHI")]},
 "rambam": {
   "starters": [P("C.J. Stroud","QB","HOU"),P("Travis Etienne Jr.","RB","NO"),P("Austin Ekeler","RB","WSH"),P("Rome Odunze","WR","CHI"),P("Matthew Golden","WR","GB"),P("Hunter Henry","TE","NE"),P("Emeka Egbuka","WR","TB"),P("Lions D/ST","D/ST","DET"),P("Tyler Bass","K","BUF")],
   "bench": [P("Tyler Warren","TE","IND"),P("Jayden Daniels","QB","WSH"),P("Kaelon Black","RB","SF"),P("Jonathan Taylor","RB","IND"),P("Ryan Flournoy","WR","DAL"),P("Seth McGowan","RB","IND"),P("Omar Cooper Jr.","WR","NYJ"),P("TreVeyon Henderson (IR)","RB","NE")]},
 "deddybaba": {
   "starters": [P("Brock Purdy","QB","SF"),P("Ollie Gordon II","RB","MIA"),P("Bucky Irving","RB","TB"),P("Rashee Rice","WR","KC"),P("Caleb Douglas","WR","MIA"),P("Tucker Kraft","TE","GB"),P("Sam Roush","TE","CHI"),P("Broncos D/ST","D/ST","DEN"),P("Ka'imi Fairbairn","K","HOU")],
   "bench": [P("Bhayshul Tuten","RB","JAX"),P("Kenny Gainwell","RB","TB"),P("Josh Downs","WR","KC"),P("Antonio Williams","WR","WSH"),P("Jaguars D/ST","D/ST","JAX"),P("Pat Bryant","WR","DEN"),P("Anthony Richardson Sr.","QB","IND"),P("RJ Harvey (IR)","RB","DEN")]},
 "bizzy": {
   "starters": [P("Sam Darnold","QB","SEA"),P("Kenneth Walker III","RB","KC"),P("Emmett Johnson","RB","KC"),P("Nico Collins","WR","HOU"),P("CeeDee Lamb","WR","DAL"),P("AJ Barner","TE","SEA"),P("Chase Brown","RB","CIN"),P("Packers D/ST","D/ST","GB"),P("Joey Slye","K","TEN")],
   "bench": [P("Colston Loveland","TE","CHI"),P("Deebo Samuel Sr.","WR","SF"),P("Keenan Allen","WR","SF"),P("Jason Sanders","K","NYJ"),P("Samaje Perine","RB","CIN"),P("Baker Mayfield","QB","TB"),P("Malachi Fields","WR","NYG"),P("Drake Maye (IR)","QB","NE")]},
 "hnfnr-aint-busy": {
   "starters": [P("Joe Burrow","QB","CIN"),P("Rhamondre Stevenson","RB","NE"),P("Tony Pollard","RB","TEN"),P("Jaxon Smith-Njigba","WR","SEA"),P("Denzel Boston","WR","CLE"),P("Dalton Kincaid","TE","BUF"),P("Jonah Coleman","RB","DEN"),P("Steelers D/ST","D/ST","PIT"),P("Jason Myers","K","SEA")],
   "bench": [P("Derrick Henry","RB","BAL"),P("Brock Bowers","TE","LV"),P("Zay Flowers","WR","BAL"),P("Brian Thomas Jr.","WR","JAX"),P("Jacory Croskey-Merritt","RB","WSH"),P("Tyler Allgeier","RB","ARI"),P("Cameron Dicker","K","LAC"),P("Malik Washington (IR)","WR","MIA")]},
 "team-noor": {
   "starters": [P("Josh Allen","QB","BUF"),P("Kyren Williams","RB","LAR"),P("Aaron Jones Sr.","RB","MIN"),P("Ja'Marr Chase","WR","CIN"),P("Christian Watson","WR","GB"),P("George Kittle","TE","SF"),P("Jaylen Waddle","WR","DEN"),P("49ers D/ST","D/ST","SF"),P("Evan McPherson","K","CIN")],
   "bench": [P("Breece Hall","RB","NYJ"),P("J.K. Dobbins","RB","JAX"),P("Mark Andrews","TE","BAL"),P("Jared Goff","QB","DET"),P("Tre Tucker","WR","LV"),P("Xavier Hutchinson","WR","HOU"),P("Tyrone Tracy Jr. (IR)","RB","NYG")]},
 "ivaafay": {
   "starters": [P("Caleb Williams","QB","CHI"),P("Bijan Robinson","RB","ATL"),P("Javonte Williams","RB","DAL"),P("George Pickens","WR","DAL"),P("DK Metcalf","WR","PIT"),P("Chig Okonkwo","TE","WSH"),P("Jordan Mason","RB","MIN"),P("Eagles D/ST","D/ST","PHI"),P("Jake Bates","K","DET")],
   "bench": [P("Jadarian Price","RB","SEA"),P("Kyle Pitts Sr.","TE","ATL"),P("Jordan Addison","WR","MIN"),P("Alvin Kamara","RB","NO"),P("Khalil Shakir","WR","BUF"),P("Bears D/ST","D/ST","CHI"),P("Courtland Sutton","WR","DEN"),P("Davante Adams (IR)","WR","LAR")]},
 "bazan": {
   "starters": [P("J.J. McCarthy","QB","NYG"),P("James Cook III","RB","BUF"),P("D'Andre Swift","RB","CHI"),P("Jalen Coker","WR","CAR"),P("Carnell Tate","WR","TEN"),P("Greg Dulcich","TE","MIA"),P("Malik Nabers","WR","NYG"),P("Chiefs D/ST","D/ST","KC"),P("Chase McLaughlin","K","TB")],
   "bench": [P("Kyle Monangai","RB","CHI"),P("Ray Davis","RB","BUF"),P("Adonai Mitchell","WR","NYJ"),P("Konata Mumpfield","WR","LAR"),P("Cam Ward","QB","TEN"),P("Ameer Abdullah","RB","JAX"),P("Bengals D/ST","D/ST","CIN"),P("Lamar Jackson (IR)","QB","BAL")]},
 "team-mbk": {
   "starters": [P("Dak Prescott","QB","DAL"),P("Jahmyr Gibbs","RB","DET"),P("Quinshon Judkins","RB","CLE"),P("Drake London","WR","ATL"),P("KC Concepcion","WR","CLE"),P("Sam LaPorta","TE","DET"),P("Josh Jacobs","RB","GB"),P("Rams D/ST","D/ST","LAR"),P("Will Reichard","K","MIN")],
   "bench": [P("Tee Higgins","WR","CIN"),P("Rico Dowdle","RB","PIT"),P("Seahawks D/ST","D/ST","SEA"),P("Matthew Stafford","QB","LAR"),P("Tank Dell","WR","HOU"),P("Sione Vaki","RB","DET"),P("Dallas Goedert","TE","PHI"),P("Isiah Pacheco (IR)","RB","DET")]},
 "i-eat-ass": {
   "starters": [P("Kirk Cousins","QB","MIN"),P("Christian McCaffrey","RB","SF"),P("Chris Rodriguez Jr.","RB","JAX"),P("Chris Olave","WR","NO"),P("Jameson Williams","WR","DET"),P("T.J. Hockenson","TE","MIN"),P("Mike Evans","WR","SF"),P("Commanders D/ST","D/ST","WSH"),P("Dominic Zvada","K","NYG")],
   "bench": [P("Jeremiyah Love","RB","ARI"),P("Woody Marks","RB","HOU"),P("Devaughn Vele","WR","NO"),P("David Montgomery","RB","HOU"),P("Jakobi Meyers","WR","JAX"),P("Mike Gesicki","TE","CIN"),P("Fernando Mendoza","QB","LV"),P("A.J. Brown (IR)","WR","NE")]},
 "chief-sheikh": {
   "starters": [P("Jordan Love","QB","GB"),P("Jaylen Warren","RB","PIT"),P("Blake Corum","RB","LAR"),P("Amon-Ra St. Brown","WR","DET"),P("Justin Jefferson","WR","MIN"),P("Trey McBride","TE","ARI"),P("Dylan Sampson","RB","CLE"),P("Buccaneers D/ST","D/ST","TB"),P("Brandon Aubrey","K","DAL")],
   "bench": [P("Parker Washington","WR","JAX"),P("Braelon Allen","RB","NYJ"),P("Josh Cameron","WR","JAX"),P("Brandon Aiyuk","WR","FA"),P("Joe Milton III","QB","PHI"),P("Devin Singletary","RB","NYG"),P("Spencer Shrader","K","IND"),P("Cam Skattebo (IR)","RB","NYG")]},
 "gang-green": {
   "starters": [P("Trevor Lawrence","QB","JAX"),P("Chuba Hubbard","RB","CAR"),P("Keaton Mitchell","RB","LAC"),P("Luther Burden III","WR","CHI"),P("Stefon Diggs","WR","WSH"),P("Harold Fannin Jr.","TE","CLE"),P("Tetairoa McMillan","WR","CAR"),P("Bills D/ST","D/ST","BUF"),P("Cam Little","K","JAX")],
   "bench": [P("Ashton Jeanty","RB","LV"),P("Garrett Wilson","WR","NYJ"),P("Mike Washington Jr.","RB","LV"),P("Jordyn Tyson","WR","NO"),P("Bryce Young","QB","CAR"),P("Justice Hill","RB","BAL"),P("Jets D/ST","D/ST","NYJ"),P("Jonathon Brooks (IR)","RB","CAR")]},
}
for tid, r in ROSTERS.items():
    slots = [{"slot": s, **p} for s, p in zip(S, r["starters"])]
    ROSTERS[tid] = {"starters": slots, "bench": r["bench"]}

# cumulative records + PF from all results through week 5
rec = {t: {"wins": 0, "losses": 0} for t in PRE_RANK}
pf = {t: 0.0 for t in PRE_RANK}
for wk in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13):
    results = json.load(open(f"{ROOT}/data/results/week-{wk}.json"))
    for m in results["matchups"]:
        hw = m["homeScore"] > m["awayScore"]
        rec[m["homeTeamId"]]["wins" if hw else "losses"] += 1
        rec[m["awayTeamId"]]["losses" if hw else "wins"] += 1
        pf[m["homeTeamId"]] = round(pf[m["homeTeamId"]] + m["homeScore"], 2)
        pf[m["awayTeamId"]] = round(pf[m["awayTeamId"]] + m["awayScore"], 2)

TEMP = 24.0
scores = {tid: s for _, tid, s, _, _ in BOARD}
# Playoff odds from the clinch math; title odds = softmax(T=24) x playoff probability.
playoff = {t: 100.0 if t in CLINCHED else 0.0 if t in ELIMINATED else BUBBLE[t] for t in scores}
assert round(sum(playoff.values()), 1) == 800.0
exps = {t: math.exp(s / TEMP) * playoff[t] / 100 for t, s in scores.items()}
total = sum(exps.values())
odds = {t: round(100 * e / total, 1) for t, e in exps.items()}
drift = round(100.0 - sum(odds.values()), 1)
fav = max(odds, key=odds.get)
odds[fav] = round(odds[fav] + drift, 1)

def american(p):
    if p <= 0:
        return "OUT"
    return f"+{round((1 - p/100) / (p/100) * 100 / 5) * 5}"

nxt = {}
for m in schedule["weeks"]["14"]:
    nxt[m["away"]] = f'at {teams_meta[m["home"]]["teamName"]}'
    nxt[m["home"]] = f'vs {teams_meta[m["away"]]["teamName"]}'

out = {"week": 13, "publishedAt": "2026-12-09", "deck": editorial["deck"], "teams": []}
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

# Corrections Dept., added 2026-12-15 with the Week 14 package.
out["corrections"] = "The Week 13 IVaafay column said Naafay was 3-1 since posting \"Time to go undefeated from here on out\" on November 11. He was 3-0 at the time, with wins in Weeks 11, 12 and 13. The desk shorted him a win during the only stretch in which the prediction was correct. He lost in Week 14, so the number is right now. The desk regrets the error."
json.dump(out, open(f"{ROOT}/data/weeks/week-13.json", "w"), indent=2)
print("odds sum:", round(sum(t["titleOdds"] for t in out["teams"]), 1))
for t in out["teams"]:
    mv = PRE_RANK[t["teamId"]] - t["powerRank"]
    delta_sum = round(sum(m["delta"] for m in t["movementReasons"]), 1)
    print(f'#{t["powerRank"]:>2} {t["teamId"]:<28} {"↑" + str(mv) if mv > 0 else "↓" + str(-mv) if mv < 0 else "—":>3}  {t["powerScore"]:>5}  {t["titleOdds"]:>4}%  {t["record"]["wins"]}-{t["record"]["losses"]}  PF {t["pointsFor"]:>6}  Δreasons {delta_sum}')
