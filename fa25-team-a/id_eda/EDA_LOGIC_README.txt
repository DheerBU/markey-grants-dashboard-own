Cell 1: Robust IDs & typing
Goal: make the dataframe reliable for grouping and math. We (a) normalize column names, (b) construct a resilient award_id, (c) coerce dates and numerics, and (d) ensure an outlay column exists.
Normalize column names
df.columns = [c.strip() for c in df.columns]
Why: USAspending exports occasionally carry trailing spaces or odd formatting. Stripping prevents silent bugs later (e.g., ' action_date' vs 'action_date').


Construct a robust award_id with fallbacks
Prefer assistance_award_unique_key; fall back to award_id_fain, award_id_uri, etc. If none exist, last-resort to a transaction id (only to avoid crashing).
Why: Award-level rollups and cumulative logic require a stable, non-empty key across transactions. Different USAspending pulls sometimes omit one or more identifiers; chaining fallbacks makes the pipeline resilient.


Drop empty award_ids
Why: empty group keys break groupby logic and produce misleading counts. We fail safely by removing those rows (rare).


Parse action dates to datetime
pd.to_datetime(..., errors="coerce")
Why: ensures correct chronological sorting for cumulative sums and “first negative date” logic. errors="coerce" turns bad strings into NaT rather than blowing up.


Coerce federal_action_obligation to numeric
pd.to_numeric(..., errors="coerce").fillna(0.0)
Why: some data arrives as strings; math requires floats. We treat non-parsable values as 0 so they don’t corrupt sums.


Guarantee an outlay column
Use total_outlayed_amount_for_overall_award if present; otherwise create it and fill with 0.0.
Why: We classify cancellations vs rescissions using outlays (were dollars actually paid?). Having a stable column keeps later code simple and predictable.


Common pitfalls this cell prevents
KeyError: 'award_id' during sort_values / groupby
Cumulative sums out of order due to string dates
Arithmetic on object dtype columns
Missing outlay column breaking classification logic
Cell 2: Sort, cumulative trajectory, negatives, and the denominator
Goal: prepare the transaction history per award, detect de-obligation events, summarize per-award snapshots, and compute global metrics using total positive obligations as the denominator.
Stable chronological sort
df = df.sort_values(["award_id", date_col])
Why: Cumulative sums must follow the real event order. Sorting by award then date ensures the trajectory is meaningful.


Cumulative obligation per award
groupby("award_id")["federal_action_obligation"].cumsum()
Why: Tracks the trajectory of an award’s funding over time so we can tell whether the award ultimately goes to zero (full termination) or remains positive (partial rescission/adjustment).


Flag negative transactions
df["is_deobligation_tx"] = df["federal_action_obligation"] < 0
Why: A negative obligation indicates a de-obligation event (money taken back). We’ll use this to count affected awards and compute the first negative date.


First negative date (per award)
Create neg_date = date where is_deobligation_tx and then groupby.min().
Why: Useful for teammate-style explanations (“funding first reduced on YYYY-MM-DD”).


Gross positive obligations (per award)
Sum of positive federal_action_obligation only.
Why: Supports (1) the chosen denominator for the rate and (2) a clear “% outlayed vs positive obligations” metric in explanations.


Per-award snapshot
final_cum_obligation: the final cumulative balance at end of period.
any_negative: whether any de-obligation occurred.
total_negative_amount: sum of negative obligations (clawbacks).
total_obligation_amount: net sum across all transactions (can be <, =, or > 0).
first_negative_date: merged from the previous step.
final outlay: last observed outlay for the award.
gross_positive_obligation: used for percentages/denominator.


Dataset-level metrics (single denominator)
Total obligations (positive-only) = sum of federal_action_obligation.clip(lower=0)
Total de-obligations (negative-only) = −sum of federal_action_obligation.clip(upper=0)
De-obligation rate = negatives / positives
Why this denominator: It answers the policy question “out of the dollars actually awarded, what share was later withdrawn?”, avoids distortions from subtracting negatives in the denominator
Cell 3: Single authoritative classification + teammate-style explanations
Goal: produce one authoritative label per award that is outlay-aware and add a short, human-readable explanation for each award (good for exports or reading in a table).
Key classification logic
We determine labels using two signals:
final_cum_obligation (did the award end at ≤ 0 or stay > 0?)
outlays (were dollars actually disbursed at any point?)


Labels:
RESCISSION: final_cum_obligation <= 0 and outlays > 0
 Funds were paid out, then clawed back to zero.
CANCELLATION: final_cum_obligation <= 0 and outlays == 0
 Award was zeroed before any payment.
PARTIAL_RES_CUM_POS: final_cum_obligation > 0, any_negative == True, outlays > 0
 Money was paid, some clawed back, award remains positive (partial reduction).
ADMIN_OR_PREPAY_ADJ: final_cum_obligation > 0, any_negative == True, outlays == 0
 Negative adjustments, but no actual payout—likely administrative or pre-payment corrections.
NO_DEOBLIGATION: any_negative == False
Why: This maps directly to real fiscal behavior (spend vs no spend) and clearly distinguishes full terminations from partial reductions
Pratik’s explanation string
We include: label, final_cum_obligation, outlays, % outlayed of positive obligations, total_negative_amount, and first_negative_date, plus a short rationale sentence.
Why: This preserves your teammate’s clarity and makes each row self-describing for easy QA.
Printed metrics
We print the dataset summary (with your chosen denominator) and a single classification count table.
Why: One authoritative view; no more dual outputs to compare.
Cell 4: Dollars by class (negative-only sums) and (optional) export
Goal: Show the policy-useful simple dollar impact per class and, if desired, write a flat award-level table.
Dollars by class
Join negative transactions to labels, group by label, sum federal_action_obligation (negative values), and print as positive for readability.
Why: Clients often want to see how much money each category accounts for, not just counts.
