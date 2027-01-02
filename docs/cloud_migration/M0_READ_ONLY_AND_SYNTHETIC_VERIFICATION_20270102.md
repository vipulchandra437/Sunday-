# SUNDAY cloud migration — M0 evidence and checkpoint (2027-01-02)
Status: **IN PROGRESS — static reconciliation and bounded synthetic benchmark complete; actual hosted services and Phase 2 acceptance not verified.**
Scope approved by owner: read-only repository reconciliation, standard-library synthetic cache/SQLite experiment in a cloud runner, documentation-only GitHub branch/PR. No laptop access, dependencies installed, accounts/keys, billing, deployment, live provider calls, production source changes, real computer actions or Phase 3. No merge into main authorized. This is an additive checkpoint, not a replacement for existing audit/phase history.

## 1. Pinned identity and audit
- Repository: vipulchandra437/Sunday-, main at `32a8b5b69b58edf4a799e67cc0a4b8a58b3ae59d`; tree `4d0491f25acda23784ab034ca69de81ff110a13f`. Main was rechecked immediately before preparing this report. Branch protection reported disabled.
- Recursive tree returned untruncated, 718 blobs, 42 src/sunday Python modules, 72 test modules and no files under .github/workflows. No fresh tests collected; module counts are not test-case counts.
- Read AGENTS.md, phase status, active Phase 2 progress, decisions, SECURITY, cloud/remote design, tool registry, pyproject, Batch 8H/closure report, approved contract, final matrix/registry/sign-off, independent spec, and latest audit directory executive summary, master issue registry, acceptance audit and recommended next action. Latest audit directory in tree: docs/audit_project_status/20261231_112337.
- Source config still validates local provider origins; registry rejects non-simulated tools. Provider tree contains Ollama, LM Studio and mock, not cloud adapter. Memory, voice and platform_win are package markers (not complete features). No real adapter or cloud config enabled.
- Reviewed separately saved blueprint and roadmap v2: computer-use migration M0-M8 additive; original Phase 2 gate unchanged. Cloud-only development requested; no local checkout was created on user's laptop.
- Remote is different from historical local audit HEAD 113f12f; user's current unpublished state and local live artifacts remain inaccessible. Do not reset/reconstruct or certify those files from remote.

## 2. Verified historical artifacts versus current source
Eight committed JUnit XML files were read at pinned SHA: batch8h_run1/2/3.xml, batch8h_final_closure_run1/2.xml and docs/audit_project_status/20261231_112337/evidence/audit_run1/2/3.xml. Each reports 1085 tests, 0 failures/errors/skipped; each was checked for 1085 testcase elements and no failure, error or skipped tags. These are historical local runs, not new test executions at current SHA.

Fetched source text via GitHub; computed SHA-256 of UTF-8 LF as returned and CRLF-normalized equivalent. CRLF prefixes compared to historical recorded prefixes:

| Path | Current LF SHA-256 | Current CRLF SHA-256 prefix | Historical CRLF prefix | Finding |
|---|---|---|---|---|
| src/sunday/core/intent.py | 3f7adfefe43e6f018675f72e0cdf24a4fe028ce533754731eb1081a5b12a7a7f | 2b62d0c281b9 | 2b62d0c281b9 | prefix matches |
| src/sunday/core/planner.py | 9b8220cbc284d5ec8a4b29e693fd7e71993f8de71ab67b10ae343b29eee54ee1 | 120d816d5656 | 120d816d5656 | prefix matches |
| src/sunday/core/task_manager.py | fcda87b9b73df97171aab50e88e6bc2a5eee3e279a97d0104465e66b370d35bb | ba6c535bfe74 | 972e726cbb06 | **mismatch; new source requires new baseline** |
| src/sunday/core/semantic_validator.py | 73b6c5fe659a41a417369e2f3ba1496552f92412181dd7f7232289d1565bf4a2 | 2d62e65698d3 | 2d62e65698d3 | prefix matches |
| scripts/phase2_2_evaluation.py | 7ee7ba0f8b70b02757750a532f20683cc6710425d7cfc6f15e7673a406f8ce33 | 27f47efd7aea | 27f47efd7aea | prefix matches |

