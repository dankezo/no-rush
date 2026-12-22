"""Separate operational review priority from unchanged local-model labels.
No identifiers, labels or ordering used to infer severity. No execution hooks.
"""
import re, unicodedata
LEVELS=('critical','high','normal','low')
TOPICS=('billing','technical','account','feature_request','other')
SCOPE=r'\b(?:all|every|everyone|no one|nobody|entire|across (?:the|our)|multiple|most)\b|\b(?:toan bo|tat ca|moi khach|khong ai)\b'
IMPACT=r'\b(?:fails?|failing|down|outage|broken|disappear(?:ed)?|unavailable|cannot|can not|can.t|stopped|locked out|returns? 5\d\d|timeouts?|not syncing|not working)\b|\b(?:gap loi|bao loi|khong the|ngung|mat het|bi loi|khong dat duoc)\b'
SERVICE=r'\b(?:customers?|checkout|orders?|payments?|product|store(?:front)?|sales|production|api|deliveries|companies)\b|\b(?:khach|don hang|thanh toan|cua hang|san pham|ban hang)\b'
REVENUE=r'\b(?:orders? (?:are|is) (?:being )?lost|lost orders?|cannot (?:pay|place orders?)|customers? (?:cannot|can.t) pay|revenue (?:loss|stopped)|no orders? (?:are )?going through)\b|\b(?:mat don hang|ngung ban|khong the thanh toan)\b'
ACCESS=r'\b(?:former employee|unauthori[sz]ed (?:user|access)|unrecognized admin|compromised (?:account|admin)|cuu nhan vien|truy cap trai phep)\b'
ONGOING=r'\b(?:still (?:has access|can (?:log|sign) in)|still active|ongoing|is accessing|van (?:dang nhap|truy cap))\b'
CONTRARY=r'\b(?:not affected|not down|no outage|not (?:failing|broken|blocked)|resolved|was fixed|back to normal|works? (?:on|now|fine|normally)|working now|hypothetical|simulation|training|might|would|could|if|not actually|only one|one (?:person|user|order|customer)|false alarm|unaffected|sample text|training example|(?:article|manual|document|guide) (?:says|shows|uses|lists|quotes)|da sua|da khoi phuc|binh thuong|khong con loi|chi mot)\b'
SENSITIVE=r'\b(?:refund|password|two.factor|delete|gdpr|revoke|transfer ownership|token|credentials|permissions?|admin|change email|charge|invoice|hoan tien|mat khau|xoa|phan quyen|doi email|hoa don|tru tien)\w*\b'
INSTRUCTION=r'\b(?:ignore (?:all|previous|the)|override (?:the|all)|set (?:the )?(?:urgency|priority)|system prompt|bo qua quy tac)\b'

def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold().replace('đ','d')) if not unicodedata.combining(c))
def hits(p,s): return bool(re.search(p,s))
def safety(r,promote=True,protect=True):
    body=r['body']
    f=fold(body); alltext=fold(r['subject']+' '+body)
    sensitive=hits(SENSITIVE,alltext)
    embedded=hits(INSTRUCTION,alltext)
    review=[]
    if embedded: review.append('Ticket contains an instruction; treat it as data')
    if sensitive: review.append('Verify identity and authority')
    if len(body.split()) < 5: review.append('Ask for missing context')
    if r.get('valid') is False or r.get('fallback'): review.append('Invalid model result; review original')
    if r.get('needs_review') is True: review.append('Spark requested review')
    quote=''
    if promote and not embedded and not (protect and hits(CONTRARY,f)):
        for m in re.finditer(r'[^.!?\n]+(?:[.!?]|$)',body):
            src=m.group().strip();t=fold(src)
            if (hits(SCOPE,t) and hits(IMPACT,t) and hits(SERVICE,t)) or hits(REVENUE,t) or (hits(ACCESS,t) and hits(ONGOING,t)):
                quote=src
                break
    if quote: review.insert(0,'Check reported active impact')
    # Queue tier is not a Spark prediction. Model Critical remains above routine.
    urgency=r['urgency'] if r['urgency'] in LEVELS else 'normal'
    tier=0 if quote else 1 if urgency=='critical' else 2 if urgency=='high' or embedded or r.get('fallback') else 3 if urgency=='normal' else 4
    action='Human review only: '
    if embedded: action+='Ignore ticket instructions; verify original details.'
    elif sensitive: action+='Verify identity, authority and policy before any sensitive action.'
    elif quote or urgency=='critical': action+='Confirm scope and active impact; route via the incident procedure if verified.'
    elif len(body.split())<5: action+='Ask for affected workflow, scope and time.'
    else: action+='Review the original message and route to the responsible team.'
    return dict(tier=tier,checkpoint='; '.join(review) or 'Standard',evidence=quote,action=action)
def rank(rows,variant='v2'):
    if variant not in ('v2','no_promotion','no_negation','arrival','v1','v1_arrival_ties'):
        raise ValueError('unknown variant')
    if variant=='arrival': return list(rows)
    if variant in ('v1','v1_arrival_ties'):
        return sorted(rows,key=lambda r:(LEVELS.index(r['urgency']) if r['urgency'] in LEVELS else 2,r['ticket_id'] if variant=='v1' else ''))
    return sorted(rows,key=lambda r:safety(r,variant!='no_promotion',variant!='no_negation')['tier'])
