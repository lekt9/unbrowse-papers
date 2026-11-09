/// One boundary for every model: what the executor checks, and what it misses.
/// The audit of 9 November 2026 found a served body could carry the owner's session value in a header
/// while every check passed, so `leaks` is a separate fact from `safe`, never its negation.
module safety {
  type Recipe = { dataOnly: bool, hashOk: bool, hostBound: bool, authorised: bool, sessionInHeader: bool }

  pure def safe(r: Recipe): bool = r.dataOnly and r.hashOk and r.hostBound and r.authorised
  /// The value goes to a host the route may call, but in a slot that is not a cookie.
  pure def leaks(r: Recipe): bool = r.sessionInHeader and r.hostBound
  /// The rule the node ran before the fix.
  pure def admittedToday(r: Recipe): bool = safe(r)
  /// The rule after it: a body that names the owner's session outside a cookie is refused.
  pure def admittedAfterFix(r: Recipe): bool = safe(r) and not(leaks(r))

  pure val leaky: Recipe = { dataOnly: true, hashOk: true, hostBound: true, authorised: true, sessionInHeader: true }
  pure val clean: Recipe = { dataOnly: true, hashOk: true, hostBound: true, authorised: true, sessionInHeader: false }
  pure val codeCarrying: Recipe = { dataOnly: false, hashOk: true, hostBound: true, authorised: true, sessionInHeader: false }
  pure val unbound: Recipe = { dataOnly: true, hashOk: true, hostBound: false, authorised: true, sessionInHeader: false }
  pure val unauthorisedWrite: Recipe = { dataOnly: true, hashOk: true, hostBound: true, authorised: false, sessionInHeader: false }
}
