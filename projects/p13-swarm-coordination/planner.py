"""Offline fulfillment optimizer. Candidate modules share a 25-decode search budget."""
import ast
import copy
import random

SITES=('west','east')
RANKERS=('order_score','depot_score')
SEARCH=('seed','scarcity','rebalance','swap','reinsert','diversify')
TARGETS=RANKERS+SEARCH
BUDGET=25
BASE={
    'order_score':"def order_score(state, event):\n    return max(event['value'].values())",
    'depot_score':"def depot_score(state, event):\n    return event['value']",
    **{name:f"def {name}(state, event):\n    return state['sequence']" for name in SEARCH},
}
CONTRACT={
    'order_score':"Rank an order for the initial greedy plan. Higher number goes first. Event is the order record. State gives all orders and initial capacities. Balance profit, unit usage, and how many depots the order can use.",
    'depot_score':"Choose a depot for an eligible order during greedy allocation. Higher score wins. Event gives order, site, value, remaining stock and slots, and remaining capacities across sites. Rank choices while preserving scarce space for other orders.",
    'seed':"Propose a new full sequence to seed greedy allocation. Explore scoring strategies beyond the initial ordering. Return IDs of every order exactly once.",
    'scarcity':"Propose a sequence based on competition for each depot, eligible sites, and unit or slot capacity. Return IDs of every order exactly once.",
    'rebalance':"Use incumbent assignment and leftover capacities to propose a sequence that moves flexible orders to different depots or gives constrained ones first access. Return IDs exactly once.",
    'swap':"Vary two or more positions in the incumbent sequence. Consider the strongest rejected orders and the accepted orders competing for capacity. Return IDs exactly once.",
    'reinsert':"Move rejected orders earlier or accepted low-value orders later to explore profitable substitutions. Return IDs exactly once.",
    'diversify':"Generate another feasible candidate order sequence with deterministic diversification, using the attempt counter. Return IDs exactly once.",
}

def bounded_range(*args):
    values=range(*args)
    if len(values)>10_000:
        raise ValueError('A candidate loop exceeds the supported range')
    return values

SAFE={'len':len,'sum':sum,'min':min,'max':max,'sorted':sorted,'all':all,'any':any,'range':bounded_range,
      'str':str,'int':int,'bool':bool,'list':list,'dict':dict,'tuple':tuple,'enumerate':enumerate,'abs':abs,'zip':zip,'reversed':reversed,'set':set}
METHODS={'get','items','values','keys','append','pop','copy','index','insert','reverse','sort','extend'}
NODES=(ast.Module,ast.FunctionDef,ast.arguments,ast.arg,ast.Return,ast.Assign,ast.AugAssign,ast.If,ast.For,ast.Break,ast.Continue,ast.While,ast.Pass,
       ast.Expr,ast.Call,ast.Attribute,ast.keyword,ast.Name,ast.Load,ast.Store,ast.Constant,ast.Subscript,ast.Slice,ast.Dict,ast.List,
       ast.Tuple,ast.ListComp,ast.DictComp,ast.GeneratorExp,ast.comprehension,ast.Compare,ast.BoolOp,ast.IfExp,ast.And,ast.Or,ast.UnaryOp,
       ast.Not,ast.USub,ast.UAdd,ast.BinOp,ast.Add,ast.Sub,ast.Mult,ast.FloorDiv,ast.Div,ast.Mod,ast.Eq,ast.NotEq,ast.Gt,ast.GtE,ast.Lt,
       ast.LtE,ast.In,ast.NotIn,ast.Is,ast.IsNot,ast.Lambda)
def checked(name,source):
    if not isinstance(source,str) or len(source)>6000: return None
    try: t=ast.parse(source,mode='exec')
    except (SyntaxError,ValueError): return None
    if len(t.body)!=1 or not isinstance(t.body[0],ast.FunctionDef): return None
    fn=t.body[0]; a=fn.args
    if (fn.name!=name or [x.arg for x in a.args]!=['state','event'] or a.defaults or a.posonlyargs or a.kwonlyargs
        or a.vararg or a.kwarg or fn.decorator_list or fn.returns or any(x.annotation for x in a.args)
        or getattr(fn,'type_params',[])):
        return None
    all_nodes=list(ast.walk(t))
    if len(all_nodes)>2000 or sum(isinstance(n,ast.FunctionDef) for n in all_nodes)!=1: return None
    for n in all_nodes:
        if not isinstance(n,NODES): return None
        if isinstance(n,ast.Name) and (n.id.startswith('_') or (isinstance(n.ctx,ast.Store) and n.id in SAFE)):
            return None
        if isinstance(n,ast.arg) and n.arg.startswith('_'): return None
        if isinstance(n,ast.Attribute) and n.attr not in METHODS: return None
        if isinstance(n,ast.Call):
            if isinstance(n.func,ast.Name):
                if n.func.id not in SAFE: return None
            elif not isinstance(n.func,ast.Attribute) or n.func.attr not in METHODS: return None
        if isinstance(n,ast.Constant) and (type(n.value) not in (str,int,float,bool,type(None)) or
            (type(n.value) in (int,float) and abs(n.value)>1_000_000_000) or (isinstance(n.value,str) and len(n.value)>160)):
            return None
    return compile(t,'<fulfillment policy candidate>','exec')

