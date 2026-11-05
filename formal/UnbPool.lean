/-
  Stake earns a share of each route's fees, on chain (spec §71, adopted by
  the owner 31 October 2026).

  Picks stay by results (R5.17); no pick reads stake (R5.21). For each
  claimed passed line, Settlement pays the serving entry's wallet
  `entry_share` (70%, rounded down) of the contributor share `c` and adds the
  rest to the route's pool (R6.25). The pool is paid to the stake assigned to
  the route, pro rata, through a running sum per route (R6.26), counting only
  wallets with an entry there past the gate (R6.27). With no counted stake on
  the route, the serving entry is paid all of `c`.

  Proved for every input: the split conserves `c`; the entry is paid at least
  70% of it less one unit; with no stake the entry is paid all of it; the
  stakers together are never paid more than the pool, whether paid exactly or
  through the contract's fixed-point accumulator; stake that hasn't passed the
  gate earns nothing; no wallet is paid more than `c` on a line, so paying
  your own route still loses money; and a fraud forfeit takes every route's
  stake with the bond.

  Spec §85 (owner, 2 November 2026): the bond is stake only, from zero, with
  no price. The last section proves that a new bond is zero, that a forfeit
  takes exactly the stake, that no stake earns nothing from a pool, that
  splitting stake across identities earns no more, and that withholding stakes
  half of every claim with no cap. `wave_never_raises_base` and
  `fall_lowers_fill` (the retired base price, R6.10) are history.

  Check:  sh formal/run_mc.sh   (imports UnbEconomy; Lean 4 core only)
-/
import UnbEconomy

namespace UnbPool

/-- The serving entry's part of a contributor share `c`: 7000 bps, rounded down. -/
def entryPart (c : Nat) : Nat := c * 7000 / 10000

/-- The route pool's part: the rest of `c`, so rounding never loses a unit. -/
def poolPart (c : Nat) : Nat := c - entryPart c

/-- A staker's exact pro-rata part of a pool `P`, for counted stake `s` of a
route total `S`. -/
def payout (P s S : Nat) : Nat := if S = 0 then 0 else P * s / S

/-- Stake counts only once its wallet's entry on the route has passed the gate. -/
def counted (qualified : Bool) (s : Nat) : Nat := if qualified then s else 0

/-- What one wallet is paid on one line: its entry part if it served, and its
pool part through its counted stake `s` of the route's total `S`. With no
counted stake on the route, the serving entry takes the pool part too. -/
def linePay (c s S : Nat) (served : Bool) : Nat :=
  (if served then entryPart c else 0) +
  (if S = 0 then (if served then poolPart c else 0) else poolPart c * s / S)

/-- The contract's accumulator: `acc = P·K / S` per unit of stake, `K` the
fixed-point scale; a staker is paid `s·acc / K`. -/
def accPay (P s S K : Nat) : Nat := s * (P * K / S) / K

theorem entryPart_le (c : Nat) : entryPart c ≤ c := by
  unfold entryPart; omega

/-- **The split conserves the contributor share** (R6.25). -/
theorem pool_split_conserves (c : Nat) : entryPart c + poolPart c = c := by
  have := entryPart_le c
  unfold poolPart; omega

/-- The entry is paid 70% of `c`, short by under one unit of rounding. -/
theorem entry_share_at_least (c : Nat) : 7000 * c < 10000 * entryPart c + 10000 := by
  unfold entryPart; omega

/-- **With no counted stake on the route, the serving entry is paid all of `c`.** -/
theorem no_stake_all_to_entry (c : Nat) : linePay c 0 0 true = c := by
  unfold linePay
  simp only [ite_true]
  exact pool_split_conserves c

/-- **Stake that hasn't passed the gate earns nothing** (R6.27). -/
theorem ungated_earns_nothing (P s S : Nat) : payout P (counted false s) S = 0 := by
  unfold payout counted
  split <;> simp

theorem sum_zeros (xs : List Nat) : (xs.map (fun _ => 0)).sum = 0 := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp [ih]

theorem div_add_div_le (a b d : Nat) : a / d + b / d ≤ (a + b) / d := by
  rcases Nat.eq_zero_or_pos d with h | h
  · subst h; simp
  · apply (Nat.le_div_iff_mul_le h).2
    rw [Nat.add_mul]
    exact Nat.add_le_add (Nat.div_mul_le_self a d) (Nat.div_mul_le_self b d)

/-- Summing rounded-down parts never beats rounding the sum down. -/
theorem sum_div_le (xs : List Nat) (d : Nat) :
    (xs.map (· / d)).sum ≤ xs.sum / d := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons]
    exact Nat.le_trans (Nat.add_le_add_left ih _) (div_add_div_le x xs.sum d)

