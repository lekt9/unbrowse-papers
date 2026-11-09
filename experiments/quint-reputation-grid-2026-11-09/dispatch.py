#!/usr/bin/env python3
"""Dispatch Quint and decode its outputs. No payoffs, transitions or policy selection here."""
import argparse, concurrent.futures, hashlib, json, os, pathlib, subprocess, time
ROOT=pathlib.Path(__file__).resolve().parent
QUINT='/Users/lewistham/unbrowse-work/quint-tools/node_modules/.bin/quint'
os.environ['PATH']='/Users/lewistham/.nvm/versions/node/v22.23.3/bin:'+os.environ['PATH']

def run(args, log):
    with open(log,'w') as stream:
        subprocess.run([QUINT,*args],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,check=True)

def decode(x):
    if isinstance(x,list):return [decode(v) for v in x]
    if isinstance(x,dict):
        if '#bigint' in x:return int(x['#bigint'])
        return {k:decode(v) for k,v in x.items()}
    return x

def state_value(path, suffix):
    itf=json.loads(path.read_text())
    state=itf['states'][-1]
    matches=[v for k,v in state.items() if k.endswith('::'+suffix) or k==suffix]
    if len(matches)!=1:raise RuntimeError('Missing or ambiguous ITF variable '+suffix)
    return decode(matches[0])

def literal(x):
    if isinstance(x,bool):return 'true' if x else 'false'
    if isinstance(x,int):return str(x)
    if isinstance(x,str):return json.dumps(x)
    if isinstance(x,list):return 'List('+','.join(literal(v) for v in x)+')'
    if isinstance(x,dict):return '{'+','.join(k+':'+literal(v) for k,v in x.items())+'}'
    raise TypeError(type(x))

def batch(start,count,horizon,out):
    name='batch_'+str(start)
    source=out/(name+'.qnt')
    source.write_text('module '+name+' { import batch(START='+str(start)+',COUNT='+str(count)+',HORIZON='+str(horizon)+').* from "../../strategic" }\n')
    trace=out/(name+'.itf.json')
    run(['run',str(source),'--main='+name,'--invariant=consistent','--max-samples=1','--max-steps=0','--n-threads=1','--mbt','--out-itf='+str(trace),'--verbosity=1'],out/(name+'.log'))
    rows=state_value(trace,'rows')
    (out/(name+'.json')).write_text(json.dumps(rows,separators=(',',':'))+'\n')
    print('Quint finished policies',start,'through',start+count-1,flush=True)
    return rows

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--count',type=int,default=1944);ap.add_argument('--batch',type=int,default=8);ap.add_argument('--jobs',type=int,default=4);ap.add_argument('--horizon',type=int,default=32);ap.add_argument('--directory',default='results/full');args=ap.parse_args()
    out=ROOT/args.directory;out.mkdir(parents=True,exist_ok=True);began=time.time()
    # CLI bounds partition work only. The meanings of every ID and all analysis live in strategic.qnt.
    tasks=[(i,min(args.batch,args.count-i),args.horizon,out) for i in range(0,args.count,args.batch)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows=[row for result in pool.map(lambda task:batch(*task),tasks) for row in result]
    (out/'evaluations.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    summaries=[r['summary'] for r in rows]
    data=out/'data.qnt';data.write_text('module data { pure val summaries = '+literal(summaries)+' }\n')
    analysis=out/'analysis.qnt'
    analysis.write_text('''module analysis {
  import strategic.* from "../../strategic"
  import data.* from "./data"
  var result: { policies: int, environments: int, eligible: int, allCaseWinners: List[int],
    unresolvedClassifications: int, frontier: List[Summary], selections: List[int], heldout: List[{ id: int, cases: List[Case] }] }
  action init = {
    val fs=frontier(summaries)
    val picks=range(0,6).foldl(List(),(ps,i)=>{
      val best=fs.foldl(fs.nth(0),(a,b)=>if(b.objectives.nth(i).hi<a.objectives.nth(i).hi or (b.objectives.nth(i).hi==a.objectives.nth(i).hi and b.id<a.id)) b else a)
      if(ps.asSet().contains(best.id)) ps else ps.append(best.id)
    })
    result'={policies:summaries.length(),environments:68,
      eligible:summaries.select(s=>s.eligible).length(),
      allCaseWinners:summaries.foldl(List(),(s,x)=>if(x.deterred) s.append(x.id) else s),
      unresolvedClassifications:summaries.foldl(0,(s,x)=>s+x.uncertain),frontier:fs,selections:picks,
      heldout:picks.foldl(List(),(s,i)=>s.append({id:i,cases:range(68,72).foldl(List(),(cs,e)=>cs.append(solve(policy(i),environment(e),32)))}))}
  }
  action step = result'=result
  val consistent = summaries.asSet().forall(s=>s.valid) and result.policies==summaries.length()
}''')
    run(['run',str(analysis),'--main=analysis','--invariant=consistent','--max-samples=1','--max-steps=0','--n-threads=1','--mbt','--out-itf='+str(out/'analysis.itf.json'),'--verbosity=1'],out/'analysis.log')
    result=state_value(out/'analysis.itf.json','result')
    (out/'conclusions.json').write_text(json.dumps(result,indent=2)+'\n')
    metadata={'engine':'Quint 0.33.1 / Rust','model_sha256':hashlib.sha256((ROOT/'strategic.qnt').read_bytes()).hexdigest(),'horizon':args.horizon,'requested_policy_count':args.count,'seconds':time.time()-began,'analysis':'All policy definitions, payoffs, optimisation, screening, frontier and heldout selection evaluated by Quint. Python dispatch/export only.'}
    (out/'run.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print('Quint analysis complete:',out/'conclusions.json',flush=True)
if __name__=='__main__':main()
