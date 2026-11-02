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

  Spec §81 (owner, 2 November 2026): the bond is stake only, from zero, with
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

/-! ## The bond is stake only, from zero (spec §81, owner, 2 November 2026)

A wallet's bond is exactly the UNB it has staked on routes; it starts at zero
and has no price, floor or target. Withholding stakes half of every claim
(R6.9). A fake identity has no stake, so it earns nothing from a route's pool,
and splitting one wallet's stake across identities earns no more. -/

/-- A wallet's bond under spec §81: the sum of its stake on routes. -/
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
