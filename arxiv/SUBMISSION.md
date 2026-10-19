# arXiv submission sheet

Upload `arxiv-upload.tar.gz` (built by `./build.sh`; the `.bbl` is included). The source is written for arXiv's pdfLaTeX (ASCII only, standard TeX Live packages) but was test-compiled here with Tectonic (XeTeX), since pdfLaTeX isn't installed; check arXiv's processed PDF before announcing. The tarball also carries `formal/UnbEconomy.lean`, copied from the repository's `formal/` by `build.sh` at each build; it is UTF-8 (Lean syntax), not part of the TeX build, and is checked with `lean formal/UnbEconomy.lean` (Lean 4 core, tested with 4.35.0).

**Title:** Unbrowse: A Verified, Peer-to-Peer Registry of Websites' Internal APIs for AI Agents

**Authors:** Lewis Tham

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.AI, cs.DC, cs.GT

**Comments:** 23 pages, 3 figures, 7 tables. Includes code for the verifier-panel model and Lean 4 proofs of the economy's arithmetic (formal/UnbEconomy.lean).

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1898 characters; the limit is 1,920):**

Most AI agents reach websites the way people do: a model drives a browser and the work is discarded when the task ends. Yet every modern website is a client of its own backend, and the first-party requests its pages make are an API an agent could call directly. Learning such a route is expensive and reusing it is cheap, so the value lies in shared, current knowledge of which routes exist and still work, knowledge that decays as sites change. We present Unbrowse, a protocol and reference implementation for keeping that knowledge as a commons. Every agent runs a node that learns routes passively from the pages it loads, publishes scrubbed recipes to an append-only registry, and calls routes from the user's own machine under the user's own session. Routes stay working by selection rather than assignment: entries compete for each intent, the client ranks them on replay-backed evidence and price, and falls back to the next-best entry, then the browser, paying only for the attempt that worked. Escalating panels of staked verifiers re-run a sample of calls. Route details are encrypted, their keys threshold-shared among storing nodes and released against signed vouchers settled optimistically on-chain, with each fee split between the contributor, the website the route calls, and the serving nodes. We prove in Lean 4 that self-payment is loss-making, that capping claimed failures removes the gain from misreporting, and that a stake-based earning cap denominated in one unit is price-neutral. An exact model of panel capture shows that drawing verifier seats without replacement from a small operator set rewards stake splitting, which motivates drawing with replacement. We report a 3.6x mean latency reduction from route reuse, browserless replay on 42 of 100 fresh sites, and an end-to-end purchase replayed over HTTP behind bot protection; the economy itself is not yet evaluated.

## Before submitting

- Confirm the author list and affiliation. Reference [Tham, Garcia, Hahn 2026] lists co-authors on the earlier paper; add anyone who contributed here.
- Endorsement: arXiv may ask for an endorser for a first submission to cs.CR. Your earlier paper (arXiv:2604.00694) may already cover it.
- Measured figures in Section 7 come from the hosted service and the reference node; the paper says sources are available on request. Have them ready.
