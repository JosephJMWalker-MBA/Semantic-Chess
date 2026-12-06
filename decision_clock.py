"""Deterministic clock ledger and persisted UTC turn anchor for the local pilot."""
POLICY="journey-classical-v1"
INITIAL_MS=60*60*1000
INCREMENT_MS=30*1000
MAX_TIMESTAMP=253402300799999

def timestamp(value):
    if type(value) is not int or not 0<=value<=MAX_TIMESTAMP:
        raise ValueError("Invalid clock timestamp")
    return value

def elapsed(anchor,now):
    timestamp(anchor);timestamp(now)
    if now<anchor:raise ValueError("Server clock moved backwards; correct system time")
    return now-anchor

def charge(balance,spent):
    if type(spent) is not int or not 0<=spent<balance:
        raise ValueError("Invalid elapsed decision time or clock exhausted")
    return balance-spent+INCREMENT_MS
