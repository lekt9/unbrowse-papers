# Browsers are the indexers and the infrastructure: site and doc changes (2026-10-16)

One-line message, used everywhere: **People's browsers are the network. They learn how sites work as their owners browse, store that knowledge, and serve it to agents. There are no central servers in the middle.**

## Site visuals (after the pricing pass lands)

1. **Hero diagram (RouteCanvas), redrawn around browsers.**
   - Three or four small browser windows (tab dots and a URL bar), each holding stored route chips with a lock (encrypted), e.g. `airbnb.com/search`, `arxiv.org/list`, `ikea.com/products`.
   - One window is mid-learn ("learning…" with request lines appearing): indexing.
   - The agent at the top asks. Search is shown as free; the details come from the browser that stores them; the agent then calls `airbnb.com`'s own API directly; JSON comes back in 67 ms.
   - Caption: "No servers in the middle. Browsers learn, store and serve the map."
   - Keep the reduced-motion version and the mobile (TALL) layout.
2. **Indexer role visual:** a browser frame with the page and a side panel, "Learned 3 requests · stored encrypted · serving 2 agents".
3. **How it works:**
   - Step 1, "Your browser becomes a node".
   - Step 2, "It learns how each site works and keeps the recipe, encrypted".
   - Step 3, "Agents fetch the details from browsers like yours; you're paid when yours is used".
4. **Scale band:** eyebrow "The map lives in browsers".
5. **Network page, "Where the map lives":** browsers store and serve the encrypted details; the chain holds only hashes; there is no central server (Unbrowse's fallback store is a backup).

## Docs (one-sentence clarity edits, after the pricing agents finish)

- Whitepaper abstract and §7 lead; economy intro; Phase 1 §5 (Storage) lead; memo "how the network works"; PRD overview.
- Claude Doc tabs regenerated from the files.

Reference: The Browser Company site (recent.design cgrh8z2), browser windows as illustration, not screenshots.
