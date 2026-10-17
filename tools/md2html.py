import re,sys,html
src,dst=sys.argv[1],sys.argv[2]
L=[re.sub(r'^(\s*)\* ',r'\1- ',x) for x in open(src).read().split('\n')]
def inl(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',r'<img src="\2" alt="\1">',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)',r'<em>\1</em>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return s
out=[];i=0;title=''
while i<len(L):
    l=L[i]
    if l.startswith('# '): title=l[2:]; out.append(f'<h1 class="title">{inl(l[2:])}</h1>'); i+=1; continue
    if l.startswith('### '): out.append(f'<h3>{inl(l[4:])}</h3>'); i+=1; continue
    if l.startswith('## '): out.append(f'<h2>{inl(l[3:])}</h2>'); i+=1; continue
    if l.startswith('|'):
        rows=[]
        while i<len(L) and L[i].startswith('|'): rows.append(L[i]); i+=1
        cells=[[c.strip() for c in r.strip('|').split('|')] for r in rows]
        h=''.join(f'<th>{inl(c)}</th>' for c in cells[0]); b=''.join('<tr>'+''.join(f'<td>{inl(c)}</td>' for c in r)+'</tr>' for r in cells[2:])
        out.append(f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'); continue
    if re.match(r'^\d+\. ',l):
        items=[]
        while i<len(L) and re.match(r'^\d+\. ',L[i]): items.append(re.sub(r'^\d+\. ','',L[i])); i+=1
        out.append('<ol>'+''.join(f'<li>{inl(x)}</li>' for x in items)+'</ol>'); continue
    if re.match(r'^\s*- ',l):
        items=[]
        while i<len(L) and (re.match(r'^\s*- ',L[i])):
            items.append(L[i]); i+=1
        html_=['<ul>']; depth=0
        for it in items:
            d=(len(it)-len(it.lstrip(' ')))//2
            while d>depth: html_.append('<ul>'); depth+=1
            while d<depth: html_.append('</ul>'); depth-=1
            txt=it.strip()[2:]
            if txt.startswith('[ ] '): html_.append(f'<li class="chk">☐ {inl(txt[4:])}</li>')
            else: html_.append(f'<li>{inl(txt)}</li>')
        while depth>0: html_.append('</ul>'); depth-=1
        html_.append('</ul>'); out.append(''.join(html_)); continue
    if l.startswith('!['):
        out.append(f'<figure>{inl(l)}</figure>'); i+=1; continue
    if l.strip()=='' : i+=1; continue
    para=[l]; i+=1
    while i<len(L) and L[i].strip() and not re.match(r'^(#|\||\s*- |!\[|\d+\. )',L[i]): para.append(L[i]); i+=1
    cls=' class="sub"' if para[0].startswith('Draft ') else ''
    out.append(f'<p{cls}>{inl(" ".join(para))}</p>')
css='''@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono&display=swap');
body{font-family:Inter,sans-serif;font-size:10.5pt;line-height:1.5;color:#16181d;margin:0}
h1.title{font-size:24pt;margin:0 0 4pt;letter-spacing:-.01em}.sub{color:#5d6370}
h2{font-size:15pt;margin:20pt 0 6pt;color:#16181d;border-bottom:1px solid #e6e8ec;padding-bottom:4pt;break-after:avoid}
h3{font-size:11.5pt;margin:14pt 0 4pt;color:#1f4fd6;break-after:avoid}
p{margin:5pt 0}ul,ol{margin:4pt 0 6pt 16pt;padding:0}li{margin:2pt 0}li.chk{list-style:none;margin-left:-14pt}
figure{margin:10pt 0 2pt;break-inside:avoid}figure img{width:100%;border:1px solid #e6e8ec;border-radius:6px}
table{border-collapse:collapse;width:100%;margin:6pt 0;font-size:9.5pt}th,td{border-bottom:1px solid #e6e8ec;padding:5pt 6pt;text-align:left;vertical-align:top}th{color:#5d6370;font-weight:500}
code{font-family:'JetBrains Mono';font-size:9pt}'''
open(dst,'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
print('ok')