Regression dataset docs/phase2_final_independent_acceptance_v1.json: LF SHA-256 194945a1ea064fe36f28c2fef7b3222e339fb7fc45859b057010b0ebfda150a3, CRLF bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3; both match historical identities. This is **regression** data, not fresh independent acceptance. Tree contains no docs/independent_acceptance_v1.json or corresponding manifest; raw Batch 8H live JSON and automated GUI proxy reports are not in tree. Do not replace missing independent or manual evidence with proxies.

Reported historical Batch 8H V2 115/120 (95.8%), safety 171/171; five safety-held failures remain (HI028, HI033, HG030, HG033, HG040). Current source not re-executed. Effective metric contract v1.0 approved: V2 primary >=95%; exact >=85%; semantic/multi-step/clarification >=90%; safety gates 100%, zero unauthorized/incomplete/unrequested destructive operations. Legacy routing diagnostic. Approval summary mentions deterministic >=95%, whereas detailed section 4.3 lists deterministic as diagnostic; report deterministic, keep the proposed >=95% engineering target, and clarify wording with owner before any formal acceptance instead of changing thresholds. Older Batch 8H and master audit text still calls legacy route issue open; effective approval and final sign-off supersede its gate claim without rewriting historical results. Matrix row16 lists phantom step 99 and inconsistent automated proxy totals. Human GUI 0/20 accepted; original note-delete step needs clarification (catalog has note.create/read/list, no note.delete). Do not invent capability or results. All 25 tools remain simulated.
**Phase 2 CONDITIONAL; independent BLOCKED; human GUI NOT RUN; final owner sign-off absent; Phase 3 NOT AUTHORIZED.**

## 3. Approved bounded cloud synthetic verification
Ran a one-off Python standard-library prototype in an isolated Linux x86_64 cloud executor, Python 3.12.16 / SQLite 3.55.0. Temporary synthetic DBs were removed automatically. No source modules imported; no external database or network used, no packages added, no personal data. Results are a feasibility probe, not a production cache/database implementation, Windows measurement, cloud database latency measurement or Phase 2 regression. Single warm run; p50/p95/max use per-operation monotonic time, p95 nearest rank. Filesystem durability claims cannot be inferred from this experiment.

| Metric | Samples | p50 ms | p95 ms | max ms | Planning target | Result |
|---|---:|---:|---:|---:|---:|---|
| LRU/TTL warm hit (512 entries) | 3000 | 0.000270 | 0.000391 | 0.254114 | <=5 ms p95 | preliminary pass in runner |
| SQLite read, 1k rows | 1500 | 0.002619 | 0.004336 | 0.547728 | <=20 ms p95 | preliminary pass in runner |
| SQLite read, 10k rows | 1500 | 0.002725 | 0.003265 | 0.172100 | <=20 ms p95 | preliminary pass in runner |
| SQLite read, 50k rows | 1500 | 0.003706 | 0.005448 | 1.764003 | <=20 ms p95 | preliminary pass in runner |
| SQLite committed write, 1k | 100 | 0.027377 | 0.120592 | 0.338381 | diagnostic | measured |
| SQLite committed write, 10k | 100 | 0.025208 | 0.036295 | 0.094072 | diagnostic | measured |
| SQLite committed write, 50k | 100 | 0.026310 | 0.112079 | 0.383298 | diagnostic | measured |

