"""Python 3.10+. python solve.py [local-index.js] > solutions.csv"""
import csv, hashlib, heapq, itertools, json, re, sys, urllib.request
from functools import lru_cache

# Coxeter group [4,5]. Frame rotation is right multiplication by bc.
rules = "cc: bb: aa: ba:ab cbcb:bcbc cbcab:bcbca cacac:acaca cacabcbc:acacabcb cacabcabcaca:acacabcabcac"
rules = [pair.split(':') for pair in rules.split()]
@lru_cache(None)
def norm(x):
    while True:
        old = x
        for a,b in rules:
            x = x.replace(a,b)
        if x == old:
            return x

def cell(x):
    return min(norm(x+'bc'*i) for i in range(4))

def prepare(data):
    tiles = sorted(set(map(cell,data['tiles'])) - set(map(cell,data.get('walls',[]))))
    ids = {norm(x+'bc'*r): 4*i+r for i,x in enumerate(tiles) for r in range(4)}
    assert len(ids)==4*len(tiles)
    step = [[-1]*4 for _ in ids]
    for x,p in ids.items():
        for d,t in enumerate(('acbc','bcac','cbca','cacb')):
            step[p][d] = ids.get(norm(x+t),-1)
    def read(field):
        return tuple(sorted(ids[norm(x)] for x in data[field]))
    return ids[''], read('boxes'), read('triangles'), step

def solve(board, push_first):
    start, boxes, goals, step = board
    # A frame is 4*tile + rotation. Walk in the player's frame.
    # If the player moves p -> q -> t, the box moves q+r -> t+r.
    pushes = [[] for _ in step]
    reverse = [[] for _ in step]
    for box in range(len(step)):
        for d,t in enumerate(step[box]):
            back = step[box][(d+2)%4]
            if min(t,back)>=0:
                pushes[box].append((back//4,t))
                reverse[t].append(box)
    inf = 10**9
    distances = []
    for goal in goals:
        dist = [inf]*len(step)
        dist[goal]=0
        queue=[goal]
        for v in queue:
            for u in reverse[v]:
                if dist[u]==inf:
                    dist[u]=dist[v]+1
                    queue.append(u)
        distances.append(dist)
    @lru_cache(None)
    def bound(bs):
        return min(sum(d[b] for d,b in zip(distances,perm)) for perm in itertools.permutations(bs))
    # Lexicographic A*. Same player tile and boxes permit the same future
    # costs in any frame. Keep the actual frame to recover the correct keys.
    def cost(m,p):
        return (p,m) if push_first else (m,p)
    best={}
    todo=[]
    def offer(player,bs,path,count):
        g=cost(len(path),count)
        key=(player//4,bs)
        if key in best and best[key]<=g: return
        h=bound(bs)
        if h>=inf: return
        best[key]=g
        heapq.heappush(todo,((g[0]+h,g[1]+h),g,player,bs,path,count))
    offer(start,boxes,'',0)
    while todo:
        _,g,p,bs,path,count=heapq.heappop(todo)
        if best[p//4,bs]!=g: continue
        if bs==goals: return len(path),count,path
        occupied={b//4 for b in bs}
        reach={p//4:(p,'')}
        queue=[p]
        for v in queue:
            walk=reach[v//4][1]
            for k,w in zip('WASD',step[v]):
                if w>=0 and w//4 not in occupied and w//4 not in reach:
                    reach[w//4]=(w,walk+k)
                    queue.append(w)
        for b in bs:
            for back,t in pushes[b]:
                if back not in reach or t//4 in occupied: continue
                v,walk=reach[back]
                d=next(i for i,w in enumerate(step[v]) if w//4==b//4)
                q=step[v][d]
                assert step[q][d]//4==t//4 and (step[q][d]-q+b-t)%4==0
                new=tuple(sorted(t if x==b else x for x in bs))
                offer(q,new,path+walk+'WASD'[d],count+1)
    raise ValueError('no solution')

if __name__=='__main__':
    raw = open(sys.argv[1],'rb').read() if len(sys.argv)>1 else urllib.request.urlopen('https://sokyokuban.com/index.js',timeout=30).read()
    print('SHA256',hashlib.sha256(raw).hexdigest(),file=sys.stderr)
    levels=re.findall(r'name:"(\w+)",puzzle:`([^`]+)`',raw.decode())
    if not levels: raise ValueError('Check site format')
    out=csv.writer(sys.stdout)
    out.writerow('level name boxes min_moves pushes_at_min_moves moves_route moves_at_min_pushes min_pushes pushes_route'.split())
    for i,(name,raw_level) in enumerate(levels,1):
        board=prepare(json.loads(raw_level))
        out.writerow([i,name,len(board[1]),*solve(board,False),*solve(board,True)])
        sys.stdout.flush()
