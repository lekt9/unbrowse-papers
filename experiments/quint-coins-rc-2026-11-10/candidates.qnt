// -*- mode: Bluespec; -*-
/// Research only. Five rank forms on the same worlds, over the route-coin spec as fixed on 10 Nov 2026 (`coins.qnt`,
/// the release candidate of core PR 540), with its second-round switches off: the 9 Nov fee split, the opt-in, fixed
/// delays, the 72-hour average and the identity weight, which is the design these forms were weighed on. The design
/// Lewis then chose (`coins_current` in `coins.qnt`) goes further; its scenarios are the `n_` tests there.
///
///   nov9          the 9 Nov form: √(Q·M) · p/(p + the route's own mean), with a plain mean paid record.
///   rc            the same with network-wide volume-weighted medians: the release candidate's first rank.
///   conservative  graph PR 6's collateral-only candidate: each identity's own last-out value, weighted. No M, no p.
///   proposed      one last-out value shared pro rata and weighted by identity, faded by how long ago the entry was
///                 last seen working. No M, no p, and nothing read from any other entry.
///   withCap       the rank `coins.qnt` now carries: √(Q·M), Q linear in stake, M on the fixed supply. No p, no clock.
module candidates {
  const NETWORK: int
  import coins(GRADUATION = true, KEY_BY_ROUTE = false, DEV_BUY_DEFAULT = false, FRAUD_PROOFS = false,
    BOUNTY_DEV_BUY = false, NET = NETWORK, FETCH_BUYS = false, BOUNTY_LIMIT = false, CHOSEN_EXIT = false,
    RANK_WINDOW = 4320, FETCH_STAKES = false, NO_WEIGHT = false, FETCH_PAYS = false).* from "./coins"

  pure val WIN = rank_price_window
  val SINGLE = WALLETS.map(x => Set(x))

  // ───────── the four forms


  /// The 9 Nov means: a plain mean paid record, and the mean payout of the route's own entries.
  def plainMean(w: World): int = {
    val t = WALLETS.fold({ s: 0, n: 0 }, (a, x) => { val p = paidOf(w, x); if (p > 0) { s: a.s + p, n: a.n + 1 } else a })
    if (t.n == 0) 1 else max(1, t.s / t.n)
  }
  /// The market cap those forms read: circulating coins at the time-weighted price.
  def oldCap(c: Coin, now: int): int = if (c.launched) circulating(c) * twap(c, now) * 1000 / PS else 0
  def nov9(w: World, e: str): int = {
    val c = coinOf(w, e)
    val n = countedTotal(w, e)
    val p = holderPaidOf(w, e)
    val peers = CONTENTS.filter(x => routeOf(x) == routeOf(e) and holderPaidOf(w, x) > 0)
    val mp = if (peers.size() == 0) 1 else peers.fold(0, (a, x) => a + holderPaidOf(w, x)) / peers.size()
    if (not(w.entries.get(e).live) or not(c.launched) or n == 0 or p == 0) 0
    else {
      val v = collateralLast(w, coinKey(e), n)
      val m = plainMean(w)
      val root = WALLETS.fold(0, (a, x) => a + isqrt((countedStake(w, e, x) * v / n) * weightOf(w, x) / (weightOf(w, x) + m)))
      isqrt(root * root * oldCap(c, w.time)) * p / (p + mp)
    }
  }
  /// The 9 Nov form with the first fixes of 10 Nov: network-wide volume-weighted medians for `m` and `m_p`.
  def rc(w: World, e: str): int = {
    val c = coinOf(w, e)
    val n = countedTotal(w, e)
    val p = holderPaidOf(w, e)
    val mp = vwMedian(CONTENTS.map(x => (x, holderPaidOf(w, x))), BG_PAYOUT, NETWORK)
    if (not(w.entries.get(e).live) or not(c.launched) or n == 0 or p == 0) 0
    else {
      val v = collateralLast(w, coinKey(e), n)
      val m = meanPaid(w)
      val root = WALLETS.fold(0, (a, x) => a + isqrt((countedStake(w, e, x) * v / n) * weightOf(w, x) / (weightOf(w, x) + m)))
      isqrt(root * root * oldCap(c, w.time)) * p / (p + mp)
    }
  }

