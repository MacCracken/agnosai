# A closed connection pool keeps its routes — for sandhi

**Found:** 2026-12-24, by agnosai 2.9.0, on sandhi 1.14.10. **Severity:** low. **Not filed yet**: copy this into sandhi's
`docs/development/issues/` and commit it there.

`sandhi_http_pool_close` closes a pool's idle connections and leaves the pool usable, so its map of routes stays: for each route the key, the
list of its idle connections and that list's room. There is no call that ends a pool for good. A pool made for one job and then dropped, with
its own allocator given back, leaves those three blocks on the freelist for each route.

agnosai's load tester makes one pool for each simulated user, for one route. By `fl_live_count()`, with `fl_poison_enable()` called first as
it counts nothing without, 12 more blocks are live after a run of 4 users, and 72 more after a run of 24. That is a few hundred bytes a user for
each run, for good.

To see it, against any server that keeps the connection open:

```
fl_poison_enable();
var before = fl_live_count();
var p = sandhi_http_pool_new_a(arena, 1, 60000);
sandhi_http_options_pool(opts, p);
sandhi_http_request_auto_a(ra, "GET", url, sandhi_headers_new(), 0, 0, opts);
sandhi_http_pool_close(p);
# fl_live_count() - before is 3: the route's key, its list, and the list's room
```

**What would do:** a `sandhi_http_pool_free(p)` that closes and then frees the routes, or `sandhi_http_pool_new_a` taking the lists from the
allocator it is given.
