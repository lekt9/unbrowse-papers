/-
  Key-share seats (notes/unb-spec.md §39.6): what it takes to read routes,
  and what a seat fee buys. Proved for every input.

  A route's key is split 3 of 5. Its five seats go to the five ring positions
  nearest the route's point. Whoever holds 3 of the 5 pieces can read it.

  §1  Binomial model (seats independent; the spec's formula c(p)).
  §2  Exact model for one route (five distinct holders out of N: counted,
      not sampled). This is the hypergeometric law; the binomial is its
      large-N limit.
  §3  Seat fees: a bound that holds for any placement, including ids an
      attacker grinds to sit next to the routes it wants.

  Check:  lean formal/UnbSeats.lean   (Lean 4 core only, no Mathlib)
-/

namespace UnbSeats

/-! ## 1. Binomial model: each seat is the attacker's with weight a, honest b

With attacker share p = a/(a+b), the chance of a given seat outcome is the
product of its weights over (a+b)^5. `mass a b keep` sums the weights of the
outcomes `keep` accepts, so `mass a b keep / (a+b)^5` is their probability. -/

/-- All 2^n seat outcomes; `true` is a seat the attacker holds. -/
def outcomes : Nat → List (List Bool)
  | 0 => [[]]
  | n + 1 => (outcomes n).map (true :: ·) ++ (outcomes n).map (false :: ·)

def weight (a b : Nat) : List Bool → Nat
  | [] => 1
  | true :: s => a * weight a b s
  | false :: s => b * weight a b s

def mass (a b : Nat) (keep : List Bool → Bool) : Nat :=
  (((outcomes 5).filter keep).map (weight a b)).sum

/-- The attacker reads the route: it holds at least 3 of the 5 seats. -/
def reads (s : List Bool) : Bool := decide (3 ≤ s.count true)

/-- c(p) = P(Bin(5,p) ≥ 3) = capNum a b / (a+b)^5. -/
def capNum (a b : Nat) : Nat := 10 * a ^ 3 * b ^ 2 + 5 * a ^ 4 * b + a ^ 5

/-- The weights of all outcomes add up to (a+b)^5: the denominator. -/
theorem total_mass (a b : Nat) : mass a b (fun _ => true) = (a + b) ^ 5 := by
  have e : (outcomes 5).filter (fun _ => true) =
      [[true,true,true,true,true], [true,true,true,true,false], [true,true,true,false,true], [true,true,true,false,false], [true,true,false,true,true], [true,true,false,true,false], [true,true,false,false,true], [true,true,false,false,false], [true,false,true,true,true], [true,false,true,true,false], [true,false,true,false,true], [true,false,true,false,false], [true,false,false,true,true], [true,false,false,true,false], [true,false,false,false,true], [true,false,false,false,false], [false,true,true,true,true], [false,true,true,true,false], [false,true,true,false,true], [false,true,true,false,false], [false,true,false,true,true], [false,true,false,true,false], [false,true,false,false,true], [false,true,false,false,false], [false,false,true,true,true], [false,false,true,true,false], [false,false,true,false,true], [false,false,true,false,false], [false,false,false,true,true], [false,false,false,true,false], [false,false,false,false,true], [false,false,false,false,false]] := by decide
  simp only [mass, e, List.map, weight, List.sum_cons, List.sum_nil]
  grind

/-- **The capture formula.** Summing the outcomes with 3 or more attacker
seats gives exactly 10a³b² + 5a⁴b + a⁵, so c(p) = 10p³(1-p)² + 5p⁴(1-p) + p⁵. -/
theorem capture_formula (a b : Nat) : mass a b reads = capNum a b := by
  have e : (outcomes 5).filter reads =
      [[true,true,true,true,true], [true,true,true,true,false], [true,true,true,false,true], [true,true,true,false,false], [true,true,false,true,true], [true,true,false,true,false], [true,true,false,false,true], [true,false,true,true,true], [true,false,true,true,false], [true,false,true,false,true], [true,false,false,true,true], [false,true,true,true,true], [false,true,true,true,false], [false,true,true,false,true], [false,true,false,true,true], [false,false,true,true,true]] := by decide
  simp only [mass, e, List.map, weight, List.sum_cons, List.sum_nil, capNum]
  grind

/-- As many attacker identities as honest ones: exactly half the routes. -/
theorem capture_half (a : Nat) : 2 * capNum a a = (a + a) ^ 5 := by
  simp [capNum]; grind

/-- Nine attacker identities per honest one read at least 99% of routes. -/
theorem capture_nine_to_one (h : Nat) :
    99 * (9 * h + h) ^ 5 ≤ 100 * capNum (9 * h) h := by
  simp [capNum]; grind

/-- Eight per honest one read under 99%. -/
theorem capture_eight_to_one_short (h : Nat) (hh : 0 < h) :
    100 * capNum (8 * h) h < 99 * (8 * h + h) ^ 5 := by
  have : 0 < h ^ 5 := Nat.pow_pos hh
  simp [capNum]; grind

/-- More attacker identities never read fewer routes: c(p) rises with p.
(Cross-multiplied: capNum a b / (a+b)^5 ≤ capNum (a+d) b / (a+d+b)^5.) -/
theorem capture_monotone (a d b : Nat) :
    capNum a b * (a + d + b) ^ 5 ≤ capNum (a + d) b * (a + b) ^ 5 := by
  simp [capNum]; grind

private theorem sq_nonneg' (x : Int) : 0 ≤ x * x := by
  rcases Int.le_total 0 x with h | h
  · exact Int.mul_nonneg h h
  · have := Int.mul_nonneg (Int.neg_nonneg_of_nonpos h) (Int.neg_nonneg_of_nonpos h)
    rwa [Int.neg_mul_neg] at this

private theorem mono_nonneg (x y : Int) (hx : 0 ≤ x) (hy : 0 ≤ y) (i j : Nat) :
    0 ≤ x ^ i * y ^ j := Int.mul_nonneg (Int.pow_nonneg hx) (Int.pow_nonneg hy)

/-- **Identities needed grow at least as fast as the map read.** To read a
fraction c of routes, an attacker needs a/b ≥ 1.9·c attacker identities per
honest one, at every share. (The exact minimum of (a/b)/c is about 1.996 at
p ≈ 0.48; 1.9 leaves room for a short certificate.) Near full capture it
grows without bound (`capture_nine_to_one`, `capture_eight_to_one_short`). -/
theorem identities_per_fraction (a b : Nat) :
    19 * b * capNum a b ≤ 10 * a * (a + b) ^ 5 := by
  suffices h : (19 * b * capNum a b : Int) ≤ 10 * a * (a + b) ^ 5 by exact_mod_cast h
  have ha : (0 : Int) ≤ a := Int.natCast_nonneg a
  have hb : (0 : Int) ≤ b := Int.natCast_nonneg b
  -- 400·(10(a+b)^5 − 19b(10a²b²+5a³b+a⁴)) = 4b·X² + a·Y² + nonnegative monomials
  have h1 := Int.mul_nonneg (Int.mul_nonneg ha hb)
    (sq_nonneg' (29 * (b:Int) ^ 2 + 12 * a * b - 41 * a ^ 2))
  have h2 := Int.mul_nonneg (Int.mul_nonneg ha ha)
    (sq_nonneg' (-129 * (b:Int) ^ 2 + 107 * a * b + 24 * a ^ 2))
  have m0 := mono_nonneg a b ha hb 1 5
  have m1 := mono_nonneg a b ha hb 2 4
  have m2 := mono_nonneg a b ha hb 3 3
  have m3 := mono_nonneg a b ha hb 4 2
  have m4 := mono_nonneg a b ha hb 5 1
  have m5 := mono_nonneg a b ha hb 6 0
  simp [capNum]; grind

/-- **Random placement wastes seats.** c(p) ≤ 1.25·p: per seat held, an
attacker on random positions reads at most 1.25/5 = 0.25 routes on average.
(The exact maximum of c(p)/p is about 1.198 at p ≈ 0.724.) -/
theorem capture_le_five_quarters_share (a b : Nat) :
    4 * capNum a b ≤ 5 * a * (a + b) ^ 4 := by
  suffices h : (4 * capNum a b : Int) ≤ 5 * a * (a + b) ^ 4 by exact_mod_cast h
  have ha : (0 : Int) ≤ a := Int.natCast_nonneg a
  have hb : (0 : Int) ≤ b := Int.natCast_nonneg b
  -- 16·(a⁴ − 10a²b² + 20ab³ + 5b⁴) = X² + ab·Y² + nonnegative monomials
  have h1 := Int.mul_nonneg ha (sq_nonneg' (-6 * (b:Int) ^ 2 + 9 * a * b - 3 * a ^ 2))
  have h2 := Int.mul_nonneg (Int.mul_nonneg ha (Int.mul_nonneg ha hb))
    (sq_nonneg' (-20 * (b:Int) + 7 * a))
  have m0 := mono_nonneg a b ha hb 1 4
  have m1 := mono_nonneg a b ha hb 2 3
  have m2 := mono_nonneg a b ha hb 3 2
  have m3 := mono_nonneg a b ha hb 4 1
  have m4 := mono_nonneg a b ha hb 5 0
  simp [capNum]; grind

/-! ## 2. Exact model for one route: five distinct holders out of N

With ring placement, a route's seats are five *different* identities, so
they are not independent draws. If ring positions are uniformly random (not
chosen), the five nearest to a route are a uniformly random 5-subset of the N
identities. Counting those subsets gives the hypergeometric law. -/

def choose : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => choose n k + choose n (k + 1)

/-- All k-element sub-lists (combinations) of a list, in order. -/
def combos : Nat → List α → List (List α)
  | 0, _ => [[]]
  | _ + 1, [] => []
  | k + 1, x :: xs => (combos k xs).map (x :: ·) ++ combos (k + 1) xs

theorem combos_length : ∀ (k : Nat) (l : List α), (combos k l).length = choose l.length k
  | 0, _ => by simp [combos, choose]
  | k + 1, [] => by simp [combos, choose]
  | k + 1, x :: xs => by
      simp [combos, choose, combos_length k xs, combos_length (k + 1) xs]

/-- **Exact count.** Among the k-subsets of N identities with T attackers and
F honest, those with exactly j attackers number C(T,j)·C(F,k−j). -/
theorem combos_count (l : List Bool) : ∀ (k j : Nat),
    ((combos k l).filter (fun s => s.count true == j)).length
      = if j ≤ k then choose (l.count true) j * choose (l.count false) (k - j) else 0 := by
  induction l with
  | nil =>
      intro k j
      cases k <;> cases j <;> simp [combos, choose]
  | cons x xs ih =>
      intro k j
      cases k with
      | zero => cases j <;> simp [combos, choose]
      | succ k =>
      have ih1 := ih k
      have ih2 := ih (k + 1)
      cases x
      · -- an honest identity: in the subset or not
        simp only [combos, List.filter_append, List.length_append, List.filter_map,
          List.length_map, Function.comp_def, List.count_cons]
        simp only [show (false == true) = false from rfl, show (false == false) = true from rfl,
          Bool.false_eq_true, ↓reduceIte, Nat.add_zero]
        rw [ih1 j, ih2 j]
        by_cases hj : j ≤ k
        · have e : k + 1 - j = (k - j) + 1 := by omega
          simp [hj, show j ≤ k + 1 by omega, e, choose]; grind
        · by_cases hj' : j = k + 1
          · subst hj'; simp [choose]; omega
          · simp [hj, show ¬ j ≤ k + 1 by omega]
      · -- an attacker identity
        simp only [combos, List.filter_append, List.length_append, List.filter_map,
          List.length_map, Function.comp_def, List.count_cons]
        simp only [show (true == true) = true from rfl, show (true == false) = false from rfl,
          Bool.false_eq_true, ↓reduceIte, Nat.add_zero]
        cases j with
        | zero =>
          rw [show (fun x : List Bool => List.count true x + 1 == 0) = (fun _ => false) from by
                funext s; simp]
          rw [ih2 0]; simp [choose]
        | succ j =>
          rw [show (fun x : List Bool => List.count true x + 1 == j + 1)
                = (fun s => s.count true == j) from by funext s; simp]
          rw [ih1 j, ih2 (j + 1)]
          by_cases hj : j ≤ k
          · have e : k + 1 - (j + 1) = k - j := by omega
            simp [hj, e, choose]; grind
          · simp [hj]

theorem combos_mem_length : ∀ (k : Nat) (l : List α) (s : List α), s ∈ combos k l → s.length = k
  | 0, _, s, h => by simp [combos] at h; simp [h]
  | k + 1, [], s, h => by simp [combos] at h
  | k + 1, x :: xs, s, h => by
      simp only [combos, List.mem_append, List.mem_map] at h
      rcases h with ⟨t, ht, rfl⟩ | h
      · simp [combos_mem_length k xs t ht]
      · exact combos_mem_length (k + 1) xs s h

private theorem split_reads (L : List (List Bool)) (hL : ∀ s ∈ L, s.length = 5) :
    (L.filter reads).length
      = (L.filter (fun s => s.count true == 3)).length
        + (L.filter (fun s => s.count true == 4)).length
        + (L.filter (fun s => s.count true == 5)).length := by
  induction L with
  | nil => simp
  | cons s L ih =>
      have hs : s.count true ≤ 5 := by
        have := List.count_le_length (a := true) (l := s); rw [hL s (by simp)] at this; exact this
      have := ih (fun t ht => hL t (by simp [ht]))
      simp only [List.filter_cons]
      rcases (by omega : s.count true ≤ 2 ∨ s.count true = 3 ∨ s.count true = 4
          ∨ s.count true = 5) with h | h | h | h
      · have h' : ¬ 3 ≤ s.count true := by omega
        simp [reads, h', show s.count true ≠ 3 by omega, show s.count true ≠ 4 by omega,
          show s.count true ≠ 5 by omega]; omega
      · simp [reads, h]; omega
      · simp [reads, h]; omega
      · simp [reads, h]; omega

/-- Hypergeometric numerator: subsets of 5 out of T attackers and F honest
with at least 3 attackers. -/
def hypNum (T F : Nat) : Nat :=
  choose T 3 * choose F 2 + choose T 4 * choose F 1 + choose T 5 * choose F 0

/-- **Exact capture count.** Of the C(N,5) ways to pick a route's five
holders from N identities (T attackers), exactly `hypNum T F` let the
attacker read the route. With random positions the capture chance is
`hypNum T F / choose N 5`, not the binomial c(p). -/
theorem exact_capture (l : List Bool) :
    ((combos 5 l).filter reads).length = hypNum (l.count true) (l.count false)
      ∧ (combos 5 l).length = choose l.length 5 := by
  refine ⟨?_, combos_length 5 l⟩
  rw [split_reads _ (fun s hs => combos_mem_length 5 l s hs),
    combos_count l 5 3, combos_count l 5 4, combos_count l 5 5]
  simp [hypNum]

/-! ## 3. Seat fees: a bound for any placement

The attacker's seats are a list of (identity, route) pairs, each paid a
non-refundable fee f when the seat was taken. Reading a route needs 3 pieces
of the same key from 3 different identities, so at least 3 of its pairs.
Nothing is assumed about how identities were placed: ids ground to sit next
to chosen routes are covered. -/

/-- How many listed seats have key `key p = r`. -/
def countBy (key : α → Nat) (ps : List α) (r : Nat) : Nat :=
  (ps.filter (fun p => key p == r)).length

private theorem length_split (key : α → Nat) (ps : List α) (r : Nat) :
    countBy key ps r + (ps.filter (fun p => key p != r)).length = ps.length := by
  induction ps with
  | nil => simp [countBy]
  | cons p ps ih =>
      simp only [countBy, List.filter_cons] at *
      by_cases h : key p = r <;> simp [h] <;> omega

private theorem countBy_filter_ne (key : α → Nat) (ps : List α) (r r' : Nat) (h : r' ≠ r) :
    countBy key (ps.filter (fun p => key p != r)) r' = countBy key ps r' := by
  simp only [countBy, List.filter_filter]
  congr 1
  apply List.filter_congr
  intro p _
  by_cases hp : key p = r' <;> simp [hp, h]

/-- Seats counted route by route, over distinct routes, never exceed the seats. -/
theorem sum_countBy_le (key : α → Nat) :
    ∀ (rs : List Nat) (ps : List α), rs.Nodup → (rs.map (countBy key ps)).sum ≤ ps.length
  | [], _, _ => by simp
  | r :: rs, ps, hn => by
      rw [List.nodup_cons] at hn
      have ih := sum_countBy_le key rs (ps.filter (fun p => key p != r)) hn.2
      have e : rs.map (countBy key (ps.filter (fun p => key p != r))) = rs.map (countBy key ps) :=
        List.map_congr_left (fun r' hr' => countBy_filter_ne key ps r r'
          (fun h => hn.1 (h ▸ hr')))
      rw [e] at ih
      have := length_split key ps r
      simp only [List.map_cons, List.sum_cons]; omega

/-- ... and equal them when every seat's key is one of the routes. -/
theorem sum_countBy_eq (key : α → Nat) :
    ∀ (rs : List Nat) (ps : List α), rs.Nodup → (∀ p ∈ ps, key p ∈ rs) →
      (rs.map (countBy key ps)).sum = ps.length
  | [], ps, _, hk => by
      cases ps with
      | nil => simp
      | cons p _ => exact absurd (hk p (by simp)) (by simp)
  | r :: rs, ps, hn, hk => by
      rw [List.nodup_cons] at hn
      have hk' : ∀ p ∈ ps.filter (fun p => key p != r), key p ∈ rs := by
        intro p hp
        simp only [List.mem_filter, bne_iff_ne, ne_eq] at hp
        have := hk p hp.1; simp at this; rcases this with h | h
        · exact absurd h hp.2
        · exact h
      have ih := sum_countBy_eq key rs (ps.filter (fun p => key p != r)) hn.2 hk'
      have e : rs.map (countBy key (ps.filter (fun p => key p != r))) = rs.map (countBy key ps) :=
        List.map_congr_left (fun r' hr' => countBy_filter_ne key ps r r'
          (fun h => hn.1 (h ▸ hr')))
      rw [e] at ih
      have := length_split key ps r
      simp only [List.map_cons, List.sum_cons]; omega

/-- **Attack cost.** If every seat costs f and the attacker reads the
distinct routes `rs` (3 or more of its seats on each), it paid at least
3·f per route read. Any placement, any map size, any overlap between routes. -/
theorem attack_cost_ge_three_fees (seats : List (Nat × Nat)) (rs : List Nat) (f : Nat)
    (hrs : rs.Nodup) (hread : ∀ r ∈ rs, 3 ≤ countBy Prod.snd seats r) :
    3 * f * rs.length ≤ f * seats.length := by
  have hsum := sum_countBy_le Prod.snd rs seats hrs
  have h3 : 3 * rs.length ≤ (rs.map (countBy Prod.snd seats)).sum := by
    clear hsum hrs
    induction rs with
    | nil => simp
    | cons r rs ih =>
        have := hread r (by simp)
        have := ih (fun r' h => hread r' (by simp [h]))
        simp only [List.map_cons, List.sum_cons, List.length_cons]; omega
  have := Nat.mul_le_mul_left f (Nat.le_trans h3 hsum)
  rw [Nat.mul_comm 3 f, Nat.mul_assoc]; exact this

/-- **The fee rule.** With a seat fee of at least half a route's rebuild
cost (2f ≥ rebuild), reading any set of routes costs at least 1.5 times
rebuilding them: 2·cost ≥ 3·rebuild·(routes read). -/
theorem fee_half_rebuild_secures (seats : List (Nat × Nat)) (rs : List Nat) (f rebuild : Nat)
    (hrs : rs.Nodup) (hread : ∀ r ∈ rs, 3 ≤ countBy Prod.snd seats r)
    (hf : rebuild ≤ 2 * f) :
    3 * rebuild * rs.length ≤ 2 * (f * seats.length) := by
  have h := attack_cost_ge_three_fees seats rs f hrs hread
  have : 3 * rebuild * rs.length ≤ 3 * (2 * f) * rs.length :=
    Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 3 hf)
  have e : 3 * (2 * f) * rs.length = 2 * (3 * f * rs.length) := by
    simp only [Nat.mul_assoc, Nat.mul_left_comm]
  omega

/-- **The bound is tight.** An attacker that places 3 identities on each of
R routes (grinding makes this possible) pays exactly 3·f·R. -/
theorem fee_bound_tight (f : Nat) (rs : List Nat) :
    f * (rs.flatMap (fun r => [(0, r), (1, r), (2, r)])).length = 3 * f * rs.length := by
  induction rs with
  | nil => simp
  | cons r rs ih =>
      simp only [List.flatMap_cons, List.length_append, List.length_cons, List.length_nil] at *
      grind

/-- **What k is.** If each of R distinct routes has exactly 5 seats, the
seats add up to 5R, and summed over the N identities that hold them, also to
5R: average routes per holder k = 5R/N. k is set by the map, not chosen. -/
theorem seats_per_holder (seats : List (Nat × Nat)) (rs ids : List Nat)
    (hrs : rs.Nodup) (hids : ids.Nodup)
    (hr : ∀ p ∈ seats, p.2 ∈ rs) (hi : ∀ p ∈ seats, p.1 ∈ ids)
    (five : ∀ r ∈ rs, countBy Prod.snd seats r = 5) :
    seats.length = 5 * rs.length ∧ (ids.map (countBy Prod.fst seats)).sum = 5 * rs.length := by
  have e1 := sum_countBy_eq Prod.snd rs seats hrs hr
  have e2 := sum_countBy_eq Prod.fst ids seats hids hi
  have h5 : (rs.map (countBy Prod.snd seats)).sum = 5 * rs.length := by
    clear e1 hr hrs
    induction rs with
    | nil => simp
    | cons r rs ih =>
        have := five r (by simp)
        have := ih (fun r' h => five r' (by simp [h]))
        simp only [List.map_cons, List.sum_cons, List.length_cons]; omega
  omega

/-- **What honest holders pay.** Every seat pays f, so the holders of R
routes pay 5·f·R in total; at f = rebuild/2 that is 2.5 times the map's
rebuild cost, paid by honest holders too. -/
theorem honest_fee_total (seats : List (Nat × Nat)) (rs : List Nat) (f : Nat)
    (hrs : rs.Nodup) (hr : ∀ p ∈ seats, p.2 ∈ rs)
    (five : ∀ r ∈ rs, countBy Prod.snd seats r = 5) :
    f * seats.length = 5 * f * rs.length := by
  have e1 := sum_countBy_eq Prod.snd rs seats hrs hr
  have h5 : (rs.map (countBy Prod.snd seats)).sum = 5 * rs.length := by
    clear e1 hr hrs
    induction rs with
    | nil => simp
    | cons r rs ih =>
        have := five r (by simp)
        have := ih (fun r' h => five r' (by simp [h]))
        simp only [List.map_cons, List.sum_cons, List.length_cons]; omega
  rw [← e1, h5, Nat.mul_left_comm, Nat.mul_assoc]

end UnbSeats

open UnbSeats in
#print axioms capture_formula
open UnbSeats in
#print axioms identities_per_fraction
open UnbSeats in
#print axioms exact_capture
open UnbSeats in
#print axioms fee_half_rebuild_secures