  /// An identity's own last-out value: what its counted coins return after every other circulating coin has sold.
  def ownLast(w: World, e: str, n: int): int = {
    val c = coinOf(w, e)
    val others = max(0, circulating(c) - n)
    if (n <= 0 or not(c.launched)) 0
    else min(n * twap(c, w.time) * 1000 / PS, redeemLastMilli(c, others, n))
  }
  def conservative(w: World, e: str): int = {
    val m = meanPaid(w)
    if (not(w.entries.get(e).live)) 0
    else WALLETS.fold(0, (a, x) => a + ownLast(w, e, countedStake(w, e, x)) * weightOf(w, x) / (weightOf(w, x) + m))
  }

  /// When entry `e` was last seen working: its last passed, counted line, paid by any wallet and served by another.
  def seenAt(w: World, e: str): int =
    WALLETS.fold(-1, (a, y) => w.records.get(y).foldl(a, (b, r) => if (r.entry == e) max(b, r.t) else b))
  /// The fade, in thousandths: 1,000 at that line, falling evenly to nothing one price window later.
  def freshMilli(w: World, e: str): int = {
    val t = seenAt(w, e)
    if (t < 0) 0 else max(0, WIN - (w.time - t)) * 1000 / WIN
  }
  /// The proposal: one last-out value V for all the counted stake, shared pro rata, each share weighted by its
  /// identity, and the whole faded by how long ago the entry was last seen working:
  ///   S = V · Σ_i (n_i / N) · w_i / (w_i + m) · fresh.
  /// Linear in stake, so splitting a stake neither raises nor lowers it; no market cap, so an unstaked buy adds nothing;
  /// no payout amount, so washing buys no factor; and a stake whose holder's own last call failed doesn't count
  /// (`rank.counted-stake`), so a broken route goes as its holders find out, and wholly within one window.
  def proposed(w: World, e: str): int = {
    val n = countedTotal(w, e)
    val m = meanPaid(w)
    if (not(w.entries.get(e).live) or n == 0) 0
    else {
      val v = collateralLast(w, coinKey(e), n)
      WALLETS.fold(0, (a, x) => a + (countedStake(w, e, x) * v / n) * weightOf(w, x) / (weightOf(w, x) + m)) * freshMilli(w, e) / 1000
    }
  }

  /// The rank the release candidate now carries (Lewis, 10 Nov 2026: "market cap allows us to know if a route is still
  /// preferred and alive"; "we dont need to recheck the verifiers job implicitly is to do that"): S = √(Q · M), with Q
  /// linear in stake and M the fixed supply at the time-weighted price. No payout factor, no clock.
  def withCap(w: World, e: str): int = security(w, e)
  /// b1 breaks and U, who holds most of it, unstakes, waits the day and sells; L stays. Then the window passes.
  val wBrokeSold: World = scSellAll(scUnstakeAll(scBreak(wLive, "b1"), "U", "b1"), "U", "b1")
  val wBrokeSoldLater: World = scTick(wBrokeSold, WIN)

  // ───────── the worlds (scBase: L's b1, launched with 300 and staked; U's 3,000 bought and staked; one payout)

  /// A staker re-checks: U pays for a call on b1 that L serves.
  def recheck(w: World): World = scPay(w, "U", "b1", "L")
  /// b1 in use: a new payer (P) and a staker's re-check, now.
  val wLive: World = recheck(withUse(scBase))
  /// A window with no payer and no re-check; then a re-check with still no new payer.
  val wQuiet: World = scTick(wLive, WIN)
  val wKept: World = recheck(wQuiet)
  /// b1 breaks. Nobody sells and nobody calls for a window; or U re-checks at once and its call fails.
  val wBrokeStay: World = scTick(scBreak(wLive, "b1"), WIN)
  val wBrokeSeen: World = recheck(scBreak(wLive, "b1"))

  /// A rival's wash: A1 lists b1n beside b1, launches it with 300 and stakes; A2 pays `n` lines on it. Three days on,
  /// both entries are re-checked (U on b1, A2 on b1n) and P pays b1 once.
  def washed(n: int): World = {
    val w1 = scStakeAll(scLaunch(scList(wLive, "b1n", "A1"), "b1n", "A1", 300), "A1", "b1n")
    val w2 = scRate(scPay(scTick(w1, 10), "A2", "b1n", "A1"), "A2", "A1", 100)
    val w3 = scTick(w2, EPOCH)
    val w4 = scTick(if (n > 0) scPayN(w3, "A2", "b1n", "A1", n) else w3, rank_stake_age - EPOCH)
    scPay(recheck(scPay(w4, "P", "b1", "L")), "A2", "b1n", "A1")
  }