def compile_policy(policy):
    functions={}
    for name,source in policy.items():
        built=checked(name,source)
        if built is None: raise ValueError('Invalid fulfillment module')
        scope={'__builtins__':SAFE.copy()}
        exec(built,scope)
        functions[name]=scope[name]
    return functions

def case(seed,index):
    rng=random.Random(seed+index*7919)
    capacities={site:{'stock':rng.randint(12,19),'slots':rng.randint(4,6)} for site in SITES}
    orders=[]
    for j in range(rng.randint(17,23)):
        units=rng.randrange(1,7)
        # Near ties and depot-specific demand make locally good choices conflict.
        weight=rng.randrange(0,14)+units*rng.randrange(2,7)
        service=rng.randrange(3)
        values={site:max(1,weight+rng.randrange(-10,11)+(7 if site==SITES[service%2] and service else 0))
                for site in SITES if rng.random()>.30}
        if not values: values[rng.choice(SITES)]=max(1,weight)
        orders.append({'id':j,'units':units,'value':values,'service':service})
    return {'orders':orders,'capacity':capacities}

def optimal(scene):
    """Independent exhaustive dynamic program across remaining capacities."""
    x,y=(scene['capacity'][site] for site in SITES)
    plans={(x['stock'],x['slots'],y['stock'],y['slots']):0}
    for o in scene['orders']:
        u=o['units']
        nxt=plans.copy()
        for (a,p,b,q),value in plans.items():
            if a>=u and p and 'west' in o['value']:
                state=(a-u,p-1,b,q)
                nxt[state]=max(nxt.get(state,-1),value+o['value']['west'])
            if b>=u and q and 'east' in o['value']:
                state=(a,p,b-u,q-1)
                nxt[state]=max(nxt.get(state,-1),value+o['value']['east'])
        plans=nxt
    return max(plans.values())

def evaluate_plan(scene,assignment):
    by_id={o['id']:o for o in scene['orders']}
    limit=scene['capacity']
    used={site:{'stock':0,'slots':0} for site in SITES}
    value=0
    for got,site in assignment.items():
        order=by_id[got]
        assert site in order['value']
        used[site]['stock']+=order['units']
        used[site]['slots']+=1
        assert used[site]['stock']<=limit[site]['stock'] and used[site]['slots']<=limit[site]['slots']
        value+=order['value'][site]
    return value

def plan(scene,policy):
    tools=compile_policy(policy)
    lookup={x['id']:x for x in scene['orders']}
    ids=set(lookup)
    cfg={'orders':scene['orders'],'by_id':lookup,'capacity':scene['capacity']}
    def num(value):
        if type(value) is not int: raise TypeError('A ranking hook must return an integer')
        return value
    def decode(sequence):
        remains=copy.deepcopy(scene['capacity'])
        assigned={}
        for idx in sequence:
            order=lookup[idx]
            choices=[site for site,fee in order['value'].items()
                     if remains[site]['stock']>=order['units'] and remains[site]['slots']>0]
            if not choices: continue
            def rank(site):
                view=dict(cfg,remaining=remains)
                target={'site':site,'value':order['value'][site],'order':order,
                        'stock':remains[site]['stock'],'slots':remains[site]['slots']}
                return num(tools['depot_score'](copy.deepcopy(view),copy.deepcopy(target)))
            site=max(choices,key=rank)
            assigned[idx]=site
            remains[site]['stock']-=order['units']
            remains[site]['slots']-=1
        return evaluate_plan(scene,assigned),assigned,remains
    initial=sorted(scene['orders'],key=lambda x:-num(tools['order_score'](copy.deepcopy(cfg),copy.deepcopy(x))))
    best_sequence=[x['id'] for x in initial]
    best,best_assignment,remaining=decode(best_sequence)
    for step in range(BUDGET-1):
        view=dict(cfg,sequence=best_sequence,assignment=best_assignment,remaining=remaining)
        candidate=tools[SEARCH[step%len(SEARCH)]](copy.deepcopy(view),{'attempt':step//len(SEARCH),'step':step})
        if not isinstance(candidate,list) or len(candidate)!=len(ids) or any(type(x) is not int for x in candidate) or set(candidate)!=ids:
            raise ValueError('Search modules must return a complete permutation')
        if candidate==best_sequence: continue
        value,allocation,current=decode(candidate)
        if value>best:
            best,best_sequence,best_assignment,remaining=value,candidate,allocation,current
    return best

def dev_score(policy):
    return [plan(case(198197,idx),policy) for idx in range(12)]

def hidden_score(policy,start,stop,seed):
    data=[]
    for idx in range(start,stop):
        scene=case(seed,idx)
        bound=optimal(scene)
        score=plan(scene,policy)
        assert 0<=score<=bound and bound>0
        data.append([score,bound])
    return data

def smoke():
    toy={'capacity':{'west':{'stock':3,'slots':1},'east':{'stock':3,'slots':1}},
         'orders':[{'id':0,'units':3,'value':{'west':9,'east':4},'service':1},
                   {'id':1,'units':3,'value':{'west':8},'service':2}]}
    assert optimal(toy)==12 and plan(toy,BASE)==9
    return True
