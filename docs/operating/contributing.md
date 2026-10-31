# Contributing

Unbrowse is free, open and forkable. The code lives in `unbrowse-ai/unbrowse-core`; the papers (`papers/`) and the protocol spec (`protocol/`) live in this repository.

## The one rule that shapes the code

**Fixes are general, never hard-coded.** A site that breaks is a case of a class — fix the class.

* No site, vendor or host names in the engine, the learner or the transport. No `if host == "…"`, no list of ad or analytics hosts, no path only one site uses.
* State the rule as a **property of the walk**: "a call that sends the walked page's own address is reporting the page, not answering it" — not "this host is noise."
* Site names belong in **tests, as fixtures**, named for the property they check, not the site.
* Before finishing, check a fix against a **different** site. If it only works because of one site's names, it isn't the fix yet.

## The shape to keep

* **The node links the engine; it never drives a daemon over a socket.** That boundary was a bug family. Keep learning in-process.
* **Everything a site-specific hack would fix is really a missing property.** Find the property and test it.

## Working on the code

* Changes go through **pull requests**, never straight to `main`.
* CI builds and tests the node, the engine, the window and the SDKs on macOS, Linux and Windows. Keep it green.
* Commit messages carry a `Release:` trailer (`none` / `patch` / `minor` / `major`) so the release picks the next version.

## Working on the papers

The papers repository has its own flow: each task lives on one `<type>/<task>-<date>` branch cut from `staging`, opens one pull request into `staging`, and `staging` moves to `main` only when the Lean **proofs** check passes (no `sorry`/`admit` in `formal/`). Don't commit to `staging` or `main` directly, and don't force-push.

## Writing docs in Unbrowse's voice

Plain, concrete, honest. Say what a thing does and read it from its own behaviour. No hype, no return promises, no "this secures the network" where it doesn't. Where the plan and the present differ, say which is which. The brand guide in the papers repo is the reference.
