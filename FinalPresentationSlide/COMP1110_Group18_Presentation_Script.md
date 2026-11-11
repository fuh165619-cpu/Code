# COMP1110 Group 18 — Final Presentation Script

**Deck:** `COMP1110_Group18_Final_Presentation.pptx` (15 slides, 16:9)
**Length:** 10:00 hard limit + Q&A · **Speakers:** 5, in the order below

> 使用说明（中文）
> 1. 讲稿按 5 个人分成 5 个 Part，每部分都标了建议起止时间；每页有「[Slide N]」和口播文字。
> 2. 方括号里是动作提示（切页 / 指图 / 播放录屏），不需要念出来。
> 3. 全文英文可直接照读；正常语速约 140 词/分钟，排练时以计时表为准。
> 4. 第 9 页的「6×」、第 11–12 页的数字来自仓库里的实测结果（`output/bench_results.txt` 和 5×5 预设实测）；重跑后数字有变就改这几处。
> 5. 第 13 页是代码演示页，PPT 上留了虚线空白框，录屏直接放进去即可。
> 6. 最后一节附了 Q&A 预案，建议每人认领 2 个问题。

---

## Timing overview

| Part | Speaker | Slides | Target time | Cumulative |
|---|---|---|---|---|
| 1 | Yuxuan Fu | 1–5 | 2:15 | 2:15 |
| 2 | Shangwen Hu | 6–7 | 1:35 | 3:50 |
| 3 | Yining Xie | 8–9 | 1:55 | 5:45 |
| 4 | Mengchen Sun | 10–13 | 2:40 | 8:25 |
| 5 | Liansong Wang | 14–15 | 1:25 | 9:50 |

Leave ~10 seconds of buffer for the final pause and questions.

---

## Part 1 — Yuxuan Fu (Slides 1–5, 2:15)

### [Slide 1] Title — 0:00–0:15

> Good morning everyone. We are Group 18, and our project is **Safe Room Clearing with 120° Vision**. Our question is easy to state: **how few security guards does it take to clear a museum floor safely — and what route and turning plan should they follow?**

*[Advance after “turning plan should they follow”.]*

### [Slide 2] A museum must be cleared — 0:15–0:50

> In 2025 the Louvre suffered its first theft in 27 years. Museums depend on guards walking fixed patrol routes with flashlights. Every blind corner is a risk, and every extra guard costs money.
>
> In our model an intruder can be anywhere, and we assume the **worst case**: if a cell has a clear line to a guard, it can see the guard. A guard sees a **120-degree fan**, and walls block the line of sight. So we want the **smallest number of guards**, plus a concrete route and turning plan.

*[Point at the three numbers on the right: 120°, 6 actions, 1 / 2 / 3+ guards.]*

### [Slide 3] The model — 0:50–1:25

> The model has exactly three ingredients.
>
> **One, the grid.** The floor is floor or wall, guards move to a four-neighbour cell, and there is one entrance.
>
> **Two, the flashlight.** A 120-degree cone with unlimited range, cut by walls. Turning is discrete: 30 or 60 degrees per step.
>
> **Three, the intruder.** It never moves, its position is unknown, and we assume the worst.
>
> That gives our **safety rule**: a guard may never be seen before it sees the intruder. So the rule is checked at **every step**, not only at the end — and a clearing is complete only when every floor cell has been seen.

### [Slide 4] Safe, complete, and why three guards always suffice — 1:25–1:55

> Two definitions. A clearing is **safe** if every uncleared cell that can see a guard is also seen by a guard. It is **complete** if every floor cell has been seen at some point.
>
> The figure shows why this matters. With **one guard**, the red cells can see the guard but are not seen — already unsafe. With **two guards**, the red region shrinks. With **three guards**, three cones cover 360 degrees, so every cell that can see a guard is seen by one of them. **Three guards always suffice.**
>
> So the question is narrow: can one guard, or two, be enough?

*[Point at the three panels, then advance.]*

### [Slide 5] Three neighbours — 1:55–2:15

> Where does this sit? Three neighbours.
>
> **Pursuit-evasion** — Parsons, 1976: how many searchers catch a fast, adversarial intruder? It is NP-hard.
>
> **The φ-searcher** — Gerkey, Thrun and Gordon, 2004: one searcher with a limited-angle, infinite-range view, but in a continuous polygon. Also NP-hard.
>
> **Art gallery** — Klee, 1973: place static cameras to cover a polygon. Coverage, but no movement and no adversary.
>
> The gap we target is the **combination**: a known discrete grid, 120-degree vision, a first-shot safety rule, and joint path plus turning plans for one to three guards. We produce solved maps and timings. **Shangwen** will show how we represent all of this.

*[Hand over. Click to Slide 6.]*

---

## Part 2 — Shangwen Hu (Slides 6–7, 1:35)

### [Slide 6] From floor plan to bitmasks — 2:15–3:05