theorem sum_mul_left (P : Nat) (xs : List Nat) :
    (xs.map (P * ·)).sum = P * xs.sum := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp only [List.map_cons, List.sum_cons, ih, Nat.mul_add]

theorem sum_mul_right (A : Nat) (xs : List Nat) :
    (xs.map (· * A)).sum = xs.sum * A := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp only [List.map_cons, List.sum_cons, ih, Nat.add_mul]

/-- **The stakers together are never paid more than the pool** (R6.26): for any
stakes summing to the route's total, exact pro-rata parts add up to at most `P`. -/
theorem pool_payouts_within_pool (P : Nat) (ss : List Nat) :
    (ss.map (fun s => payout P s ss.sum)).sum ≤ P := by
  unfold payout
  by_cases h : ss.sum = 0
  · simp [h, sum_zeros]
  · simp only [h, ite_false]
    have e : (ss.map (fun s => P * s / ss.sum)) = ((ss.map (P * ·)).map (· / ss.sum)) := by
      simp [List.map_map, Function.comp_def]
    rw [e]
    refine Nat.le_trans (sum_div_le _ _) ?_
    rw [sum_mul_left]
    exact Nat.le_of_eq (Nat.mul_div_cancel P (Nat.pos_of_ne_zero h))

/-- **The accumulator never pays out more than the pool**: paid as
`s·⌊P·K/S⌋ / K`, the way the contract does it, the stakers together are paid
at most `P`, for every fixed-point scale `K`. -/
theorem acc_payouts_within_pool (P K : Nat) (ss : List Nat) :
    (ss.map (fun s => accPay P s ss.sum K)).sum ≤ P := by
  unfold accPay
  rcases Nat.eq_zero_or_pos K with hK | hK
  · subst hK; simp [sum_zeros]
  have e : (ss.map (fun s => s * (P * K / ss.sum) / K)) =
      ((ss.map (· * (P * K / ss.sum))).map (· / K)) := by
    simp [List.map_map, Function.comp_def]
  rw [e]
  refine Nat.le_trans (sum_div_le _ _) ?_
  rw [sum_mul_right]
  apply Nat.div_le_of_le_mul
  rw [Nat.mul_comm K P]
  exact Nat.mul_div_le (P * K) ss.sum

theorem poolShare_le (c s S : Nat) (hs : s ≤ S) : poolPart c * s / S ≤ poolPart c := by
  apply Nat.div_le_of_le_mul
  rw [Nat.mul_comm S]
  exact Nat.mul_le_mul_left _ hs

/-- **No wallet is paid more than the contributor share on a line**, whatever it
served or staked. -/
theorem line_pays_wallet_at_most_contrib (c s S : Nat) (served : Bool) (hs : s ≤ S) :
    linePay c s S served ≤ c := by
  have hc := pool_split_conserves c
  have hp := poolShare_le c s S hs
  unfold linePay
  cases served <;> by_cases h : S = 0 <;> simp [h] <;> omega

/-- **Paying your own route still loses money** with the pool: on a fake fetch
of price `p ≥ 1`, the most any wallet takes back from the contributor share is
under the price (the site, platform and burn shares are lost as before). -/
theorem wash_pool_never_free (p s S : Nat) (served : Bool) (hs : s ≤ S) (hp : 1 ≤ p) :
    linePay (Unb.contribShare p) s S served < p := by
  have := line_pays_wallet_at_most_contrib (Unb.contribShare p) s S served hs
  unfold Unb.contribShare at this ⊢
  omega

/-- A wallet's base price after an epoch close at `current`: the lowest bond
price since it joined (R6.10). Withholding fills the bond to it (R6.8, R6.9). -/
def basePrice (joined current : Nat) : Nat := min joined current

/-- The base price after a run of epoch closes. -/
def baseRun (joined : Nat) (closes : List Nat) : Nat := closes.foldl basePrice joined

/-- **A wave of joins never raises what an existing wallet must fill**: over
any run of epoch closes, its base price is at most its join price. -/
theorem wave_never_raises_base (joined : Nat) (closes : List Nat) :
    baseRun joined closes ≤ joined := by
  unfold baseRun
  induction closes generalizing joined with
  | nil => simp
  | cons c cs ih =>
    simp only [List.foldl_cons]
    exact Nat.le_trans (ih _) (by unfold basePrice; omega)

/-- **A price fall lowers what a wallet must fill**: a lower close price never
gives a higher base price. -/
theorem fall_lowers_fill (joined current current' : Nat) (h : current' ≤ current) :
    basePrice joined current' ≤ basePrice joined current := by
  unfold basePrice; omega

/-- A wallet's bond: the part not assigned to any route, and its stake on each route. -/
structure Bonded where
  unassigned : Nat
  routes : List Nat

