import re,sys,xml.etree.ElementTree as ET
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
SP={'=','<','>','≤','≥','+','−','-','←','→','∥','≈','·','×','∈'}
def conv(e):
    tag=e.tag.split('}')[-1]; kids=list(e)
    if tag in('mi','mn','mtext'): return (e.text or '')
    if tag=='mo':
        t=(e.text or '').strip()
        return f' {t} ' if t in SP else t
    if tag=='mspace': return ' '
    if tag=='msub':
        b,sb=conv(kids[0]),conv(kids[1]).strip(); return f'{b}_{sb}' if len(sb)==1 else f'{b}_{{{sb}}}'
    if tag=='msup':
        b,sp=conv(kids[0]),conv(kids[1]).strip(); return f'{b}^{sp}' if len(sp)==1 else f'{b}^{{{sp}}}'
    if tag=='msubsup':
        return f'{conv(kids[0])}_{{{conv(kids[1]).strip()}}}^{{{conv(kids[2]).strip()}}}'
    if tag=='mfrac': return f'({conv(kids[0]).strip()}) / ({conv(kids[1]).strip()})'
    if tag=='msqrt': return 'sqrt('+''.join(conv(k) for k in kids)+')'
    if tag in('munderover','munder','mover'):
        b=conv(kids[0]); rest=[conv(k).strip() for k in kids[1:]]
        return b+('_{'+rest[0]+'}' if rest else '')+('^{'+rest[1]+'}' if len(rest)>1 else '')+' '
    return ''.join(conv(k) for k in kids)
def m2t(m):
    x=m.group(0)
    try: t=conv(ET.fromstring(x))
    except Exception as ex: t=re.sub(r'<[^>]+>','',x)
    return re.sub(r'\s+',' ',t).strip()
s=re.sub(r'<div class="eq">\s*(<math.*?</math>)\s*<span class="no">\((\d+)\)</span>\s*</div>',
         lambda m:'<p><code>'+m2t(re.match(r'.*',m.group(1),re.S))+'</code> ('+m.group(2)+')</p>',s,flags=re.S)
s=re.sub(r'<math.*?</math>',lambda m:'<code>'+m2t(m)+'</code>',s,flags=re.S)
s=re.sub(r'<sub>(.*?)</sub>',r'_\1',s); s=re.sub(r'<sup>(.*?)</sup>',r'^\1',s)
open(dst,'w').write(s)
