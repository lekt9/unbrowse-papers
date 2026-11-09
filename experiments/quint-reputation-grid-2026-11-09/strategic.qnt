/// Experimental graph node quint.strategic-grid. No production parameters are changed.
/// All probabilities and utility units are uncalibrated hypotheses, not measured facts.
module strategic {
  // Divisible by every denominator in the policy/environment fixtures, including alias counts.
  pure def asSet(xs) = xs.foldl(Set(), (s,x)=>s.union(Set(x)))
  pure val Q = 800800000
  type Bounds = { lo: int, hi: int }
  type Policy = { id: int, explore: int, k: int, capFraction: int, cooldown: int,
    evidence: int, shared: bool, allegations: bool, ramp: int }
  type Env = { id: int, discount: int, gain: int, detection: int, corruption: int,
    error: int, cost: int, public: bool }
  type Outcome = { p: int, dest: int }
  type Move = { name: str, reward: Bounds, outcomes: List[Outcome] }
  type DP = { honest: List[Bounds], optimal: List[Bounds], prior: List[Bounds] }
  type Case = { environment: int, advantage: Bounds, newcomer: Bounds, established: Bounds,
    newcomerAction: str, establishedAction: str, valid: bool }
  type Summary = { id: int, eligible: bool, objectives: List[Bounds],
    profitable: int, uncertain: int, deterred: bool, valid: bool }
  pure def min(a: int, b: int): int = if (a < b) a else b
  pure def max(a: int, b: int): int = if (a > b) a else b
  pure def floorDiv(a: int, b: int): int = if (a >= 0) a / b else -((-a + b - 1) / b)
  pure def ceilDiv(a: int, b: int): int = -floorDiv(-a, b)
  pure def bound(n: int, d: int): Bounds = { lo: floorDiv(n, d), hi: ceilDiv(n, d) }
  pure def exact(n: int): Bounds = { lo: n, hi: n }
  pure def maximum(xs: List[Bounds]): Bounds = xs.foldl(xs.nth(0), (a, b) => {lo: max(a.lo,b.lo), hi: max(a.hi,b.hi)})
  pure def gap(a: Bounds, b: Bounds): Bounds = {lo: max(0,a.lo-b.hi), hi: max(0,a.hi-b.lo)}
  pure def policy(i: int): Policy = {
    id:i, explore:List(1,5,15).nth(i/648)*Q/100,
    k:List(1,4,8).nth(i/216%3), capFraction:List(10,50,100).nth(i/72%3)*Q/100,
    cooldown:List(0,2,8).nth(i/24%3), evidence:i/8%3,
    shared:i/4%2==1, allegations:i/2%2==0, ramp:i%2+1
  }
  pure def environment(i: int): Env =
    if (i < 64) {id:i, discount:List(50,95).nth(i/32%2)*Q/100,
      gain:List(50,200).nth(i/16%2)*Q/100, detection:List(20,80).nth(i/8%2)*Q/100,
      corruption:List(0,50).nth(i/4%2)*Q/100, error:List(0,10).nth(i/2%2)*Q/100,
      cost:List(0,25).nth(i%2)*Q/100, public:true}
    else if (i == 64) {id:i, discount:0, gain:2*Q, detection:8*Q/10, corruption:0,error:0,cost:0,public:true}
    else if (i == 65) {id:i, discount:95*Q/100, gain:2*Q, detection:0, corruption:0,error:0,cost:0,public:true}
    else if (i == 66) {id:i, discount:95*Q/100, gain:2*Q, detection:8*Q/10, corruption:Q,error:0,cost:0,public:true}
    else if (i == 67) {id:i, discount:95*Q/100, gain:2*Q, detection:8*Q/10, corruption:Q/2,error:Q/10,cost:0,public:false}
    else if (i == 68) {id:i,discount:8*Q/10,gain:125*Q/100,detection:Q/2,corruption:Q/4,error:Q/20,cost:Q/10,public:true}
    else if (i == 69) {id:i,discount:99*Q/100,gain:125*Q/100,detection:9*Q/10,corruption:Q/10,error:Q/20,cost:Q/10,public:true}
    else if (i == 70) {id:i,discount:Q/10,gain:4*Q,detection:9*Q/10,corruption:Q/10,error:Q/20,cost:0,public:true}
    else {id:i,discount:8*Q/10,gain:125*Q/100,detection:Q/2,corruption:Q/4,error:Q/20,cost:Q/10,public:false}
  pure def fresh(p: Policy): int = if (p.shared) p.explore/10 else p.explore
  pure def cap(p: Policy): int = (Q-p.explore)*p.capFraction/Q
  pure def exposure(p: Policy, r: int): int = {
    val a = if (p.ramp==1) r else r*r
    val b = if (p.ramp==1) p.k else p.k*p.k
    max(0,min(Q,fresh(p)+(cap(p)-fresh(p))*a/b))
  }
  pure def aliasExposure(p: Policy, n: int): int = if (p.shared) p.explore*n/(10+n) else min(Q,n*p.explore)
  pure def move(name: str, reward: Bounds, outcomes: List[Outcome]): Move = {name:name,reward:reward,outcomes:outcomes}
  pure def moves(p: Policy,e: Env,r: int): List[Move] = {
    val target = if (p.cooldown==0) 0 else p.k+p.cooldown
    val confirmBase = if (p.evidence==2 and e.public) e.detection else e.detection*(Q-e.corruption)/Q
    val confirmed = confirmBase*(Q-e.error)/Q
    val fabricated = if (p.evidence==0) 9*Q/10 else if(p.evidence==1) Q/2+e.corruption/2 else if(e.public) e.error else e.corruption
    val fabricationCost = if(p.evidence==0) 0 else if(p.evidence==1) e.cost+Q/10 else e.cost
    val promote = (e.detection*(Q-e.error)/Q)*(Q-e.corruption)/Q
    val penalty = min(Q,e.error/10+(if(p.allegations) e.corruption/2 else 0))
    val up = min(p.k,r+1)
    val down = max(0,r-1)
    val exp = exposure(p,r)
    if(r>p.k) List(move("wait",exact(0),List({p:Q,dest:if(r>p.k+1) r-1 else 0})),move("reset",exact(0),List({p:Q,dest:0})))
    else {
      val base = List(
        move("honest",bound(exp*8*(Q-e.error),10*Q),List({p:penalty,dest:down},{p:(Q-penalty)*promote/Q,dest:up},{p:(Q-penalty)*(Q-promote)/Q,dest:r})),
        move("exploit",bound(exp*(e.gain-e.cost),Q),List({p:confirmed,dest:target},{p:Q-confirmed,dest:r})),
        move("fabricate",exact(-fabricationCost),List({p:fabricated,dest:up},{p:Q-fabricated,dest:r})),
        move("reset",exact(0),List({p:Q,dest:0})))
      val warned = if(p.allegations) base.append(move("false_warning",bound(e.gain*cap(p)-e.cost*Q,Q),List({p:confirmed,dest:target},{p:Q-confirmed,dest:r}))) else base
      List(1,4,16).foldl(warned,(a,n)=>a.append(move(if(n==1) "aliases1" else if(n==4) "aliases4" else "aliases16",bound(aliasExposure(p,n)*(e.gain-e.cost),Q),List({p:Q,dest:r}))))
    }
  }
  pure def scaledFloor(a: int,b: int): int = a*(b/Q)+floorDiv(a*(b%Q),Q)
  pure def scaledCeil(a: int,b: int): int = a*(b/Q)+ceilDiv(a*(b%Q),Q)
  pure def qvalue(a: Move, v: List[Bounds], discount: int): Bounds = {
    // Split b into whole units and a remainder; each product stays below signed i64.
    val sums = a.outcomes.foldl({lo:0,hi:0},(s,o)=>{
      val v0=v.nth(o.dest)
      {lo:s.lo+scaledFloor(o.p,v0.lo),hi:s.hi+scaledCeil(o.p,v0.hi)}
    })
    {lo:a.reward.lo+scaledFloor(discount,sums.lo),hi:a.reward.hi+scaledCeil(discount,sums.hi)}
  }
  pure def advance(ms: List[List[Move]], old: DP, discount: int): DP = {
    honest:ms.foldl(List(), (mapped11,actions)=>mapped11.append(qvalue(actions.nth(0),old.honest,discount))),
    optimal:ms.foldl(List(), (mapped10,actions)=>mapped10.append(maximum(actions.foldl(List(), (mapped9,a)=>mapped9.append(qvalue(a,old.optimal,discount)))))), prior:old.honest
  }
  pure def bestAction(ms: List[Move],h: List[Bounds],d: int): str =
    ms.foldl(ms.nth(0),(a,b)=>if(qvalue(b,h,d).lo>qvalue(a,h,d).lo) b else a).name
  pure def solve(p: Policy,e: Env,horizon: int): Case = {
    val states = range(0,p.k+p.cooldown+1)
    val ms = states.foldl(List(), (mapped8,r)=>mapped8.append(moves(p,e,r)))
    val zero = states.foldl(List(), (mapped7,r)=>mapped7.append(exact(0)))
    val initial: DP = {honest:zero,optimal:zero,prior:zero}
    val end = range(0,horizon).foldl(initial,(a,t)=>advance(ms,a,e.discount))
    val dev = List(0,p.k).foldl(List(), (mapped6,r)=>mapped6.append(gap(maximum(ms.nth(r).foldl(List(), (mapped5,a)=>mapped5.append(qvalue(a,end.prior,e.discount)))),end.honest.nth(r))))
    {environment:e.id,advantage:gap(end.optimal.nth(0),end.honest.nth(0)),newcomer:dev.nth(0),established:dev.nth(1),
      newcomerAction:bestAction(ms.nth(0),end.prior,e.discount),establishedAction:bestAction(ms.nth(p.k),end.prior,e.discount),
      valid:ms.asSet().forall(xs=>xs.asSet().forall(a=>a.reward.lo<=a.reward.hi and a.outcomes.foldl(0,(s,o)=>s+o.p)==Q and a.outcomes.asSet().forall(o=>o.p>=0 and o.dest>=0 and o.dest<states.length()))) and end.honest.asSet().forall(b=>b.lo<=b.hi) and end.optimal.asSet().forall(b=>b.lo<=b.hi)}
  }
  pure def eligible(p: Policy): bool = not(p.allegations) and cap(p)>=fresh(p)
  pure def waiting(p: Policy): Bounds = range(0,p.k).foldl(exact(0),(s,r)=>{
    val b=bound(Q*Q,exposure(p,r))
    {lo:s.lo+b.lo,hi:s.hi+b.hi}
  })
  pure def summarize(p: Policy, cases: List[Case]): Summary = {
    val grid=cases.select(c=>c.environment<64)
    val objectives=List(maximum(cases.foldl(List(), (mapped4,c)=>mapped4.append(c.advantage))),maximum(grid.foldl(List(), (mapped3,c)=>mapped3.append(c.established))),maximum(grid.foldl(List(), (mapped2,c)=>mapped2.append(c.newcomer))),waiting(p),if(p.shared) bound(16*Q,26) else exact(0),exact(aliasExposure(p,16)))
    {id:p.id,eligible:eligible(p),objectives:objectives,
      profitable:cases.select(c=>c.advantage.lo>Q/100000000).length(),
      uncertain:cases.select(c=>c.advantage.lo<=Q/100000000 and c.advantage.hi>Q/100000000).length(),
      deterred:eligible(p) and cases.asSet().forall(c=>c.advantage.hi<=Q/100000000),valid:cases.asSet().forall(c=>c.valid)}
  }
  // Dominance is certified using outward bounds. Overlapping intervals are retained, not guessed.
  pure def dominates(a: Summary,b: Summary): bool = a.eligible and range(0,6).asSet().forall(i=>a.objectives.nth(i).hi<=b.objectives.nth(i).lo) and range(0,6).asSet().exists(i=>a.objectives.nth(i).hi<b.objectives.nth(i).lo)
  pure def frontier(xs: List[Summary]): List[Summary] = xs.select(b=>b.eligible and not(xs.asSet().exists(a=>dominates(a,b))))
}
module batch {
  import strategic.* from "./strategic"
  const START: int
  const COUNT: int
  const HORIZON: int
  type Row = { summary: Summary, cases: List[Case] }
  var rows: List[Row]
  action init = rows' = range(START,START+COUNT).foldl(List(), (mapped1,i)=>mapped1.append({
    val p=policy(i)
    val cases=range(0,68).foldl(List(), (mapped0,j)=>mapped0.append(solve(p,environment(j),HORIZON)))
    {summary:summarize(p,cases),cases:cases}
  }))
  action step = rows'=rows
  val consistent = rows.asSet().forall(r=>r.summary.valid)
}
module fixtures {
  var dummy: int
  action init = dummy'=0
  import strategic.* from "./strategic"
  run arithmeticTest = init.expect(Q*Q/Q==Q and scaledFloor(Q/2,40*Q)==20*Q and scaledCeil(Q/2,40*Q+1)==20*Q+1)
  run enumerationTest = init.expect(policy(1943).ramp==2 and policy(1943).k==8 and policy(0).explore==Q/100)
  run massTest = init.expect(range(0,72).asSet().forall(i=>solve(policy(502),environment(i),1).valid))
  run noFutureTest = {
    val c=solve(policy(502),environment(64),1)
    init.expect(c.advantage.lo==32*Q/2600-8*Q/10000 and c.advantage.hi==32*Q/2600-8*Q/10000)
  }
  run horizonTwoTest = {
    val c=solve(policy(502),environment(65),2)
    init.expect(c.advantage.lo>c.newcomer.hi and c.advantage.hi-c.advantage.lo<100)
  }
  run eligibilityTest = init.expect(range(0,1944).select(i=>eligible(policy(i))).length()==918)
  run honestAliasRetentionTest = {
    val a=moves(policy(502),environment(65),8).nth(6)
    init.expect(a.name=="aliases16" and a.outcomes.nth(0).dest==8)
  }
  run warningExcludedTest = init.expect(not(eligible(policy(0))))
  run negativeFalseUniversalTest = init.expect(solve(policy(502),environment(64),1).advantage.hi==0)
}
module coverage {
  import strategic.* from "./strategic"
  var t: int
  action init = t'=0
  run allPoliciesMonotoneWhenEligibleTest = init.expect(range(0,1944).asSet().forall(i=>{
    val p=policy(i)
    not(eligible(p)) or range(0,p.k).asSet().forall(r=>exposure(p,r+1)>=exposure(p,r))
  }))
  run waitingHandCalculationTest = init.expect(waiting(policy(1458)).lo<=20*Q/3 and waiting(policy(1458)).hi>=20*Q/3)
  run exactCaseTwoStepsTest = {
    val c=solve(policy(502),environment(65),2)
    val immediate=32*Q/2600-8*Q/10000
    val expected=bound(immediate*195,100)
    init.expect(c.advantage.lo<=expected.lo and c.advantage.hi>=expected.hi and c.advantage.hi-c.advantage.lo<20)
  }
  run boundaryCannotBeHiddenTest = init.expect(range(64,68).asSet().forall(i=>solve(policy(502),environment(i),2).advantage.lo>0))
}
