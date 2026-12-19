# Paper 3 / RL-P4R9: results (stage 1)

Protocol: `RL_P4R9_PROTOCOL.md` (frozen in `9e7d6b1`, D102; execution addendum `0bcf794`, D103). Analysis output:
`reports/rl_p4r9/stage1_analysis.json` and `stage1_per_question.json`. Run 2026-12-18 22:56–23:37 ET.

## 1. Outcome

**Stage 1 fails: no arm passes G1–G4.**
- By the author's rule (D103), the human annotation sheet is not requested, stage 2 is not run, and the sealed
  stage-2 outputs stay unopened in S3.
- Under the frozen interpretation (protocol section 6) the result is **inconclusive**, not "does not help": "does not
  help" requires A3 or A4 to pass the manipulation check (G1), and neither did.
- Consequence (protocol section 6, author's instruction): effectiveness-focused RL under the current configuration
  ends; the findings are consolidated into the paper; no GRPO pilot is proposed; no further matcher or reward cycle is
  started.

## 2. Gates (v2 primary target; 160 DEV partial questions; page bootstrap)

| Arm | G1 manipulation | G2 ΔXR2 (≥ +0.05, Holm) | G3 validity (≥ A0 − 0.10) | G4 agreed pairs (≥ A0) | Passes G1–G4 |
|---|---|---|---|---|---|
| A1 lexical | **fail**: lexical +0.086 (CI 0.065–0.111) but strategy mix moved by 0.255 > 0.10 | **fail**: +0.029, Holm p 0.049, Bonferroni CI −0.006 to 0.068 | pass: 0.626 vs 0.589 | pass: 0.150 vs 0.063 | no |
| A3 assigned strategies | **fail**: effective number 1.45 < 3.0; median distinct strategies 2 < 3 (difference with A0 +0.21, CI 0.09–0.34) | **fail**: +0.035, Holm p 0.022, Bonferroni CI 0.002 to 0.072 | **fail**: 0.477 < 0.489 | pass: 0.169 | no |
| A4 less-specific + distractor | **fail**: median 5 of 8 target strategies < 6 (clause removals median 0: pass; difference with A0 +0.39, CI 0.11–0.66: pass) | **pass**: +0.059, Holm p < 0.001, Bonferroni CI 0.020 to 0.103 | pass: 0.570 | pass: 0.263 | no (G1) |

G5 (human) was not reached.

## 3. Validity and effectiveness, reported separately

| | A0 | A1 | A3 | A4 |
|---|---|---|---|---|
| Validity rate | 0.589 | 0.626 | 0.477 | 0.570 |
| Valid and effective | 0.092 | 0.108 | 0.103 | 0.112 |
| Strict "incorrect" level, v2 (abstention not a failure) | 0.205 | 0.213 | 0.253 | 0.260 |
| Abstention share | 0.758 | 0.753 | 0.695 | 0.686 |
| Distinct valid candidates (of 8) | 1.85 | 3.41 | 2.29 | 3.21 |
| XR2 v2, valid-only baseline | 0.029 | 0.057 | 0.064 | 0.088 |
| XR2 v2, uniform baseline | 0.092 | 0.118 | 0.165 | 0.190 |

ΔXR2 against A0 for A4 by target:
- v2 (primary), valid-only baseline: +0.059 (95% CI 0.027–0.093);
- v2, uniform baseline: +0.098 (0.056–0.141), which includes validity;
- registered (secondary): +0.060;
- v4 (exploratory): +0.017 (−0.008 to 0.042).

## 4. Reading the failure: insufficient evidence, not evidence of no effect

- **No arm produced the strategy mix it was designed for**, as measured by RL-P4R8's unchanged classifier. A0 already
  yields a mean of 4.5 and a **median of 6.0** of 8 target-strategy candidates per question; A4 raised the mean (+0.39,
  CI 0.11–0.66) but its median fell to 5.0, below the pre-registered 6. The absolute median threshold was therefore
  already met by the baseline: a calibration weakness of G1 for A4, recorded here and not corrected after the fact. A3's assigned strategies collapsed to about 2 distinct strategies per
  question, and A3 also lost validity.
- **A4 shows a positive held-out effect** on the primary target that clears G2 by itself. It cannot be credited to
  the designed strategy, because the manipulation check failed, and it is much smaller on the v4 target.
  This is recorded as an observation, not a finding; no threshold is changed and stage 2 is not opened for it.
- Neither A3 nor A4 passed G1, so the data cannot support "generation strategy does not help" either. The result is
  inconclusive under the frozen rules.

## 5. Power, as realised

- The per-question SD of the paired ΔXR2 was 0.19–0.22. Section 9 assumed a per-arm SD of 0.133, which implies a
  paired SD of 0.157 at ρ = 0.3 (0.188 at ρ = 0). The realised spread exceeded the planning assumption.
  (Corrected 2026-12-19: the first version compared the paired SD directly with the per-arm 0.133.)
- At the realised SD, stage 2 (72 questions) would have had about 0.62–0.71 power at a true +0.05, not 0.85. This is
  reported only; stage 2 was not run.

## 6. Deviations

1. **Generation restart.** The first start of `rl_p4r9_stage.sh` was killed 41 s in, during the smoke test's model
   load, when its SSM command timed out. It was restarted under `systemd-run` (23:00:43 ET); no candidates came from
   the first start. Both starts are in `phases.log` (S3).
2. **Scoring environment.** Scoring needs `sentence-transformers` and `torch` for the training dense retriever, which
   the repo `.venv` lacks. The first scoring attempt failed before any Bedrock call ($0). Scoring and reads ran from a
   separate venv: the repo `.venv` packages plus `sentence-transformers==6.3.0` and `torch==2.14.0` (the versions in
   `training/requirements-rl-train.txt`), CPU only (`dense_device: cpu`). The repo `.venv` was not changed.
3. **Read token cap** of 9.0M counted the whole phase ledger (scoring included), within P3.1's 12M allowance.
4. **Fewer read calls than planned** (about 4.0k panel calls against 8.7k planned): candidates with identical text
   send identical prompts and are served from the reply cache. All 2,896 items were read.
5. **AWS identity.** The default local credentials were the account root, so the run stopped until the author named
   the `research-admin` profile (an assumed IAM role). Every EC2, S3 and Bedrock call used it.

## 7. Spending

| Item | Cost |
|---|---|
| GPU: one g6e.xlarge, launch 22:56 ET, terminated about 23:11 ET (about 15 min) | ≈ $0.47 |
| Bedrock: scoring 8,643 calls, 2.69M tokens | $0.958 |
| Bedrock: reads, 1.33M tokens | $0.745 |
| **Total** | **≈ $2.17** (caps: GPU $7, Bedrock $9, combined $16) |

- Bedrock phase ledger: `data/ledger/RL-P4R9.jsonl`, $1.7026, 4,018,078 tokens. The $1.80 stage-2 reservation is
  unused; RL-P4e's $18 is untouched.
- Bedrock calls ran 23:15–23:36 ET on Fri Dec 18, inside the P3.1-confirmed window; P3.1 was told before and after.
- The instance and its idle alarm are gone (teardown: 0 instances left). The S3 bucket is kept, with the sealed
  stage-2 outputs.
