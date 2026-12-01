"""Pure candidate policy reference, no DB/HTTP/real provider. Test only."""
import hashlib,hmac
from dataclasses import dataclass,replace

def bucket(user, model, salt):
    payload=(model+"\0"+user).encode()
    return int.from_bytes(hmac.new(salt,payload,hashlib.sha256).digest()[:8],"big") % 10000

@dataclass(frozen=True)
class Context:
    provider_state:str="ENABLED"
    state:str="CANARY"
    provider_epoch:int=1
    release_provider_epoch:int=1
    model_epoch:int=1
    release_version:int=1
    model_version:int=1
    provider_version:int=1
    credential_version:int=1
    auth_id:str="auth-1"
    credential_id:str="credential-1"
    price_id:str="price-1"
    scope:str="END_USER_SERVICE"
    auth_status:str="APPROVED"
    start:int=10
    end:int=100
    now:int=50
    region_allowed:bool=True
    credential_active:bool=True
    price_valid:bool=True
    evidence_valid:bool=True
    entitlement:bool=True
    allowed_capability:bool=True
    exam_allowed:bool=True
    budget_reserved:bool=True
    core_available:bool=True
    audience_allowed:bool=True
    bps:int=10000
    bucket:int=500

def check(c):
    if not c.core_available:return "CORE_UNAVAILABLE"
    if c.provider_state!="ENABLED" or c.state not in ("CANARY","ACTIVE"):return "BLOCKED"
    if c.provider_epoch!=c.release_provider_epoch:return "STALE_RELEASE"
    if c.scope!="END_USER_SERVICE" or c.auth_status!="APPROVED" or not c.start<=c.now<c.end or not c.region_allowed:return "AUTH_DENIED"
    if not c.credential_active or not c.price_valid or not c.evidence_valid:return "DEPENDENCY_INVALID"
    if not (c.entitlement and c.allowed_capability and c.exam_allowed and c.budget_reserved):return "REQUEST_DENIED"
    if not c.audience_allowed or (c.state=="CANARY" and c.bucket>=c.bps):return "NOT_IN_AUDIENCE"
    return "ALLOW"

def snapshot(c):
    return (c.provider_epoch,c.model_epoch,c.release_version,c.model_version,c.provider_version,c.credential_version,c.auth_id,c.credential_id,c.price_id)

@dataclass
class Permit:
    versions:tuple
    expiry:int
    state:str="ISSUED"
    binding:str="hash:worker"
    def claim(self,c,binding="hash:worker"):
        if self.state!="ISSUED":return False
        if c.now>=self.expiry or snapshot(c)!=self.versions or binding!=self.binding or check(c)!="ALLOW":return False
        self.state="CLAIMED";return True
    def revoke(self):
        if self.state=="ISSUED":self.state="REVOKED";return True
        return False
    def receipt(self,outcome,evidence=False):
        if self.state not in ("CLAIMED","UNKNOWN"):return "NO_CHANGE"
        if outcome=="UNKNOWN":self.state="UNKNOWN";return "HOLD"
        if not evidence:return "HOLD"
        if outcome not in ("KNOWN_USAGE","PROVEN_NOT_SENT"):return "HOLD"
        self.state="FINAL";return "SETTLE" if outcome=="KNOWN_USAGE" else "RELEASE"
