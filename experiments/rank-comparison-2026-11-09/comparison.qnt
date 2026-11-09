/// Research only: graph node quint.rank-comparison. No adopted rank is replaced.
module comparison {
  import coins(GRADUATION = false, KEY_BY_ROUTE = false, DEV_BUY_DEFAULT = false,
    FRAUD_PROOFS = false, BOUNTY_DEV_BUY = false).* from "./coins-source"

  /// One route-level liquidation budget. Zero-reputation coins still occupy their supply share.
  def aggregateRank(w: World, e: str): int = {
    val n = countedTotal(w, e)
    val m = meanPaid(w)
    val discounted = WALLETS.fold(0, (a, x) =>
      a + countedStake(w, e, x) * weightOf(w, x) / (weightOf(w, x) + m))
    if (not(w.entries.get(e).live) or n == 0) 0
    else collateralLast(w, coinKey(e), n) * discounted / n
  }

  /// Each wallet gets only its last-out incremental value, after ALL other circulating coins sell.
  /// This is a conservative allocation, not independent claims on the same reserve. Sum <= joint budget.
  def ownLast(w: World, e: str, n: int): int = {
    val c = coinOf(w, e)
    val others = max(0, circulating(c) - n)
    if (n <= 0 or not(c.launched)) 0
    else min(n * twap(c, w.time) * 1000 / PS, redeemLastMilli(c, others, n))
  }
  def conservativeBy(w: World, e: str, groups: Set[Set[str]]): int = {
    val m = meanPaid(w)
    if (not(w.entries.get(e).live)) 0
    else groups.fold(0, (a, g) => {
      val n = g.fold(0, (b, x) => b + countedStake(w, e, x))
      val weight = g.fold(0, (b, x) => if (countedStake(w, e, x) > 0) b + weightOf(w, x) else b)
      a + ownLast(w, e, n) * weight / (weight + m)
    })
  }
  def conservativeRank(w: World, e: str): int = conservativeBy(w, e, WALLETS.map(x => Set(x)))
  def conservativeMerged(w: World, e: str): int = conservativeBy(w, e, HONEST.map(x => Set(x)).union(Set(ATTACKERS)))
  /// A client's known failed call excludes a candidate even if other holders keep its global score positive.
  /// This gate uses paid-call standing only; cached-call failure recording is outside this model.
  def localRank(w: World, e: str, caller: str): int =
    if (stOf(w, e, caller).checked and not(stOf(w, e, caller).latestPassed)) 0 else conservativeRank(w, e)

  val candidate_bounded_by_real_reserves = CONTENTS.forall(e =>
    conservativeRank(world, e) <= coinOf(world, e).curveUnb * 1000)
  val candidate_no_shared_reserve_double_count = CONTENTS.forall(e =>
    conservativeRank(world, e) <= collateralLast(world, coinKey(e), countedTotal(world, e)))
  val candidate_splitting_cannot_raise_rank = CONTENTS.forall(e =>
    conservativeRank(world, e) <= conservativeMerged(world, e))
  val local_failure_excludes_candidate = CONTENTS.forall(e => WALLETS.forall(x =>
    (stOf(world, e, x).checked and not(stOf(world, e, x).latestPassed)) implies localRank(world, e, x) == 0))
  val candidate_invariants = and {
    unb_is_conserved, usdc_is_conserved, coin_supply_is_fixed,
    candidate_bounded_by_real_reserves, candidate_no_shared_reserve_double_count,
    candidate_splitting_cannot_raise_rank, local_failure_excludes_candidate,
  }

  /// Same paid record, stake and curve, with holder payments removed. Cache use is unobserved by the chain.
  val mature_report = {
    val w = withUse(scBase)
    val quiet = { ...w, holderPaid: CONTENTS.mapBy(e => []) }
    { baseline: security(w, "b1"), baselineQuiet: security(quiet, "b1"),
      aggregate: aggregateRank(w, "b1"), aggregateQuiet: aggregateRank(quiet, "b1"),
      conservative: conservativeRank(w, "b1"), conservativeQuiet: conservativeRank(quiet, "b1") }
  }
  run comparison_cached_adoption_does_not_erase_backing = init.expect(
    mature_report.baseline > 0 and mature_report.baselineQuiet == 0
    and mature_report.aggregate > 0 and mature_report.aggregateQuiet == mature_report.aggregate
    and mature_report.conservative > 0 and mature_report.conservativeQuiet == mature_report.conservative)

