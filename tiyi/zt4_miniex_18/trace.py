import math, bisect
from collections import Counter
from itertools import product
# steps(3)
known={1:0}
def power(y):
    if y not in known:
        known[y] = power(y//2)+1 if y%2==0 else power(3*y+1)+1
    return known[y]
print(power(3), known)
# race
costs,change,total=[2,8],5,4
best=[math.inf]*(total+1); best[0]=-change
for i in range(1,total+1):
    for laps in range(1,min(i,len(costs))+1):
        best[i]=min(best[i],best[i-laps]+change+costs[laps-1])
    print('race',i,best)
# lis
tails=[]
for v in [3,1,2,5,4]:
    s=bisect.bisect_left(tails,v)
    if s==len(tails): tails.append(v)
    else: tails[s]=v
    print('lis',v,s,tails)
# add_column
ways=[1,0,0]; c=Counter("ab"); print(c)
for j in range(2,-1,-1):
    ways[j+1] if False else None
for j in range(len("aab")-1,-1,-1):
    print('j',j)
