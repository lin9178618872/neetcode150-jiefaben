def parents(pre, post):
    stack = [pre[0]]; done = 0; answer = []
    for value in pre[1:]:
        while stack[-1] == post[done]:
            print('  pop', stack[-1], 'done->', done+1); stack.pop(); done += 1
        answer.append(stack[-1]); print('value', value, 'parent', stack[-1], 'stack', stack)
        stack.append(value)
    return answer
print(parents([1, 2, 4, 5, 3, 6, 7], [4, 5, 2, 6, 7, 3, 1]))
print([sum(l) for l in [[5], [8, 9], [2, 1, 3, 7], [4, 6]]])
def count(vals, parent):
    total = vals[:]; size = [1]*len(vals); m=0
    for i in range(len(vals)-1,-1,-1):
        print(i, total[i], size[i], total[i]//size[i], vals[i])
        if total[i]//size[i]==vals[i]: m+=1
        if parent[i]>=0: total[parent[i]]+=total[i]; size[parent[i]]+=size[i]
    return m
print(count([4, 8, 5, 0, 1, 6], [-1, 0, 0, 1, 1, 2]))
def deepest(tree):
    def dive(t):
        if t is None: return 0, None
        ld, la = dive(t[1]); rd, ra = dive(t[2])
        r = (ld+1, la) if ld>rd else (rd+1, ra) if rd>ld else (ld+1, t[0])
        print('node', t[0], ld, rd, r); return r
    return dive(tree)[1]
print(deepest([3, [5, [6, None, None], [2, None, None]], [1, None, None]]))
def sizes(children):
    answer = [0]*len(children); seen=0; stack=[(0,False)]
    while stack:
        node, f = stack.pop()
        if f:
            answer[node]=seen-answer[node]; print('finish', node, seen, answer[node]); continue
        answer[node]=seen; print('enter', node, 'seen', seen); seen+=1
        stack.append((node,True))
        for c in children[node]: stack.append((c,False))
    return answer
print(sizes([[1, 2], [3], [], []]))
def count_prefix(prefix, n):
    total=0; first=last=prefix
    while first<=n:
        total+=min(last,n)-first+1; print(first,last,total); first*=10; last=last*10+9
    return total
print(count_prefix(1,13))
def pick(words, query):
    def common(word):
        same=0
        for x,y in zip(reversed(word), reversed(query)):
            if x!=y: break
            same+=1
        return same
    best=0
    for i,w in enumerate(words):
        print(i,w,(common(w),-len(w)))
        if (common(w),-len(w))>(common(words[best]),-len(words[best])): best=i
    return best
print(pick(["abcd", "bcd", "xbcd"], "cd"))
import heapq
def counts(cells, queries):
    heap=cells[:]; heapq.heapify(heap); points=0; answer=[0]*len(queries)
    print('order', sorted(range(len(queries)), key=lambda i: queries[i]), 'heap', heap)
    for index in sorted(range(len(queries)), key=lambda i: queries[i]):
        while heap and heap[0]<queries[index]:
            heapq.heappop(heap); points+=1
        answer[index]=points; print(index, queries[index], points)
    return answer
print(counts([2, 5, 7, 3, 5, 3], [5, 6, 2]))
def merges(nums):
    nums=nums[:]; c=0
    while any(nums[i]>nums[i+1] for i in range(len(nums)-1)):
        i=min(range(len(nums)-1), key=lambda j: nums[j]+nums[j+1])
        nums[i:i+2]=[nums[i]+nums[i+1]]; c+=1; print(i, nums)
    return c
print(merges([5, 2, 3, 1]))
print(min([0,2], key=lambda s: (s - 4) % 3), [(s-4)%3 for s in [0,2]], 4%3)
