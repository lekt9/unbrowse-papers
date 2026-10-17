import sys,re,html
from html.parser import HTMLParser
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
s=re.sub(r'<(script|style|head)[^>]*>.*?</\1>','',s,flags=re.S)
s=re.sub(r'<span class="n">(\d+)</span>',r'\1. ',s)
class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.out=[]; s.buf=''; s.stack=[]; s.lists=[]; s.table=None; s.cell=None; s.pre=False; s.inline=[]
    def flush(s):
        t=re.sub(r'[ \t\n]+',' ',s.buf).strip()
        s.buf=''
        return t
    def emit(s,t): 
        if t: s.out.append(t)
    def handle_starttag(s,tag,a):
        a=dict(a)
        if s.pre: return
        if tag=='p' and s.stack and s.stack[-1]=='li':
            s.buf+=' '; return
        if tag in('h1','h2','h3','h4','p','li','blockquote','figcaption','div') and s.cell is None:
            if tag=='div' and 'class' not in a: return
            t=s.flush()
            if t: s.close_block(t)
            s.stack.append(tag)
        if tag in('ul','ol'):
            t=s.flush(); 
            if t: s.close_block(t)
            s.lists.append([tag,0])
        if tag=='li' and s.lists: s.lists[-1][1]+=1
        if tag=='table': t=s.flush(); s.close_block(t) if t else None; s.table=[]
        if tag=='tr' and s.table is not None: s.table.append([])
        if tag in('td','th') and s.table is not None: s.cell=''; s.buf=''
        if tag=='pre': t=s.flush(); s.close_block(t) if t else None; s.pre=True; s.prebuf=''
        if tag=='code': s.buf+='`'
        if tag in('i','em'): s.buf+='*'
        if tag in('b','strong'): s.buf+='**'
        if tag=='br': s.buf+=' '
        if tag=='a': s.href=a.get('href'); s.buf+='['
    def handle_endtag(s,tag):
        if s.pre:
            if tag=='pre':
                s.pre=False; s.out.append('```\n'+s.prebuf.strip('\n')+'\n```')
            return
        if tag=='code': s.buf+='`'
        if tag in('i','em'): s.buf+='*'
        if tag in('b','strong'): s.buf+='**'
        if tag=='a': s.buf+=f']({s.href})' if s.href else ']'
        if tag in('td','th') and s.table is not None:
            s.table[-1].append(s.flush().replace('|','\\|')); s.cell=None
        if tag=='table' and s.table is not None:
            rows=[r for r in s.table if r]
            if rows:
                n=max(len(r) for r in rows); rows=[r+['']*(n-len(r)) for r in rows]
                md=['| '+' | '.join(rows[0])+' |','| '+' | '.join(['---']*n)+' |']+['| '+' | '.join(r)+' |' for r in rows[1:]]
                s.out.append('\n'.join(md))
            s.table=None
        if tag in('ul','ol') and s.lists: s.lists.pop()
        if tag=='p' and s.stack and s.stack[-1]=='li': return
        if s.stack and tag==s.stack[-1] and s.cell is None:
            s.stack.pop(); t=s.flush()
            if t: s.close_block(t,tag)
    def close_block(s,t,tag=None):
        tag=tag or (s.stack[-1] if s.stack else 'p')
        if tag=='h1': t='# '+t
        elif tag=='h2': t='## '+t
        elif tag in('h3','h4'): t='### '+t
        elif tag=='li' and s.lists:
            kind,n=s.lists[-1]; t=(f'{n}. ' if kind=='ol' else '- ')+t
            if s.out and re.match(r'^(\d+\. |- )',s.out[-1]): s.out[-1]+='\n'+t; return
        s.out.append(t)
    def handle_data(s,d):
        if s.pre: s.prebuf+=d
        else: s.buf+=d
p=P(); p.feed(s); t=p.flush()
if t: p.out.append(t)
md='\n\n'.join(x for x in p.out if x.strip())
md=re.sub(r'\*\*\s+',r'** ',md)
open(dst,'w').write(md+'\n')
