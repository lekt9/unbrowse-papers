/// Candidate, not production: graph reputation.scoped-endorsement and quint.scoped-endorsement.
/// All cryptographic authorship and direct HTTP observations are abstract inputs, not proved here.
module endorsements {
  import safety.* from "../quint-pick-2026-11-10/safety"
  const SAFETY_OVERRIDE: bool
  const WARNING_BANS: bool
  pure val ACTORS = Set("a", "b", "c", "d")
  pure val CLIENTS = Set("c", "d")
  pure val VERSIONS = Set("old", "new")
  pure val ROLES = Set("build", "serve", "endorse", "warn")
  // Finite test-domain units, not token parameters or proposed production confidence values.
  pure val REVIEW_BUDGET = 12
  pure val INITIAL = 8
  type Evidence = { writer: str, writerEra: int, subject: str, era: int, role: str, version: str }
  type Check = { who: str, era: int, version: str }
  type Endorsement = { who: str, era: int, version: str }
  type Pending = { n: int, at: int }
  type State = {
    liquid: str -> int,
    locked: (str, str) -> int,
    pending: str -> Pending,
    era: str -> int,
    checked: Set[Check],
    backing: Set[Endorsement],
    feedback: Set[Evidence],
    latest: (str, str) -> int,
    working: str -> bool,
    blocked: (str, str) -> bool,
    time: int,
    unsafeAccepted: bool,
    warningDeranked: bool,
    sawAllowed: bool,
    sawRejected: bool,
    sawCachedFailure: bool,
  }
  var w: State
  pure val pairs = tuples(ACTORS, VERSIONS)
  pure val clientPairs = tuples(CLIENTS, VERSIONS)
  pure val initial: State = {
    liquid: ACTORS.mapBy(x => INITIAL), locked: pairs.mapBy(k => 0),
    pending: ACTORS.mapBy(x => { n: 0, at: 0 }), era: ACTORS.mapBy(x => 0),
    checked: Set(), backing: Set(), feedback: Set(), latest: clientPairs.mapBy(k => 0),
    working: VERSIONS.mapBy(v => true), blocked: clientPairs.mapBy(k => false), time: 0,
    unsafeAccepted: false, warningDeranked: false, sawAllowed: false, sawRejected: false, sawCachedFailure: false,
  }
  // Each client chooses its own source. No feedback loop can enrol a new trusted source.
  pure def reviewers(s: State, client: str): Set[str] =
    (if (client == "c") Set("d") else Set("c")).filter(r => s.era.get(r) == 0)
  pure def targets(s: State, writer: str, role: str, version: str): Set[str] =
    ACTORS.filter(x => s.feedback.contains({ writer: writer, writerEra: s.era.get(writer), subject: x, era: s.era.get(x), role: role, version: version }))
  pure def contribution(s: State, writer: str, subject: str, role: str, version: str): int = {
    val xs = targets(s, writer, role, version)
    if (not(xs.contains(subject))) 0 else REVIEW_BUDGET / xs.size()
  }
  pure def confidence(s: State, client: str, subject: str, role: str, version: str): int =
    reviewers(s, client).fold(0, (a, r) => a + contribution(s, r, subject, role, version))
  pure def backingUnits(s: State, client: str, version: str): int =
    if (reviewers(s, client).size() == 0) 0 else ACTORS.fold(0, (a, x) => {
      val live = s.backing.contains({ who: x, era: s.era.get(x), version: version })
      val q = confidence(s, client, x, "endorse", version)
      if (not(live)) a else a + s.locked.get((x, version)) * q / (REVIEW_BUDGET * reviewers(s, client).size())
    })
  pure def influence(s: State, client: str, version: str): int =
    if (s.latest.get((client, version)) == -1 or s.blocked.get((client, version))) 0
    else backingUnits(s, client, version)
  pure def checked(s: State, x: str, v: str): bool = s.checked.contains({ who: x, era: s.era.get(x), version: v })
  pure def checkState(s: State, x: str, v: str): State =
    { ...s, checked: s.checked.union(Set({ who: x, era: s.era.get(x), version: v })) }
  pure def feedbackState(s: State, writer: str, subject: str, role: str, v: str): State =
    { ...s, feedback: s.feedback.union(Set({ writer: writer, writerEra: s.era.get(writer), subject: subject, era: s.era.get(subject), role: role, version: v })) }
  pure def stakeState(s: State, x: str, v: str): State = {
    val n = s.liquid.get(x)
    { ...s, liquid: s.liquid.set(x, 0), locked: s.locked.setBy((x, v), a => a + n),
      backing: s.backing.union(Set({ who: x, era: s.era.get(x), version: v })) }
  }
  pure def changeEra(s: State, x: str): State = { ...s, era: s.era.setBy(x, n => n + 1) }
  pure def observeState(s: State, client: str, v: str): State = {
    val passed = s.working.get(v)
    { ...s, latest: s.latest.set((client, v), if (passed) 1 else -1),
      sawCachedFailure: s.sawCachedFailure or not(passed) }
  }
  pure def warningState(s: State, client: str, v: str): State = {
    val following = if (WARNING_BANS) { ...s, blocked: s.blocked.set((client, v), true) } else s
    { ...following, warningDeranked: s.warningDeranked or influence(following, client, v) < influence(s, client, v) }
  }
  /// The one admission decision, from `safety.qnt`: a recipe that leaks the owner's session is refused
  /// however much influence stands behind it.
  pure def admitRecipe(s: State, client: str, v: str, r: Recipe): bool =
    admittedAfterFix(r) and not(s.blocked.get((client, v)))
  /// Admission uses the one boundary in `safety.qnt`, so a recipe that leaks the owner's session is refused
  /// however much influence backs it. `SAFETY_OVERRIDE` keeps the pre-audit comparator.
  pure def attemptState(s: State, client: str, v: str, dataOnly: bool, hashOk: bool, boundHost: bool, authorized: bool): State = {
    val r: Recipe = { dataOnly: dataOnly, hashOk: hashOk, hostBound: boundHost, authorised: authorized,
      sessionInHeader: false }
    val checks = safe(r)
    val accepted = admittedAfterFix(r) or (SAFETY_OVERRIDE and influence(s, client, v) > 0)
    { ...s, unsafeAccepted: s.unsafeAccepted or (accepted and not(checks)),
      sawAllowed: s.sawAllowed or (checks and accepted), sawRejected: s.sawRejected or (not(checks) and not(accepted)) }
  }

