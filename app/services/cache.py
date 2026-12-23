import time
# Local exact cache fallback. Replace with Redis + embedding/pgvector for semantic caching.
_store = {}
def get_cache(key):
    item = _store.get(key)
    if not item:
        return None
    expires, value = item
    if time.time() > expires:
        _store.pop(key, None)
        return None
    return value
def set_cache(key, value, ttl):
    _store[key] = (time.time() + ttl, value)