  /// Removing holder-paid scaling also removes any guarantee of automatic global failure decay.
  val unseen_break_report = {
    val w = withUse(scBase)
    val failed = scBreak(w, "b1")
    { before: conservativeRank(w, "b1"), after: conservativeRank(failed, "b1") }
  }
  run comparison_unobserved_break_keeps_collateral_rank = init.expect(
    unseen_break_report.before > 0 and unseen_break_report.after == unseen_break_report.before)

  /// Report identity splitting on one identical world, not worlds with different paid histories.
  val candidate_report = { baseline: security(withUse(scBase), "b1"),
    aggregate: aggregateRank(withUse(scBase), "b1"), conservative: conservativeRank(withUse(scBase), "b1"),
    reserve: coinOf(scBase, "b1").curveUnb * 1000 }
  run comparison_candidates_have_reachable_positive_rank = init.expect(
    candidate_report.baseline > 0 and candidate_report.aggregate > 0 and candidate_report.conservative > 0)
  /// A zero-weight holder buys, then stakes; compare identical balances, time and check history.
  val dust_report = {
    val w0 = scBuy(scTick(withUse(scBase), 10), "A1", "b1", 300)
    val w1 = { ...w0, standing: w0.standing.setBy("b1", m => m.setBy("A1", st => { ...st, checked: true, latestPassed: true })) }
    val before = scTick(w1, rank_stake_age)
    val after = scTick(scStakeAll(w1, "A1", "b1"), rank_stake_age)
    { aggregateBefore: aggregateRank(before, "b1"), aggregateAfter: aggregateRank(after, "b1"),
      conservativeBefore: conservativeRank(before, "b1"), conservativeAfter: conservativeRank(after, "b1") }
  }
  run comparison_dust_does_not_lower_conservative_rank = init.expect(
    dust_report.conservativeBefore > 0 and dust_report.conservativeBefore == dust_report.conservativeAfter)

  val pump_comparison = {
    val w0 = withUse(scBase)
    val w1 = scTick(scBuy(scTick(w0, 10), "A1", "b1", 9000), rank_price_window)
    { before: conservativeRank(w0, "b1"), after: conservativeRank(w1, "b1"),
      capBefore: marketCap(coinOf(w0, "b1"), w0.time), capAfter: marketCap(coinOf(w1, "b1"), w1.time) }
  }
  run comparison_unstaked_pump_does_not_raise_conservative_rank = init.expect(
    pump_comparison.capAfter > pump_comparison.capBefore and pump_comparison.after <= pump_comparison.before)

  /// The simpler pro-rata allocation still rewards a zero-weight holder for staking.
  run comparison_zero_weight_stake_can_raise_aggregate_rank = init.expect(
    dust_report.aggregateAfter > dust_report.aggregateBefore)

  val identity_comparison = {
    val w0 = scStakeAll(scLaunch(scList(scBase, "b4", "A1"), "b4", "A1", 3000), "A1", "b4")
    val n = staked(posOf(w0, "b4", "A1"))
    val w1 = { ...w0, pos: w0.pos.setBy("b4", m =>
      m.set("A1", { ...posOf(w0, "b4", "A1"), lots: [{ n: n / 2, since: w0.time, earnFrom: epochOf(w0.time) + 1 }] })
       .set("A2", { ...posOf(w0, "b4", "A2"), lots: [{ n: n - n / 2, since: w0.time, earnFrom: epochOf(w0.time) + 1 }] })) }
    val w2 = scRate(scPay(scTick(w1, 10), "A3", "b4", "A1"), "A3", "A1", 100)
    val w3 = scPay(w2, "A2", "b4", "A1")
    val w4 = scTick(scPay(scTick(w3, EPOCH), "A3", "b4", "A1"), rank_stake_age - EPOCH)
    { baselineSplit: security(w4, "b4"), baselineMerged: securityMerged(w4, "b4"),
      conservativeSplit: conservativeRank(w4, "b4"), conservativeMerged: conservativeMerged(w4, "b4") }
  }
  run comparison_splitting_has_no_conservative_bonus = init.expect(
    identity_comparison.baselineSplit > identity_comparison.baselineMerged
    and identity_comparison.conservativeSplit > 0
    and identity_comparison.conservativeSplit <= identity_comparison.conservativeMerged)

}
