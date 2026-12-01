from dataclasses import dataclass, replace
@dataclass(frozen=True)
class Head:
    active: bool
    epoch: int
    control: int
    fetch_paused: bool

def suspend(head, scope):
    if scope == 'FETCH_ONLY': return replace(head,control=head.control+1,fetch_paused=True)
    if scope == 'ALL': return Head(False,head.epoch+1,head.control+1,True)
    raise ValueError(scope)

def permit(head, reviewed_epoch, purpose, decision, current=True, obligations=True, authority=True):
    return (authority and current and obligations and head.active and head.epoch==reviewed_epoch and decision=='ALLOW' and not(purpose=='FETCH' and head.fetch_paused))

def coverage(reviewed_scope, published, unknown):
    if reviewed_scope is None: return dict(numerator=None,denominator=None,ratio=None,unknown=unknown)
    s=set(reviewed_scope); n=len(s & set(published)); d=len(s)
    return dict(numerator=n,denominator=d,ratio=n/d if d else None,unknown=unknown)

def candidate_match(expected, actual, reviewed, scope_ok):
    return expected==actual and reviewed and scope_ok

def can_commit(lease_fence, current_fence, expected_epoch, head, state, lease_current, hash_ok):
    return state=='LEASED' and lease_current and hash_ok and lease_fence==current_fence and permit(head,expected_epoch,'FETCH','ALLOW')