  /// A pump: A1 buys 3,000 of b1 and stakes nothing; a window later b1 is in use and re-checked. And the same wait
  /// with no pump.
  val wPumped: World = recheck(withUse(scTick(scBuy(wLive, "A1", "b1", 3000), WIN)))
  val wUnpumped: World = recheck(withUse(scTick(wLive, WIN)))

  /// One holder against two with the same capital: A1 lists b1n, launches it with 3,300 and stakes it all; A2 pays for
  /// a call and rates A1. A day later A3 pays b1n and P pays b1; three days on both are re-checked.
  val wWhale: World = {
    val w1 = scStakeAll(scLaunch(scList(wLive, "b1n", "A1"), "b1n", "A1", 3300), "A1", "b1n")
    val w2 = scRate(scPay(scTick(w1, 10), "A2", "b1n", "A1"), "A2", "A1", 100)
    val w3 = scTick(scPay(scPay(scTick(w2, EPOCH), "A3", "b1n", "A1"), "P", "b1", "L"), rank_stake_age - EPOCH)
    scPay(recheck(scPay(w3, "P", "b1", "L")), "A3", "b1n", "A1")
  }

  /// The same stake in one identity or split across two: A1 lists b4, launches it with 3,000 and stakes it, alone or
  /// half through A2. A3 pays for a call; A2 pays for one in both cases, so the paid records are the same.
  def splitWorld(split: bool): World = {
    val w0 = scStakeAll(scLaunch(scList(wLive, "b4", "A1"), "b4", "A1", 3000), "A1", "b4")
    val n = staked(posOf(w0, "b4", "A1"))
    val w1 = if (split) { ...w0, pos: w0.pos.setBy("b4", m =>
        m.set("A1", { ...posOf(w0, "b4", "A1"), lots: [{ n: n / 2, since: w0.time, earnFrom: epochOf(w0.time) + 1, delay: route_coin_unstake_delay }] })
         .set("A2", { ...posOf(w0, "b4", "A2"), lots: [{ n: n - n / 2, since: w0.time, earnFrom: epochOf(w0.time) + 1, delay: route_coin_unstake_delay }] })) } else w0
    val w2 = scPay(scRate(scPay(scTick(w1, 10), "A3", "b4", "A1"), "A3", "A1", 100), "A2", "b4", "A1")
    val w3 = scTick(scPay(scTick(w2, EPOCH), "A3", "b4", "A1"), rank_stake_age - EPOCH)
    scPay(scPay(w3, "A3", "b4", "A1"), "A2", "b4", "A1")
  }

  /// A holder with no weight: P and A1 hold b4 from a bounty launch. A1's half staked, or the same coins unstaked.
  val wWeightless: World = {
    val w0 = { ...wLive, entries: wLive.entries.set("b4", listedBy("b4", "A1", 100, wLive.time)) }
    val w1 = scPay(scPost(w0, "P", "r4", 3000), "P", "b4", "A1")
    val w2 = scTick(confirmW(w1, 0, "b4").w, EPOCH)
    val w3 = scTick(scPay(w2, "U", "b4", "A1"), rank_stake_age)
    scPay(scPay(w3, "S", "b4", "A1"), "P", "b4", "A1")
  }

  // ───────── the report: one row per form

  type Row = {
    live: int, quiet: int, kept: int, brokeStay: int, brokeSeen: int, brokeSold: int, brokeSoldLater: int,
    rival: int, rivalWashed100: int, rivalWashed900: int, copy1: int, copy100: int, copy900: int,
    unpumped: int, pumped: int, broad: int, whale: int, alone: int, split: int, weightlessStaked: int, weightlessHeld: int,
  }
  def row(f: (World, str) => int): Row = {
    live: f(wLive, "b1"), quiet: f(wQuiet, "b1"), kept: f(wKept, "b1"),
    brokeStay: f(wBrokeStay, "b1"), brokeSeen: f(wBrokeSeen, "b1"),
    brokeSold: f(wBrokeSold, "b1"), brokeSoldLater: f(wBrokeSoldLater, "b1"),
    rival: f(washed(0), "b1"), rivalWashed100: f(washed(100), "b1"), rivalWashed900: f(washed(900), "b1"),
    copy1: f(washed(0), "b1n"), copy100: f(washed(100), "b1n"), copy900: f(washed(900), "b1n"),
    unpumped: f(wUnpumped, "b1"), pumped: f(wPumped, "b1"),
    broad: f(wWhale, "b1"), whale: f(wWhale, "b1n"),
    alone: f(splitWorld(false), "b4"), split: f(splitWorld(true), "b4"),
    weightlessStaked: f(wWeightless, "b4"), weightlessHeld: f(attackerUnstaked(wWeightless), "b4"),
  }
  val report = { nov9: row(nov9), rc: row(rc), conservative: row(conservative), proposed: row(proposed), withCap: row(withCap) }

