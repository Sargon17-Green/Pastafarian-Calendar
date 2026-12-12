"""தனி ஒப்பீட்டு மாதிரியின் சிறு குடும்பங்களை முழுவதும் விரித்து சரிபார்."""
from itertools import combinations, permutations, product, pairwise
from collections import Counter
from model54 import partition, distinct, lengths, at_most, check
from weave54 import _factors, _unrank
from years54 import check_frozen
import json

def words(limit, prefix=()):
    if not any(limit):
        yield list(prefix)
        return
    for j,amount in enumerate(limit):
        if amount>0:
            yield from words(limit[:j]+(amount-1,)+limit[j+1:],prefix+(j+1,))

def audit():
    stats=Counter()
    for g in range(6,13):
        for k in range(6,g+1):
            for fixed in [None,*range(1,g)]:
                q=0
                for cuts in combinations(range(1,g),k-1):
                    if fixed is not None and fixed not in cuts:
                        continue
                    q+=1
                    check(partition(g,k,fixed,q)==[b-a for a,b in pairwise((0,*cuts,g))],'துண்டுகள்')
                stats['partition']+=q
    for n in range(1,8):
        for k in range(1,n+1):
            for q,row in enumerate(permutations(range(1,n+1),k),1):
                check(distinct(n,k,q)==list(row),'பெயர்கள்')
                stats['names']+=1
    for m in (1,2,3,4):
        for t in range(13):
            count=0
            for row in product(range(t+1),repeat=m):
                if sum(row)!=t:
                    continue
                count+=1
                check(lengths(4*m+t,m,count)==[v+4 for v in row],'நீளங்கள்')
            check(count==at_most(m,t)-at_most(m,t-1),'மொத்தம்')
            stats['lengths']+=count
    for m in range(1,5):
        for size in product(range(2,5),repeat=m):
            if sum(size)>10:
                continue
            count=0
            family=_factors(size)
            for word in words(size):
                if any(word.index(i)>word.index(i+1) or word[::-1].index(i)<word[::-1].index(i+1)
                       for i in range(1,m)):
                    continue
                count+=1
                check(word==_unrank(size,family.copy(),count),'சொல்')
            check(count==family[-1][0],'நெசவின் மொத்தம்')
            stats['weavings']+=count
            stats['families']+=1
    return stats

if __name__=='__main__':
    check_frozen()
    print(json.dumps(audit(),sort_keys=True))
