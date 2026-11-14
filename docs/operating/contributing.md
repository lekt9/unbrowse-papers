# Contributing

Unbrowse is free, open source and forkable. Core runtime and contract code lives in `unbrowse-ai/unbrowse-core`; protocol design lives in `unbrowse-ai/unbrowse-graph`; and the papers (`papers/`), normative spec (`protocol/`) and documentation (`docs/`) live in this repository.

## One engineering rule above all

**Fixes must be general properties, never per-site hacks.** When a website breaks capture or replay, treat it as an instance of a general class and fix the class:

* Never hardcode domain, vendor or CDN names inside the browser engine, learner or replay transport (zero `if host == "…"` branches or static ad-host blocklists).
* Express every filter as a **structural property of the trace**: for example, "a request carrying the walked page's own URL in a beacon parameter is telemetry rather than data answering the user's goal".
* Specific website URLs belong exclusively in **test fixtures**, named after the structural property under test.
* Validate every fix against at least one **unrelated website** exhibiting the same pattern before merging.

## Architectural boundaries to preserve

* **Keep capture in-process:** `unbrowse-node` links `agent-browser-core` directly as a Rust library and never drives a background browser daemon over a socket for route learning.
* **Find the missing invariant:** Whenever a site-specific workaround looks tempting, identify the underlying HTTP, DOM or script provenance invariant instead.

## Code workflow (`unbrowse-core`)

* All changes land through **pull requests**, never direct pushes to `main`.
* CI verifies the node, browser engine, native window and SDKs across macOS, Linux and Windows.
* Commits include a `Release:` trailer (`none` / `patch` / `minor` / `major`) driving automated version cuts.

## Specification and papers workflow (`unbrowse-papers`)

Design changes land in `unbrowse-graph` first, then propagate in the same pass to `protocol/` and `papers/` on a dedicated `<type>/<task>-<date>` branch cut from `staging`. Pull requests target `staging`, which promotes automatically to `main` once CI's Lean 4 `proofs` suite passes with zero `sorry`.

## Writing style

Write with clear intention and causal "why": explain the concrete problem before introducing any rule or formula, state trade-offs candidly, distinguish live software from proposed protocol design, use zero em dashes, and never promise token prices or returns (`brand/brand-guide.md`).