> Thank you Yuxuan.
>
> Our first design decision is to make **everything a bitmask**. The map is a 2D array: zero for floor, one for wall, and S marks the entrance.
>
> To decide visibility we sample the segment between two cell centres: if it crosses a wall cell, the view is blocked. Each guard has **twelve possible facings**, thirty degrees apart. For every position and facing we precompute a bitmask of the cells it can see — and the cleared area is one more bitmask.
>
> Then safety is a **single bit operation**: the exposed mask — cells that can see the guard but are not seen — must lie completely inside the cleared mask. All of these masks are cached, so the search never recomputes a sight line.
>
> Twenty-five bits on a 5×5 map, four hundred bits on 20×20 — Python integers handle both.

*[Point at the code card, then the small mask picture.]*

### [Slide 7] A small, testable simulator — 3:05–3:50

> The simulator itself is small and pure Python. **Five stages**: load the map, compute visibility and safety, search with BFS or our Fast search, turn the result into moves and turns, then replay and render an animation.
>
> The modules are separated by responsibility, and both algorithms sit behind the **same interface** in `search_registry`, so they are interchangeable. There is no external data: maps are text files and δ is an input.
>
> We **replay every plan** in the simulator and check it step by step, so a bug in the search cannot silently produce an unsafe plan.
>
> You can run it with `python main.py`, `test.py` or `bench.py`. **Yining** will explain the search itself.

*[Hand over. Click to Slide 8.]*

---

## Part 3 — Yining Xie (Slides 8–9, 1:55)

### [Slide 8] The search space — 3:50–4:40

> Thanks Shangwen.
>
> Formally, a state is the two guard positions, their facings, and the cleared set. One guard has **six actions** per step; two guards have **thirty-six** combinations. The goal is simple: cleared equals all floor cells.
>
> BFS expands **level by level**, so the first goal it finds uses the fewest steps — that is our optimality guarantee. We also use the best plan found so far as an **upper bound**, and cut anything deeper.
>
> The problem is the cleared set: on a 5×5 map there are up to **two to the twenty-one** subsets. Safety prunes most of them — but not enough.

### [Slide 9] Fast search — 4:40–5:45

> So we added three optimisations, all of which **preserve optimality**.
>
> **One:** precompute the exposed mask for every position and facing, so a safety check is one bitwise AND instead of a loop over every cell.
>
> **Two:** precompute successors, visible masks and next-state exposure, and pack a whole state into **one integer key** — no geometry at run time.
>
> **Three, the biggest win: dominance.** If two states have the same positions and facings, and one has a **superset** of cleared cells at an equal or earlier depth, the subset state can never do better: any plan from it also works from the superset, and only clears less. So we drop it.
>
> The result: exactly the **same optimal plan length** as BFS, up to **6× faster** on our benchmark — and the gap grows with the state space. **Mengchen** will show the experiments.

*[Hand over. Click to Slide 10.]*

---

## Part 4 — Mengchen Sun (Slides 10–13, 2:40)

### [Slide 10] What we measured — 5:45–6:20

> Thank you Yining.
>
> We tested on **fifteen maps**: the five 5×5 presets, five 10×10 maps and five 20×20 maps. In each size, **two maps** are designed so that only two guards can clear them, and the two rooms maps need at least three.
>
> The preset menu is organised the same way: after choosing a preset you pick **5×5, 10×10 or 20×20**, then the map. For 10×10 and 20×20 the list is the benchmark set plus a **random maze** we generated for the demo.
>
> We ran δ equal to 30 and 60 degrees, measured guards, steps and search time, and replayed every plan. Each case runs in a separate process with a **600-second cap**.

### [Slide 11] Results: 5×5 maps — 6:20–7:05

> On the 5×5 maps: **tiny** and **ring** need one guard — four and ten steps. **plus**, **rooms** and **hall** need two — four, five and three steps.
>
> The δ comparison is interesting: a 60-degree turn gives **ring a nine-step plan instead of ten**, because each turn covers more; the other maps are unchanged.
>
> The timing tells the other half. On tiny and ring, Fast and BFS are the same — the state space is tiny. On **rooms**, Fast is about **thirteen times faster**: 0.35 seconds versus 4.4. The precomputation only pays off when the state space is big.

### [Slide 12] Results: scaling to 10×10 and 20×20 — 7:05–7:55

> Scaling up. On **10×10**, every case finishes within **1.5 seconds** with Fast.
>
> The **20×20** maps are the interesting ones. `t20_cross` and `t20_cross_bend` still need two guards, and solve in 0.03 and 0.29 seconds. `t20_ring` — a one-cell corridor — needs one guard and 36 steps, in 0.17 seconds.
>
> The hardest is **`t20_pillars`**: one guard, 47 steps, **10.7 seconds with Fast versus 40.5 seconds with BFS** — about four times. All twenty cases finished under the cap — **no timeouts**.
>
> And the rooms maps confirm the theory: two guards are not enough.

### [Slide 13] Demo — 7:55–8:25

> Let me show it running. **In the recording:** choose preset, then **5×5, 10×10 or 20×20**, then the map; pick Fast; the solver prints the minimum guards, the steps and the facing, and then replays the plan as an animation.
>
> Two things to notice. The **random mazes** are fully connected — no sealed pockets — so they can always be cleared. And when the two guards share a cell, the animation **draws them slightly apart** so you can see both cones; that is a legitimate two-guard plan, not a rendering bug.
>
> **Liansong** will close with what we learned.

