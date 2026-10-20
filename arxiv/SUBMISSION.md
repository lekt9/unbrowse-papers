# arXiv submission sheet

Upload `arxiv-upload.tar.gz` (built by `./build.sh`; the `.bbl` is included). The source is written for arXiv's pdfLaTeX (ASCII only, standard TeX Live packages) but was test-compiled here with Tectonic (XeTeX), since pdfLaTeX isn't installed; check arXiv's processed PDF before announcing. Both figures are drawn in TikZ inside `main.tex`, so the tarball needs no figure files. The tarball also carries `formal/UnbEconomy.lean`, copied from the repository's `formal/` by `build.sh` at each build; it is UTF-8 (Lean syntax), not part of the TeX build, and is checked with `lean formal/UnbEconomy.lean` (Lean 4 core, tested with 4.35.0).

**Title:** Unbrowse: A Verified, Peer-to-Peer Registry of Websites' Internal APIs for AI Agents

**Authors:** Lewis Tham

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.AI, cs.DC, cs.GT

**Comments:** 26 pages, 2 figures, 7 tables. Includes Lean 4 proofs of the economy's arithmetic (formal/UnbEconomy.lean, 38 theorems).

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1898 characters; the limit is 1,920):**

Most AI agents reach websites the way people do: a model drives a browser and the work is discarded when the task ends. Yet every modern website is a client of its own backend, and the first-party requests its pages make are an API an agent could call directly. Learning such a route is expensive and reusing it is cheap, so the value lies in shared, current knowledge of which routes exist and still work, knowledge that decays as sites change. We present Unbrowse, a protocol and reference implementation for keeping that knowledge as a commons. Every agent runs a node that learns routes passively from the pages it loads, lists scrubbed recipes in an append-only registry, and calls routes from the user's own machine under the user's own session. The protocol has six steps. A node lists a route for a write fee and a refundable pledge; clients rank candidates on reputation, price and speed, with a share of picks for newcomers; an agent pays per fetch of a route's encrypted details, only for uses that passed; each use leaves a rating bound to its receipt and weighted by the payer's record; payees claim directly from payer-signed receipts, 60% to the contributor, 30% to the website the route calls and 10% to the nodes that held and served it; and bad actors lose reputation, with a pledge forfeited only for provable fraud. Nobody re-runs calls and nothing is settled per epoch: the market selects on reputation. We prove in Lean 4 that claims never exceed what passed and was signed for, that paying yourself on a site you do not own loses at least the website's share, and, as a stated limit, that it is free only to a party that owns the route, the site and its holders. We report a 3.6x mean latency reduction from route reuse, browserless replay on 42 of 100 fresh sites, and an end-to-end purchase replayed over HTTP behind bot protection; the economy itself is not yet evaluated.

## Before submitting

- Confirm the author list and affiliation. Reference [Tham, Garcia, Hahn 2026] lists co-authors on the earlier paper; add anyone who contributed here.
- Endorsement: arXiv may ask for an endorser for a first submission to cs.CR. Your earlier paper (arXiv:2604.00694) may already cover it.
- Measured figures in Section 7 come from the hosted service and the reference node; the paper says sources are available on request. Have them ready.
