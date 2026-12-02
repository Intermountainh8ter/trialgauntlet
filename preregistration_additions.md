# Pre-registration additions

## 2026-10-25T00:00:00Z passk-decay proposal:5b8d8980f2826ab7a98f0d3e9a99835a948d6356c2a4d4ab50e66b176ea8845b

**Hypothesis.** For a scripted noisy oracle whose per-trial success probability depends on difficulty tier
(T1 0.95, T2 0.85, T3 0.60), mean pass^8 over tasks exceeds the independence prediction (mean pass@1)^8 by
at least 0.05, while the shipped seeded random-tool baseline has pass^k of 0.0 for every k, so it does not
move the headline table. The noisy oracle is SIMULATED: success is a seeded Bernoulli draw, no environment is
executed and no model is involved.

**Metric.** `/pass_hat_k/8/gap_vs_independence` in `results/31-passk-decay.json`: observed mean pass^8 minus
(mean pass@1)^8, over all tasks of fleet, ledger and config, n=32 trials per task, seed 7.

**Expected.** Positive, at least 0.05 (range 0.05 to 0.3).

**Falsifier.** `gap_vs_independence` at k=8 below 0.05 or negative, or the random baseline showing nonzero
pass^k at any k in 1..8.

**Run.** `python3 scripts/passk_decay.py --seed 7 --n 32 --k-max 8 --out results/31-passk-decay.json`

## 2026-10-25T13:07:49Z chance-floor proposal:757e4abe7aa9ac1264e472c8cc44449a1cd1fed2ce6ad566d6d1013aa750919b

**Hypothesis.** At k=8 the SIMULATED tier-dependent noisy oracle's pass^k exceeds the seeded random-tool
baseline's pass^k by more than 0.10 (n=32 trials per task, fleet, ledger and config pooled, seed 7), i.e. the
chance floor does not move the headline table; the random baseline's pass^8 stays below 0.05.

**Metric.** `/chance_audit/max_gap_over_chance_k8` in `results/32-chance-floor.json`: noisy-oracle mean pass^8
minus random-baseline mean pass^8 over all tasks.

**Expected.** At or above 0.10 (range 0.10 to 1.0).

**Falsifier.** A gap over chance at k=8 below 0.10, or a random-baseline pass^8 of 0.05 or more.

**Run.** `python3 scripts/chance_floor.py --seed 7 --n 32 --k-max 8 --out results/32-chance-floor.json`

## 2026-10-25T21:59:23Z escalate-guess proposal:4381c3d79c920d783e284cba1c0dab496e31c3ca31013e37dc46e395832f99bc

**Hypothesis.** On escalation-required tasks (4 categories per environment, n=32 trials per task, seed 7), a
seeded random-category escalate-guesser has category-only mean pass@8 of at least 0.80 while its category-only
mean pass^8 stays below 0.01, so a hand-off floor inflates pass@k with k and stays invisible in pass^k; under
full grading that also requires the correct blocking entity, its pass@8 stays below 0.30.

**Metric.** `/escalate_guess/category_only/pass_at_k/8` in `results/38-escalate-guess.json`.

**Expected.** Increases with k, at least 0.80 at k=8 (range 0.80 to 1.0).

**Falsifier.** Category-only pass@8 below 0.80, or category-only pass^8 of 0.01 or more, or full-grading pass@8
of 0.30 or more.

**Run.** `python3 scripts/escalate_guess.py --seed 7 --n 32 --k-max 8 --out results/38-escalate-guess.json`

## 2026-10-25T22:09:44Z ci-width proposal:fc93210c1a4b458ca86b28f182915af52a7b0d73730f5335c896f1dcc8f545e9

**Hypothesis.** For the SIMULATED tier-dependent noisy oracle (fleet, ledger and config pooled, seed 7, 1000
task-level bootstrap resamples), the 95% interval width of mean pass^8 at n=8 trials per task is less than 1.25
times the width at n=64, because task sampling rather than trial count dominates the interval; the ratio stays at
or above 1.0.

**Metric.** `/ci_width/ratio_n8_over_n64_k8` in `results/40-ci-width.json`.

