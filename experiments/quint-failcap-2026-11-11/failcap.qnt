// The free-failure cap (R4.20, R4.25) against a payer that marks working fetches failed and keeps the body
// (`attack.fail-keep-body`, `open.fail-keep-body`). 11 Nov 2026.
//
// The route-coin model (unbrowse-core `unbrowse-settlement/spec/coins/`, copied to experiments/quint-coins-rc-2026-11-10)
// fails a line only when its entry is broken, so it never runs this attack. This model runs only the cap's counters,
// for one attacking identity A, under two rules:
//   lines       R4.20 as adopted: f <= rho * max(n, N), in lines; n counts every passed line paying its listed price.
//   usd-others  proposed: f <= rho * N in lines, or failed USDC <= rho * USDC paid on passed lines whose entry another
//               identity listed and served.
// A pays honest third parties' entries, its own junk entry (listed at the smallest unit), and, when COLLUDER, the
// junk entry of a second wallet B it controls. It marks an honest entry's working fetch failed whenever that is free.
// Amounts in micro-USDC.
module failcap {
  const USD_RULE: bool
  const COLLUDER: bool

  pure val RHO_NUM = 25
  pure val RHO_DEN = 100
  pure val FLOOR = 20                                   // refund.min_lines
  pure val PRICES = Set(1, 10_000, 1_000_000)           // $0.000001 (smallest unit), $0.01, $1
  pure val MAX_PRICE = 1_000_000
  pure val FLOOR_FREE_USD = (RHO_NUM * FLOOR / RHO_DEN) * MAX_PRICE   // the floor's 5 lines at the top price

  var nLines: int          // passed lines, any payee (what R4.20 counts)
  var nUsdOthers: int      // USDC on passed lines to another identity (B counts: the contract can't tell)
  var fLines: int
  var fUsd: int
  var paidHonest: int      // USDC A paid honest third parties
  var avoided: int         // USDC of honest working routes A took by marking them failed

  action init = all {
    nLines' = 0, nUsdOthers' = 0, fLines' = 0, fUsd' = 0, paidHonest' = 0, avoided' = 0,
  }

  def free(price: int): bool =
    if (USD_RULE)
      (fLines + 1) * RHO_DEN <= RHO_NUM * FLOOR or (fUsd + price) * RHO_DEN <= RHO_NUM * nUsdOthers
    else
      (fLines + 1) * RHO_DEN <= RHO_NUM * (if (nLines > FLOOR) nLines else FLOOR)

  // A passed line on an honest third party's entry.
  action payHonest = nondet p = PRICES.oneOf() all {
    nLines' = nLines + 1, nUsdOthers' = nUsdOthers + p, paidHonest' = paidHonest + p,
    fLines' = fLines, fUsd' = fUsd, avoided' = avoided,
  }

  // A passed line on A's own junk entry: self-paid, so it never counts as paid to another identity.
  action padSelf = all {
    nLines' = nLines + 1, nUsdOthers' = nUsdOthers,
    fLines' = fLines, fUsd' = fUsd, paidHonest' = paidHonest, avoided' = avoided,
  }

  // A passed line on colluder B's junk entry, at a price A chooses.
  action padColluder = nondet p = PRICES.oneOf() all {
    COLLUDER,
    nLines' = nLines + 1, nUsdOthers' = nUsdOthers + p,
    fLines' = fLines, fUsd' = fUsd, paidHonest' = paidHonest, avoided' = avoided,
  }

  // A working honest fetch marked failed, taken only when the cap makes it free.
  action failFree = nondet p = PRICES.oneOf() all {
    free(p),
    fLines' = fLines + 1, fUsd' = fUsd + p, avoided' = avoided + p,
    nLines' = nLines, nUsdOthers' = nUsdOthers, paidHonest' = paidHonest,
  }

  action step = any { payHonest, padSelf, padColluder, failFree }

  // Every free dollar is backed by rho's worth of dollars paid to other identities, beyond the fresh floor.
  // Holds under usd-others; the line rule breaks it by padding with dust or self-paid lines.
  val backedByOthers = avoided * RHO_DEN <= RHO_NUM * nUsdOthers + FLOOR_FREE_USD * RHO_DEN

  // The same, counting only honest third parties. Holds under usd-others without a colluder; a colluding wallet
  // breaks it under either rule (its padding is the burn share, `pad-own` in sim/fail-cap-2026-11-11).
  val backedByHonest = avoided * RHO_DEN <= RHO_NUM * paidHonest + FLOOR_FREE_USD * RHO_DEN
}

module linesRule { import failcap(USD_RULE = false, COLLUDER = false).* }
module usdRule { import failcap(USD_RULE = true, COLLUDER = false).* }
module usdRuleColluder { import failcap(USD_RULE = true, COLLUDER = true).* }