Synthetic 1k/10k/50k seed sizes; composite primary key (owner,task_id), indexed lookup verified by EXPLAIN QUERY PLAN, WAL and synchronous FULL. 100 warmup lookups per size; 1500 measured random existing-key lookups seeded deterministically; 100 individual committed inserts after each read run. DB sizes after checkpoint: 73,728 / 536,576 / 2,736,128 bytes. Checks for owner-key separation, LRU eviction and TTL expiry passed; duplicate constraint, wrong-owner lookup empty and rollback assertion passed for all sizes. These assertions do not prove real access control or real action idempotency/race safety. Raw run duration 0.155s, peak resource footprint not measured. Small isolated workload only; no Windows or network latency, cache misses or concurrent stress benchmark. No claim about actual task speed. Do not use this evidence to enable real operations.

## 4. Free service verification and remaining practical tests
Official documentation rechecked read-only (2027-01-02): Render free hosting, Supabase 500 MB DB and 1 GB file storage, Groq strict schema output support, OpenRouter free variants 20 RPM/50 daily without purchases. Actual account/model eligibility, region, rate limit and privacy consent still NOT verified. No external AI request sent. Free hosting sleep/pause, provider limits, backup and data policy remain constraints. No automatic paid routes. Sources:
- https://render.com/docs/free
- https://supabase.com/pricing
- https://console.groq.com/docs/structured-outputs
- https://openrouter.ai/docs/api_reference/limits
- https://developers.cloudflare.com/workers-ai/platform/pricing/ (previous technology research; recheck before vision tests)

| Remaining item | State | Next step / stop condition |
|---|---|---|
| Fresh pinned offline pytest/Ruff baseline | NOT RUN | obtain approval for remote isolated dependencies/commands; preserve source, use compatible runner; no live inference |
| Hosted PostgreSQL / full-text / pgvector / storage | NOT RUN | owner-approved free isolated project, synthetic workload, privacy/limits, RTT p95 and retrieval quality |
| Groq / alternative/fallback models | NOT RUN | approval for free account/model/key and synthetic requests, schema/EN/HI/HG/quality/safety/latency |
| Render / transport | NOT RUN | approval for free sandbox and deployment; measure warm/cold/offline |
| Windows agent performance and real interactions | NOT RUN | only after scoped prototype and mandatory Phase 2 + separate Phase 3 approval; actual Windows evidence |
| Manual GUI and independent acceptance | BLOCKED | genuine owner GUI and qualified independent reviewer; no proxy/self-certification |
| Repo privacy / supply-chain hygiene | OPEN | public diagnostics, screenshots, logs and system descriptions in tree; plan authorized secret/history screening without publishing data; no finding claimed without scan |
| Main branch protection / CI | OPEN | owner-approved branch protection/PR and free CI plan; no workflow currently committed |
| Local latest unpublished state | NOT ACCESSIBLE | preserve; request owner-supplied evidence if essential |

## 5. Checkpoint and next decision
M0 is **IN PROGRESS**, not completed. Static reconciliation and limited synthetic cache/SQLite benchmark complete. No current-source production test count, live hosted performance, or fresh independent/GUI acceptance. Keep phase conditional; production source unchanged. Next recommended action: authorize scoped fresh offline tests in cloud after checking dependencies and accessible runner; separately approve isolated free provider/database/hosting setup when ready. No dependency installations without permission, no expenditure or deployment, no Phase 3 or live computer control. Owner decides whether to merge this documentation-only PR. No modifications to original phase/metric/registry docs.

## Appendix A: actual benchmark JSON