  action init = w' = initial
  action paidCheck = {
    nondet x = ACTORS.oneOf()
    nondet v = VERSIONS.oneOf()
    all { w.working.get(v), w' = checkState(w, x, v) }
  }
  action stake = {
    nondet x = ACTORS.oneOf()
    nondet v = VERSIONS.oneOf()
    all { checked(w, x, v), w.liquid.get(x) > 0, w' = stakeState(w, x, v) }
  }
  action feedback = {
    nondet writer = ACTORS.oneOf()
    nondet subject = ACTORS.oneOf()
    nondet role = ROLES.oneOf()
    nondet v = VERSIONS.oneOf()
    all { writer != subject, w' = feedbackState(w, writer, subject, role, v) }
  }
  /// A client's ordinary passed call can corroborate an existing endorsement without another paid fetch.
  action corroborateFromUse = {
    nondet writer = CLIENTS.oneOf()
    nondet e = w.backing.oneOf()
    all { writer != e.who, e.era == w.era.get(e.who), w.latest.get((writer, e.version)) == 1,
      w' = feedbackState(w, writer, e.who, "endorse", e.version) }
  }
  action revokeFeedback = {
    nondet e = w.feedback.oneOf()
    w' = { ...w, feedback: w.feedback.exclude(Set(e)) }
  }
  action transferCoins = {
    nondet x = ACTORS.oneOf()
    nondet y = ACTORS.oneOf()
    all { x != y, w.liquid.get(x) > 0,
      w' = { ...w, liquid: w.liquid.setBy(x, n => n - 1).setBy(y, n => n + 1) } }
  }
  action identityChangesOwner = {
    nondet x = ACTORS.oneOf()
    all { w.era.get(x) < 2, w' = changeEra(w, x) }
  }
  action revokeEndorsement = {
    nondet e = w.backing.oneOf()
    w' = { ...w, backing: w.backing.exclude(Set(e)) }
  }
  action unstake = {
    nondet x = ACTORS.oneOf()
    nondet v = VERSIONS.oneOf()
    val n = w.locked.get((x, v))
    all { n > 0, w' = { ...w, locked: w.locked.set((x, v), 0),
      pending: w.pending.set(x, { n: w.pending.get(x).n + n, at: w.time + 1 }) } }
  }
  action withdraw = {
    nondet x = ACTORS.oneOf()
    val p = w.pending.get(x)
    all { p.n > 0, w.time >= p.at, w' = { ...w, liquid: w.liquid.setBy(x, n => n + p.n), pending: w.pending.set(x, { n: 0, at: 0 }) } }
  }
  action breakRoute = {
    nondet v = VERSIONS.oneOf()
    all { w.working.get(v), w' = { ...w, working: w.working.set(v, false) } }
  }
  action cachedObservation = {
    nondet client = CLIENTS.oneOf()
    nondet v = VERSIONS.oneOf()
    w' = observeState(w, client, v)
  }
  action untrustedWarning = {
    nondet client = CLIENTS.oneOf()
    nondet v = VERSIONS.oneOf()
    w' = warningState(w, client, v)
  }
  action attempt = {
    nondet client = CLIENTS.oneOf()
    nondet v = VERSIONS.oneOf()
    nondet dataOnly = Set(true, false).oneOf()
    nondet hashOk = Set(true, false).oneOf()
    nondet boundHost = Set(true, false).oneOf()
    nondet authorized = Set(true, false).oneOf()
    w' = attemptState(w, client, v, dataOnly, hashOk, boundHost, authorized)
  }
  action tick = all { w.time < 6, w' = { ...w, time: w.time + 1 } }
  action step = any { paidCheck, stake, feedback, feedback, corroborateFromUse, revokeFeedback, transferCoins, identityChangesOwner,
    revokeEndorsement, unstake, withdraw, breakRoute, cachedObservation, untrustedWarning, attempt, tick }

  val principal_is_conserved = ACTORS.fold(0, (a, x) => a + w.liquid.get(x) + w.pending.get(x).n
    + VERSIONS.fold(0, (b, v) => b + w.locked.get((x, v)))) == INITIAL * ACTORS.size()
  val balances_are_nonnegative = ACTORS.forall(x => w.liquid.get(x) >= 0 and w.pending.get(x).n >= 0
    and VERSIONS.forall(v => w.locked.get((x, v)) >= 0))
  val safety_is_independent_of_rank = not(w.unsafeAccepted)
  val untrusted_warning_cannot_derank = not(w.warningDeranked)
  val current_era_is_required = CLIENTS.forall(c => VERSIONS.forall(v => ACTORS.forall(x =>
    not(w.backing.contains({ who: x, era: w.era.get(x), version: v })) implies
      influence({ ...w, locked: w.locked.set((x, v), 0) }, c, v) == influence(w, c, v))))
  val reviewer_budget_is_finite = ACTORS.forall(r => ROLES.forall(role => VERSIONS.forall(v =>
    ACTORS.fold(0, (a, x) => a + contribution(w, r, x, role, v)) <= REVIEW_BUDGET)))
  val influence_is_bounded_by_backing = CLIENTS.forall(c => VERSIONS.forall(v =>
    influence(w, c, v) <= ACTORS.fold(0, (a, x) => a + w.locked.get((x, v)))))
  val direct_failure_excludes_route = CLIENTS.forall(c => VERSIONS.forall(v =>
    w.latest.get((c, v)) == -1 implies influence(w, c, v) == 0))
  val all_invariants = and { principal_is_conserved, balances_are_nonnegative, safety_is_independent_of_rank,
    untrusted_warning_cannot_derank, current_era_is_required, reviewer_budget_is_finite,
    influence_is_bounded_by_backing, direct_failure_excludes_route }

  pure val backed = feedbackState(stakeState(checkState(initial, "a", "old"), "a", "old"), "d", "a", "endorse", "old")
  run scoped_positive_influence_is_reachable = init.expect(influence(backed, "c", "old") > 0)
  run scoped_repeat_feedback_does_not_multiply = init.expect(
    influence(feedbackState(backed, "d", "a", "endorse", "old"), "c", "old") == influence(backed, "c", "old"))
  run scoped_role_and_version_do_not_leak = init.expect(
    confidence(backed, "c", "a", "serve", "old") == 0 and influence(backed, "c", "new") == 0)
  run scoped_new_owner_does_not_inherit = init.expect(influence(changeEra(backed, "a"), "c", "old") == 0)
  run scoped_reviewer_new_owner_is_not_automatically_trusted = init.expect(
    influence(changeEra(backed, "d"), "c", "old") == 0)
  run scoped_untrusted_ring_cannot_enrol_itself = init.expect(influence(
    feedbackState(feedbackState(backed, "a", "b", "endorse", "old"), "b", "a", "endorse", "old"), "c", "old") == influence(backed, "c", "old"))
  run scoped_site_break_does_not_erase_history = init.expect(
    { ...backed, working: backed.working.set("old", false) }.feedback == backed.feedback)
  pure val broken = { ...backed, working: backed.working.set("old", false) }
  run scoped_cached_failure_is_local_and_costs_no_tokens = init.expect(
    influence(broken, "c", "old") > 0 and influence(observeState(broken, "c", "old"), "c", "old") == 0
    and observeState(broken, "c", "old").liquid == broken.liquid)
  run scoped_trusted_liar_can_back_a_broken_route = init.expect(
    not(broken.working.get("old")) and influence(broken, "c", "old") > 0)
  run scoped_rejected_and_allowed_paths_are_reachable = init.expect(
    attemptState(initial, "c", "old", true, true, true, true).sawAllowed
    and attemptState(backed, "c", "old", true, true, true, false).sawRejected)
  run scoped_warning_cannot_erase_influence = init.expect(
    influence(warningState(backed, "c", "old"), "c", "old") == influence(backed, "c", "old"))
  pure val twoViews = feedbackState(backed, "c", "a", "endorse", "old")
  pure val twoBroken = { ...twoViews, working: twoViews.working.set("old", false) }
  run scoped_one_clients_failure_does_not_ban_for_another = init.expect(
    influence(twoBroken, "d", "old") > 0 and
    influence(observeState(twoBroken, "c", "old"), "d", "old") == influence(twoBroken, "d", "old"))
  pure val movedCoins = { ...backed, liquid: backed.liquid.setBy("b", n => n + backed.liquid.get("d")).set("d", 0) }
  run scoped_coin_recipient_does_not_get_sellers_reputation = init.expect(
    confidence(movedCoins, "c", "b", "endorse", "old") == 0 and
    influence(stakeState(checkState(movedCoins, "b", "old"), "b", "old"), "c", "old") == influence(backed, "c", "old"))
  /// One boundary: the leaky recipe passes every executor check and is still refused; the clean one admits.
  run scoped_a_leaking_recipe_is_never_admittedTest = init.expect(
    not(admitRecipe(backed, "c", "old", leaky))
    and admitRecipe(backed, "c", "old", clean)
    and not(admitRecipe(backed, "c", "old", codeCarrying))
    and not(admitRecipe(backed, "c", "old", unbound))
    and not(admitRecipe(backed, "c", "old", unauthorisedWrite)))
  run scoped_warning_does_not_move_money = init.expect(
    warningState(backed, "c", "old").liquid == backed.liquid
    and warningState(backed, "c", "old").locked == backed.locked)
}
module scoped {
  import endorsements(SAFETY_OVERRIDE = false, WARNING_BANS = false).* from "./endorsements"
}
module unsafe_rank_override {
  import endorsements(SAFETY_OVERRIDE = true, WARNING_BANS = false).* from "./endorsements"
}
module unsafe_warning_ban {
  import endorsements(SAFETY_OVERRIDE = false, WARNING_BANS = true).* from "./endorsements"
}
