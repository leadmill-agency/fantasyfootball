#!/usr/bin/env python3
"""Build data/weeks/week-12.json — the twelfth in-season power snapshot.

Board: Version B formula (results = 20% win% + 40% all-play% + 40% scoring vs
league average; blend 70/30 with structure). Rameel agreed to the recommended
plan on 2026-12-01: MBK 2nd (formula 2nd), Chief 3rd, DEDDYBABA 4th (formula
6th), GG 5th, Bizzy 6th (formula 4th), RamBam 7th (formula 10th), Noor 8th,
RN 9th (formula 11th), IVaafay 10th, IEA 11th, Bazan 12th.
Editorial: first week of the "keep it fresh" brief (playoff race, schedule
swap, close games, consistency; rotated column formats).
Rosters: Week 12 lineups as played, from the ESPN box scores (final, 2026-12-01).
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
grades = {t["teamId"]: t["grade"] for t in json.load(open(f"{ROOT}/data/draft-grades.json"))["teams"]}
teams_meta = {t["teamId"]: t for t in json.load(open(f"{ROOT}/data/teams.json"))["teams"]}
editorial = json.load(open(f"{ROOT}/scripts/editorial-week-12.json"))
schedule = json.load(open(f"{ROOT}/data/schedule.json"))

PRE_RANK = {"hnfnr-aint-busy": 1, "chief-sheikh": 2, "bizzy": 3, "team-mbk": 4, "deddybaba": 5,
            "gang-green": 6, "team-noor": 7, "mustafas-magnificent-team": 8, "rambam": 9,
            "i-eat-ass": 10, "ivaafay": 11, "bazan": 12}

# rank, teamId, powerScore, tier, ceilingRank
BOARD = [
    (1, "hnfnr-aint-busy", 90.4, "Favorite", 1),
    (2, "team-mbk", 87.2, "Favorite", 2),
    (3, "chief-sheikh", 86.4, "Contender", 3),
    (4, "deddybaba", 83.6, "Contender", 8),
    (5, "gang-green", 82.4, "Contender", 4),
    (6, "bizzy", 81.6, "Playoff-caliber", 6),
    (7, "rambam", 75.0, "Playoff-caliber", 5),
    (8, "team-noor", 73.6, "Playoff-caliber", 7),
    (9, "mustafas-magnificent-team", 70.6, "Fringe contender", 10),
    (10, "ivaafay", 69.8, "Fringe contender", 9),
    (11, "i-eat-ass", 68.0, "Fringe contender", 11),
    (12, "bazan", 63.2, "Fragile", 12),
]

ARCHETYPE = {"team-noor": "The Complete Team", "bizzy": "The RB Machine", "team-mbk": "The Floor Monster",
             "bazan": "The Nuclear Core", "rambam": "The Venture Portfolio",
             "mustafas-magnificent-team": "The Deep Bench", "hnfnr-aint-busy": "The Stars Up Top",
             "i-eat-ass": "The Volatility Bet", "chief-sheikh": "The WR Superteam",
             "gang-green": "The Moonshot", "ivaafay": "The Bijan Build", "deddybaba": "The No-RB Experiment"}

MOVEMENT = {
  "hnfnr-aint-busy": [(1.4, "123.94, beat Noor by 46; 9-3"), (-0.4, "Bowers inactive again; Stevenson's 40.0 left on the bench")],
  "team-mbk": [(2.2, "135.84, the weekly high; three straight wins, clinched"), (0.8, "Top-three score in six of twelve weeks, most in the league")],
  "chief-sheikh": [(-1.2, "105.42, lost by 28; five-game winning streak over"), (-0.4, "Outscored by 27.22 on the season; Buccaneers D/ST −4.0")],
  "deddybaba": [(1.6, "101.82, beat Bizzy; 8-4 and clinched"), (0.4, "Bucky 28.7; Richardson 16.92 covering Purdy's ankle")],
  "gang-green": [(2.6, "133.72, third straight win; clinched at 7-5"), (0.8, "Hubbard 42.0, the third-best game of the season")],
  "bizzy": [(-2.2, "93.5, lost to DEDDYBABA; 6-6"), (-1.6, "Loveland's MCL sprain; Maye still out")],
  "rambam": [(3.2, "124.74, a season high one week after the season low"), (1.6, "6-6 and one win from clinching; Taylor 31.4")],
  "team-noor": [(-3.0, "77.84, the week's low; three straight losses, 4-8"), (-1.2, "Allen 3.54, Chase 2.0; no top-six score since Week 6")],
  "mustafas-magnificent-team": [(-0.8, "113.36, lost to RamBam; 5-7 and holding the last seat; Barkley's stinger")],
  "ivaafay": [(2.8, "130.4, a season high and a second straight win")],
  "i-eat-ass": [(-1.2, "Third straight loss, by 3.28; 4-8"), (0.4, "132.56, a season high against the weekly high")],
  "bazan": [(-0.6, "Fourth straight loss; Ward 24.42 and Coker 25.2 on the bench")],
}

STOCK = {
  "hnfnr-aint-busy": ("Rhamondre Stevenson", "Brock Bowers"),
  "team-mbk": ("Jahmyr Gibbs", "Tee Higgins"),
  "chief-sheikh": ("Blake Corum", "Buccaneers D/ST"),
  "deddybaba": ("Bucky Irving", "Brock Purdy"),
  "gang-green": ("Chuba Hubbard", "Luther Burden III"),
  "bizzy": ("Deshaun Watson", "Colston Loveland"),
  "rambam": ("Jonathan Taylor", "Ryan Flournoy"),
  "team-noor": ("Kyren Williams", "Josh Allen"),
  "mustafas-magnificent-team": ("DeVonta Smith", "Saquon Barkley"),
  "ivaafay": ("Javonte Williams", "Bears D/ST"),
  "i-eat-ass": ("Chris Rodriguez Jr.", "Mike Evans"),
  "bazan": ("Cam Ward", "Geno Smith"),
}

DEVELOPMENT = {
  "hnfnr-aint-busy": "Won by 46 with Stevenson's 40.0 on the bench; that lineup takes the weekly high by 19.",
  "team-mbk": "Gibbs' 45.7 on Thanksgiving is the season's best game; weekly high, first $100, clinched.",
  "chief-sheikh": "5-0 in games decided by ten or fewer, 8-4 overall, and outscored by 27.22 on the season.",
  "deddybaba": "Clinched at 8-4. Four other managers would have more wins with his schedule.",
  "gang-green": "Hubbard 42.0; clinched; missed the weekly high by 2.12. Softest schedule in the league.",
  "bizzy": "Weekly finishes swing from first to eleventh; one more win clinches. Loveland hurt his knee.",
  "rambam": "Season low (43.86) and season high (124.74) in back-to-back weeks; one win clinches.",
  "team-noor": "Week's low, 77.84. Needs two wins and help; 8-4 with his brother's schedule.",
  "mustafas-magnificent-team": "Holding the eighth seat at 5-7 on a 3-0 record in close games; wins out and he's in.",
  "ivaafay": "Season-high 130.4. Would be 8-4 with Mustafa's or Yaseen's schedule; plays both next.",
  "i-eat-ass": "Lost with a season-high 132.56. Nobody in the league wins more than five with his schedule.",
  "bazan": "Bottom-three finish in seven of twelve weeks; left 85.78 on the bench, enough for the weekly high.",
}

S = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "D/ST", "K"]
def P(name, pos, nfl): return {"player": name, "position": pos, "nflTeam": nfl}
ROSTERS = {
 "mustafas-magnificent-team": {
   "starters": [P("Patrick Mahomes","QB","KC"),P("Omarion Hampton","RB","LAC"),P("Saquon Barkley","RB","PHI"),P("DeVonta Smith","WR","PHI"),P("DJ Moore","WR","BUF"),P("Travis Kelce","TE","KC"),P("Zach Charbonnet","RB","SEA"),P("Vikings D/ST","D/ST","MIN"),P("Drew Stevens","K","WSH")],
   "bench": [P("Ladd McConkey","WR","LAC"),P("Isaiah Likely","TE","NYG"),P("Germie Bernard","WR","PIT"),P("Makai Lemon","WR","PHI"),P("Bills D/ST","D/ST","BUF"),P("Kimani Vidal","RB","LAC"),P("Cairo Santos","K","CHI"),P("Tank Bigsby (IR)","RB","PHI")]},
 "rambam": {
   "starters": [P("C.J. Stroud","QB","HOU"),P("Travis Etienne Jr.","RB","NO"),P("Jonathan Taylor","RB","IND"),P("Rome Odunze","WR","CHI"),P("Matthew Golden","WR","GB"),P("Tyler Warren","TE","IND"),P("Ryan Flournoy","WR","DAL"),P("Patriots D/ST","D/ST","NE"),P("Tyler Bass","K","BUF")],
   "bench": [P("Emeka Egbuka","WR","TB"),P("Jayden Daniels","QB","WSH"),P("Kaelon Black","RB","SF"),P("Seth McGowan","RB","IND"),P("Omar Cooper Jr.","WR","NYJ"),P("Jack Bech","WR","LV"),P("Austin Ekeler","RB","WSH"),P("TreVeyon Henderson (IR)","RB","NE")]},
 "deddybaba": {
   "starters": [P("Anthony Richardson Sr.","QB","IND"),P("Ollie Gordon II","RB","MIA"),P("Bucky Irving","RB","TB"),P("Rashee Rice","WR","KC"),P("Antonio Williams","WR","WSH"),P("Tucker Kraft","TE","GB"),P("Caleb Douglas","WR","MIA"),P("Broncos D/ST","D/ST","DEN"),P("Ka'imi Fairbairn","K","HOU")],
   "bench": [P("Bhayshul Tuten","RB","JAX"),P("Kenny Gainwell","RB","TB"),P("Josh Downs","WR","KC"),P("Brock Purdy","QB","SF"),P("Jaguars D/ST","D/ST","JAX"),P("Pat Bryant","WR","DEN"),P("Dalton Schultz","TE","HOU"),P("RJ Harvey (IR)","RB","DEN")]},
 "bizzy": {
   "starters": [P("Deshaun Watson","QB","CLE"),P("Emmett Johnson","RB","KC"),P("Chase Brown","RB","CIN"),P("Nico Collins","WR","HOU"),P("CeeDee Lamb","WR","DAL"),P("Colston Loveland","TE","CHI"),P("Deebo Samuel Sr.","WR","SF"),P("Chargers D/ST","D/ST","LAC"),P("Jason Sanders","K","NYJ")],
   "bench": [P("Kenneth Walker III","RB","KC"),P("Tyler Shough","QB","NO"),P("Keenan Allen","WR","SF"),P("Lions D/ST","D/ST","DET"),P("Samaje Perine","RB","CIN"),P("Packers D/ST","D/ST","GB"),P("Kaleb Johnson","RB","GB"),P("Drake Maye (IR)","QB","NE")]},
 "hnfnr-aint-busy": {
   "starters": [P("Joe Burrow","QB","CIN"),P("Derrick Henry","RB","BAL"),P("Tony Pollard","RB","TEN"),P("Jaxon Smith-Njigba","WR","SEA"),P("Zay Flowers","WR","BAL"),P("Brock Bowers","TE","LV"),P("Jonah Coleman","RB","DEN"),P("Steelers D/ST","D/ST","PIT"),P("Cameron Dicker","K","LAC")],
   "bench": [P("Rhamondre Stevenson","RB","NE"),P("Brian Thomas Jr.","WR","JAX"),P("Tyler Allgeier","RB","ARI"),P("Dalton Kincaid","TE","BUF"),P("Denzel Boston","WR","CLE"),P("Jason Myers","K","SEA"),P("Malik Washington","WR","MIA"),P("Jacory Croskey-Merritt (IR)","RB","WSH")]},
 "team-noor": {
   "starters": [P("Josh Allen","QB","BUF"),P("Breece Hall","RB","NYJ"),P("Kyren Williams","RB","LAR"),P("Ja'Marr Chase","WR","CIN"),P("Christian Watson","WR","GB"),P("George Kittle","TE","SF"),P("Aaron Jones Sr.","RB","MIN"),P("Bengals D/ST","D/ST","CIN"),P("Evan McPherson","K","CIN")],
   "bench": [P("Jaylen Waddle","WR","DEN"),P("Mark Andrews","TE","BAL"),P("Jared Goff","QB","DET"),P("Tre Tucker","WR","LV"),P("49ers D/ST","D/ST","SF"),P("Tutu Atwell","WR","LAR"),P("Xavier Hutchinson","WR","HOU"),P("J.K. Dobbins (IR)","RB","DEN")]},
 "ivaafay": {
   "starters": [P("Caleb Williams","QB","CHI"),P("Bijan Robinson","RB","ATL"),P("Javonte Williams","RB","DAL"),P("George Pickens","WR","DAL"),P("DK Metcalf","WR","PIT"),P("Chig Okonkwo","TE","WSH"),P("Jadarian Price","RB","SEA"),P("Browns D/ST","D/ST","CLE"),P("Jake Bates","K","DET")],
   "bench": [P("Kyle Pitts Sr.","TE","ATL"),P("Jordan Mason","RB","MIN"),P("Jordan Addison","WR","MIN"),P("Alvin Kamara","RB","NO"),P("Khalil Shakir","WR","BUF"),P("Bears D/ST","D/ST","CHI"),P("Courtland Sutton","WR","DEN"),P("Davante Adams (IR)","WR","LAR")]},
 "bazan": {
   "starters": [P("Geno Smith","QB","NYJ"),P("James Cook III","RB","BUF"),P("D'Andre Swift","RB","CHI"),P("Malik Nabers","WR","NYG"),P("Carnell Tate","WR","TEN"),P("Pat Freiermuth","TE","PIT"),P("Adonai Mitchell","WR","NYJ"),P("Chiefs D/ST","D/ST","KC"),P("Will Reichard","K","MIN")],
   "bench": [P("Kyle Monangai","RB","CHI"),P("Jalen Coker","WR","CAR"),P("Ray Davis","RB","BUF"),P("Konata Mumpfield","WR","LAR"),P("Bo Nix","QB","DEN"),P("Cam Ward","QB","TEN"),P("Elic Ayomanor","WR","TEN"),P("Lamar Jackson (IR)","QB","BAL")]},
 "team-mbk": {
   "starters": [P("Dak Prescott","QB","DAL"),P("Jahmyr Gibbs","RB","DET"),P("Quinshon Judkins","RB","CLE"),P("Drake London","WR","ATL"),P("Tee Higgins","WR","CIN"),P("Sam LaPorta","TE","DET"),P("KC Concepcion","WR","CLE"),P("Rams D/ST","D/ST","LAR"),P("Chris Boswell","K","PIT")],
   "bench": [P("Josh Jacobs","RB","GB"),P("Rico Dowdle","RB","PIT"),P("Seahawks D/ST","D/ST","SEA"),P("Matthew Stafford","QB","LAR"),P("Tank Dell","WR","HOU"),P("Sione Vaki","RB","DET"),P("Dallas Goedert","TE","PHI"),P("Michael Pittman Jr. (IR)","WR","PIT")]},
 "i-eat-ass": {
   "starters": [P("Fernando Mendoza","QB","LV"),P("Christian McCaffrey","RB","SF"),P("Chris Rodriguez Jr.","RB","JAX"),P("Chris Olave","WR","NO"),P("Jameson Williams","WR","DET"),P("T.J. Hockenson","TE","MIN"),P("Jakobi Meyers","WR","JAX"),P("Commanders D/ST","D/ST","WSH"),P("Dominic Zvada","K","NYG")],
   "bench": [P("Woody Marks","RB","HOU"),P("Devaughn Vele","WR","NO"),P("Kirk Cousins","QB","MIN"),P("David Montgomery","RB","HOU"),P("Mike Evans","WR","SF"),P("Mike Gesicki","TE","CIN"),P("A.J. Brown (IR)","WR","NE"),P("Jeremiyah Love (IR)","RB","ARI")]},
 "chief-sheikh": {
   "starters": [P("J.J. McCarthy","QB","NYG"),P("Cam Skattebo","RB","NYG"),P("Blake Corum","RB","LAR"),P("Justin Jefferson","WR","MIN"),P("Josh Cameron","WR","JAX"),P("Trey McBride","TE","ARI"),P("Amon-Ra St. Brown","WR","DET"),P("Buccaneers D/ST","D/ST","TB"),P("Brandon Aubrey","K","DAL")],
   "bench": [P("Jaylen Warren","RB","PIT"),P("Texans D/ST","D/ST","HOU"),P("Braelon Allen","RB","NYJ"),P("Jordan Love","QB","GB"),P("Dylan Sampson","RB","CLE"),P("Travis Hunter","WR","JAX"),P("Brandon Aiyuk","WR","FA"),P("Parker Washington (IR)","WR","JAX")]},
 "gang-green": {
   "starters": [P("Trevor Lawrence","QB","JAX"),P("Ashton Jeanty","RB","LV"),P("Chuba Hubbard","RB","CAR"),P("Garrett Wilson","WR","NYJ"),P("Luther Burden III","WR","CHI"),P("Harold Fannin Jr.","TE","CLE"),P("Tetairoa McMillan","WR","CAR"),P("Jets D/ST","D/ST","NYJ"),P("Cam Little","K","JAX")],
   "bench": [P("Stefon Diggs","WR","WSH"),P("Mike Washington Jr.","RB","LV"),P("Jordyn Tyson","WR","NO"),P("Bryce Young","QB","CAR"),P("Justice Hill","RB","BAL"),P("Brenton Strange","TE","JAX"),P("Tyjae Spears (IR)","RB","TEN"),P("Jonathon Brooks (IR)","RB","CAR")]},
}
for tid, r in ROSTERS.items():
    slots = [{"slot": s, **p} for s, p in zip(S, r["starters"])]
    ROSTERS[tid] = {"starters": slots, "bench": r["bench"]}

# cumulative records + PF from all results through week 5
rec = {t: {"wins": 0, "losses": 0} for t in PRE_RANK}
pf = {t: 0.0 for t in PRE_RANK}
for wk in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
    results = json.load(open(f"{ROOT}/data/results/week-{wk}.json"))
    for m in results["matchups"]:
        hw = m["homeScore"] > m["awayScore"]
        rec[m["homeTeamId"]]["wins" if hw else "losses"] += 1
        rec[m["awayTeamId"]]["losses" if hw else "wins"] += 1
        pf[m["homeTeamId"]] = round(pf[m["homeTeamId"]] + m["homeScore"], 2)
        pf[m["awayTeamId"]] = round(pf[m["awayTeamId"]] + m["awayScore"], 2)

TEMP = 24.0
scores = {tid: s for _, tid, s, _, _ in BOARD}
exps = {t: math.exp(s / TEMP) for t, s in scores.items()}
total = sum(exps.values())
odds = {t: round(100 * e / total, 1) for t, e in exps.items()}
drift = round(100.0 - sum(odds.values()), 1)
fav = max(odds, key=odds.get)
odds[fav] = round(odds[fav] + drift, 1)
lo, hi = min(scores.values()), max(scores.values())
playoff = {t: 66.7 + (-1.2 + (s - lo) / (hi - lo) * 2.4) * 10 for t, s in scores.items()}
scale = 800 / sum(playoff.values())
playoff = {t: round(v * scale, 1) for t, v in playoff.items()}

def american(p):
    return f"+{round((1 - p/100) / (p/100) * 100 / 5) * 5}"

nxt = {}
for m in schedule["weeks"]["13"]:
    nxt[m["away"]] = f'at {teams_meta[m["home"]]["teamName"]}'
    nxt[m["home"]] = f'vs {teams_meta[m["away"]]["teamName"]}'

out = {"week": 12, "publishedAt": "2026-12-01", "deck": editorial["deck"], "teams": []}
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

json.dump(out, open(f"{ROOT}/data/weeks/week-12.json", "w"), indent=2)
print("odds sum:", round(sum(t["titleOdds"] for t in out["teams"]), 1))
for t in out["teams"]:
    mv = PRE_RANK[t["teamId"]] - t["powerRank"]
    delta_sum = round(sum(m["delta"] for m in t["movementReasons"]), 1)
    print(f'#{t["powerRank"]:>2} {t["teamId"]:<28} {"↑" + str(mv) if mv > 0 else "↓" + str(-mv) if mv < 0 else "—":>3}  {t["powerScore"]:>5}  {t["titleOdds"]:>4}%  {t["record"]["wins"]}-{t["record"]["losses"]}  PF {t["pointsFor"]:>6}  Δreasons {delta_sum}')