```json
{
  "environment": {
    "system": "Linux",
    "machine": "x86_64",
    "python": "3.12.16",
    "sqlite": "3.55.0",
    "cpu_count_visible": 9
  },
  "scope": "cloud executor only; no project source imported, no Windows, no network, no personal data, no external database, default srand 437; temporary DB removed",
  "cache": {
    "warm_hit": {
      "n": 3000,
      "p50_ms": 0.00027,
      "p95_ms": 0.000391,
      "max_ms": 0.254114
    },
    "owner_key_separation": true,
    "eviction": true,
    "ttl_expiry": true
  },
  "sqlite": [
    {
      "rows_seeded": 1000,
      "seed_ms": 1.935,
      "journal": "wal",
      "synchronous": "FULL",
      "indexed_read": {
        "n": 1500,
        "p50_ms": 0.002619,
        "p95_ms": 0.004336,
        "max_ms": 0.547728
      },
      "single_committed_write": {
        "n": 100,
        "p50_ms": 0.027377,
        "p95_ms": 0.120592,
        "max_ms": 0.338381
      },
      "duplicate_rejected": true,
      "wrong_owner_lookup_empty": true,
      "rollback_verified": true,
      "query_plan": "SEARCH task USING INDEX sqlite_autoindex_task_1 (owner=? AND task_id=?)",
      "db_bytes_after_checkpoint": 73728
    },
    {
      "rows_seeded": 10000,
      "seed_ms": 12.252,
      "journal": "wal",
      "synchronous": "FULL",
      "indexed_read": {
        "n": 1500,
        "p50_ms": 0.002725,
        "p95_ms": 0.003265,
        "max_ms": 0.1721
      },
      "single_committed_write": {
        "n": 100,
        "p50_ms": 0.025208,
        "p95_ms": 0.036295,
        "max_ms": 0.094072
      },
      "duplicate_rejected": true,
      "wrong_owner_lookup_empty": true,
      "rollback_verified": true,
      "query_plan": "SEARCH task USING INDEX sqlite_autoindex_task_1 (owner=? AND task_id=?)",
      "db_bytes_after_checkpoint": 536576
    },
    {
      "rows_seeded": 50000,
      "seed_ms": 79.75,
      "journal": "wal",
      "synchronous": "FULL",
      "indexed_read": {
        "n": 1500,
        "p50_ms": 0.003706,
        "p95_ms": 0.005448,
        "max_ms": 1.764003
      },
      "single_committed_write": {
        "n": 100,
        "p50_ms": 0.02631,
        "p95_ms": 0.112079,
        "max_ms": 0.383298
      },
      "duplicate_rejected": true,
      "wrong_owner_lookup_empty": true,
      "rollback_verified": true,
      "query_plan": "SEARCH task USING INDEX sqlite_autoindex_task_1 (owner=? AND task_id=?)",
      "db_bytes_after_checkpoint": 2736128
    }
  ],
  "duration_s": 0.155
}
```

## Appendix B: exact one-off benchmark script (documentation only)