def Bonded.total (b : Bonded) : Nat := b.unassigned + b.routes.sum

/-- A fraud forfeit (R6.16) burns the whole bond and zeroes every route's stake. -/
def forfeit (b : Bonded) : Nat × Bonded :=
  (b.total, { unassigned := 0, routes := b.routes.map (fun _ => 0) })

/-- **A fraud forfeit takes every route's stake with the bond**: what is burned
is the whole bond, assigned stake included, and nothing is left staked. -/
theorem forfeit_takes_route_stake (b : Bonded) :
    (forfeit b).1 = b.unassigned + b.routes.sum ∧ (forfeit b).2.total = 0 := by
  refine ⟨rfl, ?_⟩
  simp [forfeit, Bonded.total, sum_zeros]

/-! ## The bond is stake only, from zero (spec §85, owner, 2 November 2026)

A wallet's bond is exactly the UNB it has staked on routes; it starts at zero
and has no price, floor or target. Withholding stakes half of every claim
(R6.9). A fake identity has no stake, so it earns nothing from a route's pool,
and splitting one wallet's stake across identities earns no more. -/

/-- A wallet's bond under spec §85: the sum of its stake on routes. -/
def stakeBond (routes : List Nat) : Nat := routes.sum

/-- **A new wallet's bond is zero**: no stake on any route, no bond. -/
theorem fresh_bond_zero : stakeBond [] = 0 := rfl

/-- **A fraud forfeit takes exactly the stake-only bond**: with nothing
unassigned, what is burned is the wallet's stake on every route. -/
theorem stake_bond_forfeit (routes : List Nat) :
    (forfeit { unassigned := 0, routes := routes }).1 = stakeBond routes := by
  simp [forfeit, Bonded.total, stakeBond]

/-- **No stake, no pool earnings**, paid exactly or through the accumulator. -/
theorem zero_stake_earns_nothing (P S K : Nat) : payout P 0 S = 0 ∧ accPay P 0 S K = 0 := by
  constructor
  · unfold payout; split <;> simp
  · unfold accPay; simp

/-- **Splitting stake across two identities earns no more** from a pool than
keeping it in one wallet. -/
theorem split_stake_earns_no_more (P S a b : Nat) :
    payout P a S + payout P b S ≤ payout P (a + b) S := by
  unfold payout
  split
  · simp
  · rw [Nat.mul_add]; exact div_add_div_le _ _ _

/-- **Splitting stake across any number of identities earns no more.** -/
theorem split_many_earns_no_more (P S : Nat) (xs : List Nat) :
    (xs.map (fun s => payout P s S)).sum ≤ payout P xs.sum S := by
  induction xs with
  | nil => unfold payout; split <;> simp
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons]
    exact Nat.le_trans (Nat.add_le_add_left ih _) (split_stake_earns_no_more P S x xs.sum)

/-- What the claim pays now when half of it is staked (R6.9), with no target. -/
def stakePaid (c : Nat) : Nat := c - Unb.half c

/-- Paid plus staked is the claim. -/
theorem stake_withhold_conserves (c : Nat) : stakePaid c + Unb.half c = c := by
  unfold stakePaid Unb.half; omega

/-- The earner is paid at least half of every claim. -/
theorem stake_withhold_pays_half (c : Nat) : c ≤ 2 * stakePaid c := by
  unfold stakePaid Unb.half; omega

/-- The bond after a run of claims, staking half of each. -/
def stakeAfter : Nat → List Nat → Nat
  | p, [] => p
  | p, c :: cs => stakeAfter (p + Unb.half c) cs

/-- **The bond is what it started with plus the staked halves**: from zero it
holds exactly the withheld parts, and it has no cap. -/
theorem stake_fill_is_halves (cs : List Nat) : ∀ p : Nat,
    stakeAfter p cs = p + (cs.map Unb.half).sum := by
  induction cs with
  | nil => intro p; simp [stakeAfter]
  | cons c cs ih =>
    intro p; simp only [stakeAfter, List.map_cons, List.sum_cons]; rw [ih]; omega

/-! ## Withheld stake across a claim's routes (spec §85 item 2, R6.8 (b), R6.9)

The withheld part `w` of a claim is staked on the routes the claim's lines came
from, in proportion to what each route's lines paid. With `xs` the amounts each
route's lines paid in the claim, route `i` gets `⌊w·x_i / Σ xs⌋`. Rounding each
share down leaves dust: less than one unit per route. The spec doesn't say where
that dust goes (OPEN for the owner): left in the swap buffer, burned, or added to
one route. `propExact` adds it to the first route, so the claim's routes together
receive exactly `w`; the contract may pick another route, and the bounds below
hold for any route chosen. -/