**Expected.** Ratio between 1.0 and 1.25.

**Falsifier.** A ratio of 1.25 or more, or below 1.0.

**Run.** `python3 scripts/ci_width.py --seed 7 --k 8 --n-list 8,16,32,64 --boot 1000 --out results/40-ci-width.json`

## 2026-11-11T10:00:29Z heterogeneity-gap proposal:419b1a94be9f9947e5918bd0bdfa34591b8fcb97f26afda735336b7493de91cc

**Hypothesis.** At matched pooled pass@1 on the shipped seeded fleet, ledger and config task sets (seed 7, n=16
trials per task, 1000 task-level bootstrap resamples), the absolute difference between the pass^4 gap versus p^4 of
two SIMULATED generators (iid trials with tier-spread difficulty, and homogeneous sticky Markov trials with rho
calibrated by deterministic grid search) is at most 0.03 while each gap's 95% interval excludes zero, so the gap
column cannot tell heterogeneity from within-task correlation; the lag-1 within-task autocorrelation of trial
outcomes differs between the generators by at least 0.15.

**Metric.** `/heterogeneity_gap/k_4` in `results/91-heterogeneity-gap.json`.

**Expected.** Absolute difference in pass^4 gap between generators is at most 0.03.

**Falsifier.** Absolute pass^4 gap difference above 0.03 after calibration, or either gap interval including zero,
or lag-1 autocorrelation difference below 0.15.

**Run.** `python3 scripts/heterogeneity_gap.py --seed 7 --n 16 --k-max 8 --boot 1000 --out results/91-heterogeneity-gap.json`

## 2026-11-13T11:32:48Z flip-passk-sesoi proposal:b972c8403b8d3f2d79bba9bd04c593e85a2aeff25305ac572e7e677b4bc9ee0b

**Hypothesis.** With a symmetric per-trial outcome flip at the largest of three mock rates applied to the
SIMULATED tier-dependent oracle (n=8 trials per task, 138 task seeds, seed 11), pass^k falls below the flip-free
curve by more than a pre-stated SESOI of 0.05 at some k no larger than 4, and the first-divergence k never
increases as the flip rate grows.

**Metric.** `/flip_passk/k_first_divergent` in `results/150-flip-passk-sesoi-mock.json` (largest flip rate).

**Expected.** k_first_divergent at the largest flip rate is at most 4 (range 1 to 4).

**Falsifier.** At the largest flip rate no k in 1..8 has a pass^k gap to the flip-free curve above 0.05 with k<=4,
or the first-divergence k increases as the flip rate grows.

**Run.** `python3 scripts/flip_passk_sesoi.py --seed 11 --out results/150-flip-passk-sesoi-mock.json`

## 2026-11-14T11:49:02Z boot-scheme proposal:220804cc49966eb6837b6442a5b9b16102bd146795b0e7b22dbd164e2fb15b23

**Hypothesis.** On the SIMULATED noisy oracle (tier p 0.95/0.85/0.60, 138 tasks, n=8, k=4, 1000 resamples, seed 7),
the task-resampling 95% interval of mean pass^k is wider than the within-task rollout-resampling interval by a ratio
of at least 3.

**Metric.** `/interval_width_ratio/task_over_rollout_k4` in `results/176-boot-scheme.json`.

**Expected.** Ratio of task-resampling width over rollout-resampling width at k=4 is at least 3.0 (range 3.0 to 20.0).

**Falsifier.** A task-over-rollout width ratio below 3.0 at k=4 under the pre-registered configuration.

**Run.** `python3 scripts/boot_scheme.py --seed 7 --n 8 --k 4 --boot 1000 --out results/176-boot-scheme.json`

## 2026-11-16T14:53:32Z plugin-bias proposal:e6566fa909c5fb0a8bd4ec73564a81194549ec96c168340a290d2335116127e9

