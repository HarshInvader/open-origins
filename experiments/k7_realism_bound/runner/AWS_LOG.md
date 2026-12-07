# K7 on AWS spot: run log

Approved by the coordinator on 2026-12-08: spot instances only, launched through `spot.py`, within the $50/month
cap. If the estimate is over $35, stop and ask first. The gates are the GitHub kit's, unchanged:
1. Code hashes (`code.sha256`).
2. Linux ALE byte reproduction (`alecheck`, 12 of 12).
3. Build digests (`expected_build.sha256`) on every rung.

The jobs run through `run_job.sh` exactly as the workflow runs them.

## Cost estimate (written 2026-12-08, before any launch)
- **Month so far:** `spot.py spent` reports $0.00 booked for December 2026. There are no December rows in the
  ledger.
- **Work:**
  - The ALE build: about 10 minutes.
  - `alecheck`.
  - `bg1`: 700 families.
  - 10 rungs: seed × m ∈ {1, 10, 50, 150, 600}, N = 250, no cap.
  - 2 reports.
- **Size of the work:** the kit README sizes the largest job at about 1 core-hour on 4 vCPU. Assume at most
  4 vCPU-hours per job, so the 11 heavy jobs need at most about 44 vCPU-hours.
- **Machine:** one c7a.8xlarge (32 vCPU), running the jobs in sequence with 32 ALE workers each. Expected wall time
  is about 2-3 hours, including setup. Booked: **6 hours**. Machines self-terminate when the booking ends.
- **Price:** c7a.8xlarge spot in us-east-1 was $0.88-0.89/h in November (ledger rows). spot.py budgets
  against the dearest zone, with a 15% margin.
- **Estimate:** 6 h × about $0.89 × 1.15 ≈ **$6.15**. If the first run is cut short, one re-launch of the
  unfinished jobs is allowed: at most about $12.30 in all. Both figures are well under the $35 stop line.

## Status
- **2026-12-08: blocked before launch.** `spot.py` needs the AWS profile `oc-research` (the scoped IAM user
  `research-compute`). That profile is not configured on this Mac, which was set up on 2026-11-26. The only
  profiles here use the root login, and the thread rules forbid them. Nothing was launched and nothing was spent.
  Reported to the coordinator: it needs the owner to recreate the `oc-research` credentials.
