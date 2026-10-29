/-
  Enumerate every knob setting, gate it with the Lean properties (Knobs.lean),
  then Monte Carlo the flywheel on each. Common random numbers: run i uses the
  same world (demand, growth, shocks, pool depth, holding behaviour) under
  every setting, so differences come from the knobs.

  Flywheel modelled: paid calls -> contributor dollars -> more routes when a
  route earns above its running cost -> better coverage -> more paid calls.
  The token's side: whatever use locks, burns or holds is bought in a
  constant-product pool, which also takes random speculative flow and one
  random shock (x0.2 .. x5).

  Reflexive channels (2026-10-22, knobs in `Ext`, world params in `World`):
    mining pool  pre-minted share of supply released per verified paid call on a
                 fixed daily emission (flat over 730 days, or halving every 90);
                 miners keep a world share; route growth counts mined UNB at market price
    Sybil        self-dealt share of volume rises with pool reward per $ above the
                 wash cost (burn + platform cut, Knobs.wash_unprofitable_with_pool);
                 anti-Sybil caps it at 5% for a 3% onboarding friction
    attention    momentum inflow on the trailing 30-day log return; new holders,
                 a world share of whom become paying agent teams
    float        FDRY airdrop (instant or 90-day vest, recipients sell a world share);
                 a 10% treasury unlocked by a day-180 cliff or by counted paid volume

  Organic difficulty (2026-10-22, `Ext.sites`, on unless --legacy or --v1)
    sites        call popularity over sites is Zipf-Mandelbrot (density ~ (rank + K)^-a, world a);
                 routes map sites in popularity order, so a new route takes the next, smaller
                 site, and entry and exit follow the frontier site's income, not the average
    contest      each site's calls go to the route with the best pass rate, then the lowest
                 price (Knobs.pick_ignores_stake: stake is pass/fail only). A challenger share
                 of a contested site's calls goes to challengers so they build a pass record
    breaks       a site change breaks its route (world rate); uncontested sites lose calls until
                 repaired, contested ones fail over; the reopened contest can move the site
    emission     `organic`: a fixed UNB reward per verified paid call, set at launch to the flat
                 schedule's day-0 rate, with no clock (replaces halving); `flat` and pool-off kept
    cap          most demand routes can add, as a multiple of launch demand (2x as before)

  Demand mechanisms (2026-10-24, `Ext` bounty/integG/rebate/optIn/hold, all off by default, so every
  earlier run is unchanged). Each is paid from a pre-minted demand fund (Knobs P11) and aims at paid
  calls from unrelated accounts; each token program stops on `progEnd` (day 270) or when the fund
  runs dry, and the lasting lift is read on day 365.
    bounty       M1 match: UNB $ per $ of unrelated paid calls on the tail band (sites mapped in the last 90 days,
                 at least the outer 20% of routes); the next missed site is always eligible
                 from logged missed requests; it lifts the frontier site's income, so entry follows
    integG       M2 grant: UNB $ per $ of paid volume an integrator routes from unrelated end accounts;
                 integrators adopt when the grant (at a vesting haircut) beats their switching threshold,
                 natural adopters are paid too (deadweight), and paid ones stay after with world `stick`
    rebate       M3 first paid calls of a new account rebated in UNB up to $rebate; lifts trial -> paying
                 conversion; sybils farm it when rebate x (1 - discount) beats account + wash cost
    optIn        M4 sites that claim the escrow stop blocking: calls on claimed sites stop failing and
                 repeat use rises (success ^ eRep); `optBonus` adds UNB per $, `optUnb` pays part of the
                 escrow in UNB at par instead of USDC
    hold         M5 holding `holdDays` of spend in UNB cuts the call price by `hold`, paid from the
                 platform cut (list price stays USDC; Knobs P13 bounds a holder's price move by `hold`)
    farming      related-account share of rewarded volume slips the unrelated-account filter at
                 1 - detect; profit-driven fakes switch on when the stacked reward per $ beats the wash
                 bound (Knobs P12), which a holder's discount lowers (P13)

  Build and run:  lake build && .lake/build/bin/knobsmc
  Demand run:     .lake/build/bin/knobsmc 1000 --demand   (results_demand.csv)
-/
import Knobs
open Knobs

structure Rng where s : UInt64

def Rng.next (r : Rng) : UInt64 × Rng :=
  let s := r.s + 0x9E3779B97F4A7C15
  let z := (s ^^^ (s >>> 30)) * 0xBF58476D1CE4E5B9
  let z := (z ^^^ (z >>> 27)) * 0x94D049BB133111EB
  (z ^^^ (z >>> 31), ⟨s⟩)

def Rng.unit (r : Rng) : Float × Rng :=
  let (x, r) := r.next
  ((x >>> 11).toFloat / 9007199254740992.0, r)

def Rng.unif (r : Rng) (a b : Float) : Float × Rng :=
  let (u, r) := r.unit; (a + (b - a) * u, r)

def Rng.logu (r : Rng) (a b : Float) : Float × Rng :=
  let (u, r) := r.unit; (Float.exp (Float.log a + (Float.log b - Float.log a) * u), r)

def Rng.normal (r : Rng) : Float × Rng :=
  let (u1, r) := r.unit
  let (u2, r) := r.unit
  (Float.sqrt (-2 * Float.log (u1 + 1e-12)) * Float.cos (6.283185307179586 * u2), r)

structure Pool where
  unb : Float
  usd : Float

def Pool.price (p : Pool) : Float := p.usd / p.unb

def Pool.buy (p : Pool) (d : Float) : Pool × Float :=
  if d ≤ 0 then (p, 0) else
  let din := d * 0.995
  let k := p.unb * p.usd
  let usd' := p.usd + din
  let unb' := k / usd'
  ({ unb := unb', usd := usd' }, p.unb - unb')

def Pool.sell (p : Pool) (u : Float) : Pool × Float :=
  if u ≤ 0 then (p, 0) else
  let k := p.unb * p.usd
  let unb' := p.unb + u
  let usd' := k / unb'
  ({ unb := unb', usd := usd' }, (p.usd - usd') * 0.995)

def Pool.shock (p : Pool) (m : Float) : Pool :=
  let s := Float.sqrt m
  { unb := p.unb / s, usd := p.usd * s }

structure World where
  d0 : Float          -- $ of paid calls per day at launch
  growth : Float      -- organic demand growth per day
  keep : Float        -- share of cash income earners choose to keep in UNB
  depth : Float       -- $ on the pool's USDC side at launch
  shockDay : Nat
  shockMult : Float
  sigma : Float       -- daily speculative flow, share of pool USDC
  routeCost : Float   -- $ per route per day to run
  seed : UInt64
  minerKeep : Float   -- share of mined UNB miners hold
  farmMax : Float     -- self-dealt share of volume when washing a pool pays at least 2x its cost
  mom : Float         -- momentum inflow per unit of 30-day log return, share of pool USDC per day
  conv : Float        -- share of new holders who become paying agent teams
  teamSpend : Float   -- $ per day a converted team spends
  airSell : Float     -- share of unlocked airdrop recipients sell
  zipf : Float        -- popularity exponent a: site at rank x gets calls ~ (x + K)^-a
  brk : Float         -- per site per day: chance a site change breaks its route
  fixDays : Float     -- days an incumbent takes to repair a broken route
  pOpen : Float       -- chance a reopened, uncontested site goes to a new mapper
  pBetter : Float     -- share of challengers whose route passes more often than the incumbent's
  chalGap : Float     -- extra failure rate on calls routed to unproven challengers
  -- demand mechanisms (2026-10-24), drawn on a third stream so every earlier draw is unchanged
  relShare : Float := 0   -- share of rewarded real volume from accounts related to the claimant
  detect : Float := 0     -- unrelated-account filter: share of related and sybil volume it catches
  recvSell : Float := 1   -- share of demand-fund UNB its recipients sell at once
  uHair : Float := 0.7    -- $ a business puts on $1 of vesting UNB
  integW : Array (Float × Float × Float × Float × Float) := #[]
                          -- integrators: (size x d0, threshold, lag days, natural adoption day or 0, stay draw)
  stick : Float := 0      -- paid integrators that keep Unbrowse as default when the grant stops
  arr : Float := 0        -- new trial accounts per day per paying team-equivalent of current spend
  c0 : Float := 0         -- trial -> paying conversion without a rebate
  uMax : Float := 0       -- most a rebate lifts that conversion (relative)
  acctCost : Float := 1   -- $ to get one sybil account through onboarding
  sybMax : Float := 0     -- sybil accounts per real arrival when farming pays fully
  bf : Float := 0         -- share of calls on unclaimed sites that fail to bot blocking
  eRep : Float := 1       -- demand on a site ~ success rate ^ eRep (direct + repeat use)
  vLo : Float := 0.1      -- sites' blocking value per $ of agent calls ~ logU(vLo, 400 vLo)
  partShare : Float := 0  -- share of spend from customers who would hold UNB for a discount
  eps : Float := 0.5      -- price elasticity of calls

def mkWorld (i : Nat) : World := Id.run do
  let mut r : Rng := ⟨(i.toUInt64 + 1) * 0x2545F4914F6CDD1D⟩
  let (d0, r1) := r.logu 10 20000; r := r1
  let (g, r2) := r.unif (-0.005) 0.015; r := r2
  let (keep, r3) := r.unif 0 0.6; r := r3
  let (depth, r4) := r.logu 1e5 2e6; r := r4
  let (sd, r5) := r.unif 20 300; r := r5
  let (sm, r6) := r.logu 0.2 5; r := r6
  let (sig, r7) := r.unif 0.002 0.03; r := r7
  let (rc, r8) := r.logu 0.005 0.2; r := r8
  let (_, r9) := r.next; r := r9
  -- reflexive params on their own stream, so the original worlds are unchanged
  let mut q : Rng := ⟨(i.toUInt64 + 1) * 0xD1B54A32D192ED03 + 0x632BE59BD9B4E019⟩
  let (mk, q1) := q.unif 0.2 0.8; q := q1
  let (fm, q2) := q.unif 0 0.4; q := q2
  let (mo, q3) := q.unif 0 0.01; q := q3
  let (cv, q4) := q.unif 0 0.02; q := q4
  let (ts, q5) := q.logu 2 50; q := q5
  let (asl, q6) := q.unif 0.2 0.9; q := q6
  -- organic-difficulty params drawn after, so every earlier draw is unchanged
  let (za, q7) := q.unif 1.1 2.0; q := q7
  let (bk, q8) := q.logu 0.001 0.02; q := q8
  let (fx, q9) := q.unif 1 7; q := q9
  let (po, q10) := q.unif 0.1 0.5; q := q10
  let (pb, q11) := q.unif 0.1 0.5; q := q11
  let (cg, _) := q.unif 0 0.2
  -- demand-mechanism params on a third stream
  let mut m : Rng := ⟨(i.toUInt64 + 1) * 0xA0761D6478BD642F + 0xE7037ED1A0B428DB⟩
  let (rs, m1) := m.unif 0.02 0.2; m := m1
  let (dt, m2) := m.unif 0.5 0.9; m := m2
  let (rsl, m3) := m.unif 0.5 1.0; m := m3
  let (uh, m4) := m.unif 0.5 0.9; m := m4
  let (pNat, m5) := m.unif 0.1 0.4; m := m5
  let mut iw : Array (Float × Float × Float × Float × Float) := #[]
  for _ in [0:12] do
    let (sz, a1) := m.logu 0.01 0.5; m := a1
    let (th, a2) := m.logu 0.03 1.0; m := a2
    let (lg, a3) := m.unif 30 90; m := a3
    let (un, a4) := m.unit; m := a4
    let (nd, a5) := m.unif 30 300; m := a5
    let (st, a6) := m.unit; m := a6
    iw := iw.push (sz, th, lg, (if un < pNat then nd else 0), st)
  let (sk, m6) := m.unif 0.3 0.9; m := m6
  let (ar, m7) := m.unif 0.005 0.02; m := m7
  let (cz, m8) := m.unif 0.02 0.1; m := m8
  let (um, m9) := m.unif 0 0.5; m := m9
  let (ac, m10) := m.logu 0.2 5; m := m10
  let (sy, m11) := m.unif 0 2; m := m11
  let (bfx, m12) := m.unif 0.05 0.3; m := m12
  let (er, m13) := m.unif 1 3; m := m13
  let (vl, m14) := m.logu 0.02 0.2; m := m14
  let (ps, m15) := m.unif 0.05 0.4; m := m15
  let (el, _) := m.unif 0.3 1.5
  return { d0, growth := g, keep, depth, shockDay := sd.toUInt64.toNat, shockMult := sm,
           sigma := sig, routeCost := rc, seed := r.s,
           minerKeep := mk, farmMax := fm, mom := mo, conv := cv, teamSpend := ts, airSell := asl,
           zipf := za, brk := bk, fixDays := fx, pOpen := po, pBetter := pb, chalGap := cg,
           relShare := rs, detect := dt, recvSell := rsl, uHair := uh, integW := iw, stick := sk,
           arr := ar, c0 := cz, uMax := um, acctCost := ac, sybMax := sy, bf := bfx, eRep := er,
           vLo := vl, partShare := ps, eps := el }

/-- New knobs. `legacy` switches every new channel off (reproduces the previous sweep);
`attention := false` and `priceBlind` (mined UNB valued at launch price) are for attribution. -/
structure Ext where
  poolBps : Nat := 0       -- mining pool, share of supply (0, 5%, 10%)
  halving : Bool := false  -- emission halves every 90 days (else flat over 730)
  antiSybil : Bool := false
  airBps : Nat := 0        -- FDRY airdrop, share of supply (0, 5%, 10%)
  airVest : Bool := false  -- 90-day linear vest (else liquid at launch, sold over 10 days)
  milestones : Bool := false  -- treasury unlocks 25% per counted paid-volume milestone (else day-180 cliff)
  attention : Bool := true
  priceBlind : Bool := false
  legacy : Bool := false
  sites : Bool := true     -- organic-difficulty site market (off: the previous reflexive model)
  organic : Bool := false  -- emission: fixed reward per verified paid call, no clock (else flat/halving)
  chalBps : Nat := 0       -- share of a contested site's calls routed to challengers (0, 5%, 10%)
  capMult : Float := 2     -- demand from routes is at most this multiple of launch demand
  zipfOver : Float := -1   -- force the popularity exponent in every world (sensitivity)
  brkOver : Float := -1    -- force the route break rate in every world (sensitivity)
  orgCap : Bool := false   -- organic rate capped at the proved wash bound at launch price (sensitivity)
  -- demand mechanisms (2026-10-24); all off by default
  bounty : Float := 0      -- M1 UNB $ per $ of unrelated paid calls on the tail band
  bountyFix : Float := 0   -- M1' fixed UNB $ per tail-band site per day (what the mining pool does, aimed)
  bountyGate : Bool := false -- M1' pay a site only up to the wash bound x its unrelated paid $ (P12)
  integG : Float := 0      -- M2 UNB $ per $ of paid volume an integrator routes from unrelated end accounts
  rebate : Float := 0      -- M3 $ cap of the UNB rebate on a new account's first paid calls
  optIn : Bool := false    -- M4 claim program: claimed sites stop blocking
  optUnb : Float := 0      -- M4 share of the site escrow paid in UNB at par instead of USDC
  optBonus : Float := 0    -- M4 UNB $ per $ of unrelated paid calls on claimed sites, on top
  hold : Float := 0        -- M5 price discount for holders (share of list price, from the platform cut)
  holdDays : Float := 90   -- M5 days of own spend a customer must hold in UNB for the full discount
  antiFarm : Bool := true  -- unrelated-account filter, sybil discount, rebate vests after a second $R
  progEnd : Nat := 270     -- token programs stop on this day (or when the fund is dry)
  fundBps : Nat := 500     -- demand fund, share of supply, pre-minted
  priors : Int := 0        -- -1 pessimistic / +1 optimistic behavioural priors (sensitivity)

def Ext.label (e : Ext) : String :=
  s!"pool {e.poolBps / 100}%{if e.poolBps > 0 then (if e.organic then " organic" else if e.halving then " halving/90d" else " flat") else ""}{if e.sites then s!", challengers {e.chalBps / 100}%" else ""}, anti-Sybil {if e.antiSybil then "on" else "off"}, airdrop {e.airBps / 100}%{if e.airBps > 0 then (if e.airVest then " vested 90d" else " instant") else ""}, treasury {if e.milestones then "volume milestones" else "day-180 cliff"}"

structure Res where
  usageMult : Float     -- paid $/day at the end vs launch
  priceMult : Float
  lockPerUsage : Float  -- $ locked + burned (at end price) per $ of cumulative paid usage
  earnerWorst : Float   -- worst 14-day earner $ income vs what the same calls would pay in USDC
  custDrift : Float     -- worst customer $/call vs the USDC price
  stakerShare : Float   -- share of contributor $ that went to stake (not work)
  routesMult : Float
  usageEnd : Float      -- real (not self-dealt) paid $/day on the last day
  farmed : Float        -- self-dealt share of all paid volume
  washDays : Float      -- share of days washing the pool paid (reward per $ > burn + platform cut)
  newShare : Float := 0 -- newcomers' share of route income (work + mined $) over the year
  newRoutes : Float := 0 -- newcomers' share of live routes (owners + challengers) on the last day
  perRoute : Float := 0  -- last day: income per launch route / income per newcomer route
  cum : Float := 0       -- cumulative real paid $ over the year (list price)
  dmCost : Float := 0    -- $ paid by the demand fund (at payout price) + holder discounts
  dmFarm : Float := 0    -- $ of that captured by related accounts and fakes
  fundOut : Float := 0   -- demand-fund UNB paid out, share of supply
  fundDry : Bool := false
  holdDrift : Float := 0 -- largest move in a qualified holder's price (share of list price)
  usageProg : Float := 0 -- real paid $/day on day 269 (incentives still running)
  holdLock : Float := 0  -- $ of UNB held for discounts on the last day, per $ of cumulative usage

def days : Nat := 365
def S0 : Float := 700

def sim (c : Cfg) (e : Ext) (w : World) : Res := Id.run do
  let mut rng : Rng := ⟨w.seed⟩
  let mut pool : Pool := { unb := w.depth / 0.001, usd := w.depth }
  let p0 := pool.price
  let mut routes := S0
  let mut feeMult := 1.0        -- UNB pricing: dollar cost multiplier since last reprice
  let mut lastRepriceP := p0
  let mut pledgeUnb := 0.0      -- contributors' pledges
  let mut sliceQ : Array Float := #[]
  let mut burned := 0.0
  let mut keptUnb := 0.0
  let mut inv := 0.0            -- callers' prefunded UNB
  let mut stakeUnb := 0.0       -- yield stakers
  let mut earnWin : Array Float := #[]
  let mut tgtWin : Array Float := #[]
  let mut worst := 1e9
  let mut drift := 0.0
  let mut cumUsage := 0.0
  let mut contribTot := 0.0
  let mut yieldTot := 0.0
  let mut contribAvg := 0.0     -- 30-day average contributor work income, $/day
  let mut spend0 := 0.0
  let mut spendEnd := 0.0
  let cB := c.cBps.toFloat / 10000
  let sB := c.sBps.toFloat / 10000
  let burnB := c.burnBps.toFloat / 10000
  let sliceB := c.sliceBps.toFloat / 10000
  let yB := c.yieldBps.toFloat / 10000
  let wB := c.withholdBps.toFloat / 10000
  let k := c.pledgeMonths.toFloat
  -- reflexive state. Supply: the pool's launch float is half of it.
  let supply := 2 * pool.unb
  let poolU0 := supply * e.poolBps.toFloat / 10000
  let mut poolLeft := poolU0
  let airU := supply * e.airBps.toFloat / 10000
  let treasU := if e.legacy then 0 else supply * 0.10
  let mut treasSell : Array Float := Array.replicate (days + 92) 0
  if treasU > 0 && !e.milestones then
    for j in [0:90] do treasSell := treasSell.modify (180 + j) (· + 0.5 * treasU / 90)
  let miles : Array Float := #[1e5, 1e6, 1e7, 1e8]
  let mut nextMile := 0
  let mut cumCounted := 0.0
  let mut priceHist : Array Float := #[]
  let mut teams := 0.0
  let mut rhoPrev := 0.0
  let mut farmVol := 0.0
  let mut totVol := 0.0
  let mut washDays := 0.0
  let washCost := burnB + (1 - burnB) * (1 - cB - sB)
  let fric := if e.antiSybil then 0.97 else 1.0
  let mom := if e.attention && !e.legacy then w.mom else 0
  -- organic difficulty: sites in popularity order. G(r) = share of all reachable demand on the
  -- top r sites, normalised so C(S0) = cap * G(S0) = 1 (launch demand) and C(inf) = cap.
  let useSites := e.sites && !e.legacy
  let cap := e.capMult
  let za := if e.zipfOver > 0 then e.zipfOver else w.zipf
  let brk := if e.brkOver ≥ 0 then e.brkOver else w.brk
  let rhoK := Float.pow (1 - 1 / cap) (1 / (za - 1))
  let kZ := rhoK * S0 / (1 - rhoK)
  let gZ (r : Float) : Float := 1 - Float.pow (kZ / (r + kZ)) (za - 1)
  let dZ (r : Float) : Float := (za - 1) * Float.pow kZ (za - 1) * Float.pow (r + kZ) (-za)
  let sCh := e.chalBps.toFloat / 10000
  let mut chal := if useSites && e.chalBps > 0 then 0.1 * S0 else 0   -- sites with a live challenger (the top ones)
  let mut foundTop := S0        -- launch routes hold the top S0 sites ...
  let mut hFound := 1.0         -- ... and this share of them is still theirs
  let mut incFound := 0.0
  let mut incNew := 0.0
  let mut orgRate := 0.0        -- organic emission, UNB per $ of verified paid calls
  let mut lastRatio := 0.0
  let conv := if e.attention && !e.legacy then w.conv else 0
  -- demand mechanisms (2026-10-24): every UNB incentive is paid from a pre-minted demand fund
  let dmOn := useSites && (e.bounty > 0 || e.bountyFix > 0 || e.integG > 0 || e.rebate > 0 || e.optIn || e.hold > 0)
  let fundU0 := if dmOn then supply * e.fundBps.toFloat / 10000 else 0
  let mut fundLeft := fundU0
  let mut endDay := e.progEnd            -- programs stop here, or the day after the fund runs dry
  let det := if e.antiFarm then w.detect else 0
  let pm := if e.priors < 0 then 0.5 else if e.priors > 0 then 1.5 else 1.0
  let hD := if dmOn then min e.hold ((1 - burnB) * (1 - cB - sB)) else 0   -- discount fits in the platform cut
  let washF := washCost - hD             -- a holder who self-deals keeps the discount (Knobs P13)
  let rStack := e.bounty + e.integG + e.optBonus   -- per-$ rewards one call can collect at once (P12)
  let farmAt (r : Float) : Float :=
    if r ≤ 0 then 0 else if washF ≤ 0 then w.farmMax else w.farmMax * max 0 (min 1 (r / washF - 1))
  let mut hwHist : Array Float := #[]    -- routes high-water by day (bounty: sites mapped in the last 90 days)
  let mut hwMax := S0
  let mut rebTeams := 0.0
  let mut claimed := 0.0
  let mut holdUnb := 0.0
  let mut hf := 0.0
  let mut tierSeen := false
  let mut holdDrift := 0.0
  let mut dmCost := 0.0
  let mut dmFarm := 0.0
  let mut usageProg := 0.0
  let mut spendPrev := 0.0
  for day in [0:days] do
    if day == w.shockDay then pool := pool.shock w.shockMult
    -- launch float: airdrop recipients sell their share as it unlocks; treasury sells half of each unlock over 90 days
    let airToday := if airU > 0 then (if e.airVest then (if day < 90 then airU / 90 else 0) else (if day < 10 then airU / 10 else 0)) else 0
    if airToday > 0 then
      pool := (pool.sell (airToday * w.airSell)).1; keptUnb := keptUnb + airToday * (1 - w.airSell)
    if treasSell[day]! > 0 then pool := (pool.sell treasSell[day]!).1
    -- speculative flow
    let (z, r1) := rng.normal; rng := r1
    let flow := z * w.sigma * pool.usd
    if flow > 0 then pool := (pool.buy flow).1 else pool := (pool.sell (-flow / pool.price)).1
    -- attention: momentum on the trailing 30-day return; buyers are new holders
    let ref := if day ≥ 30 then priceHist[day - 30]! else p0
    let ret := max (-0.5) (min 0.5 (Float.log (pool.price / ref)))
    let mflow := mom * ret * pool.usd
    let mut newHolders := 0.0
    if mflow > 0 then
      pool := (pool.buy mflow).1; newHolders := mflow / 250
    else if mflow < 0 then
      pool := (pool.sell (-mflow / pool.price)).1
    let π := pool.price
    priceHist := priceHist.push π
    teams := teams * 0.995 + newHolders * conv * fric
    -- demand: organic growth (+ converted teams) x coverage from routes
    let coverage := if useSites then cap * gZ routes else (routes / (routes + S0)) / 0.5
    -- share of mapped demand on sites with a live challenger; broken uncontested sites lose
    -- calls until repaired, contested ones fail over; calls sent to challengers fail a bit more
    let contested := if useSites && chal > 0 then gZ (min chal routes) / gZ routes else 0
    let siteLoss := if useSites then brk * w.fixDays * (1 - contested) + sCh * w.chalGap * contested else 0
    -- demand mechanisms: new integrator volume, rebate-converted teams, claimed sites, holder discount
    let live := day < endDay
    let mut iNew := 0.0      -- integrator volume that would not exist without the grant (launch-coverage $/day)
    let mut iPaid := 0.0     -- integrator volume the grant pays on today (incl. natural adopters)
    if dmOn && e.integG > 0 then
      let gEff := e.integG * w.uHair
      for (sz, th, lg, nd, st) in w.integW do
        let ramp (t0 : Float) : Float := max 0 (min 1 ((day.toFloat - t0) / 60))
        let paid := th / pm ≤ gEff
        let a := if paid then lg else if nd > 0 then nd else 1e9
        let leaves := paid && nd == 0 && st ≥ min 1 (w.stick * pm)
        let fade := if leaves && !live then max 0 (1 - (day.toFloat - endDay.toFloat) / 30) else 1
        let v := sz * pm * w.d0 * ramp a * fade
        let vCf := if nd > 0 then sz * pm * w.d0 * ramp nd else 0
        iNew := iNew + max 0 (v - vCf)
        if live then iPaid := iPaid + v
    let dmAdd := iNew + rebTeams * w.teamSpend
    let bfx := min 0.5 (w.bf * pm)
    let optMult := if dmOn && e.optIn then 1 + claimed * (Float.pow (1 / (1 - bfx)) w.eRep - 1) else 1.0
    let holdMult := if hD > 0 then 1 + w.partShare * (Float.pow (1 - hD * hf) (-w.eps) - 1) else 1.0
    let dmMult := optMult * holdMult
    let base := if useSites then
        (w.d0 * Float.pow (1 + w.growth) day.toFloat + teams * w.teamSpend + dmAdd) * coverage * fric * (1 - siteLoss) * dmMult
      else (w.d0 * Float.pow (1 + w.growth) day.toFloat + teams * w.teamSpend) * coverage * fric
    -- UNB pricing: contributors reprice every 14 days; customers react (elasticity 0.5)
    if c.settleUnb && day % 14 == 0 then lastRepriceP := π
    feeMult := if c.settleUnb then π / lastRepriceP else 1.0
    let spend := base * Float.pow feeMult 0.5
    let d := Float.abs (feeMult - 1)
    if d > drift then drift := d
    if day == 0 then spend0 := spend
    spendEnd := spend
    cumUsage := cumUsage + spend
    -- pledge state
    let need := if k > 0 then k * 30 * contribAvg else routes * 1.0
    let haveUsd := pledgeUnb * pool.price + (if c.starter then routes * 10 else 0)
    let short := haveUsd < need
    -- cap: earnings beyond what the pledge supports are not earned (refunded to caller)
    let capFrac := if c.cap && k > 0 && need > 0 then min 1 (haveUsd / need) else 1
    let earned := spend * capFrac
    -- split in dollars
    let burnUsd := earned * burnB
    let net := earned - burnUsd
    let contrib := net * cB
    let site := net * sB
    let dsc := if hD > 0 then min (net - contrib - site) (hD * hf * w.partShare * earned) else 0
    let holders := net - contrib - site - dsc
    let yieldUsd := contrib * yB
    let work := contrib - yieldUsd
    let withheld := if short && !c.cap && k > 0 then min (work * wB) (need - haveUsd) else 0
    let slice := holders * sliceB
    let cashEarn := work - withheld + (holders - slice) + site
    contribTot := contribTot + contrib
    yieldTot := yieldTot + yieldUsd
    contribAvg := contribAvg * (29/30) + work / 30
    -- token flows
    if c.settleUnb then
      -- caller buys UNB for the whole fee; burn, locks and pledge stay; cash is sold except kept
      let (p1, u) := pool.buy earned; pool := p1
      let per := u / earned
      burned := burned + burnUsd * per
      pledgeUnb := pledgeUnb + withheld * per
      sliceQ := sliceQ.push (slice * per)
      stakeUnb := stakeUnb   -- yield paid in UNB to stakers, sold below
      let sellU := (cashEarn + yieldUsd) * per * (1 - w.keep)
      keptUnb := keptUnb + (cashEarn + yieldUsd) * per * w.keep
      pool := (pool.sell sellU).1
    else
      if c.prefund then
        let want := 30 * spend
        if inv * pool.price < want then
          let (p1, u) := pool.buy (want - inv * pool.price); pool := p1; inv := inv + u
        let uS := earned / pool.price
        pool := (pool.sell uS).1; inv := inv - uS
      let (p2, ub) := pool.buy burnUsd; pool := p2; burned := burned + ub
      let (p3, uw) := pool.buy withheld; pool := p3; pledgeUnb := pledgeUnb + uw
      let (p4, us) := pool.buy slice; pool := p4; sliceQ := sliceQ.push us
      let (p5, uk) := pool.buy (cashEarn * w.keep); pool := p5; keptUnb := keptUnb + uk
    -- capped contributors reinvest half their cash into pledge while short
    if c.cap && k > 0 && short then
      let (p6, u) := pool.buy (0.5 * work); pool := p6; pledgeUnb := pledgeUnb + u
    -- uncapped, no withholding (withhold 0 is not a knob value) handled above
    -- floor pledges when k = 0: $1 per new route
    if k == 0 && short then
      let (p7, u) := pool.buy (need - haveUsd); pool := p7; pledgeUnb := pledgeUnb + u
    -- release pledge excess above 1.2x need
    if k > 0 && pledgeUnb * pool.price > 1.2 * need && need > 0 then
      let ex := pledgeUnb - need / pool.price
      pool := (pool.sell (ex * (1 - w.keep))).1; pledgeUnb := pledgeUnb - ex
      keptUnb := keptUnb + ex * w.keep
    -- yield stakers: stake until yield = 15% a year
    if c.yieldBps > 0 then
      let target := yieldUsd * 365 / 0.15
      let held := stakeUnb * pool.price
      let mv := 0.05 * (target - held)
      if mv > 0 then
        let (p8, u) := pool.buy mv; pool := p8; stakeUnb := stakeUnb + u
      else
        let u := min stakeUnb (-mv / pool.price)
        pool := (pool.sell u).1; stakeUnb := stakeUnb - u
    -- slice locks release after 30 days
    if sliceQ.size > 30 then
      let rel := sliceQ[sliceQ.size - 31]!
      pool := (pool.sell (rel * (1 - w.keep))).1; keptUnb := keptUnb + rel * w.keep
    -- mining pool: today's emission split pro rata over paid volume, real and self-dealt
    let f0 := if e.poolBps > 0 && washCost > 0 then w.farmMax * max 0 (min 1 (rhoPrev / washCost - 1)) else 0
    let f := if e.antiSybil then min f0 0.05 else f0
    let vFarm := if f > 0 then spend * f / (1 - f) else 0
    if e.organic && day == 0 then
      orgRate := if e.orgCap then min (poolU0 / 730 / spend) (washCost / p0) else poolU0 / 730 / spend
    let want := if e.organic then orgRate * (spend + vFarm)
      else if e.halving then poolU0 / 180 * Float.pow 0.5 (day / 90).toFloat else poolU0 / 730
    let rel := min poolLeft want
    poolLeft := poolLeft - rel
    let vol := spend + vFarm
    let realMined := if vol > 0 then rel * spend / vol else 0
    let farmMined := rel - realMined
    rhoPrev := if vol > 0 then rel * pool.price / vol else 0
    if e.poolBps > 0 && rhoPrev > washCost then washDays := washDays + 1
    if rel > 0 then
      pool := (pool.sell (realMined * (1 - w.minerKeep) + farmMined)).1
      keptUnb := keptUnb + realMined * w.minerKeep
    if vFarm > 0 then
      let (pb, ub) := pool.buy (vFarm * burnB); pool := pb; burned := burned + ub
      let (pk, uk) := pool.buy (vFarm * (1 - burnB) * (1 - cB - sB) * w.keep); pool := pk
      keptUnb := keptUnb + uk
    farmVol := farmVol + vFarm
    totVol := totVol + vol
    cumCounted := cumCounted + vol
    -- demand mechanisms: what each program owes today, the fund pays, fakes and related accounts take
    let mut bFront := 0.0
    if dmOn then
      let rel := w.relShare
      let leak := (1 - rel) + rel * (1 - det)           -- share of rewarded real volume paid
      let relCut := rel * (1 - det)                      -- of which related accounts
      let hw90 := if day ≥ 90 then hwHist[day - 90]! else S0
      -- M1 bounty: the next missed site is always eligible (frontier income), and the fund pays on the
      -- tail band: sites mapped in the last 90 days, or at least the outer 20% of routes by popularity
      let lower := min hw90 (0.8 * routes)
      let bandFrac := if e.bounty > 0 || e.bountyFix > 0 then (gZ routes - gZ lower) / gZ routes else 0
      let vB := if live then spend * bandFrac else 0
      if live && e.bounty > 0 then
        bFront := e.bounty * spend * dZ routes / gZ routes * (if fundLeft > 0 then 1 else 0)
      let fB := farmAt (rStack * (1 - det))
      let vFB := if vB > 0 then vB * fB / (1 - fB) else 0
      -- M1' fixed bounty per tail site. Ungated, junk sites with no real calls claim it too (up to
      -- farmMax x the band, minus what review catches); gated, a site earns at most washF x its paid $
      let nBand := routes - lower
      let sBand := if nBand > 0 then spend * bandFrac / nBand else 0
      let sF := spend * dZ routes / gZ routes
      let fixPer := if e.bountyGate then min e.bountyFix (washF * sBand) else e.bountyFix
      if live && e.bountyFix > 0 && fundLeft > 0 then
        bFront := bFront + (if e.bountyGate then min e.bountyFix (washF * sF) else e.bountyFix)
      let fixReal := if live && e.bountyFix > 0 then nBand * fixPer * (1 - relCut) else 0
      let fixFarm := if live && e.bountyFix > 0 then
          nBand * fixPer * relCut + (if e.bountyGate then 0 else nBand * w.farmMax * (1 - det) * e.bountyFix)
        else 0
      -- M2 grant on routed integrator volume, at today's coverage
      let vI := iPaid * coverage * fric * (1 - siteLoss) * dmMult
      let fI := farmAt (rStack * (1 - det))
      let vFI := if vI > 0 then vI * fI / (1 - fI) else 0
      -- M3 rebates: every real arrival claims; sybils come when the rebate beats their cost
      let nArr := w.arr * spendPrev / w.teamSpend
      let rR := e.rebate
      let realRate := if e.antiFarm then 0.6 * 0.9 else 1.0     -- vesting: a second $R paid first; trust discount
      let realReb := if live && rR > 0 then nArr * rR * realRate else 0
      let sybProfit := rR * (1 - det) - washF * rR * (if e.antiFarm then 2 else 1) - w.acctCost
      let nS := if live && rR > 0 && sybProfit > 0 then nArr * w.sybMax * min 1 (sybProfit / w.acctCost) else 0
      let sybReb := nS * rR * (1 - det)
      let vFR := nS * rR * (if e.antiFarm then 2 else 1)
      if rR > 0 then
        let u := min 1 (w.uMax * pm) * rR / (rR + 5)
        rebTeams := rebTeams * 0.995 + (if live && fundLeft > 0 then nArr * w.c0 * u else 0)
      -- M4 claimed sites: claims follow what the escrow (+ bonus) is worth to a site
      let vO := if live && e.optIn then claimed * spend else 0
      let fO := farmAt (rStack * (1 - det))
      let vFO := if vO > 0 && e.optBonus > 0 then vO * fO / (1 - fO) else 0
      let escrowU := site * e.optUnb                     -- escrow paid in UNB: bought with the escrow USDC
      if e.optIn then
        let pay := sB * (1 - burnB) * ((1 - e.optUnb) + e.optUnb * w.uHair) +
          (if live && fundLeft > 0 then e.optBonus * w.uHair else 0)
        let tgt := max 0 (min 1 (Float.log (pay / w.vLo) / Float.log 400))
        claimed := claimed + (tgt - claimed) / 60
        if escrowU > 0 then
          let (pe, ue) := pool.buy escrowU; pool := pe
          pool := (pool.sell (ue * w.recvSell)).1; keptUnb := keptUnb + ue * (1 - w.recvSell)
      -- what is owed, and to whom
      let realUsd := e.bounty * vB * leak + e.integG * vI * leak + realReb + e.optBonus * vO * leak + fixReal
      let farmUsd := fixFarm + e.bounty * (vB * relCut + vFB * (1 - det)) + e.integG * (vI * relCut + vFI * (1 - det)) +
        sybReb + e.optBonus * (vO * relCut + vFO * (1 - det))
      let wantUsd := realUsd + farmUsd
      if wantUsd > 0 && fundLeft > 0 then
        let wantU := wantUsd / pool.price
        let payU := min fundLeft wantU
        fundLeft := fundLeft - payU
        let paidUsd := payU * pool.price
        let fr := farmUsd / wantUsd
        dmCost := dmCost + paidUsd
        dmFarm := dmFarm + paidUsd * fr
        pool := (pool.sell (payU * (fr + (1 - fr) * w.recvSell))).1
        keptUnb := keptUnb + payU * (1 - fr) * (1 - w.recvSell)
        if fundLeft ≤ 1e-9 * fundU0 && endDay > day + 1 then endDay := day + 1
      -- fakes: pay burn + platform cut like any wash volume, add no coverage
      let vFD := if fundLeft > 0 || wantUsd == 0 then vFB + vFI + vFR + vFO else 0
      if vFD > 0 then
        let (pb, ub) := pool.buy (vFD * burnB); pool := pb; burned := burned + ub
        let (pk, uk) := pool.buy (vFD * (1 - burnB) * (1 - cB - sB) * w.keep); pool := pk
        keptUnb := keptUnb + uk
      farmVol := farmVol + vFD
      totVol := totVol + vFD
      cumCounted := cumCounted + vFD
      -- M5 holders: buy toward the tier, then the discount follows what they hold
      if hD > 0 then
        dmCost := dmCost + dsc
        let target := e.holdDays * w.partShare * spend
        let held := holdUnb * pool.price
        let mv := 0.05 * (target - held)
        if mv > 0 then
          let (ph, u) := pool.buy mv; pool := ph; holdUnb := holdUnb + u
        else
          let u := min holdUnb (-mv / pool.price)
          pool := (pool.sell u).1; holdUnb := holdUnb - u
        hf := if target > 0 then min 1 (holdUnb * pool.price / target) else 0
        if hf ≥ 0.99 then tierSeen := true
        if tierSeen && hD * (1 - hf) > holdDrift then holdDrift := hD * (1 - hf)
    spendPrev := spend
    if day + 1 == 270 then usageProg := spend
    if treasU > 0 && e.milestones then
      for _ in [0:4] do
        if nextMile < 4 && cumCounted ≥ miles[nextMile]! then
          nextMile := nextMile + 1
          for j in [0:90] do treasSell := treasSell.modify (day + 1 + j) (· + 0.5 * 0.25 * treasU / 90)
    let minedUsd := realMined * (if e.priceBlind then p0 else pool.price)
    -- earners' dollar income vs a USDC benchmark of the same calls
    let earnUsd := if c.settleUnb then (work - withheld + holders - slice + site) * (pool.price / π) else cashEarn
    let bench := base * (1 - burnB) * (1 - cB * yB)
    earnWin := earnWin.push earnUsd; tgtWin := tgtWin.push bench
    if earnWin.size ≥ 14 then
      let e := (earnWin.extract (earnWin.size - 14) earnWin.size).foldl (· + ·) 0
      let t := (tgtWin.extract (tgtWin.size - 14) tgtWin.size).foldl (· + ·) 0
      if t > 0 && e / t < worst then worst := e / t
    if useSites && day + 1 == days then
      let fT := min foundTop routes
      let fF := hFound * gZ fT / gZ routes * (1 - sCh * gZ (min chal fT) / gZ fT)
      let nR := routes - hFound * fT + chal
      lastRatio := if fF < 1 && hFound * fT > 0 then (fF / (hFound * fT)) / ((1 - fF) / nR) else 0
    if useSites then
      -- income by cohort: launch routes vs everyone after (tail mappers, challengers, contest winners)
      foundTop := min foundTop routes
      let fF := hFound * gZ foundTop / gZ routes * (1 - sCh * gZ (min chal foundTop) / gZ foundTop)
      let inc := work + minedUsd
      incFound := incFound + inc * fF
      incNew := incNew + inc * (1 - fF)
      -- contests on launch routes' sites: a break reopens the site (a live challenger wins it
      -- more often); a challenger with a better pass rate takes it once its record is long enough
      let phi := min chal foundTop / foundTop
      -- a new challenger arrives about every 90 days per slot and needs `trec` days of calls
      -- (30 at a 5% share, 15 at 10%) before its pass rate counts
      let trec := if e.chalBps > 0 then 30 * 500 / e.chalBps.toFloat else 1
      let lam := brk * (phi * (0.5 + 0.5 * w.pOpen) + (1 - phi) * w.pOpen) +
        (if e.chalBps > 0 then phi * w.pBetter / (90 + trec) else 0)
      hFound := hFound * (1 - min 1 lam)
      -- entry and exit follow the frontier: the next site's owner, the next challenger slot
      let tot := work - withheld + (holders - slice) + minedUsd
      let perSite (x : Float) : Float := tot * dZ x / gZ routes
      let mR := perSite routes * (if chal ≥ routes then 1 - sCh else 1) + bFront
      let gR := max (-0.02) (min 0.02 (0.02 * (mR - w.routeCost) / w.routeCost))
      if e.chalBps > 0 then
        let mC := sCh * perSite chal
        let gC := max (-0.02) (min 0.02 (0.02 * (mC - w.routeCost) / w.routeCost))
        chal := max 5 (chal * (1 + gC))
      routes := max 50 (routes * (1 + gR))
      chal := min chal routes
      if dmOn then
        hwMax := max hwMax routes
        hwHist := hwHist.push hwMax
    else
      -- routes grow when a route's work income beats its cost
      let perRoute := (work - withheld + (holders - slice) + minedUsd) / routes
      let margin := (perRoute - w.routeCost) / w.routeCost
      let g := max (-0.02) (min 0.02 (0.02 * margin))
      routes := max 50 (routes * (1 + g))
  let live := (sliceQ.toList.drop (sliceQ.size - min sliceQ.size 30)).foldl (· + ·) 0
  let lockUsd := (pledgeUnb + live + burned + stakeUnb + inv + holdUnb) * pool.price
  return { usageMult := spendEnd / spend0, priceMult := pool.price / p0,
           lockPerUsage := lockUsd / cumUsage, earnerWorst := worst, custDrift := drift,
           stakerShare := if contribTot > 0 then yieldTot / contribTot else 0,
           routesMult := routes / S0, usageEnd := spendEnd,
           farmed := if totVol > 0 then farmVol / totVol else 0, washDays := washDays / days.toFloat,
           newShare := if incFound + incNew > 0 then incNew / (incFound + incNew) else 0,
           newRoutes := if useSites then (routes - hFound * foundTop + chal) / (routes + chal) else 0,
           perRoute := lastRatio,
           cum := cumUsage, dmCost, dmFarm,
           fundOut := if supply > 0 then (fundU0 - fundLeft) / supply else 0,
           fundDry := dmOn && fundU0 > 0 && fundLeft ≤ 1e-9 * fundU0,
           holdDrift, usageProg,
           holdLock := if cumUsage > 0 then holdUnb * pool.price / cumUsage else 0 }

def quant (xs : Array Float) (q : Float) : Float :=
  let s := xs.qsort (· < ·)
  if s.size == 0 then 0 else s[min (s.size - 1) (q * s.size.toFloat).toUInt64.toNat]!

def allCfgs : List Cfg := Id.run do
  let mut out : Array Cfg := #[]
  for su in [false, true] do
    for pf in (if su then [false] else [false, true]) do
      for burn in [0, 200, 500] do
        for slice in [0, 1000] do
          for (cb, sb) in [(6000, 3000), (7000, 2000), (5000, 4000)] do
            for y in [0, 3000] do
              for km in [0, 1, 2, 3] do
                for wh in (if km == 0 then [5000] else [2500, 5000, 10000]) do
                  for cap in (if km == 0 then [false] else [false, true]) do
                    for st in (if km == 0 then [false] else [false, true]) do
                      if !(cap && wh != 5000) then
                        out := out.push (Cfg.mk su pf burn slice km wh cap st y cb sb)
  return out.toList

def Knobs.Cfg.label (c : Cfg) : String :=
  s!"{if c.settleUnb then "pay UNB" else if c.prefund then "pay USDC via UNB" else "pay USDC"}, burn {c.burnBps / 100}%, lock {c.sliceBps / 100}% of holders, split {c.cBps / 100}/{c.sBps / 100}/{100 - c.cBps / 100 - c.sBps / 100}, pledge {if c.pledgeMonths == 0 then "$1 floor" else s!"{c.pledgeMonths} mo"}{if c.pledgeMonths > 0 then (if c.cap then ", capped" else s!", withhold {c.withholdBps / 100}%") else ""}{if c.starter then ", $10 starter" else ""}{if c.yieldBps > 0 then s!", stake yield {c.yieldBps / 100}%" else ""}"

def f2 (x : Float) : String := toString (Float.round (x * 100) / 100)

abbrev Row := Cfg × Float × Float × Float × Float × Float × Float × Float × Float

instance : Inhabited Cfg := ⟨Cfg.mk false false 0 0 0 0 false false 0 0 0⟩
instance : Inhabited Ext := ⟨{}⟩
deriving instance Inhabited for Res
deriving instance Inhabited for World

/-- Map over an array on `nThreads` dedicated threads, keeping order. -/
def nThreads : Nat := 10

def parMap {α β : Type} [Inhabited α] (xs : Array α) (f : α → Array β) : Array β := Id.run do
  let tasks := (List.range nThreads).map fun k =>
    Task.spawn (prio := .dedicated) fun _ => Id.run do
      let mut out : Array (Nat × Array β) := #[]
      for i in [0:xs.size] do
        if i % nThreads == k then out := out.push (i, f xs[i]!)
      return out
  let parts := tasks.map Task.get
  let mut slots : Array (Array β) := Array.replicate xs.size #[]
  for part in parts do
    for (i, ys) in part do slots := slots.set! i ys
  return slots.foldl (· ++ ·) #[]

def phaseA (runs : Nat) (legacy : Bool) (sites : Bool) : IO Unit := do
  let cfgs := allCfgs
  let worlds := ((List.range runs).map mkWorld).toArray
  let e : Ext := { legacy, sites }
  -- conservation cross-check of the proved split on every setting (should print 0)
  let mut bad := 0
  for c in cfgs do
    for p in [0, 1, 7, 99, 10000, 123457, 1000000007] do
      for sh in [false, true] do
        if (split c p sh).total != p then bad := bad + 1
  IO.println s!"settings: {cfgs.length}, worlds per setting: {runs}, conservation mismatches: {bad}"
  let cfgArr := cfgs.toArray
  let rowsOf (c : Cfg) : Row :=
    let rs := worlds.map (sim c e)
    let um := quant (rs.map (·.usageMult)) 0.5
    let pm := quant (rs.map (·.priceMult)) 0.5
    let p10 := quant (rs.map (·.priceMult)) 0.1
    let lk := quant (rs.map (·.lockPerUsage)) 0.5
    let ew := quant (rs.map (·.earnerWorst)) 0.1
    let cd := quant (rs.map (·.custDrift)) 0.9
    let ss := quant (rs.map (·.stakerShare)) 0.5
    let rm := quant (rs.map (·.routesMult)) 0.5
    (c, um, pm, p10, lk, ew, cd, ss, rm)
  let rows : Array Row := parMap cfgArr (fun c => #[rowsOf c])
  let csv := rows.toList.map (fun r =>
    let (c, um, pm, p10, lk, ew, cd, ss, rm) := r
    s!"\"{c.label}\",{gConserves c && gStablePrice c && gOnlyWorkEarns c && gSoloPaid c},{um},{pm},{p10},{lk},{ew},{cd},{ss},{rm}")
  IO.FS.writeFile (if legacy then "results_legacy.csv" else if sites then "results_sites.csv" else "results.csv") ("setting,passes_gates,usage_mult,price_med,price_p10,lock_per_usd,earner_worst_p10,cust_drift_p90,staker_share,routes_mult\n" ++ String.intercalate "\n" csv ++ "\n")
  let gates (c : Cfg) : Bool := gConserves c && gStablePrice c && gOnlyWorkEarns c && gSoloPaid c
  let pass := rows.filter (fun r => gates r.1)
  let fail := rows.filter (fun r => !gates r.1)
  IO.println s!"pass all proof gates: {pass.size}; fail at least one: {fail.size}"
  -- counts of failures per gate
  IO.println s!"  fail stable price (pay in UNB): {(rows.filter (fun r => !gStablePrice r.1)).size}"
  IO.println s!"  fail only-work-earns (stake yield): {(rows.filter (fun r => !gOnlyWorkEarns r.1)).size}"
  IO.println s!"  fail solo builder paid day 1: {(rows.filter (fun r => !gSoloPaid r.1)).size}"
  let showTop (title : String) (xs : Array Row) (n : Nat) : IO Unit := do
    IO.println s!"\n{title}"
    for r in xs.toList.take n do
      let (c, um, pm, p10, lk, ew, cd, ss, rm) := r
      IO.println s!"- {c.label}\n    usage x{f2 um}, routes x{f2 rm}, price x{f2 pm} (p10 x{f2 p10}), locked+burned ${f2 lk} per $ of usage, earner worst 2 wks {f2 (ew*100)}% (p10), customer drift {f2 (cd*100)}% (p90), to stakers {f2 (ss*100)}%"
  let byLock := pass.qsort (fun a b => a.2.2.2.2.1 > b.2.2.2.2.1)
  showTop "TOP by locked+burned per $ of usage (all gates pass):" byLock 8
  let byUsage := pass.qsort (fun a b => a.2.1 > b.2.1)
  showTop "TOP by usage growth (all gates pass):" byUsage 5
  let byPrice := pass.qsort (fun a b => a.2.2.1 > b.2.2.1)
  showTop "TOP by median price (all gates pass):" byPrice 5
  let failPrice := fail.qsort (fun a b => a.2.2.1 > b.2.2.1)
  showTop "Gate-failing settings with the highest median price (for comparison):" failPrice 5
  -- knob marginal effects among passing settings
  IO.println "\nKnob effects (median over passing settings):"
  let med (f : Cfg → Bool) (g : _ → Float) : String :=
    let xs := (pass.filter (fun r => f r.1)).map g
    f2 (quant xs 0.5)
  let knobsList : List (String × (Cfg → Bool)) := [("pledge $1 floor", fun c => c.pledgeMonths == 0), ("pledge 1 mo", fun c => c.pledgeMonths == 1),
                  ("pledge 2 mo", fun c => c.pledgeMonths == 2), ("pledge 3 mo", fun c => c.pledgeMonths == 3),
                  ("burn 0", fun c => c.burnBps == 0), ("burn 2%", fun c => c.burnBps == 200), ("burn 5%", fun c => c.burnBps == 500),
                  ("lock slice 0", fun c => c.sliceBps == 0), ("lock slice 10%", fun c => c.sliceBps == 1000),
                  ("prefund (round trip)", fun c => c.prefund), ("no prefund", fun c => !c.prefund),
                  ("withhold 25%", fun c => c.pledgeMonths > 0 && c.withholdBps == 2500), ("withhold 50%", fun c => c.pledgeMonths > 0 && c.withholdBps == 5000 && !c.cap),
                  ("capped + starter", fun c => c.cap),
                  ("split 60/30/10", fun c => c.cBps == 6000), ("split 70/20/10", fun c => c.cBps == 7000), ("split 50/40/10", fun c => c.cBps == 5000)]
  for (nm, f) in knobsList do
    IO.println s!"  {nm}: usage x{med f (·.2.1)}, price x{med f (·.2.2.1)}, lock ${med f (·.2.2.2.2.1)}/$, routes x{med f (·.2.2.2.2.2.2.2.2)}, earner worst {med f (fun r => r.2.2.2.2.2.1 * 100)}%"

/-! ## Phase B: the reflexive grid on every gate-passing setting.

spark (per world) = real paid $/day on day 365 >= 1.5x the same world, same setting,
with the mining pool off. -/

structure RowB where
  c : Cfg
  e : Ext
  pSpark : Float
  usage : Float
  price : Float
  p10 : Float
  farmed : Float
  wash : Float
  routes : Float
  newShare : Float := 0
  newRoutes : Float := 0
  perRoute : Float := 0
  pLift : Float := 0      -- share of worlds where the pool lifts real usage >= 1.1x
deriving Inhabited

def poolVariants : List (Nat × Bool) := [(0, false), (500, false), (500, true), (1000, false), (1000, true)]

def sparkOf (on off : Array Res) : Float :=
  let n := (List.range on.size).filter (fun i => on[i]!.usageEnd ≥ 1.5 * off[i]!.usageEnd)
  n.length.toFloat / on.size.toFloat

def evalGroup (worlds : Array World) (c : Cfg) (g : Ext) : Array RowB :=
  let off := worlds.map (sim c { g with poolBps := 0 })
  (poolVariants.map fun (pb, hv) =>
    let e := { g with poolBps := pb, halving := hv }
    let rs := if pb == 0 then off else worlds.map (sim c e)
    { c, e, pSpark := sparkOf rs off,
      usage := quant (rs.map (·.usageMult)) 0.5,
      price := quant (rs.map (·.priceMult)) 0.5,
      p10 := quant (rs.map (·.priceMult)) 0.1,
      farmed := quant (rs.map (·.farmed)) 0.5,
      wash := quant (rs.map (·.washDays)) 0.5,
      routes := quant (rs.map (·.routesMult)) 0.5 : RowB }).toArray

def gates (c : Cfg) : Bool := gConserves c && gStablePrice c && gOnlyWorkEarns c && gSoloPaid c

def v49 : Cfg := Cfg.mk false false 0 0 1 5000 false false 0 6000 3000

def phaseB (runs : Nat) : IO Unit := do
  let worlds := ((List.range runs).map mkWorld).toArray
  let base := allCfgs.toArray.filter gates
  let mut groups : Array (Cfg × Ext) := #[]
  for c in base do
    for (ab, av) in [(0, false), (500, false), (500, true), (1000, false), (1000, true)] do
      for ms in [false, true] do
        for sy in [false, true] do
          groups := groups.push (c, { airBps := ab, airVest := av, milestones := ms, antiSybil := sy, sites := false })
  IO.println s!"\nPHASE B: {base.size} gate-passing settings x {groups.size / base.size * 5} new-knob combos = {groups.size * 5} settings, {runs} worlds each"
  let rows := parMap groups (fun (c, g) => evalGroup worlds c g)
  let csv := rows.toList.map (fun r =>
    s!"\"{r.c.label}\",{r.e.poolBps / 100},{if r.e.poolBps == 0 then "none" else if r.e.halving then "halving90" else "flat"},{r.e.antiSybil},{r.e.airBps / 100},{if r.e.airBps == 0 then "none" else if r.e.airVest then "vest90" else "instant"},{if r.e.milestones then "milestones" else "cliff180"},{r.pSpark},{r.usage},{r.price},{r.p10},{r.farmed},{r.wash},{r.routes}")
  IO.FS.writeFile "results_reflexive.csv" ("setting,mining_pool_pct,difficulty,anti_sybil,airdrop_pct,airdrop_unlock,treasury_unlock,p_spark,usage_mult,price_med,price_p10,farmed_share_med,wash_profitable_days_med,routes_mult\n" ++ String.intercalate "\n" csv ++ "\n")
  let line (r : RowB) : String :=
    s!"- {r.c.label} | {r.e.label}\n    P(spark) {f2 (r.pSpark * 100)}%, usage x{f2 r.usage}, price x{f2 r.price} (p10 x{f2 r.p10}), farmed {f2 (r.farmed * 100)}%, wash-profitable days {f2 (r.wash * 100)}%, routes x{f2 r.routes}"
  let ranked := rows.qsort (fun a b => a.pSpark > b.pSpark || (a.pSpark == b.pSpark && a.price > b.price))
  IO.println "\nTOP 10 by P(spark), tie-break median price:"
  for r in ranked.toList.take 10 do IO.println (line r)
  let antiOnRanked := ranked.filter (·.e.antiSybil)
  IO.println "\nTOP 5 with anti-Sybil on:"
  for r in antiOnRanked.toList.take 5 do IO.println (line r)
  let v49rows := rows.filter (fun r => r.c == v49)
  let v49plain := v49rows.filter (fun r => r.e.poolBps == 0 && r.e.airBps == 0 && !r.e.milestones && !r.e.antiSybil)
  IO.println "\nv49 (USDC, 60/30/10, 1-month pledge, withhold 50%, no pool, no airdrop, treasury cliff):"
  for r in v49plain.toList do IO.println (line r)
  let v49best := v49rows.qsort (fun a b => a.pSpark > b.pSpark || (a.pSpark == b.pSpark && a.price > b.price))
  IO.println "v49 base with its best new-knob combos:"
  for r in v49best.toList.take 3 do IO.println (line r)
  -- marginal effects of each new knob
  let mean (xs : Array Float) : Float := if xs.size == 0 then 0 else xs.foldl (· + ·) 0 / xs.size.toFloat
  let eff (nm : String) (sel : RowB → Bool) : IO Unit := do
    let xs := rows.filter sel
    IO.println s!"  {nm} (n={xs.size}): P(spark) mean {f2 (mean (xs.map (·.pSpark)) * 100)}% / best {f2 ((quant (xs.map (·.pSpark)) 0.999) * 100)}%, usage x{f2 (quant (xs.map (·.usage)) 0.5)}, price x{f2 (quant (xs.map (·.price)) 0.5)}, p10 x{f2 (quant (xs.map (·.p10)) 0.5)}, farmed {f2 (quant (xs.map (·.farmed)) 0.5 * 100)}%"
  IO.println "\nNew-knob effects (median over settings; P(spark) mean). Pool rows only where P(spark) needs a pool:"
  eff "pool 0" (fun r => r.e.poolBps == 0)
  eff "pool 5% flat" (fun r => r.e.poolBps == 500 && !r.e.halving)
  eff "pool 5% halving" (fun r => r.e.poolBps == 500 && r.e.halving)
  eff "pool 10% flat" (fun r => r.e.poolBps == 1000 && !r.e.halving)
  eff "pool 10% halving" (fun r => r.e.poolBps == 1000 && r.e.halving)
  let on := fun (r : RowB) => r.e.poolBps > 0
  eff "anti-Sybil off (pool on)" (fun r => on r && !r.e.antiSybil)
  eff "anti-Sybil on (pool on)" (fun r => on r && r.e.antiSybil)
  eff "airdrop 0 (pool on)" (fun r => on r && r.e.airBps == 0)
  eff "airdrop 5% instant (pool on)" (fun r => on r && r.e.airBps == 500 && !r.e.airVest)
  eff "airdrop 5% vest (pool on)" (fun r => on r && r.e.airBps == 500 && r.e.airVest)
  eff "airdrop 10% instant (pool on)" (fun r => on r && r.e.airBps == 1000 && !r.e.airVest)
  eff "airdrop 10% vest (pool on)" (fun r => on r && r.e.airBps == 1000 && r.e.airVest)
  eff "treasury cliff (pool on)" (fun r => on r && !r.e.milestones)
  eff "treasury milestones (pool on)" (fun r => on r && r.e.milestones)
  IO.println "  same knobs, all settings (price effects with and without pool):"
  eff "anti-Sybil off" (fun r => !r.e.antiSybil)
  eff "anti-Sybil on" (fun r => r.e.antiSybil)
  eff "airdrop 0" (fun r => r.e.airBps == 0)
  eff "airdrop 10% instant" (fun r => r.e.airBps == 1000 && !r.e.airVest)
  eff "airdrop 10% vest" (fun r => r.e.airBps == 1000 && r.e.airVest)
  eff "treasury cliff" (fun r => !r.e.milestones)
  eff "treasury milestones" (fun r => r.e.milestones)
  IO.println "  old knobs (pool on):"
  eff "burn 0" (fun r => on r && r.c.burnBps == 0)
  eff "burn 5%" (fun r => on r && r.c.burnBps == 500)
  eff "pledge $1 floor" (fun r => on r && r.c.pledgeMonths == 0)
  eff "pledge 3 mo" (fun r => on r && r.c.pledgeMonths == 3)
  eff "prefund" (fun r => on r && r.c.prefund)
  -- attribution for the top settings and v49: is it the price, or the subsidy?
  IO.println "\nAttribution (same worlds): P(spark) as run | with mined UNB valued at launch price (price channel cut) | with attention off; and P(attention lifts usage 1.5x vs attention off)"
  let probe := (ranked.toList.take 5) ++ (v49best.toList.take 1) ++ v49plain.toList
  for r in probe do
    let off := worlds.map (sim r.c { r.e with poolBps := 0 })
    let on' := worlds.map (sim r.c r.e)
    let blindOn := worlds.map (sim r.c { r.e with priceBlind := true })
    let noAttOn := worlds.map (sim r.c { r.e with attention := false })
    let noAttOff := worlds.map (sim r.c { r.e with attention := false, poolBps := 0 })
    let attLift := sparkOf on' noAttOn
    let sparkIdx := (List.range worlds.size).filter (fun i => on'[i]!.usageEnd ≥ 1.5 * off[i]!.usageEnd)
    let d0s := (sparkIdx.map (fun i => worlds[i]!.d0)).toArray
    let rcs := (sparkIdx.map (fun i => worlds[i]!.routeCost)).toArray
    let priceUp := (sparkIdx.filter (fun i => on'[i]!.priceMult > off[i]!.priceMult)).length
    IO.println s!"- {r.c.label} | {r.e.label}\n    P(spark) {f2 (sparkOf on' off * 100)}% | price-blind {f2 (sparkOf blindOn off * 100)}% | attention off {f2 (sparkOf noAttOn noAttOff * 100)}%; attention lift {f2 (attLift * 100)}%\n    spark worlds: {sparkIdx.length}, median launch demand ${f2 (quant d0s 0.5)}/day (all worlds ${f2 (quant (worlds.map (·.d0)) 0.5)}), median route cost ${f2 (quant rcs 0.5)} (all ${f2 (quant (worlds.map (·.routeCost)) 0.5)}), pool-on price above pool-off in {priceUp} of them"


/-! ## Phase B2: organic difficulty (2026-10-22).

Emission is flat (pool/730 a day, split over paid volume) or organic (a fixed UNB reward per
verified paid call, set at launch to the flat day-0 rate). Halving is gone. New knob: the
challenger share. spark as before: real paid $/day on day 365 >= 1.5x pool off, same world,
same setting (same challenger share). -/

def poolVariants2 : List (Nat × Bool) := [(0, false), (500, false), (500, true), (1000, false), (1000, true)]

def rowOf (c : Cfg) (e : Ext) (rs off : Array Res) : RowB :=
  { c, e, pSpark := sparkOf rs off,
    usage := quant (rs.map (·.usageMult)) 0.5,
    price := quant (rs.map (·.priceMult)) 0.5,
    p10 := quant (rs.map (·.priceMult)) 0.1,
    farmed := quant (rs.map (·.farmed)) 0.5,
    wash := quant (rs.map (·.washDays)) 0.5,
    routes := quant (rs.map (·.routesMult)) 0.5,
    newShare := quant (rs.map (·.newShare)) 0.5,
    newRoutes := quant (rs.map (·.newRoutes)) 0.5,
    perRoute := quant (rs.map (·.perRoute)) 0.5,
    pLift := ((List.range rs.size).filter (fun i => rs[i]!.usageEnd ≥ 1.1 * off[i]!.usageEnd)).length.toFloat / rs.size.toFloat }

def evalGroup2 (worlds : Array World) (c : Cfg) (g : Ext) : Array RowB :=
  let off := worlds.map (sim c { g with poolBps := 0, organic := false })
  (poolVariants2.map fun (pb, og) =>
    let e := { g with poolBps := pb, organic := og }
    let rs := if pb == 0 then off else worlds.map (sim c e)
    rowOf c e rs off).toArray

def emisLabel (e : Ext) : String :=
  if e.poolBps == 0 then "none" else if e.organic then "organic" else "flat"

def phaseB2 (runs : Nat) : IO Unit := do
  let worlds := ((List.range runs).map mkWorld).toArray
  let base := allCfgs.toArray.filter gates
  let mut groups : Array (Cfg × Ext) := #[]
  for c in base do
    for (ab, av) in [(0, false), (500, false), (500, true), (1000, false), (1000, true)] do
      for ms in [false, true] do
        for sy in [false, true] do
          for ch in [0, 500, 1000] do
            groups := groups.push (c, { airBps := ab, airVest := av, milestones := ms, antiSybil := sy, chalBps := ch })
  IO.println s!"\nPHASE B2 (organic difficulty): {base.size} gate-passing settings x {groups.size / base.size * 5} new-knob combos = {groups.size * 5} settings, {runs} worlds each"
  let rows := parMap groups (fun (c, g) => evalGroup2 worlds c g)
  let csv := rows.toList.map (fun r =>
    s!"\"{r.c.label}\",{r.e.poolBps / 100},{emisLabel r.e},{r.e.chalBps / 100},{r.e.antiSybil},{r.e.airBps / 100},{if r.e.airBps == 0 then "none" else if r.e.airVest then "vest90" else "instant"},{if r.e.milestones then "milestones" else "cliff180"},{r.pSpark},{r.usage},{r.price},{r.p10},{r.farmed},{r.wash},{r.routes},{r.newShare},{r.newRoutes},{r.perRoute},{r.pLift}")
  IO.FS.writeFile "results_organic.csv" ("setting,mining_pool_pct,emission,challenger_pct,anti_sybil,airdrop_pct,airdrop_unlock,treasury_unlock,p_spark,usage_mult,price_med,price_p10,farmed_share_med,wash_profitable_days_med,routes_mult,newcomer_income_share_med,newcomer_route_share_med,launch_vs_newcomer_income_per_route_med,p_lift_1_1x\n" ++ String.intercalate "\n" csv ++ "\n")
  let line (r : RowB) : String :=
    s!"- {r.c.label} | {r.e.label}\n    P(spark) {f2 (r.pSpark * 100)}%, usage x{f2 r.usage}, price x{f2 r.price} (p10 x{f2 r.p10}), farmed {f2 (r.farmed * 100)}%, wash-profitable days {f2 (r.wash * 100)}%, routes x{f2 r.routes}, newcomers {f2 (r.newShare * 100)}% of route income on {f2 (r.newRoutes * 100)}% of routes, launch route earns x{f2 r.perRoute} a newcomer's, P(lift>=1.1x) {f2 (r.pLift * 100)}%"
  let ranked := (rows.filter (·.e.poolBps > 0)).qsort (fun a b => a.pSpark > b.pSpark ||
    (a.pSpark == b.pSpark && (a.pLift > b.pLift || (a.pLift == b.pLift && a.price > b.price))))
  IO.println "\nTOP 10 pool-on settings by P(spark), then P(lift>=1.1x), then median price:"
  for r in ranked.toList.take 10 do IO.println (line r)
  IO.println "\nTOP 5 with anti-Sybil on:"
  for r in (ranked.filter (·.e.antiSybil)).toList.take 5 do IO.println (line r)
  IO.println "\nTOP 5 by median price, any pool (all gates pass):"
  for r in (rows.qsort (fun a b => a.price > b.price)).toList.take 5 do IO.println (line r)
  IO.println "\nTOP 5 with organic emission:"
  for r in (ranked.filter (·.e.organic)).toList.take 5 do IO.println (line r)
  let isV49 (r : RowB) (pb : Nat) (og sy : Bool) : Bool :=
    r.c == v49 && r.e.poolBps == pb && r.e.organic == og && r.e.antiSybil == sy && r.e.airBps == 0 && !r.e.milestones
  IO.println "\nv49 (USDC, 60/30/10, 1-month pledge, withhold 50%; no airdrop, treasury cliff):"
  for (pb, og, sy) in [(0, false, false), (1000, false, true), (1000, true, true), (500, true, true)] do
    for r in (rows.filter (fun r => isV49 r pb og sy)).toList do IO.println (line r)
  let v49best := (rows.filter (·.c == v49)).qsort (fun a b => a.pSpark > b.pSpark || (a.pSpark == b.pSpark && a.price > b.price))
  IO.println "v49 base with its best new-knob combos:"
  for r in v49best.toList.take 3 do IO.println (line r)
  -- marginal effects
  let mean (xs : Array Float) : Float := if xs.size == 0 then 0 else xs.foldl (· + ·) 0 / xs.size.toFloat
  let eff (nm : String) (sel : RowB → Bool) : IO Unit := do
    let xs := rows.filter sel
    IO.println s!"  {nm} (n={xs.size}): P(spark) mean {f2 (mean (xs.map (·.pSpark)) * 100)}% / best {f2 ((quant (xs.map (·.pSpark)) 0.999) * 100)}%, usage x{f2 (quant (xs.map (·.usage)) 0.5)}, price x{f2 (quant (xs.map (·.price)) 0.5)}, p10 x{f2 (quant (xs.map (·.p10)) 0.5)}, farmed {f2 (quant (xs.map (·.farmed)) 0.5 * 100)}%, newcomer income {f2 (quant (xs.map (·.newShare)) 0.5 * 100)}%, launch/newcomer per route x{f2 (quant (xs.map (·.perRoute)) 0.5)}, P(lift>=1.1x) mean {f2 (mean (xs.map (·.pLift)) * 100)}%"
  IO.println "\nNew-knob effects (median over settings; P(spark) mean):"
  eff "pool 0" (fun r => r.e.poolBps == 0)
  eff "pool 5% flat" (fun r => r.e.poolBps == 500 && !r.e.organic)
  eff "pool 5% organic" (fun r => r.e.poolBps == 500 && r.e.organic)
  eff "pool 10% flat" (fun r => r.e.poolBps == 1000 && !r.e.organic)
  eff "pool 10% organic" (fun r => r.e.poolBps == 1000 && r.e.organic)
  for ch in [0, 500, 1000] do
    eff s!"challengers {ch / 100}% (all)" (fun r => r.e.chalBps == ch)
  for ch in [0, 500, 1000] do
    eff s!"challengers {ch / 100}% (pool on)" (fun r => r.e.poolBps > 0 && r.e.chalBps == ch)
  for ch in [0, 500, 1000] do
    eff s!"challengers {ch / 100}% (10% organic)" (fun r => r.e.poolBps == 1000 && r.e.organic && r.e.chalBps == ch)
  let on := fun (r : RowB) => r.e.poolBps > 0
  eff "anti-Sybil off (pool on)" (fun r => on r && !r.e.antiSybil)
  eff "anti-Sybil on (pool on)" (fun r => on r && r.e.antiSybil)
  eff "anti-Sybil off (organic)" (fun r => on r && r.e.organic && !r.e.antiSybil)
  eff "anti-Sybil on (organic)" (fun r => on r && r.e.organic && r.e.antiSybil)
  eff "airdrop 0 (pool on)" (fun r => on r && r.e.airBps == 0)
  eff "airdrop 10% instant (pool on)" (fun r => on r && r.e.airBps == 1000 && !r.e.airVest)
  eff "airdrop 10% vest (pool on)" (fun r => on r && r.e.airBps == 1000 && r.e.airVest)
  eff "treasury cliff (all)" (fun r => !r.e.milestones)
  eff "treasury milestones (all)" (fun r => r.e.milestones)
  eff "burn 0 (pool on)" (fun r => on r && r.c.burnBps == 0)
  eff "burn 5% (pool on)" (fun r => on r && r.c.burnBps == 500)
  eff "pledge 1 mo (all)" (fun r => r.c.pledgeMonths == 1)
  eff "pledge 3 mo (all)" (fun r => r.c.pledgeMonths == 3)
  -- probes: attribution and world-parameter sensitivity, same worlds
  let byKey := fun (c : Cfg) (pb : Nat) (og sy : Bool) (ch : Nat) =>
    (rows.filter (fun r => r.c == c && r.e.poolBps == pb && r.e.organic == og && r.e.antiSybil == sy &&
      r.e.airBps == 0 && !r.e.milestones && r.e.chalBps == ch)).toList
  let probe := (ranked.toList.take 3) ++ (ranked.filter (·.e.organic)).toList.take 1 ++
    byKey v49 0 false false 0 ++ byKey v49 0 false false 500 ++ byKey v49 0 false false 1000 ++
    byKey v49 1000 false true 0 ++ byKey v49 1000 false true 500 ++ byKey v49 1000 false true 1000 ++
    byKey v49 1000 true true 0 ++ byKey v49 1000 true true 1000
  IO.println "\nProbes (same worlds). Each line: P(spark), price med (p10), farmed, newcomer income share / route share."
  let probeLine (c : Cfg) (e : Ext) : String :=
    let off := worlds.map (sim c { e with poolBps := 0, organic := false })
    let rs := if e.poolBps == 0 then off else worlds.map (sim c e)
    let r := rowOf c e rs off
    s!"P(spark) {f2 (r.pSpark * 100)}%, P(lift>=1.1x) {f2 (r.pLift * 100)}%, usage x{f2 r.usage}, price x{f2 r.price} (p10 x{f2 r.p10}), farmed {f2 (r.farmed * 100)}%, newcomers {f2 (r.newShare * 100)}% of income, launch route x{f2 r.perRoute}"
  let jobs : Array (Nat × String × Ext) := Id.run do
    let mut out := #[]
    for i in [0:probe.length] do
      let r := probe[i]!
      out := out.push (i, "as run", r.e)
      out := out.push (i, "price-blind (mined UNB at launch price)", { r.e with priceBlind := true })
      out := out.push (i, "attention off", { r.e with attention := false })
      if r.e.organic then out := out.push (i, "organic rate capped at wash bound", { r.e with orgCap := true })
      if !r.e.organic && r.e.poolBps > 0 then out := out.push (i, "same pool, organic emission", { r.e with organic := true })
      if r.e.organic then out := out.push (i, "same pool, flat emission", { r.e with organic := false })
      for cm in [3.0, 5.0] do out := out.push (i, s!"coverage cap {cm}x", { r.e with capMult := cm })
      for b in [0.001, 0.005, 0.02] do out := out.push (i, s!"break rate {b}/site/day", { r.e with brkOver := b })
      out := out.push (i, "break rate 0", { r.e with brkOver := 0.0 })
      for a in [1.1, 1.5, 2.0] do out := out.push (i, s!"Zipf exponent {a}", { r.e with zipfOver := a })
    return out
  let outs := parMap jobs (fun (i, nm, e) => #[(i, nm, probeLine probe[i]!.c e)])
  for i in [0:probe.length] do
    let r := probe[i]!
    IO.println s!"- {r.c.label} | {r.e.label}"
    for (j, nm, txt) in outs do
      if j == i then IO.println s!"    {nm}: {txt}"

/-! ## Phase D: token mechanisms aimed at demand (2026-10-24).

Each variant against the same worlds with the variant off. Lasting lift = real paid $/day on
day 365 (95 days after token programs stop on day 270) >= 1.5x (and >= 1.1x) the same world
without it. Cost per $1 = demand-fund $ paid (at payout price) + holder discounts, over the
extra cumulative real paid usage of the year. -/

structure DVar where
  name : String
  mech : String
  ext : Ext
  rpc : Float        -- UNB reward per $ one call can collect (wash bound check, Knobs P12)
  disc : Float := 0  -- holder discount (lowers the bound, P13)
deriving Inhabited

structure RowD where
  base : String
  v : DVar
  pL15 : Float
  pL11 : Float
  multMed : Float
  multP90 : Float
  multProg : Float
  priceMed : Float
  priceRatio : Float
  p10 : Float
  farmShare : Float
  costMed : Float
  costAgg : Float
  fundOut : Float
  dry : Float
  drift : Float
  holdLock : Float
  washSafe : Bool
deriving Inhabited

def dec : Cfg := Cfg.mk false false 0 0 3 2500 false false 0 6000 3000

/-- Apply a variant's demand knobs on top of a base `Ext` (keeps the base's pool, challengers, anti-Sybil). -/
def withD (b d : Ext) : Ext :=
  { b with bounty := d.bounty, bountyFix := d.bountyFix, bountyGate := d.bountyGate, integG := d.integG, rebate := d.rebate, optIn := d.optIn, optUnb := d.optUnb,
           optBonus := d.optBonus, hold := d.hold, holdDays := d.holdDays, antiFarm := d.antiFarm,
           progEnd := d.progEnd, fundBps := d.fundBps, priors := d.priors, capMult := d.capMult }

def combine (a b : DVar) : DVar :=
  let x := a.ext
  let y := b.ext
  let e : Ext := { x with bounty := x.bounty + y.bounty, bountyFix := x.bountyFix + y.bountyFix,
                          bountyGate := x.bountyGate || y.bountyGate, integG := x.integG + y.integG,
                          rebate := x.rebate + y.rebate, optIn := x.optIn || y.optIn,
                          optUnb := x.optUnb + y.optUnb, optBonus := x.optBonus + y.optBonus,
                          hold := x.hold + y.hold, holdDays := max x.holdDays y.holdDays,
                          antiFarm := x.antiFarm && y.antiFarm }
  { name := s!"{a.name} + {b.name}", mech := s!"{a.mech}+{b.mech}", ext := e,
    rpc := a.rpc + b.rpc, disc := a.disc + b.disc }

def dVars : List DVar := Id.run do
  let mut out : List DVar := []
  for af in [true, false] do
    let tag := if af then "" else " (no anti-farm)"
    for m in [0.05, 0.10, 0.25, 0.5, 1.0] do
      out := out ++ [{ name := s!"bounty match {f2 (m*100)}%{tag}", mech := "M1 bounty", ext := { bounty := m, antiFarm := af }, rpc := m }]
    for fx in [0.02, 0.05, 0.2] do
      out := out ++ [{ name := s!"fixed bounty ${f2 fx}/tail site/day, {if af then "gated at the wash bound" else "ungated, no anti-farm"}", mech := "M1 bounty",
                       ext := { bountyFix := fx, bountyGate := af, antiFarm := af }, rpc := if af then 0 else 1 }]
    for g in [0.05, 0.10, 0.2, 0.4] do
      out := out ++ [{ name := s!"integrator grant {f2 (g*100)}%{tag}", mech := "M2 integrator", ext := { integG := g, antiFarm := af }, rpc := g }]
    for r in [1.0, 5.0, 20.0] do
      out := out ++ [{ name := s!"rebate first ${f2 r}{tag}", mech := "M3 rebate", ext := { rebate := r, antiFarm := af }, rpc := 1.0 }]
    for b in [0.05, 0.10, 0.25] do
      out := out ++ [{ name := s!"site opt-in + UNB bonus {f2 (b*100)}%{tag}", mech := "M4 opt-in", ext := { optIn := true, optBonus := b, antiFarm := af }, rpc := b }]
  for fx in [0.02, 0.05, 0.2] do
    out := out ++ [{ name := s!"fixed bounty ${f2 fx}/tail site/day, ungated, review on", mech := "M1 bounty",
                     ext := { bountyFix := fx, bountyGate := false, antiFarm := true }, rpc := 1 }]
  out := out ++ [{ name := "site opt-in, escrow in USDC only (no token)", mech := "M4 opt-in", ext := { optIn := true }, rpc := 0 }]
  out := out ++ [{ name := "site opt-in, half the escrow in UNB at par", mech := "M4 opt-in", ext := { optIn := true, optUnb := 0.5 }, rpc := 0 }]
  for d in [0.05, 0.10] do
    for hd in [30.0, 90.0] do
      out := out ++ [{ name := s!"hold-to-discount {f2 (d*100)}% for {f2 hd} days of spend held", mech := "M5 hold", ext := { hold := d, holdDays := hd }, rpc := 0, disc := d }]
  return out

def evalD (worlds : Array World) (bname : String) (c : Cfg) (b : Ext) (v : DVar) : RowD :=
  let off := worlds.map (sim c b)
  let on := worlds.map (sim c (withD b v.ext))
  let n := worlds.size.toFloat
  let idx := List.range worlds.size
  let cnt (f : Nat → Bool) : Float := (idx.filter f).length.toFloat / n
  let ratio := (idx.map fun i => if off[i]!.usageEnd > 0 then on[i]!.usageEnd / off[i]!.usageEnd else 1).toArray
  let ratioP := (idx.map fun i => if off[i]!.usageProg > 0 then on[i]!.usageProg / off[i]!.usageProg else 1).toArray
  let pr := (idx.map fun i => on[i]!.priceMult / off[i]!.priceMult).toArray
  let cost := (idx.map fun i =>
    let dU := on[i]!.cum - off[i]!.cum
    if on[i]!.dmCost ≤ 0 then 0 else if dU > 0 then on[i]!.dmCost / dU else 1e9).toArray
  let sumC := on.foldl (fun a r => a + r.dmCost) 0
  let sumF := on.foldl (fun a r => a + r.dmFarm) 0
  let sumD := (idx.map fun i => on[i]!.cum - off[i]!.cum).foldl (· + ·) 0
  let wc := (1 - c.burnBps.toFloat / 10000) * (1 - (c.cBps + c.sBps).toFloat / 10000) + c.burnBps.toFloat / 10000
  let poolR := if b.poolBps > 0 then 1 else 0   -- a live mining pool also pays per call; its own bound is checked in phase B2
  { base := bname, v, pL15 := cnt (fun i => on[i]!.usageEnd ≥ 1.5 * off[i]!.usageEnd),
    pL11 := cnt (fun i => on[i]!.usageEnd ≥ 1.1 * off[i]!.usageEnd),
    multMed := quant ratio 0.5, multP90 := quant ratio 0.9, multProg := quant ratioP 0.5,
    priceMed := quant (on.map (·.priceMult)) 0.5, priceRatio := quant pr 0.5, p10 := quant (on.map (·.priceMult)) 0.1,
    farmShare := if sumC > 0 then sumF / sumC else 0,
    costMed := quant cost 0.5, costAgg := if sumD > 0 then sumC / sumD else 1e9,
    fundOut := quant (on.map (·.fundOut)) 0.5, dry := cnt (fun i => on[i]!.fundDry),
    drift := quant (on.map (·.holdDrift)) 1.0, holdLock := quant (on.map (·.holdLock)) 0.5,
    washSafe := v.rpc + v.disc ≤ wc + 1e-9 && (poolR == 0 || v.disc == 0) }

def fmtCost (x : Float) : String := if x ≥ 1e8 then "n/a (no gain)" else s!"${f2 x}"

def lineD (r : RowD) : String :=
  s!"- [{r.base}] {r.v.mech} | {r.v.name}\n    lasting lift P(>=1.5x) {f2 (r.pL15*100)}%, P(>=1.1x) {f2 (r.pL11*100)}%, usage x{f2 r.multMed} med (p90 x{f2 r.multP90}; while running x{f2 r.multProg}), price x{f2 r.priceMed} (vs off x{f2 r.priceRatio}, p10 x{f2 r.p10}), farmed/related {f2 (r.farmShare*100)}% of rewards, cost per $1 new usage {fmtCost r.costMed} med / {fmtCost r.costAgg} pooled, fund used {f2 (r.fundOut*100)}% of supply (dry in {f2 (r.dry*100)}% of worlds), holder price drift max {f2 (r.drift*100)}%, held for discount ${f2 r.holdLock}/$ usage, wash-safe {r.washSafe}"

def csvD (r : RowD) : String :=
  s!"\"{r.base}\",\"{r.v.mech}\",\"{r.v.name}\",{r.v.ext.antiFarm},{r.pL15},{r.pL11},{r.multMed},{r.multP90},{r.multProg},{r.priceMed},{r.priceRatio},{r.p10},{r.farmShare},{r.costMed},{r.costAgg},{r.fundOut},{r.dry},{r.drift},{r.holdLock},{r.washSafe}"

def better (a b : RowD) : Bool :=
  a.pL11 > b.pL11 || (a.pL11 == b.pL11 && (a.multMed > b.multMed || (a.multMed == b.multMed && a.costMed < b.costMed)))

def phaseD (runs : Nat) : IO Unit := do
  let worlds := ((List.range runs).map mkWorld).toArray
  let bases : List (String × Cfg × Ext) :=
    [("decided 22 Oct, no pool", dec, {}),
     ("decided 22 Oct + mining pool 10% flat, chal 10%, anti-Sybil", dec, { poolBps := 1000, antiSybil := true, chalBps := 1000 })]
  IO.println s!"PHASE D (demand mechanisms): {dVars.length} variants x {bases.length} bases, {runs} worlds; base gates pass: {gates dec}"
  let jobs : Array (Nat × DVar) := Id.run do
    let mut out := #[]
    for bi in [0:bases.length] do
      for v in dVars do out := out.push (bi, v)
    return out
  let evalJob := fun ((bi, v) : Nat × DVar) =>
    let (bn, c, b) := bases[bi]!
    #[evalD worlds bn c b v]
  let rows := parMap jobs evalJob
  -- best per mechanism (anti-farm on, decided base, no pool), then every pair of them
  let b0 := rows.filter (fun r => r.base == (bases[0]!).1 && r.v.ext.antiFarm)
  let mechs := ["M1 bounty", "M2 integrator", "M3 rebate", "M4 opt-in", "M5 hold"]
  let bests : List RowD := mechs.filterMap fun m =>
    let xs := (b0.filter (fun r => r.v.mech == m && r.v.rpc + r.v.disc > 0)).qsort better
    xs[0]?
  IO.println "\nBest token variant per mechanism (anti-farm on, decided base):"
  for r in bests do IO.println (lineD r)
  let pairs : List (DVar × DVar) := Id.run do
    let mut out := []
    for i in [0:bests.length] do
      for j in [i+1:bests.length] do out := out ++ [(bests[i]!.v, bests[j]!.v)]
    return out
  -- wash-safe designs: the rewards one call can stack stay within the 10% bound (Knobs P12)
  let ig10 : DVar := { name := "integrator grant 10%", mech := "M2 integrator", ext := { integG := 0.10 }, rpc := 0.10 }
  let ig5 : DVar := { name := "integrator grant 5%", mech := "M2 integrator", ext := { integG := 0.05 }, rpc := 0.05 }
  let esc : DVar := { name := "site opt-in, escrow in USDC only (no token)", mech := "M4 opt-in", ext := { optIn := true }, rpc := 0 }
  let ob5 : DVar := { name := "site opt-in + UNB bonus 5%", mech := "M4 opt-in", ext := { optIn := true, optBonus := 0.05 }, rpc := 0.05 }
  let safe : List DVar := [combine ig10 esc, combine ig5 ob5]
  let cjobs : Array (Nat × DVar) := Id.run do
    let mut out := #[]
    for bi in [0:bases.length] do
      for (a, b) in pairs do out := out.push (bi, combine a b)
      for v in safe do out := out.push (bi, v)
    return out
  let crows := parMap cjobs evalJob
  let all := rows ++ crows
  IO.FS.writeFile "results_demand.csv" ("base,mechanism,variant,anti_farm,p_lasting_1_5x,p_lasting_1_1x,usage_mult_med,usage_mult_p90,usage_mult_while_running,price_med,price_vs_off_med,price_p10,farmed_share_of_rewards,cost_per_new_usd_med,cost_per_new_usd_pooled,fund_used_share_of_supply_med,fund_dry_share,holder_price_drift_max,hold_lock_per_usd,wash_safe\n" ++ String.intercalate "\n" (all.toList.map csvD) ++ "\n")
  for (bn, _, _) in bases do
    IO.println s!"\n== {bn} =="
    for r in all.toList do
      if r.base == bn then IO.println (lineD r)
  let comb0 := (crows.filter (fun r => r.base == (bases[0]!).1 && r.v.mech.length > 0 && !(safe.any (·.name == r.v.name)))).qsort better
  IO.println "\nCombos ranked (decided base):"
  for r in comb0.toList do IO.println (lineD r)
  -- robustness: best per mechanism and the best combo across every gate-passing setting, 200 worlds
  let rw := worlds.extract 0 (min 200 worlds.size)
  let cfgs := allCfgs.toArray.filter gates
  let top : List DVar := bests.map (·.v) ++ (comb0.toList.take 1).map (·.v) ++ [ig10, esc] ++ safe
  let rjobs : Array (Nat × Nat) := Id.run do
    let mut out := #[]
    for k in [0:top.length] do
      for ci in [0:cfgs.size] do out := out.push (k, ci)
    return out
  let rrows := parMap rjobs (fun (k, ci) => #[(k, evalD rw "any" cfgs[ci]! {} top[k]!)])
  IO.println s!"\nRobustness over all {cfgs.size} gate-passing settings (pool off, {rw.size} worlds): mean P(>=1.1x), mean P(>=1.5x), median usage x, median cost per $1, share of settings with P(>=1.1x) >= 10%"
  let mean (xs : Array Float) : Float := if xs.size == 0 then 0 else xs.foldl (· + ·) 0 / xs.size.toFloat
  for k in [0:top.length] do
    let xs := (rrows.filter (·.1 == k)).map (·.2)
    IO.println s!"- {top[k]!.name}: P(>=1.1x) {f2 (mean (xs.map (·.pL11)) * 100)}%, P(>=1.5x) {f2 (mean (xs.map (·.pL15)) * 100)}%, usage x{f2 (quant (xs.map (·.multMed)) 0.5)}, cost {fmtCost (quant (xs.map (·.costMed)) 0.5)}, settings >=10%: {f2 ((xs.filter (·.pL11 ≥ 0.1)).size.toFloat / xs.size.toFloat * 100)}%"
  -- probes on the decided base: priors, coverage, program length, fund size, anti-farm off
  let probes : List (String × (Ext → Ext)) :=
    [("as run", id), ("pessimistic priors", fun e => { e with priors := -1 }), ("optimistic priors", fun e => { e with priors := 1 }),
     ("coverage cap 5x", fun e => { e with capMult := 5 }), ("never stops (runs all year)", fun e => { e with progEnd := 365 }),
     ("fund 2% of supply", fun e => { e with fundBps := 200 }), ("fund 10% of supply", fun e => { e with fundBps := 1000 }),
     ("anti-farm off", fun e => { e with antiFarm := false })]
  let pjobs : Array (Nat × Nat) := Id.run do
    let mut out := #[]
    for k in [0:top.length] do
      for pi in [0:probes.length] do out := out.push (k, pi)
    return out
  let prows := parMap pjobs (fun (k, pi) =>
    let v := top[k]!
    let pv := { v with ext := (probes[pi]!).2 { v.ext with capMult := 2 } }
    -- the coverage probe must move the base too, so the off-world shares the cap
    let b : Ext := if (probes[pi]!).1 == "coverage cap 5x" then { capMult := 5 } else {}
    #[(k, pi, evalD worlds "decided 22 Oct, no pool" dec b pv)])
  IO.println "\nProbes (decided base, same worlds):"
  for k in [0:top.length] do
    IO.println s!"- {top[k]!.name}"
    for (k', pi, r) in prows do
      if k' == k then
        IO.println s!"    {(probes[pi]!).1}: P(>=1.5x) {f2 (r.pL15*100)}%, P(>=1.1x) {f2 (r.pL11*100)}%, usage x{f2 r.multMed} (running x{f2 r.multProg}), price vs off x{f2 r.priceRatio}, farmed {f2 (r.farmShare*100)}%, cost {fmtCost r.costMed} med / {fmtCost r.costAgg} pooled, dry {f2 (r.dry*100)}%"

def debugD (runs : Nat) : IO Unit := do
  for i in [0:runs] do
    let w := mkWorld i
    let off := sim dec {} w
    let h := sim dec { hold := 0.1, holdDays := 90 } w
    IO.println s!"{i} d0 {f2 w.d0} depth {f2 w.depth} part {f2 w.partShare} | price off x{f2 off.priceMult} hold x{f2 h.priceMult} | lock/usage {f2 h.holdLock} cum ${f2 off.cum} | lockPerUsage off {f2 off.lockPerUsage} on {f2 h.lockPerUsage}"

def debugDump (runs : Nat) : IO Unit := do
  for i in [0:runs] do
    let w := mkWorld i
    let off := sim v49 {} w
    let on := sim v49 { poolBps := 1000, antiSybil := true } w
    let org := sim v49 { poolBps := 1000, antiSybil := true, organic := true } w
    let old := sim v49 { sites := false } w
    let oldOn := sim v49 { sites := false, poolBps := 1000, antiSybil := true } w
    IO.println s!"{i} d0 {f2 w.d0} rc {f2 (w.routeCost*100)}c a {f2 w.zipf} | sites: routes off/flat/org x{f2 off.routesMult}/{f2 on.routesMult}/{f2 org.routesMult} usage ${f2 off.usageEnd}/{f2 on.usageEnd}/{f2 org.usageEnd} | v1: routes x{f2 old.routesMult}/{f2 oldOn.routesMult} usage ${f2 old.usageEnd}/{f2 oldOn.usageEnd}"

def main (args : List String) : IO Unit := do
  let runs := (args.head? >>= String.toNat?).getD 48
  if args.contains "--debug" then
    debugDump runs
    return
  if args.contains "--dbgd" then
    debugD runs
    return
  if args.contains "--demand" then
    phaseD runs
    return
  if args.contains "--sites-only" then
    phaseA runs false true
    return
  let legacy := args.contains "--legacy"
  let v1 := args.contains "--v1"   -- the previous reflexive model (no site market), old file names
  phaseA runs legacy (!v1)
  if !legacy && !args.contains "--no-reflexive" then
    if v1 then phaseB runs else phaseB2 runs