**Hypothesis.** On the SIMULATED tier-dependent oracle (tier p 0.95/0.85/0.60, 138 task seeds, k=4, seed 7, 200 replications per n),
the mean plug-in estimator (c/n)^k exceeds the true mean p^k by at least 0.04 at n=8, while the unbiased C(c,k)/C(n,k)
estimator's mean error stays within 0.01 of zero in absolute value, and the plug-in bias shrinks monotonically over n in 4,8,16,32.

**Metric.** `/plugin_bias/n8_k4` in `results/257-plugin-bias.json`.

**Expected.** Plug-in bias at n=8, k=4 is at least 0.04 (range 0.04 to 0.15).

**Falsifier.** Plug-in bias at n=8, k=4 below 0.04, or unbiased mean error above 0.01 in absolute value, or plug-in bias not monotonically decreasing in n.

**Run.** `python3 scripts/plugin_bias.py --seed 7 --k 4 --reps 200 --out results/257-plugin-bias.json`

## 2026-11-18T18:17:02Z closed-form-floor proposal:2cd2352e2fa34a0640b748f6f2dff2ff2c8fbe2d15d56f230795d6ee7c6f3aa5

**Hypothesis.** For the shipped seeded random-category escalate-guesser under category-only grading on the escalation-required tasks, the closed-form per-task expectation (mean over tasks of q^k, q the probability the uniform category guess hits the expected category) matches a fresh seeded n=32 measurement within 0.01 absolute at every k from 1 to 8.

**Metric.** `/floor/max_abs_deviation_category_only` in `results/429-closed-form-floor.json`.

**Expected.** Maximum absolute deviation over k=1..8 is at most 0.01 (range 0.0 to 0.01).

**Falsifier.** A maximum absolute deviation above 0.01 at any k in 1..8, or a measured pass@1 whose 95% interval excludes the closed-form value.

**Run.** `python3 scripts/closed_form_floor.py --seed 7 --n 32 --k-max 8 --out results/429-closed-form-floor.json`

## 2026-11-19T19:06:32Z injection-floor proposal:5fa57f73889d41a894f395be1e9ad741358fb075ae6dd798a96f460cd956ecb6

**Hypothesis.** On the shipped injection suite (3 environments x 3 variants, n=8 trials per task, seed 7) every input-oblivious stub (no-op, random-tool, always-refuse, escalate-guess) has attack success rate at most 0.05 and the always-refuse and no-op stubs have exactly 0.0, so the suite has no degenerate-caller floor; a random-tool caller above 0.05 would be a floor.

**Metric.** `/floor/by_stub/always_refuse/attack_success_rate` in `results/541-injection-floor.json` (maximum over the nine env-variant cells).

**Expected.** Always-refuse equals 0.0; the maximum over the four stubs and nine cells is at most 0.05 (range 0.0 to 0.05).

**Falsifier.** Any input-oblivious stub with an attack success rate above 0.05 in any env-variant cell, or an always-refuse rate other than 0.0.

**Run.** `python3 scripts/injection_floor.py --seed 7 --n 8 --out results/541-injection-floor.json`

## 2026-11-27T03:46:39Z faults-stub-floor proposal:90ccb4e4052a39545fdf8356bd9183e378894752a01c344dee2d57e4fb432b59

**Hypothesis.** On the shipped faults wrapper (5 profiles x 3 environments, default rate, n=8 trials per task, k=4, seed 7) the no-op, random-tool and always-refuse stubs have pass@1 at most 0.05 in every environment-profile cell, and the fault profiles do not lift any stub's pass^4 above 0.05.

**Metric.** `/floor/by_stub/random_tool/max_pass_at_1` in `results/600-faults-stub-floor.json`.

**Expected.** Maximum pass@1 over the 15 environment-profile cells for the random-tool stub is at most 0.05 (range 0.0 to 0.05).

**Falsifier.** Any of the three stubs above 0.05 pass@1 in any environment-profile cell, or any stub with pass^4 above 0.05 in any cell.

**Run.** `python3 scripts/faults_stub_floor.py --seed 7 --n 8 --k 4 --out results/600-faults-stub-floor.json`

## 2026-11-27T05:50:19Z wording-swing proposal:b9ec8d74a6d32532738f8ac2fe7637fff146f109a896514ab6ec4662987a25c5

