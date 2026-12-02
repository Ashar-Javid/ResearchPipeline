# Abstract writing guide (DRL_UAV TWC paper)

Built 2026-11-27 from IEEE Author Center, MIT EECS CommKit and Koopman (CMU) guidance, and an analysis of 16 abstracts:
Wu-Zeng-Zhang (multi-UAV trajectory, TWC), Zeng-Zhang (energy-efficient UAV), Zeng-Xu-Zhang (rotary-wing energy),
Zhang-Zeng-Zhang (UAV RAN), Cui-Liu-Nallanathan (MARL UAV resources), Challita-Saad-Bettstetter (cellular UAV DRL, TWC),
Bayerlein et al. (multi-UAV DRL path planning), Zeng et al. (SNARM), Liu-Liu-Chen-Hanzo (multi-UAV trajectory and power),
Nasir-Guo (MADRL power allocation), MADDPG, MAPPO, CPO, TRPO, RL-CBF (safe RL) and OpenAI Five (Dota 2).

## What the strong abstracts do
| Observation | Count / value |
|---|---|
| Length | 102-264 words, median 197; wireless/UAV papers average about 229. IEEE asks for 150-250. |
| Order | setting -> challenge/gap -> "we propose" -> 1-3 mechanism sentences -> theory -> results -> (implication) |
| First sentence | broad context 7/16, specific setting 3/16, contribution-first 5/16 |
| Named individual baselines | 0/16. Generic classes ("benchmark schemes", "existing methods", "state-of-the-art algorithms") 6/16 |
| Quantified results | 1/16 ("about 17%"); Koopman and MIT recommend one concrete headline number |
| Gap sentence | 7/16 state a limit of prior work or a root cause ("However, ... is a new challenge"; "absence of safety guarantees") |
| Ending | results 8/16, implication 4/16; none ends on a limitation |
| Voice | "we" in 14/16; passive-heavy abstracts read as specifications |

## Rules for our abstract
1. 200-250 words, one paragraph, no math symbols, no citations, acronyms only if standard (UAV) or used again.
2. Open on the specific setting and its need (UAVs serving mobile groups must keep moving), not on a generic
   "UAVs are promising" line and not on a "because" clause.
3. Second sentence: the tension. Moving with users brings UAVs together (interference, collision risk), and the
   decisions live on different time scales. The reader should see why a central or flat solution struggles.
4. "In this paper, we propose ..." once. Put "local information" and "consensus" in the same sentence.
5. Mechanisms as consequences, not a parts list: each sentence answers a challenge raised earlier
   (time scales -> hierarchy; connectivity -> windowed connectivity with a bound; safety -> execution layer).
6. Name the five pillars in plain words: trajectory, power, service, windowed connectivity, consensus; safety once.
7. Results: one headline number, then comparisons against classes (model-based rule, centralized optimization,
   learning-based methods) as relative gains; no per-baseline list.
8. Close with one implication sentence, no limitation.
9. Vary sentence openings; active voice; no "Specifically / Moreover / Furthermore" chains.
10. Every number matches Table II of the paper; recompute when the seeds change.