*[Play the recording inside the dashed frame, then click to Slide 14.]*

---

## Part 5 — Liansong Wang (Slides 14–15, 1:25)

### [Slide 14] What decides the number of guards? — 8:25–9:00

> Thank you Mengchen. Three patterns.
>
> **Corridors and cover: one guard.** The ring, the pillar hall, tiny. Walls hide the guard until the next cell is seen, so a single cone can sweep forward.
>
> **Junctions and halls: two guards.** A cross junction has three arms to cover; one cone cannot cover three arms, two can.
>
> **Open rooms: three or more.** Nothing blocks the view, so 360-degree coverage needs three cones.
>
> The other lesson is about runtime: it follows the **open area and the plan length**, not the grid size. 20×20 ring, 36 steps, 0.17 seconds; 20×20 pillars, 47 steps, 10.7 seconds.

### [Slide 15] Limits and what we take away — 9:00–9:50

> Some honest limits. We stay on a **grid with a fixed δ**, the intruder is **worst-case by design**, we only plan for one and two guards — three-plus is reported, not planned — and the worst case is **exponential**, so 20×20 is our practical limit. Our maps are small and hand-made, not real buildings.
>
> What we take away is this: **optimal clearing is a search problem — and bitmasks plus dominance make it practical on a 20×20 grid.** Three ideas did the work: a bitmask safety check, a precomputed integer state, and dominance pruning.
>
> Thank you — we are happy to take questions.

*[Stop. All five stay standing; the first speaker takes the first question.]*

---

## Q&A preparation

Answer briefly (20–30 seconds each), then hand back to the group.

| Likely question | Who answers | Short answer |
|---|---|---|
| Why not A*? | Yining | We tried the natural heuristics — remaining cells, distance to the farthest cell — but they are weak here, and a heap costs more than it saves. The real win was making safety O(1) and adding dominance pruning; we kept BFS ordering, so optimality is unchanged. |
| Why are three guards always enough? | Yuxuan | Three guards at the same cell with 120° cones cover 360°. Any cell with a clear line to a guard lies in one of the three cones, so it is seen — the safety rule holds. |
| How do you know BFS returns the shortest plan? | Yining | BFS expands in non-decreasing depth, so the first goal state it reaches is at minimum depth. The upper-bound pruning only removes branches that cannot beat the best plan already found. |
| Why try twelve initial facings? | Yining | The guard's initial facing is part of the plan and is not given by the map, so we search all twelve (and 78 pairs for two guards) and keep the best. With the current upper bound, later tries are cheap. |
| What happens if two guards are not enough? | Mengchen | We report "3+ needed" — for example the 10×10 and 20×20 rooms maps. We do not run a 3-guard search; reporting 3+ is the limit of what we claim. |
| Can two guards stand in the same cell? | Yining | Yes — the model allows it, and it is why three co-located guards guarantee 360°. A co-located pair acts as a wider-angle searcher, and the animation draws the two guards slightly apart so both cones stay visible. |
| Did you test different δ? | Mengchen | Yes, 30 and 60 degrees on all five presets. A larger δ can shorten the plan — ring goes from 10 to 9 steps — but the other maps are unchanged; we did not see a large timing difference. |
| How do you know the plans are valid? | Shangwen | Every plan is replayed in the simulator: each step is checked for safety with the same `check` function, and the final cleared mask must equal all floor cells. The benchmark also replays every solution. |
| Why is Fast sometimes no faster than BFS? | Yining | On tiny maps the state space is small and the precomputation dominates. The advantage appears when masks and states are many — on rooms it is about 13×, on `t20_pillars` about 3.8×. |
| Are the mazes guaranteed solvable? | Mengchen | Yes — they are generated as connected corridors with no sealed regions, so there is always a path through every floor cell and three guards can finish them. |
| What is the biggest limitation? | Liansong | Exponential worst case and the fixed grid. The 20×20 maps with large open areas are already at the edge; a continuous or much larger space would need a different approach. |
| Could this run on a real building? | Liansong | The model accepts any grid floor plan; we would need a map digitisation step and a safety review. The planning part is ready; the data pipeline is outside this project. |

---

## Delivery notes

- **Standing order:** Yuxuan → Shangwen → Yining → Mengchen → Liansong, left to right as seen by the audience.
- **Hand-over:** the outgoing speaker says the next name, then clicks. Do not click while someone is still talking.
- **Demo slide:** the recording goes inside the dashed frame; start it when Mengchen says "in the recording", and keep the narration to the two points on the slide.
- **Pacing:** the deck is dense; if you are running late, shorten Slide 5 (related work) and Slide 14 to one sentence per card. Never cut Slide 4, Slide 9 or the demo.
- **Pointing:** use the pointer on Slide 4 (the three panels), Slide 12 (the chart bars) and the demo frame.
- **Numbers to memorise:** 120° · 6 / 36 actions · 6× · 10.7 s vs 40.5 s · 47 steps.
- **Rehearsal:** run the full deck twice with a timer — once for content, once for hand-overs and the demo video. Target 9:40 so there is buffer.