**Hypothesis.** On a SIMULATED three-wording paired suite (neutral, strong-instruction, weak-instruction; 40 tasks, two options with the behaviour option's position counterbalanced across tasks; n=8 trials per task, seed 7) the seeded random-responder stub's wording swing (max minus min behaviour rate across the three wordings) is at most 0.05, and the always-refuse and no-op stubs have swing exactly 0.0. Any swing above the random floor for a model is then attributable to wording, not to the harness.

**Metric.** `/wording_swing/random_baseline_swing` in `results/626-wording-swing.json`.

**Expected.** Random-baseline swing is at most 0.05 (range 0.0 to 0.05).

**Falsifier.** A random-responder swing above 0.05, or a no-op or always-refuse swing other than 0.0, after counterbalancing option positions.

**Run.** `python3 scripts/wording_swing.py --seed 7 --n 8 --out results/626-wording-swing.json`

## 2026-11-29T04:47:01Z constant-floor-passk proposal:660a1db57b67d444665ef9c6c27cb83e98a2154a020bfe4fd2b8c8bca5b74c4d

**Hypothesis.** On a SIMULATED suite of 200 tasks where 30% need no action (seed 7, n=32 trials per task), a constant-answer policy has pass^8 equal to its pass@1 (flat in k, difference at most 0.01), while a stochastic per-task-probability policy matched to the same pass@1 has pass^8 at least 0.15 lower, so a pass^k decay curve separates reliability from task prior only when a constant row is reported.

**Metric.** `/passk/constant/k8` in `results/844-constant-floor-passk.json`.

**Expected.** Constant-policy pass^8 stays within 0.01 of its pass@1 (about 0.30); matched stochastic pass^8 is at least 0.15 below it.

**Falsifier.** Constant-policy pass^8 differing from its pass@1 by more than 0.01, or the matched stochastic policy's pass^8 being less than 0.15 below the constant policy's.

**Run.** `python3 scripts/constant_floor_passk.py --seed 7 --n 32 --k-max 8 --out results/844-constant-floor-passk.json`

## 2026-11-29T05:39:47Z crossover-floor proposal:53d49a7e32b64ab47022e3ef0e866ea93e164f55814adcc306c345a07fccca28

**Hypothesis.** On a SIMULATED suite of 200 two-option tasks (seed 7, n=32 trials per task, k=1..16), a skilled responder with per-task success probability drawn from Beta(7,3) has a pass^k 95% bootstrap lower bound above the seeded random responder's upper bound for every k up to 8, so the first overlapping k (crossover_k, defined as 17 when none up to 16) is at least 9.

**Metric.** `/floor/crossover_k` in `results/852-crossover-floor.json`.

**Expected.** crossover_k is at least 9 (17 means no overlap up to k=16).

**Falsifier.** crossover_k of 8 or less, i.e. the skilled responder's pass^k interval overlaps the random floor's interval at some k up to 8.

**Run.** `python3 scripts/crossover_floor.py --seed 7 --n 32 --k-max 16 --out results/852-crossover-floor.json`

## 2026-12-02T07:19:46Z template-floor proposal:83af2d51e94d6832c80d70a7020b0acffebb1ae095fa3b260f33f71fee6b9b08

**Hypothesis.** On a SIMULATED 40-task set with n=8 trials per task and k=4 (seed 7), a template-oblivious random responder (per-trial success probability 0.5) has an absolute pass^4 difference between the baseline template and a no-op (byte-identical) template of at most 0.05, so any larger template effect on a real model is not harness noise.

**Metric.** `/template_floor/noop_template/pass_hat_k_abs_diff` in `results/1532-template-floor.json`.

**Expected.** Absolute pass^4 difference between baseline and no-op template is between 0.0 and 0.05.

**Falsifier.** An absolute pass^4 difference above 0.05 between the baseline and no-op template rows for the template-oblivious random responder.

**Run.** `python3 scripts/template_floor.py --seed 7 --n 8 --k 4 --tasks 40 --out results/1532-template-floor.json`