/-- Each route's floor share of the withheld part `w`, in proportion to `xs`. -/
def propShares (w : Nat) (xs : List Nat) : List Nat := xs.map (fun x => w * x / xs.sum)

/-- The floor shares with the dust added to the first route. -/
def propExact (w : Nat) (xs : List Nat) : List Nat :=
  match propShares w xs with
  | [] => []
  | _ :: rest => (w - rest.sum) :: rest

theorem sum_map_mul_left' (w : Nat) (xs : List Nat) :
    (xs.map (fun x => w * x)).sum = w * xs.sum := sum_mul_left w xs

/-- Splitting a sum into quotients and remainders. -/
theorem sum_div_mod (d : Nat) (ys : List Nat) :
    ys.sum = d * (ys.map (· / d)).sum + (ys.map (· % d)).sum := by
  induction ys with
  | nil => simp
  | cons y ys ih =>
    simp only [List.map_cons, List.sum_cons, Nat.mul_add]
    have := Nat.div_add_mod y d
    omega

/-- Each remainder is under `d`, so `n` of them sum to at most `n·(d − 1)`. -/
theorem sum_mod_bound (d : Nat) (hd : 0 < d) (ys : List Nat) :
    (ys.map (· % d)).sum + ys.length ≤ ys.length * d := by
  induction ys with
  | nil => simp
  | cons y ys ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.add_mul, Nat.one_mul]
    have := Nat.mod_lt y hd
    omega

