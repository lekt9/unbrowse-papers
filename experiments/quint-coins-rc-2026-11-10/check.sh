#!/bin/sh
# Deterministic gate for the route-coin release candidate and the four-way rank comparison.
# The sampled invariants (10,000 runs a module) stay with the spec's own check.sh in unbrowse-core.
set -eu
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
"$QUINT" typecheck coins.qnt
"$QUINT" typecheck candidates.qnt
SCENARIOS='^(broken_route_rank_falls_once_holders_sell|a_broken_route_keeps_rank_inside_the_window|one_big_holder_never_beats_two_independent_ones|a_stayer_cant_keep_a_broken_route_on_top_test|a_pump_lifts_rank_through_the_market_cap_and_outlasts_its_capital|a_paid_record_doesnt_drag_a_rival_down|a_dust_stake_earns_only_its_share|the_lister_keeps_what_unstaked_and_unchecked_coins_would_earn|a_fresh_near_copy_ranks_nothing|a_near_copy_outranks_only_once_it_is_backed_more|splitting_across_two_paid_identities_raises_rank|an_opted_in_lister_cant_profit_from_launching_ahead|a_lister_gains_by_opting_out|an_open_bounty_holds_the_launch|a_keepers_bounty_restores_a_mature_route|wash_calls_never_lower_a_rival_in_a_large_network|a_washer_out_paying_half_a_small_network_lowers_a_rival|dust_records_dont_move_the_median|a_bounty_pays_locked_launch_coins_the_lower_of_cost_and_market|washing_a_bounty_released_by_use_loses_money|a_weightless_stake_raises_rank)$'
"$QUINT" test coins.qnt --main=coins_current --match "$SCENARIOS" --seed=0x1
"$QUINT" test coins.qnt --main=coins_small_net --match "$SCENARIOS" --seed=0x1
"$QUINT" test candidates.qnt --main=candidates_net --match '^cand_' --seed=0x1
"$QUINT" test candidates.qnt --main=candidates_small --match '^cand_' --seed=0x1
