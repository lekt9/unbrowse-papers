## 7. Key shares, seats and holding

| Term | Meaning |
|---|---|
| Ring position | `H(agentId)`, a node's point on the ring, fixed when its ERC-8004 identity is registered. |
| Route point | `H(route identifier ∥ version)`. |
| Holding record | A record signed by a node for a route version it chooses to hold, anchored in a listing root like a listing. |
| Seat-eligible node | A node with (a) an anchored holding record for the version, (b) a payer record: at least {{refund.min_lines}} paid lines on at least {{refund.min_sites}} sites over at least {{refund.min_epochs}}, without the failure-rate test, and (c) its wallet's bond posted in full (R6.11). |
| Holder set | The {{seats.holders:n}} seat-eligible nodes whose ring positions are closest to the route point. |
| Seat | A place in a holder set: one key share and a copy of the encrypted body. |

`H` and the ring distance are part of the versioned ranking specification; their exact choice is OPEN (owner).

### 7.1 Key shares and seats

**R7.1** Each route version's body is encrypted under its own key. The key is split {{seats.threshold:n}} of {{seats.holders:n}} among the version's holder set by threshold secret sharing; any {{seats.threshold:n}} shares rebuild the key. Each seat-holder also stores the encrypted body. (spec §25, §25.5; whitepaper §6)

**R7.2** A node's ring position is `H(agentId)`, fixed at registration. It is never derived from a peer key or anything else that can be regenerated, so a node cannot move closer to a route it wants. *(client)* (spec §29, §38.4; whitepaper §6, A25)

**R7.3** A seat needs the payer record and the full bond of the seat-eligible definition, never cash alone. A node without them MAY still store and serve encrypted bodies as an extra copy through the hash table, and holds no key share. *(client)* (spec §38.4, §50.1; whitepaper §6, A25; `UnbLaunch.seats_stake_ge`)

**R7.4** A client computes a version's holder set from chain data and signed listings and holding records alone. It MUST NOT query the hash table for a route it wants, which keeps its interest private. *(client)* (spec §25.5; whitepaper §6)

**R7.5** A seat-holder releases its share only against a voucher covering the detail fee, after checking on-chain that the payer has a funded deposit, no withdrawal pending that would empty it, an authorised agent key, and whether it holds the refund right; or against pay on fetch for a payer without the right. *(client)* (whitepaper §6, §10)

**R7.6** The holders named in a receipt line are paid {{fees.holders}} of its fee, in equal parts, on passed and failed lines alike. Holding pays nothing else: there is no cost floor and no top-up. A route whose fees do not cover holding attracts no holders and falls back to the browser. (spec §47.2; whitepaper §6, §11)

### 7.2 Re-dealing

**R7.7** At each epoch boundary clients recompute every holder set from the ring. If a set has changed (a holder left, lost eligibility or was removed under R7.11, or a closer node became eligible), its key is re-dealt to the new set, with old and new holders overlapping for one epoch. If the set is unchanged, the key is not re-dealt. *(client)* (spec §25.5, §50.2; whitepaper §6, A25)

**R7.8** Who runs and pays for a re-deal, and whether a newly eligible node closer to the route point displaces a sitting holder at once or only at the next boundary, are OPEN (owner). (spec §27.8; whitepaper Annex D)

### 7.3 Holder lookup

**R7.9** A client asks the {{seats.lookup_fastest:n}} fastest holders of the set in parallel and, if one is slow, sends a hedged request to one more. If fewer than {{seats.threshold:n}} answer, the agent uses the browser and relearns the route. *(client)* (spec §26.3, §27.2; whitepaper §6)

**R7.10** Beyond the holder set, nodes run a distributed hash table that lists further nodes caching an encrypted body. A provider record is signed by a registered node, is valid for {{seats.lookup_record_epochs}} and is refreshed every epoch. A lookup returns at most {{seats.lookup_max_providers:n}} providers. Each node rate-limits provider queries per peer. A record from a node that is not registered, or that has no anchored holding record for the route it claims to hold, is ignored. *(client)* (spec §26.3; whitepaper §6)

### 7.4 Withholding

**R7.11** Each receipt line names the holders whose shares served it and the holders that were asked and did not answer. A holder that answered fewer than {{seats.withhold_answer_share}} of the requests it was sent in an epoch, counted from claimed lines of at least {{seats.withhold_min_payers:n}} distinct payers with a record, is withholding. Clients detect it from claimed lines. *(client)* (spec §38.4; whitepaper §6, A25)

**R7.12** On its `k`-th offence a withholding holder is off the ring for the sets of the route it withheld, for `min(2^(k−1), P)` epochs, with `P` = {{seats.penalty_cap}}: one epoch, then two, four and so on, doubling to the cap. The next-closest seat-eligible node takes its seat, and the key is re-dealt at the next epoch boundary (R7.7). The holder returns to the ring when its period ends. Whether removal covers only that route's sets (whitepaper §6) or every seat the holder has (spec §50.2: it "leaves the ring"), whether offences are counted per route or per holder, and whether the count ever resets, are OPEN (owner). *(client)* (spec §38.4, §50.2; `UnbLaunch.penalty`, `UnbLaunch.penalty_pos`, `UnbLaunch.penalty_le`)

**R7.13** Silence cannot be proved, so withholding never forfeits a bond. It costs the holder its seats, its holding pay and its reputation. *(client)* (spec §38.4, §49.3; whitepaper §6)

*Informative.* A captured set keeps a route down only while each offence is being detected: `downEpochs 1 30 = 5` (one-epoch detection lag), and `downEpochs 1 365 = 15` (`UnbLaunch.downEpochs_le`, `UnbLaunch.down_month`, `UnbLaunch.down_year`). The detection lag is an input, not proved; receipts must name silent holders within the epoch, and the pilot measures it (spec §50.3). A contributor re-publishing a dead route as a new version, which moves it to a new holder set at once, is proposed and not a rule (spec §29; whitepaper Annex D).

### 7.5 Founder genesis seats

**R7.14** At launch the founder bonds {{seats.founder_genesis:n}} seats, each at the floor ({{bond.floor}}), and hands them to indexers one for one as they complete bonds. Genesis seats follow every rule of this chapter and are forfeitable for provable fraud like any other (R6.16). Their UNB, the handover and its accounting are specified in the supply chapter. (spec §49.1, §50.1)

### 7.6 What secrecy does not promise

**R7.15** Encryption and key shares raise the cost of copying routes. They do not promise secrecy. (spec §38.4, §45.3; whitepaper §10)

*Informative.* Any {{seats.threshold:n}} holders of a set that collude can rebuild the key and publish the route body; a plaintext body carries no trace of whose shares made it, and traceable secret sharing (Goyal, Song and Srinivasan; Boneh, Partap and Rotem; spec §45.1) does not cover that case by construction. It covers partial leaks: fewer than {{seats.threshold:n}} holders selling shares to a buyer who exposes a reconstruction service. A payer can also pass on a body it paid for, and a body re-encrypted under a new key competes as a new entry. The defence is economic: one leak shows what one paid fetch shows, and copying the map needs control of many holder sets, which costs many funded identities with full bonds and payer records at ring positions fixed at registration (spec §45.2; `UnbSeats.capture_formula`, `UnbSeats.capture_monotone`, `UnbSeats.attack_cost_ge_three_fees`, `UnbLaunch.seats_stake_ge`). Share tracing counted as provable fraud, and per-fetch fingerprinting of bodies, are research items for after the pilot, not rules (spec §45.3).