/-- **The routes never receive more than was withheld** (R6.8 (b)): the floor
shares sum to at most `w`. -/
theorem prop_shares_within (w : Nat) (xs : List Nat) : (propShares w xs).sum ≤ w := by
  unfold propShares
  by_cases h : xs.sum = 0
  · simp only [h, Nat.div_zero]; rw [sum_zeros]; exact Nat.zero_le _
  · have e : xs.map (fun x => w * x / xs.sum) = (xs.map (fun x => w * x)).map (· / xs.sum) := by
      simp [List.map_map, Function.comp_def]
    rw [e]
    refine Nat.le_trans (sum_div_le _ _) ?_
    rw [sum_map_mul_left']
    exact Nat.le_of_eq (Nat.mul_div_cancel w (Nat.pos_of_ne_zero h))

/-- **The dust is less than one unit per route**: when the claim's lines paid
anything, `w` less the floor shares is under the number of routes. -/
theorem prop_dust_lt_routes (w : Nat) (xs : List Nat) (h : 0 < xs.sum) :
    w < (propShares w xs).sum + xs.length := by
  have hn : 0 < xs.length := by
    cases xs with
    | nil => simp at h
    | cons _ _ => simp
  let ys := xs.map (fun x => w * x)
  have h1 := sum_div_mod xs.sum ys
  have h2 := sum_mod_bound xs.sum h ys
  have hy : ys.sum = w * xs.sum := sum_map_mul_left' w xs
  have hl : ys.length = xs.length := by simp [ys]
  have hq : (ys.map (· / xs.sum)).sum = (propShares w xs).sum := by
    simp [ys, propShares, List.map_map, Function.comp_def]
  rw [hy, hq] at h1
  rw [hl] at h2
  -- xs.sum * w = xs.sum * S + R with R + n ≤ n * xs.sum, n ≥ 1, so R < n * xs.sum
  have hR : (ys.map (· % xs.sum)).sum < xs.length * xs.sum := by omega
  have key : xs.sum * w < xs.sum * ((propShares w xs).sum + xs.length) := by
    rw [Nat.mul_add, Nat.mul_comm xs.sum xs.length, Nat.mul_comm xs.sum w]
    omega
  exact Nat.lt_of_mul_lt_mul_left key

/-- **With the dust added to one route, the routes receive exactly `w`.** -/
theorem prop_exact_sums (w : Nat) (xs : List Nat) (h : xs ≠ []) :
    (propExact w xs).sum = w := by
  have hw := prop_shares_within w xs
  unfold propExact
  cases e : propShares w xs with
  | nil => simp [propShares] at e; exact absurd e h
  | cons a rest =>
    rw [e] at hw
    simp only [List.sum_cons] at hw ⊢
    omega

/-- **No route gets less than its floor share** when the dust goes to one route. -/
theorem prop_exact_first_ge (w a : Nat) (rest xs : List Nat) (e : propShares w xs = a :: rest) :
    a ≤ w - rest.sum := by
  have hw := prop_shares_within w xs
  rw [e] at hw; simp only [List.sum_cons] at hw; omega

/-! ## One passed line, end to end (R4.1, R6.25, R6.9)

A detail line of price `p` splits 55/30/5/5/5 (R4.1); the contributor share `c`
splits 70/30 between the entry that served and the route's pool when the route
has counted stake (R6.25); and of the entry's claim half is withheld and staked
(R6.9). Whether a wallet's pool earnings, once collected as claims (R6.26), and
the serving share are withheld too follows R6.9's "each claim of a wallet that
lists"; this section withholds only the entry part, and every part below lands
somewhere. -/

/-- Where one passed line's USDC goes, with counted stake on its route:
(site, server, platform, burn, entry paid now, entry withheld, pool). -/
def lineFlow (p : Nat) : Nat × Nat × Nat × Nat × Nat × Nat × Nat :=
  let c := Unb.contribShare p
  (Unb.siteShare p, Unb.holderShare p, Unb.platformShare p, Unb.burnShare p,
   stakePaid (entryPart c), Unb.half (entryPart c), poolPart c)

/-- **A staked route's line lands in full**: site + server + platform + burn +
entry paid + entry withheld + pool = p, for every price. -/
theorem line_flow_conserves (p : Nat) :
    let f := lineFlow p
    f.1 + f.2.1 + f.2.2.1 + f.2.2.2.1 + f.2.2.2.2.1 + f.2.2.2.2.2.1 + f.2.2.2.2.2.2 = p := by
  simp only [lineFlow]
  have h1 := Unb.split_conserves p
  have h2 := pool_split_conserves (Unb.contribShare p)
  have h3 := stake_withhold_conserves (entryPart (Unb.contribShare p))
  omega

/-- **An unstaked route's line lands in full too**: the entry takes all of `c`
(R6.25), half of it withheld. -/
theorem line_flow_unstaked_conserves (p : Nat) :
    Unb.siteShare p + Unb.holderShare p + Unb.platformShare p + Unb.burnShare p
      + stakePaid (Unb.contribShare p) + Unb.half (Unb.contribShare p) = p := by
  have h1 := Unb.split_conserves p
  have h3 := stake_withhold_conserves (Unb.contribShare p)
  omega

/-- **The burn is a twentieth of the line at least, staked or not**, and the
entry is paid now at least 0.55 × 0.7 × 0.5 of the price less rounding. -/
theorem line_flow_entry_paid_at_least (p : Nat) :
    p * 1925 / 10000 ≤ stakePaid (entryPart (Unb.contribShare p)) + 2 := by
  unfold stakePaid Unb.half entryPart Unb.contribShare; omega

/-! ## Withholding when the swap fails (R6.9; PR #86 item 9)

The withheld USDC goes to a buffer that is swapped for UNB once an epoch (like
the burn, R4.6); a swap that can't run leaves the buffer for the next epoch. So
what a claim pays out never depends on the swap. The deployed Settlement pays a
claim in full when its swap fails (`LeanSettlement.sol:849`, found in PR #86),
so a claim large enough to fail its swap escapes the 50%: `withhold_on_failed_swap_breaks`. -/

/-- One step of the withholding ledger: a claim, or an epoch's swap. -/
inductive WOp where
  | claim (c : Nat)
  | swap (ok : Bool)

/-- Paid out, USDC in the buffer, USDC swapped, UNB staked. -/
structure WState where
  paid : Nat
  buffer : Nat
  swapped : Nat
  staked : Nat

/-- The fixed rule: a claim pays `c − ⌊c/2⌋` and buffers `⌊c/2⌋`; a swap that
runs moves the whole buffer to stake at quote `q`, one that fails moves nothing. -/
def wstep (q : Nat → Nat) (st : WState) : WOp → WState
  | .claim c => { st with paid := st.paid + stakePaid c, buffer := st.buffer + Unb.half c }
  | .swap ok => if ok then { st with buffer := 0, swapped := st.swapped + st.buffer,
                                     staked := st.staked + q st.buffer } else st

def wrun (q : Nat → Nat) (st : WState) (ops : List WOp) : WState := ops.foldl (wstep q) st

def claimsOf : List WOp → List Nat
  | [] => []
  | .claim c :: ops => c :: claimsOf ops
  | .swap _ :: ops => claimsOf ops

/-- **What claims pay never depends on the swap**: over any run of claims and
swaps, succeeded or failed, the payout is the sum of `c − ⌊c/2⌋`, and every
withheld unit is in the buffer or swapped. -/
theorem withhold_independent_of_swap (q : Nat → Nat) (ops : List WOp) : ∀ st : WState,
    (wrun q st ops).paid = st.paid + ((claimsOf ops).map stakePaid).sum ∧
    (wrun q st ops).buffer + (wrun q st ops).swapped
      = st.buffer + st.swapped + ((claimsOf ops).map Unb.half).sum := by
  induction ops with
  | nil => intro st; simp [wrun, claimsOf]
  | cons op ops ih =>
    intro st
    cases op with
    | claim c =>
      have := ih (wstep q st (.claim c))
      simp only [wrun, List.foldl_cons, claimsOf, List.map_cons, List.sum_cons] at this ⊢
      simp only [wstep] at this ⊢
      omega
    | swap ok =>
      have := ih (wstep q st (.swap ok))
      simp only [wrun, List.foldl_cons, claimsOf] at this ⊢
      cases ok <;> simp only [wstep, ite_true, Bool.false_eq_true, ite_false] at this ⊢ <;> omega

/-- **Batching dodges nothing**: one claim of `a + b` pays no more than two
claims of `a` and `b`, and splitting gains at most one unit of rounding. -/
theorem withhold_batch_no_gain (a b : Nat) :
    stakePaid (a + b) ≤ stakePaid a + stakePaid b ∧
    stakePaid a + stakePaid b ≤ stakePaid (a + b) + 1 := by
  unfold stakePaid Unb.half; omega

/-- **Over any run, at most half of what was claimed is paid out, plus one unit
of rounding a claim**, whatever the swaps did. -/
theorem withhold_run_at_most_half (q : Nat → Nat) (ops : List WOp) :
    2 * (wrun q ⟨0, 0, 0, 0⟩ ops).paid ≤ (claimsOf ops).sum + (claimsOf ops).length := by
  rw [(withhold_independent_of_swap q ops _).1]
  simp only [Nat.zero_add]
  generalize claimsOf ops = cs
  induction cs with
  | nil => simp
  | cons c cs ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons]
    have : 2 * stakePaid c ≤ c + 1 := by unfold stakePaid Unb.half; omega
    omega

/-- The deployed rule (rejected): a claim whose swap of `⌊c/2⌋` fails, here
because it is over the swap's cap, is paid in full. -/
def buggyPay (cap c : Nat) : Nat := if Unb.half c ≤ cap then stakePaid c else c

/-- **The deployed rule breaks withholding**: whatever the swap's cap, a claim
of `2·cap + 2`, as a batch of small claims can be made, is paid in full. -/
theorem withhold_on_failed_swap_breaks (cap : Nat) :
    buggyPay cap (2 * cap + 2) = 2 * cap + 2 ∧ stakePaid (2 * cap + 2) < 2 * cap + 2 := by
  unfold buggyPay stakePaid Unb.half
  constructor
  · have : ¬ ((2 * cap + 2) * 5000 / 10000 ≤ cap) := by omega
    simp [this]
  · omega

/-! ### Early stake weighs more (spec §93, §94, R6.38)

Each route counts `U`, the prices of its claimed counting lines (R4.33). Every
stake on the route (a top-up, R6.23; the withheld part of a claim, R6.9; a
builder's part of a released bounty, R8.10; a poster's stake left by a release,
R8.27) is weighted, once and for good, by `earlyMult M U H`: `B` (1x) plus
`(M − B)` times a fade that halves every `H` of paid use, interpolated linearly
inside each half-life. §93 weighted earned stake only; §94 weighs every stake.
The pool pays weight pro rata (R6.26 with weight in place of stake). -/

/-- One times, in basis points. -/
def earlyB : Nat := 10000

/-- The fade (§93 item 2), in basis points: `(B >>> k)·(2H − ρ) / (2H)` with
`k = ⌊U / H⌋`, `ρ = U mod H`, and 0 from `k = 64`. With `H = 0` it is 0: no
early weight. -/
def earlyH (U H : Nat) : Nat :=
  if 64 ≤ U / H then 0 else (earlyB >>> (U / H)) * (2 * H - U % H) / (2 * H)

/-- The multiplier, in basis points: `B + (M − B)·h / B`. -/
def earlyMult (M U H : Nat) : Nat := earlyB + (M - earlyB) * earlyH U H / earlyB

/-- The weight of `a` UNB staked when the route's paid use is `U`, whatever its source (§94). -/
def stakeWeight (a M U H : Nat) : Nat := a * earlyMult M U H / earlyB

theorem earlyB_shift (k : Nat) : earlyB >>> k = earlyB / 2 ^ k := Nat.shiftRight_eq_div_pow _ _

/-- The fade never exceeds 1x. -/
theorem earlyH_le (U H : Nat) : earlyH U H ≤ earlyB := by
  unfold earlyH
  split
  · exact Nat.zero_le _
  · rcases Nat.eq_zero_or_pos H with h0 | hp
    · subst h0; simp
    · have h1 : (earlyB >>> (U / H)) * (2 * H - U % H) / (2 * H) ≤ earlyB >>> (U / H) := by
        apply Nat.div_le_of_le_mul
        rw [Nat.mul_comm]
        exact Nat.mul_le_mul_right _ (Nat.sub_le _ _)
      refine Nat.le_trans h1 ?_
      rw [earlyB_shift]
      exact Nat.div_le_self _ _

/-- **Later paid use never gives more weight (the fade)**: within a half-life the
interpolation falls, and at a half-life's end it is still at least the next
half-life's start, `B >>> (k+1)`. -/
theorem earlyH_antitone (U U' H : Nat) (h : U ≤ U') : earlyH U' H ≤ earlyH U H := by
  rcases Nat.eq_zero_or_pos H with h0 | hp
  · subst h0; simp [earlyH]
  have hk : U / H ≤ U' / H := Nat.div_le_div_right h
  unfold earlyH
  by_cases c' : 64 ≤ U' / H
  · simp [c']
  have c : ¬ 64 ≤ U / H := by omega
  simp only [c, c', ite_false]
  have h2H : 0 < 2 * H := by omega
  rcases Nat.lt_or_eq_of_le hk with hlt | heq
  · -- a later half-life: at most its start, `B >>> k'`, which is at most `(B >>> k) / 2`
    have hA : (earlyB >>> (U' / H)) * (2 * H - U' % H) / (2 * H) ≤ earlyB >>> (U' / H) := by
      apply Nat.div_le_of_le_mul
      rw [Nat.mul_comm]
      exact Nat.mul_le_mul_right _ (Nat.sub_le _ _)
    have hB : earlyB >>> (U' / H) ≤ (earlyB >>> (U / H)) / 2 := by
      rw [earlyB_shift, earlyB_shift, Nat.div_div_eq_div_mul, ← Nat.pow_succ]
      exact Nat.div_le_div_left (Nat.pow_le_pow_right (by decide) hlt) (Nat.pow_pos (by decide))
    have hC : (earlyB >>> (U / H)) / 2 ≤ (earlyB >>> (U / H)) * (2 * H - U % H) / (2 * H) := by
      have hm : U % H < H := Nat.mod_lt _ hp
      have e : (earlyB >>> (U / H)) / 2 = (earlyB >>> (U / H)) * H / (2 * H) := by
        exact (Nat.mul_div_mul_right _ _ hp).symm
      rw [e]
      apply Nat.div_le_div_right
      exact Nat.mul_le_mul_left _ (by omega)
    exact Nat.le_trans hA (Nat.le_trans hB hC)
  · -- the same half-life: a larger remainder, a smaller numerator
    rw [← heq]
    apply Nat.div_le_div_right
    apply Nat.mul_le_mul_left
    have e1 := Nat.div_add_mod U H
    have e2 := Nat.div_add_mod U' H
    rw [← heq] at e2
    omega

/-- **The multiplier is between 1x and `M`** (§93 item 2), whenever `B ≤ M`. -/
theorem early_mult_bounds (M U H : Nat) (hM : earlyB ≤ M) :
    earlyB ≤ earlyMult M U H ∧ earlyMult M U H ≤ M := by
  unfold earlyMult
  refine ⟨Nat.le_add_right _ _, ?_⟩
  have : (M - earlyB) * earlyH U H / earlyB ≤ M - earlyB := by
    apply Nat.div_le_of_le_mul
    rw [Nat.mul_comm earlyB]
    exact Nat.mul_le_mul_left _ (earlyH_le U H)
  omega

/-- Earned stake weighs at least its UNB and at most `M/B` times it. -/
theorem early_weight_bounds (a M U H : Nat) (hM : earlyB ≤ M) :
    a ≤ stakeWeight a M U H ∧ stakeWeight a M U H ≤ a * M / earlyB := by
  obtain ⟨lo, hi⟩ := early_mult_bounds M U H hM
  unfold stakeWeight
  constructor
  · have : a * earlyB / earlyB = a := Nat.mul_div_cancel a (by decide)
    calc a = a * earlyB / earlyB := this.symm
      _ ≤ a * earlyMult M U H / earlyB := Nat.div_le_div_right (Nat.mul_le_mul_left _ lo)
  · exact Nat.div_le_div_right (Nat.mul_le_mul_left _ hi)

/-- **Later paid use never gives more weight** (§93 item 2): a deposit made after
the route has been paid more weighs no more. -/
theorem early_mult_antitone (M U U' H : Nat) (h : U ≤ U') : earlyMult M U' H ≤ earlyMult M U H := by
  unfold earlyMult
  apply Nat.add_le_add_left
  apply Nat.div_le_div_right
  exact Nat.mul_le_mul_left _ (earlyH_antitone U U' H h)

/-- **A flat multiplier is §71's pro rata**: with `M = B` every UNB weighs one. -/
theorem early_flat_is_pro_rata (a U H : Nat) :
    earlyMult earlyB U H = earlyB ∧ stakeWeight a earlyB U H = a := by
  have e : earlyMult earlyB U H = earlyB := by simp [earlyMult]
  refine ⟨e, ?_⟩
  unfold stakeWeight
  rw [e]
  exact Nat.mul_div_cancel a (by decide)

theorem add_div_le_succ (x y d : Nat) (hd : 0 < d) : (x + y) / d ≤ x / d + y / d + 1 := by
  have ex := Nat.div_add_mod x d
  have ey := Nat.div_add_mod y d
  have rx := Nat.mod_lt x hd
  have ry := Nat.mod_lt y hd
  apply Nat.le_of_lt_succ
  rw [Nat.div_lt_iff_lt_mul hd]
  have : (x / d + y / d + 1 + 1) * d = d * (x / d) + d * (y / d) + 2 * d := by
    rw [Nat.add_mul, Nat.add_mul, Nat.add_mul, Nat.mul_comm (x / d), Nat.mul_comm (y / d)]
    omega
  rw [this]
  omega

/-- **Splitting a deposit gains nothing** (§93, §94): two deposits at the same paid use
weigh no more than one of their sum, and less by at most one unit of rounding. -/
theorem early_weight_split (a b M U H : Nat) :
    stakeWeight a M U H + stakeWeight b M U H ≤ stakeWeight (a + b) M U H ∧
    stakeWeight (a + b) M U H ≤ stakeWeight a M U H + stakeWeight b M U H + 1 := by
  unfold stakeWeight
  rw [Nat.add_mul]
  exact ⟨div_add_div_le _ _ _, add_div_le_succ _ _ _ (by decide)⟩

/-- **Waiting or restaking never weighs more** (§94): UNB staked when the route
has more paid use weighs no more, so a wallet gains nothing by unstaking and
staking again, and a staker who comes later never outweighs one who came first. -/
theorem restake_weighs_no_more (a M U U' H : Nat) (h : U ≤ U') :
    stakeWeight a M U' H ≤ stakeWeight a M U H := by
  unfold stakeWeight
  exact Nat.div_le_div_right (Nat.mul_le_mul_left _ (early_mult_antitone M U U' H h))

/-- **The pool still never pays out more than it holds** when it pays weights pro
rata (R6.26 with weight in place of stake, §93 item 3). -/
theorem early_pool_within (P : Nat) (ws : List Nat) :
    (ws.map (fun w => payout P w ws.sum)).sum ≤ P := pool_payouts_within_pool P ws

end UnbPool

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbPool.pool_split_conserves
#print axioms UnbPool.entry_share_at_least
#print axioms UnbPool.no_stake_all_to_entry
#print axioms UnbPool.ungated_earns_nothing
#print axioms UnbPool.pool_payouts_within_pool
#print axioms UnbPool.acc_payouts_within_pool
#print axioms UnbPool.line_pays_wallet_at_most_contrib
#print axioms UnbPool.wash_pool_never_free
#print axioms UnbPool.forfeit_takes_route_stake
#print axioms UnbPool.wave_never_raises_base
#print axioms UnbPool.fall_lowers_fill
#print axioms UnbPool.fresh_bond_zero
#print axioms UnbPool.stake_bond_forfeit
#print axioms UnbPool.zero_stake_earns_nothing
#print axioms UnbPool.split_stake_earns_no_more
#print axioms UnbPool.split_many_earns_no_more
#print axioms UnbPool.stake_withhold_conserves
#print axioms UnbPool.stake_withhold_pays_half
#print axioms UnbPool.stake_fill_is_halves
#print axioms UnbPool.prop_shares_within
#print axioms UnbPool.prop_dust_lt_routes
#print axioms UnbPool.prop_exact_sums
#print axioms UnbPool.prop_exact_first_ge
#print axioms UnbPool.line_flow_conserves
#print axioms UnbPool.line_flow_unstaked_conserves
#print axioms UnbPool.line_flow_entry_paid_at_least
#print axioms UnbPool.withhold_independent_of_swap
#print axioms UnbPool.withhold_batch_no_gain
#print axioms UnbPool.withhold_run_at_most_half
#print axioms UnbPool.withhold_on_failed_swap_breaks
#print axioms UnbPool.earlyH_le
#print axioms UnbPool.earlyH_antitone
#print axioms UnbPool.early_mult_bounds
#print axioms UnbPool.early_weight_bounds
#print axioms UnbPool.early_mult_antitone
#print axioms UnbPool.early_flat_is_pro_rata
#print axioms UnbPool.early_weight_split
#print axioms UnbPool.restake_weighs_no_more
#print axioms UnbPool.early_pool_within
