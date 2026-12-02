# Research paper writing guide (all projects)

Built 2026-11-27 from IEEE Author Center, MIT EECS CommKit and Koopman (CMU) guidance and a section-by-section reading
of 15 strong papers: UAV optimization (Wu-Zeng-Zhang TWC; Zeng-Zhang; Zeng-Xu-Zhang; Zhang-Zeng-Zhang; Challita-Saad-
Bettstetter TWC), learning for wireless (Nasir-Guo JSAC; Cui-Liu-Nallanathan TWC; Bayerlein et al.; Zeng et al. SNARM;
Liu-Liu-Chen-Hanzo) and RL methods (CPO, TRPO, MAPPO, RL-CBF, MADDPG). The abstract rules come from a separate reading
of 16 abstracts (see the project's docs/writing/abstract_guide.md where present). The user's global rules override
anything here: no "limitations" or "negative results" sections, no apologetic or self-limiting wording, scope stated as
design choices and future directions, every number accurate.

## Abstract (150-250 words, one paragraph)
Specific setting and its need -> the tension or gap -> "We propose" + core idea in one sentence -> one to three
sentences on the mechanisms, each answering a challenge named earlier -> guarantees -> one headline number and gains
against classes of methods (model-based, centralized, learning-based), not a per-baseline list and no ranges ->
one implication sentence. No math symbols, citations or undefined acronyms; active voice.

## Introduction
- Open with the concrete application or scenario, then narrow within a few sentences; avoid a generic
  "X is promising" opening when a specific need can lead.
- Build the tension with paired sentences ("On the one hand ... On the other hand ...") or an "Intuitively," setup.
- State the gap in its own sentence as a precise absence ("does not provide ... for ..."; "none of the above ...
  considers ..."), then a motivation sentence ("This motivates ...").
- Contributions: 3-5 items, each opening with a verb ("We formulate / propose / prove / show"), pre-announced by one
  sentence. Prose with "First ... Second ... Finally" or a short itemized list; pick one style per paper.
- Close with a one-sentence-per-section organization paragraph and, if notation is dense, a short "Notation:" paragraph.

## Related work
- Inside the introduction (as a subsection) for wireless journals; group by idea or approach, one paragraph per thread.
- Each thread ends with a contrast that positions the paper ("In contrast to these works, ..."; "However, ... do not
  ..."). Name prior works by what they do, not by author lists.
- Keep adjacent fields to one closing paragraph.

## System model
- Open with the figure: "As shown in Fig. 1, we consider ...". Order: entities and time structure -> mobility and
  safety -> channel/signal -> coordination -> constraints.
- Give every assumption its reason in the same sentence ("For tractability, ...", "which holds when ...").
- Label constraints and explain each family in one sentence; put side conditions in footnotes.

## Problem formulation
- Display the problem as (P1) with numbered constraints the text refers to later.
- Argue difficulty in a short enumerated paragraph ("(P1) is challenging for three reasons. First, ...").
- Bridge explicitly to the solution approach (why decomposition / learning / hierarchy).

## Method
- Motivate each component by the difficulty it removes before its equations; one design choice per paragraph.
- Name approximations and why they are acceptable; state assumptions then show how they are relaxed or met.
- Separate training from execution clearly; give one algorithm box for the full procedure.
- Report complexity concretely: parameters, per-decision latency, signalling, scaling with fleet size.

## Theory
- Lead into each result with one framing sentence (what it connects or guarantees).
- State the result, give the proof location immediately ("The proof is in Appendix A."), then interpret it in one or
  two sentences ("Theorem 1 shows that ..."). Use a bridge sentence when moving from the bound to the practical form.
- Phrase assumptions as scope statements inside definitions; keep each statement self-contained.
- End the section with a compact summary of what is guaranteed.

## Numerical results
- Open with the questions the section answers (numbered or as a roadmap sentence).
- Setup paragraph plus one parameter/hyperparameter table; define every baseline once by its information and role.
- Figure order: training -> main comparison -> mechanism (trajectories) -> ablations -> sensitivity/robustness ->
  computation. Each figure paragraph: claim first, then one or two numbers, then the cause ("This is because ...").
- Captions describe what is plotted and may carry the takeaway; keep numbers consistent across text, tables, captions.
- Include generalization or robustness tests and compute/timing with hardware.

## Conclusion
- One or two paragraphs: what the paper delivers, the headline result, and one or two future directions phrased as
  extensions. No new results, no limitation list.

## Sentence-level style
- Active voice with "we" for the authors' actions; "the authors of [x]" or the method name for prior work.
- Paragraphs of 3-7 sentences; one idea per paragraph; transitions that refer to the previous result or figure rather
  than chains of "Moreover / Furthermore".
- Vary sentence openings and lengths; avoid list-like strings of short clauses; prefer prose for reasoning chains.
- Calibrate claims inside the sentence (exact numbers, scope words) rather than with hedges or apologies.
- Avoid: symbols defined but unused, table/text disagreements, dangling clauses, future work hidden in footnotes.
