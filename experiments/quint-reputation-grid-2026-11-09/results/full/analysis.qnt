module analysis {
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
}