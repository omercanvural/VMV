"""Reconstruct the speaker from learned receiver weights and heard messages only."""
from player import np
from collections import Counter

def invert(weights,heard):
    """Returns a map from four-output functions to heard IDs and productions by equality pattern.
    No teacher, operation inventory, source messages, expected outputs or pattern labels enter this function.
    """
    n=(heard!=0).sum(1)
    last=heard[np.arange(len(heard)),n-1]
    signatures,counts=np.unique(n*(len(weights['gate']))+last,return_counts=True)
    candidates=Counter()
    for code,count in zip(signatures.tolist(),counts.tolist()):
        length,tail=divmod(code,len(weights['gate']))
        scores=weights['base']+weights['len'][length]+weights['gate'][tail]
        route=scores[:,:length].argmax(1).tolist()
        used=sorted(set(route))
        # A compressed message uses each action slot at least once.
        if used!=list(range(len(used))) or length-len(used)>1:continue
        first=list(dict.fromkeys(route))
        pattern=''.join(str(first.index(j)+1)for j in route)
        order=tuple(route.index(i)for i in used)
        candidates[pattern,order,tail if length>len(used) else 0]+=count
    rules={}
    for (pattern,order,tag),votes in candidates.most_common():
        if pattern not in rules:
            rules[pattern]=[list(order),tag]
        if len(rules)==9:break
    if len(rules)!=9:return None
    tags={tag for order,tag in rules.values() if tag}
    tokens=sorted(set(np.unique(heard).tolist())-tags-{0})
    dictionary={}
    for token in tokens:
        meaning=tuple(weights['action'][token].argmax(1).tolist())
        if meaning in dictionary:return None
        dictionary[meaning]=token
    return dictionary,rules