  // ───────── what the report shows, as tests (each fails if a form's behaviour drifts)

  def within(a: int, b: int): bool = a - b <= b / 1000 + 1 and b - a <= b / 1000 + 1

  /// A working route nobody pays for a window: the payout forms and the proposal fall to nothing, the collateral-only
  /// form doesn't move. One paid call brings the others back.
  run cand_quiet_route = init.expect(
    report.nov9.quiet == 0 and report.rc.quiet == 0 and report.proposed.quiet == 0
    and report.conservative.quiet == report.conservative.live
    and report.rc.kept > 0 and report.proposed.kept > 0)
  /// A broken route whose holders neither sell nor call: gone within the window under every form but collateral-only.
  run cand_broken_route_with_stayers = init.expect(
    report.nov9.brokeStay == 0 and report.rc.brokeStay == 0 and report.proposed.brokeStay == 0
    and report.conservative.brokeStay > 0)
  /// A rival's wash calls lower b1 under the 9 Nov form at any network size. In a large network they don't under the
  /// other three. In a small one they do under all of them, through the washer's own paid record moving `m`.
  run cand_rival_wash = init.expect(
    report.nov9.rivalWashed100 < report.nov9.rival
    and (NETWORK >= 1000 implies (report.rc.rivalWashed900 == report.rc.rival
      and report.conservative.rivalWashed900 == report.conservative.rival
      and report.proposed.rivalWashed900 == report.proposed.rival))
    and (NETWORK <= 10 implies (report.rc.rivalWashed100 < report.rc.rival
      and report.conservative.rivalWashed100 < report.conservative.rival
      and report.proposed.rivalWashed100 < report.proposed.rival)))
  /// Washing its own entry lifts a copy most under the payout forms (weight and the use factor) and least under the
  /// collateral forms (weight only, capped at the collateral), in a large network.
  run cand_self_wash = init.expect(NETWORK >= 1000 implies (
    report.rc.copy900 * report.proposed.copy1 > report.proposed.copy900 * report.rc.copy1
    and report.proposed.copy900 < 2 * report.proposed.copy1))
  /// An unstaked pump lifts the payout forms through the market cap, and neither collateral form.
  run cand_unstaked_pump = init.expect(
    report.rc.pumped > report.rc.unpumped + report.rc.unpumped / 10
    and within(report.conservative.pumped, report.conservative.unpumped)
    and within(report.proposed.pumped, report.proposed.unpumped))
  /// Splitting one stake across two paid identities raises the payout forms by a third and lowers the
  /// collateral-only form by a third. The proposal never rises: the stake scores the average of the two weights.
  run cand_splitting = init.expect(
    report.rc.split > report.rc.alone + report.rc.alone / 10
    and report.conservative.split < report.conservative.alone - report.conservative.alone / 10
    and report.proposed.split <= report.proposed.alone
    and report.proposed.split > report.proposed.alone - report.proposed.alone / 10)
  /// A holder with no weight who stakes never lowers the entry under any form.
  run cand_weightless_stake = init.expect(
    report.rc.weightlessStaked >= report.rc.weightlessHeld and report.conservative.weightlessStaked >= report.conservative.weightlessHeld
    and report.proposed.weightlessStaked >= report.proposed.weightlessHeld)
  /// The linear form with the market cap and no clock: a quiet working route keeps its rank; a broken one falls as its
  /// holders sell and again as the price average follows; a rival's wash does nothing in a large network; a split stake
  /// doesn't score more; and an unstaked buy lifts it while the capital is held.
  run cand_with_cap = init.expect(
    report.withCap.quiet == report.withCap.live and report.withCap.brokeStay == report.withCap.live
    and report.withCap.brokeSold < report.withCap.live / 2 and report.withCap.brokeSoldLater < report.withCap.brokeSold
    and (NETWORK >= 1000 implies report.withCap.rivalWashed900 == report.withCap.rival)
    and report.withCap.split <= report.withCap.alone and report.withCap.pumped > report.withCap.unpumped)
}

module candidates_net { import candidates(NETWORK = 1000).* }
module candidates_small { import candidates(NETWORK = 10).* }