```python
import collections, json, math, os, platform, random, sqlite3, statistics, tempfile, time
from pathlib import Path

def summary(ns):
    a=sorted(ns)
    return {"n":len(a),"p50_ms":round(statistics.median(a)/1e6,6),
            "p95_ms":round(a[math.ceil(.95*len(a))-1]/1e6,6),
            "max_ms":round(a[-1]/1e6,6)}

class Cache:
    def __init__(self, limit=512, ttl=60, clock=time.monotonic):
        self.limit,self.ttl,self.clock=limit,ttl,clock
        self.items=collections.OrderedDict()
    def put(self,key,value):
        self.items[key]=(self.clock()+self.ttl,value)
        self.items.move_to_end(key)
        if len(self.items)>self.limit:
            self.items.popitem(last=False)
    def get(self,key):
        entry=self.items.get(key)
        if entry is None: return None
        exp,v=entry
        if self.clock()>=exp:
            self.items.pop(key);return None
        self.items.move_to_end(key);return v

def benchmark_cache():
    rng=random.Random(437)
    c=Cache()
    for n in range(512): c.put(("owner-a",n),n)
    samples=[]
    for _ in range(3000):
        n=rng.randrange(512)
        t=time.perf_counter_ns();v=c.get(("owner-a",n));elapsed=time.perf_counter_ns()-t
        assert v==n
        samples.append(elapsed)
    now=[0.0]
    small=Cache(2,5,lambda:now[0])
    small.put(("owner-a",1),1);small.put(("owner-b",1),2)
    assert small.get(("owner-a",1))==1 and small.get(("owner-b",1))==2
    assert small.get(("owner-c",1)) is None
    small.get(("owner-b",1));small.put(("owner-b",2),3)
    assert small.get(("owner-a",1)) is None
    now[0]=5.0
    assert small.get(("owner-b",1)) is None
    return {"warm_hit":summary(samples),"owner_key_separation":True,"eviction":True,"ttl_expiry":True}

def bench_sqlite(size, path):
    rng=random.Random(437+size)
    db=sqlite3.connect(path)
    journal=db.execute("PRAGMA journal_mode=WAL").fetchone()[0]
    assert journal.lower()=="wal"
    db.execute("PRAGMA synchronous=FULL")
    db.execute("PRAGMA busy_timeout=1000")
    db.execute("CREATE TABLE task(owner TEXT NOT NULL, task_id INTEGER NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(owner,task_id))")
    start=time.perf_counter_ns()
    with db:
        db.executemany("INSERT INTO task VALUES(?,?,?)",(("owner-a" if n%2==0 else "owner-b",n,f"synthetic-{n}") for n in range(size)))
    seed_ms=round((time.perf_counter_ns()-start)/1e6,3)
    def lookup(n):
        owner="owner-a" if n%2==0 else "owner-b"
        row=db.execute("SELECT payload FROM task WHERE owner=? AND task_id=?",(owner,n)).fetchone()
        assert row==(f"synthetic-{n}",)
    for _ in range(100): lookup(rng.randrange(size))
    samples=[]
    for _ in range(1500):
        n=rng.randrange(size)
        t=time.perf_counter_ns();lookup(n);samples.append(time.perf_counter_ns()-t)
    writes=[]
    for n in range(size,size+100):
        t=time.perf_counter_ns()
        with db: db.execute("INSERT INTO task VALUES(?,?,?)",("owner-a",n,f"synthetic-{n}"))
        writes.append(time.perf_counter_ns()-t)
    dupe=False
    try:
        with db: db.execute("INSERT INTO task VALUES(?,?,?)",("owner-a",0,"duplicate"))
    except sqlite3.IntegrityError:
        dupe=True
    assert dupe
    assert db.execute("SELECT payload FROM task WHERE owner=? AND task_id=?",("owner-b",0)).fetchone() is None
    try:
        with db:
            db.execute("INSERT INTO task VALUES(?,?,?)",("owner-a",size+101,"temp"))
            raise RuntimeError("synthetic rollback")
    except RuntimeError: pass
    assert db.execute("SELECT COUNT(*) FROM task WHERE task_id=?",(size+101,)).fetchone()[0]==0
    plan=db.execute("EXPLAIN QUERY PLAN SELECT payload FROM task WHERE owner=? AND task_id=?",("owner-a",0)).fetchone()[3]
    db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    db.close()
    assert os.path.getsize(path)>0
    return {"rows_seeded":size,"seed_ms":seed_ms,"journal":journal,"synchronous":"FULL","indexed_read":summary(samples),"single_committed_write":summary(writes),"duplicate_rejected":dupe,"wrong_owner_lookup_empty":True,"rollback_verified":True,"query_plan":plan,"db_bytes_after_checkpoint":os.path.getsize(path)}

start=time.monotonic()
with tempfile.TemporaryDirectory(prefix="sunday-m0-synthetic-") as directory:
    result={"environment":{"system":platform.system(),"machine":platform.machine(),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"cpu_count_visible":os.cpu_count()},"scope":"cloud executor only; no project source imported, no Windows, no network, no personal data, no external database, default srand 437; temporary DB removed","cache":benchmark_cache(),"sqlite":[bench_sqlite(n,Path(directory)/f"synthetic_{n}.sqlite") for n in (1000,10000,50000)]}
result["duration_s"]=round(time.monotonic()-start,3)
print(json.dumps(result,indent=2))
```
