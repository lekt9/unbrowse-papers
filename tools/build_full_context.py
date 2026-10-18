import re
def demote(md, by=1):
    out=[]; fence=False
    for line in md.splitlines():
        if line.startswith('```'): fence=not fence
        if not fence and re.match(r'^#{1,5} ',line): line='#'*by+line
        out.append(line)
    return '\n'.join(out)
readme=open('README.md').read()
def draft(src):
    # the paper's own draft number, from its kicker, so the labels never drift
    m=re.search(r'class="kicker">[^<]*?Draft (\d+)',open(src).read())
    return m.group(1)
parts=[(f"Appendix A. Whitepaper, Draft {draft('src/whitepaper.html')}",open('/tmp/whitepaper.md').read()),(f"Appendix B. Phase 1 specification, Draft {draft('src/mvp.html')}",open('/tmp/mvp.md').read()),(f"Appendix C. Economy, Draft {draft('src/economy.html')}",open('/tmp/economy.md').read()),("Appendix D. Node app PRD",open('prd/prd-unbrowse-node-app.md').read())]
pack=open('verifiers/check-pack/v1.json').read()
head="# UNBROWSE: FULL CONTEXT (single file)\n\nEverything needed to build to spec, in one file. Order of authority: whitepaper (Appendix A) → Phase 1 spec (B) → economy (C) → PRD (D) → the summary in Part 1. **To build the verifier, use Part 1 §13**, the build spec with Jev as the judge, together with the check pack in Appendix E.\n\nNot included: the private investor memo.\n\n---\n\n# Part 1. Overview and build context (README)\n\n"
body=head+demote(readme,1)
for t,md in parts:
    md=re.sub(r'!\[[^\]]*\]\((shots2/[^)]+)\)', r'*(screenshot: prd/\1, not embedded)*', md)
    body+="\n\n---\n\n# "+t+"\n\n"+demote(md,1)
body+="\n\n---\n\n# Appendix E. Verifier check pack (`verifiers/check-pack/v1.json`)\n\n```json\n"+pack.strip()+"\n```\n"
assert 'The strategy, which is not stated' not in body
open('UNBROWSE-FULL-CONTEXT.md','w').write(body)
print(len(body.splitlines()),'lines')
