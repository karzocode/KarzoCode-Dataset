"""90 distinct programming contracts; 54 English, 36 Arabic."""
from functools import partial
from .. import E
P = partial(E, "t01")

EXAMPLES = [
    # 1–20: Python contracts and regression cases.
    P("python", "b", "en", "default-list", "Make a function that appends to a fresh list by default but mutates a supplied list. Test both behaviours.",
      "Use None as the omitted-argument sentinel. A default list would be shared between calls.",
      '''def add(value, items=None):
    if items is None:
        items = []
    items.append(value)
    return items
assert add(1) == [1]
assert add(2) == [2]
x = []
assert add(3, x) is x and x == [3]''',
      follow=("Should I use items or [] instead?", "No. That replaces an explicitly supplied empty list, breaking the mutation contract. Test identity, not only equality.")),
    P("python", "b", "en", "dict-missing", "Read config['retries'] with default 3 only when absent; preserve zero and None.",
      "dict.get distinguishes an absent key from a present false-like value; boolean or does not.",
      '''def retries(config):
    return config.get("retries", 3)
assert retries({}) == 3
assert retries({"retries": 0}) == 0
assert retries({"retries": None}) is None'''),
    P("python", "i", "en", "closure-capture", "Build three zero-argument callbacks returning 0, 1, 2 rather than all returning 2.",
      "Bind each value at function creation through a default argument; the loop variable itself is shared.",
      '''callbacks = [lambda value=i: value for i in range(3)]
assert [f() for f in callbacks] == [0, 1, 2]''',
      follow=("What if the loop values are mutable dictionaries?", "The default captures the object reference, not a deep snapshot. Copy explicitly if later mutation must not affect the callback, and choose shallow or deep copying based on the nested data contract.")),
    P("python", "b", "en", "sort-return", "Sort a list without changing the input and show that the result is a new object.",
      "Use sorted; list.sort mutates the list and returns None.",
      '''source = [3, 1, 2]
result = sorted(source)
assert result == [1, 2, 3]
assert source == [3, 1, 2] and result is not source'''),
    P("python", "i", "en", "nested-alias", "Create a 2 by 3 zero matrix whose rows can be modified independently.",
      "Create each row separately. Repeating one inner list repeats references to the same row.",
      '''matrix = [[0] * 3 for _ in range(2)]
matrix[0][0] = 9
assert matrix == [[9, 0, 0], [0, 0, 0]]
assert matrix[0] is not matrix[1]'''),
    P("python", "b", "en", "stable-unique", "Remove duplicate hashable values while preserving their first-seen order.",
      "Dictionary keys retain insertion order in modern Python. This requires hashable elements.",
      '''def unique(values):
    return list(dict.fromkeys(values))
assert unique([2, 1, 2, 3, 1]) == [2, 1, 3]
assert unique([]) == []'''),
    P("python", "a", "en", "iterator-consumption", "I call any() on a generator then iterate it, and values disappear. Demonstrate the cause and a safe finite-input alternative.",
      "any consumes through the first truthy element; it cannot rewind an iterator. Materialise finite input when both operations need the entire sequence.",
      '''it = iter([0, 2, 3])
assert any(it) is True
assert list(it) == [3]
values = list(iter([0, 2, 3]))
assert any(values) and values == [0, 2, 3]''',
      follow=("Can I materialise an infinite iterator?", "No. Decide whether you need a bounded sample or a streaming algorithm. itertools.tee can split iteration but buffers when consumers diverge, so it isn't a general bounded-memory solution.")),
    P("python", "i", "en", "decimal-price", "Add decimal currency values 0.10 and 0.20 exactly using the standard library.",
      "Construct Decimal from strings rather than binary floats. Rounding policy is a separate business rule.",
      '''from decimal import Decimal
amount = Decimal("0.10") + Decimal("0.20")
assert amount == Decimal("0.30")
assert str(amount) == "0.30"'''),
    P("python", "i", "en", "aware-date", "Parse an ISO timestamp with +00:00 and verify that it represents a UTC-aware datetime.",
      "Preserve the timezone information; a naive datetime does not identify a unique instant.",
      '''from datetime import datetime, timedelta
value = datetime.fromisoformat("2025-01-02T03:04:05+00:00")
assert value.utcoffset() == timedelta(0)
assert value.hour == 3'''),
    P("python", "a", "en", "strict-zip", "Combine two equal-length columns, but fail instead of silently truncating unequal input. Python 3.10+.",
      "Use strict=True and consume the iterator inside the error boundary. The mismatch is raised during iteration, not necessarily at construction.",
      '''assert list(zip([1, 2], ["a", "b"], strict=True)) == [(1, "a"), (2, "b")]
try:
    list(zip([1, 2], ["a"], strict=True))
except ValueError:
    pass
else:
    raise AssertionError("length mismatch accepted")''',
      follow=("Will strict zip roll back writes already made in my loop?", "No. Earlier pairs may already have been processed. If writes must be all-or-nothing, validate finite input lengths before writing or use a transaction around the writes.")),
    P("python", "b", "en", "safe-int", "Parse a user-supplied string as an integer, returning None on invalid integer syntax.",
      "Catch ValueError for this string-only contract. Don't mask unrelated programming errors with a bare except.",
      '''def parse_integer(text):
    try:
        return int(text)
    except ValueError:
        return None
assert parse_integer(" 12 ") == 12
assert parse_integer("12.5") is None'''),
    P("python", "i", "en", "group-defaultdict", "Group records by team without losing records in teams that appear repeatedly.",
      "Append into a bucket for each team; assigning a record directly would overwrite earlier entries.",
      '''from collections import defaultdict
rows = [{"team": "a", "id": 1}, {"team": "a", "id": 2}]
groups = defaultdict(list)
for row in rows:
    groups[row["team"]].append(row["id"])
assert dict(groups) == {"a": [1, 2]}'''),
    P("python", "i", "en", "dataclass-field", "Give each dataclass instance its own list of tags.",
      "A default factory constructs a new list for each instance rather than sharing mutable state.",
      '''from dataclasses import dataclass, field
@dataclass
class Item:
    tags: list[str] = field(default_factory=list)
a, b = Item(), Item()
a.tags.append("new")
assert b.tags == []'''),
    P("python", "a", "en", "context-cleanup", "Show a custom context manager that releases a resource even when the body raises.",
      "Put cleanup in finally. This controls resource lifetime without swallowing the original exception.",
      '''from contextlib import contextmanager
events = []
@contextmanager
def resource():
    events.append("open")
    try:
        yield "handle"
    finally:
        events.append("close")
try:
    with resource() as handle:
        raise RuntimeError("body failed")
except RuntimeError:
    pass
assert events == ["open", "close"]''',
      follow=("Should cleanup return True to acknowledge the error?", "Not here. A contextmanager generator suppresses an exception if it catches it and finishes normally. Let the original error propagate unless suppression is an explicit, documented part of the API.")),
    P("python", "i", "en", "csv-quoted", "Read CSV containing a comma inside a quoted field without splitting the name incorrectly.",
      "Use the csv parser, not string.split(','); quoting changes where separators count.",
      r'''import csv, io
rows = list(csv.reader(io.StringIO('name,age\n"Doe, Jane",30\n')))
assert rows == [["name", "age"], ["Doe, Jane", "30"]]'''),
    P("python", "b", "en", "enumerate-index", "Produce one-based positions paired with list values.",
      "enumerate accepts a start argument, so no separate counter is needed.",
      '''pairs = list(enumerate(["x", "y"], start=1))
assert pairs == [(1, "x"), (2, "y")]'''),
    P("python", "i", "en", "bounded-deque", "Keep only the latest three sensor readings as new readings arrive.",
      "deque(maxlen=3) discards the oldest entry on append once full. It is a recent-history buffer, not persistent storage.",
      '''from collections import deque
history = deque(maxlen=3)
for reading in [10, 20, 30, 40]:
    history.append(reading)
assert list(history) == [20, 30, 40]'''),
    P("python", "a", "en", "exception-chain", "Translate an integer parsing error into a domain error while retaining its cause.",
      "Use raise ... from exc so callers get a stable domain exception without losing diagnostic context.",
      '''class QuantityError(ValueError):
    pass
def quantity(text):
    try:
        return int(text)
    except ValueError as exc:
        raise QuantityError("invalid quantity") from exc
try:
    quantity("bad")
except QuantityError as exc:
    assert isinstance(exc.__cause__, ValueError)
else:
    raise AssertionError("expected error")''',
      follow=("Should I show the entire exception chain to an end user?", "Not automatically. Show an appropriate domain message to the user and retain detailed diagnostics in access-controlled logs. Internal causes can contain implementation or input details.")),
    P("python", "i", "en", "atomic-counter-thread", "Implement a counter increment protected from concurrent read-modify-write races using a thread lock.",
      "Guard the whole update with the same lock. The smoke case checks the resulting count, not every possible interleaving.",
      '''from threading import Lock, Thread
lock = Lock()
count = 0
def work():
    global count
    for _ in range(100):
        with lock:
            count += 1
threads = [Thread(target=work) for _ in range(4)]
for thread in threads: thread.start()
for thread in threads: thread.join()
assert count == 400'''),
    P("python", "a", "en", "async-gather-order", "Use asyncio.gather on independent tasks and test that results follow argument order, not completion order.",
      "gather returns results in input order. These tasks use cooperative waits; no blocking sleep belongs in the coroutine.",
      '''import asyncio
async def task(value, delay):
    await asyncio.sleep(delay)
    return value
async def main():
    return await asyncio.gather(task("first", 0.001), task("second", 0))
assert asyncio.run(main()) == ["first", "second"]'''),
    # 21–30: JavaScript semantics.
    P("javascript", "b", "en", "nullish-default", "Use a JavaScript default of 5 for null or undefined while preserving 0 and false.",
      "Use nullish coalescing, not logical OR, when false-like values are meaningful.",
      '''const assert = require('node:assert/strict');
const fallback = value => value ?? 5;
assert.equal(fallback(null), 5);
assert.equal(fallback(undefined), 5);
assert.equal(fallback(0), 0);
assert.equal(fallback(false), false);''', syntax="javascript",
      follow=("Does an empty string use the fallback?", "No. An empty string is neither null nor undefined. If blank text needs special treatment, encode that requirement separately rather than broadening every default to all false-like values.")),
    P("javascript", "b", "en", "numeric-sort", "Sort JavaScript numbers ascending without mutating the source.",
      "Copy the array and supply a numeric comparator; the default comparison uses strings.",
      '''const assert = require('node:assert/strict');
const source = [10, 2, 1];
const result = [...source].sort((a, b) => a - b);
assert.deepEqual(result, [1, 2, 10]);
assert.deepEqual(source, [10, 2, 1]);''', syntax="javascript"),
    P("javascript", "i", "en", "map-reference-keys", "Demonstrate that Map object keys use reference identity, not structural equality.",
      "Two separately created objects are different keys even when their fields match.",
      '''const assert = require('node:assert/strict');
const key = {id: 1};
const map = new Map([[key, 'found']]);
assert.equal(map.get(key), 'found');
assert.equal(map.get({id: 1}), undefined);''', syntax="javascript"),
    P("javascript", "a", "en", "async-foreach", "Replace async forEach when processing must be sequential. Demonstrate ordered results without external I/O.",
      "Use for...of with await. forEach doesn't collect or await callback promises.",
      '''const assert = require('node:assert/strict');
async function run(values) {
  const output = [];
  for (const value of values) {
    output.push(await Promise.resolve(value * 2));
  }
  return output;
}
run([1, 2]).then(result => assert.deepEqual(result, [2, 4])).catch(error => { console.error(error); process.exitCode = 1; });''', syntax="javascript",
      follow=("Can I replace it with Promise.all(values.map(...))?", "Yes only if operations may run concurrently. Promise.all preserves result order but starts mapped operations without sequential waiting, so side effects can complete in a different order.")),
    P("javascript", "i", "en", "object-spread-shallow", "Show why spreading an object doesn't isolate its nested settings.",
      "Spread copies one level. The nested object reference remains shared; copy that level explicitly when it must be independent.",
      '''const assert = require('node:assert/strict');
const source = {settings: {mode: 'a'}};
const copy = {...source, settings: {...source.settings}};
copy.settings.mode = 'b';
assert.equal(source.settings.mode, 'a');''', syntax="javascript"),
    P("javascript", "i", "en", "array-holes", "Why doesn't map initialise Array(3)? Give a correct construction of indexes.",
      "A sparse array has empty slots; map skips them. Array.from calls its mapping function for each index.",
      '''const assert = require('node:assert/strict');
const indexes = Array.from({length: 3}, (_, i) => i);
assert.deepEqual(indexes, [0, 1, 2]);''', syntax="javascript"),
    P("javascript", "b", "en", "nan-validation", "Reject NaN without coercing a numeric-looking string into a number.",
      "Check the type and finiteness explicitly. Number.isFinite doesn't coerce strings.",
      '''const assert = require('node:assert/strict');
const valid = value => typeof value === 'number' && Number.isFinite(value);
assert.equal(valid(3), true);
assert.equal(valid('3'), false);
assert.equal(valid(NaN), false);
assert.equal(valid(Infinity), false);''', syntax="javascript"),
    P("javascript", "a", "en", "promise-all-failure", "If one promise rejects, does Promise.all cancel the other tasks? Demonstrate with controlled promises.",
      "No. Rejection stops the combined success result, not other work. Cancellation requires separate cooperative support.",
      '''const assert = require('node:assert/strict');
(async () => {
  let finish;
  let completed = false;
  const other = new Promise(resolve => { finish = () => { completed = true; resolve(); }; });
  await assert.rejects(Promise.all([Promise.reject(new Error('fail')), other]));
  finish();
  await other;
  assert.equal(completed, true);
})().catch(error => { console.error(error); process.exitCode = 1; });''', syntax="javascript",
      follow=("So retrying the whole group is always safe?", "No. Other operations may already have succeeded or may still be running. Retry only with an operation-specific idempotency strategy and a way to determine prior outcomes.")),
    P("javascript", "i", "en", "destructure-default", "Test when a destructuring default applies to a field set to null.",
      "The default applies to undefined, including an absent property, but not to explicit null.",
      '''const assert = require('node:assert/strict');
const read = ({limit = 10}) => limit;
assert.equal(read({}), 10);
assert.equal(read({limit: undefined}), 10);
assert.equal(read({limit: null}), null);''', syntax="javascript"),
    P("javascript", "i", "en", "unicode-codepoints", "Count Unicode code points in a JavaScript string, and distinguish this from user-perceived characters.",
      "Iteration handles surrogate pairs, unlike .length. Combining sequences and joined emoji may still contain multiple code points per visible character.",
      '''const assert = require('node:assert/strict');
assert.equal('😀'.length, 2);
assert.equal([... '😀'].length, 1);
assert.equal([... 'e\u0301'].length, 2);''', syntax="javascript"),
    # 31–38: self-contained SQLite queries with expected result fixtures.
    P("sql", "i", "en", "left-join-filter", "Return every customer and their paid orders, retaining customers with no paid orders. SQLite demo.",
      "Place the paid-status condition in ON. A WHERE condition on the nullable joined side would remove unmatched customers.",
      '''CREATE TABLE customers(id INTEGER PRIMARY KEY);
CREATE TABLE orders(id INTEGER, customer_id INTEGER, status TEXT);
INSERT INTO customers VALUES (1),(2);
INSERT INTO orders VALUES (10,1,'paid'),(11,2,'new');
SELECT c.id, o.id FROM customers c LEFT JOIN orders o
ON o.customer_id=c.id AND o.status='paid' ORDER BY c.id;''', syntax="sql", rows=[[1,10],[2,None]],
      follow=("Can I count matched orders with COUNT(*)?", "Not per customer after this left join: the unmatched row still counts as one. Use COUNT(o.id) when order IDs are non-null, grouping by customer ID.")),
    P("sql", "b", "en", "null-predicate", "Select rows whose completion date is absent. Provide a runnable SQLite example.",
      "Use IS NULL; equality with NULL evaluates to unknown rather than true.",
      '''CREATE TABLE jobs(id INTEGER, completed TEXT);
INSERT INTO jobs VALUES (1,NULL),(2,'2025-01-01');
SELECT id FROM jobs WHERE completed IS NULL;''', syntax="sql", rows=[[1]]),
    P("sql", "i", "en", "aggregate-having", "Find categories with at least two entries, not individual rows with a precomputed count.",
      "HAVING filters aggregated groups after GROUP BY.",
      '''CREATE TABLE items(category TEXT);
INSERT INTO items VALUES ('a'),('a'),('b');
SELECT category, COUNT(*) FROM items GROUP BY category HAVING COUNT(*) >= 2;''', syntax="sql", rows=[["a",2]]),
    P("sql", "i", "en", "count-distinct-null", "Show COUNT(*), COUNT(value), and COUNT(DISTINCT value) when duplicates and NULL exist.",
      "COUNT(*) counts rows; the other forms ignore NULL, and DISTINCT also removes duplicate non-null values.",
      '''CREATE TABLE readings(value INTEGER);
INSERT INTO readings VALUES (4),(4),(NULL),(7);
SELECT COUNT(*),COUNT(value),COUNT(DISTINCT value) FROM readings;''', syntax="sql", rows=[[4,3,2]]),
    P("sql", "a", "en", "latest-row-tie", "Choose exactly one latest event per account, breaking equal timestamps by larger ID. SQLite window function.",
      "Use ROW_NUMBER with an explicit tie-breaker. MAX(timestamp) alone doesn't identify a unique complete row.",
      '''CREATE TABLE events(id INTEGER, account INTEGER, ts TEXT);
INSERT INTO events VALUES (1,9,'2025-01-01'),(2,9,'2025-01-01'),(3,8,'2024-01-01');
WITH ranked AS (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY account ORDER BY ts DESC,id DESC) AS rn FROM events
)
SELECT account,id FROM ranked WHERE rn=1 ORDER BY account;''', syntax="sql", rows=[[8,3],[9,2]],
      follow=("Will it stay deterministic if id is nullable and duplicated?", "Not necessarily. The ordering needs a non-null unique tie-breaker for a guaranteed single repeatable choice. Enforce that key in the schema, not only in example data.")),
    P("sql", "a", "en", "not-exists-null", "Find parent IDs with no child record without the NULL trap of NOT IN.",
      "A correlated NOT EXISTS is not poisoned by unrelated NULL child IDs.",
      '''CREATE TABLE parent(id INTEGER);
CREATE TABLE child(parent_id INTEGER);
INSERT INTO parent VALUES (1),(2);
INSERT INTO child VALUES (1),(NULL);
SELECT p.id FROM parent p WHERE NOT EXISTS
(SELECT 1 FROM child c WHERE c.parent_id=p.id);''', syntax="sql", rows=[[2]]),
    P("sqlite", "i", "en", "upsert-unique", "Insert a counter or increment it when the same key already exists in SQLite.",
      "Declare a unique key and use ON CONFLICT against it; application-side check-then-insert can race.",
      '''CREATE TABLE counts(name TEXT PRIMARY KEY, n INTEGER NOT NULL);
INSERT INTO counts VALUES ('x',1);
INSERT INTO counts VALUES ('x',1) ON CONFLICT(name) DO UPDATE SET n=counts.n+excluded.n;
SELECT name,n FROM counts;''', syntax="sql", rows=[["x",2]]),
    P("sql", "a", "en", "running-total-frame", "Compute row-by-row running totals when multiple sales share a day.",
      "Order by a unique sequence and specify a ROWS frame. Ordering only by day can group peers or leave their order unspecified.",
      '''CREATE TABLE sales(id INTEGER PRIMARY KEY, day TEXT, amount INTEGER);
INSERT INTO sales VALUES (1,'2025-01-01',5),(2,'2025-01-01',7),(3,'2025-01-02',2);
SELECT id,SUM(amount) OVER(ORDER BY day,id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
FROM sales ORDER BY day,id;''', syntax="sql", rows=[[1,5],[2,12],[3,14]]),
    # 39–54: web, workflow and algorithms.
    P("react", "i", "en", "react-derived-state", "A React component copies props.items into state in an effect just to filter them. What's the simpler fix?",
      "Compute the filtered list during render from items and the filter. Duplicate state can lag behind props and adds an extra render. Add useMemo only after measuring expensive recomputation, not as a correctness requirement.",
      follow=("What if the user edits an unsaved local draft?", "That's a different contract: a draft is independent state. Define when it resets, how external changes are handled, and how the user confirms discarding edits. Don't overwrite it on every props change.")),
    P("react", "i", "en", "react-key-identity", "Why do editable rows keep the wrong local state after reordering when keyed by array index?",
      "React associates component state with position and key. An index key can move an existing component onto a different record. Use a stable record ID; don't generate random keys on every render because that remounts rows and loses state."),
    P("accessibility", "b", "en", "button-native", "Should a clickable div with only onClick replace a button for submitting a form?",
      "Use a native button with type=submit. It supplies keyboard and form semantics without recreating them manually. For a non-submit action inside a form, use type=button so clicking it doesn't submit unexpectedly."),
    P("html_css", "i", "en", "flex-min-width", "A long URL inside a flex child overflows even with flex:1. What should I inspect?",
      "The child's default min-width:auto can prevent shrinking below its content size. Try min-width:0 on that flex child and overflow-wrap:anywhere for long unbroken text. Check which element owns the overflow before hiding it, because hidden overflow may cut off useful content."),
    P("rest_api", "a", "en", "pagination-cursor", "My API pages by created_at, but equal timestamps cause skipped rows. Design the cursor condition.",
      "Order by (created_at, id) with a unique non-null ID. For ascending pages, select created_at > last_time OR (created_at = last_time AND id > last_id), with matching ordering and limit. Include both values in the cursor and validate its format. Concurrent edits still require a documented consistency policy.",
      follow=("Will this give a frozen snapshot across requests?", "No. Keyset pagination avoids offset drift for the ordering contract but doesn't freeze changing data. Use a snapshot boundary or versioned dataset if the client needs repeatable membership.")),
    P("rest_api", "a", "en", "idempotency-binding", "Design an idempotency key for creating orders when a client retries after a timeout.",
      "Persist a unique key scoped to the caller and operation, plus a canonical request fingerprint and outcome. The same key with a different payload must conflict, not reuse another order. Make reservation and order creation atomic, define in-progress responses and retention, and test a retry after the server committed but the response was lost."),
    P("nodejs", "i", "en", "event-loop-block", "An async Node handler runs a huge synchronous JSON transformation. Why does latency rise for other requests?",
      "async doesn't move CPU work off the event loop. Measure event-loop delay and CPU profiles; bound input and move substantial CPU processing to a worker thread or background job. Streaming can reduce memory but doesn't automatically make CPU work non-blocking."),
    P("typescript", "a", "en", "runtime-boundary", "Does casting JSON.parse(text) as User validate that an incoming object is a User?",
      "No. A type assertion is erased at runtime. Treat external input as unknown and validate required fields, types, bounds, and unexpected values before constructing a trusted User. Tests should include null, arrays, absent properties, and a field with the wrong primitive type."),
    P("git", "i", "en", "revert-shared", "I pushed a bad commit onto a shared branch. Should I reset and force-push to remove it?",
      "Usually create a revert commit instead; rewriting shared history can disrupt collaborators. Confirm the exact commit and inspect its effects first. Reverting a merge needs an explicit parent choice and a plan for future merges.",
      follow=("Does reverting a leaked credential make it safe again?", "No. Revoke or rotate the credential immediately. A revert doesn't erase existing clones, logs, caches, or exposure. Treat repository cleanup as separate from credential remediation.")),
    P("git", "b", "en", "staged-diff", "Which Git view shows exactly what will enter the next commit, not all working tree edits?",
      "Use git diff --cached and git status. A file can contain both staged and unstaged changes, so ordinary git diff alone doesn't show the next commit's full patch."),
    P("npm_pnpm", "i", "en", "ci-lockfile", "Why prefer npm ci in CI when package-lock.json is committed?",
      "It installs from the lockfile, rejects a manifest/lockfile mismatch instead of silently updating the lock, and starts with a clean dependency tree. Pin the Node/npm environment too; a lockfile alone doesn't make platform-dependent installation behaviour identical."),
    P("testing_unit", "a", "en", "fake-clock", "A test asserts that a timeout fires within 101 real milliseconds and flakes in CI. Improve the test strategy.",
      "Inject a clock or use controlled fake timers. Assert no firing before the threshold, one firing at or after it, and cancellation behaviour. Keep a small real-timer integration test with tolerant bounds if needed, rather than making unit correctness depend on scheduler speed."),
    P("algorithms", "a", "en", "binary-first", "Find the first index of a target in a sorted list with duplicates; return -1 if absent.",
      "Use a lower-bound search over a half-open interval. Time O(log n), auxiliary space O(1).",
      '''def first_index(values, target):
    low, high = 0, len(values)
    while low < high:
        middle = (low + high) // 2
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low if low < len(values) and values[low] == target else -1
assert first_index([1, 2, 2, 4], 2) == 1
assert first_index([], 2) == -1
assert first_index([1, 3], 2) == -1''',
      follow=("Can I use this on an unsorted list?", "No. Its invariant depends on ordering. Sort a copy if changed positions are acceptable, or scan linearly if you need the first original index.")),
    P("algorithms", "i", "en", "two-sum-indices", "Return indexes of two distinct items summing to a target; support equal values at different indexes.",
      "Look up the complement before storing the current value so an item cannot pair with itself. Average time O(n), space O(n).",
      '''def two_sum(values, target):
    seen = {}
    for index, value in enumerate(values):
        if target - value in seen:
            return seen[target - value], index
        seen[value] = index
    return None
assert two_sum([3, 3], 6) == (0, 1)
assert two_sum([3], 6) is None'''),
    P("data_structures", "i", "en", "bfs-mark-enqueue", "Implement unweighted shortest-path distance and prevent repeatedly enqueueing a vertex.",
      "Mark visited on enqueue, not dequeue. Each vertex enters the queue at most once; complexity is O(V+E) for adjacency lists.",
      '''from collections import deque
def distance(graph, start, goal):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        node, depth = queue.popleft()
        if node == goal: return depth
        for nxt in graph.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, depth + 1))
    return None
assert distance({1: [2], 2: [1, 3]}, 1, 3) == 2
assert distance({}, 1, 2) is None'''),
    P("algorithms", "a", "en", "merge-intervals", "Merge closed numeric intervals, including touching intervals, without mutating the input.",
      "Sort a copy and extend the last result when the next start is at most its end. Assumes each start <= end; time O(n log n).",
      '''def merge(intervals):
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])
    return result
source = [[3, 5], [1, 3], [8, 9]]
assert merge(source) == [[1, 5], [8, 9]]
assert source == [[3, 5], [1, 3], [8, 9]]
assert merge([]) == []'''),
    # 55–74: Egyptian Arabic, new contracts rather than translated copies.
    P("python", "b", "eg", "slice-step", "عايز أعكس نص Python من غير ما أغيّر النص الأصلي، بمثال صغير.",
      "استخدم slicing بخطوة سالبة. ده بيعكس ترتيب code points، مش بالضرورة الحروف المرئية المركبة.",
      '''text = "abc"
assert text[::-1] == "cba"
assert text == "abc"'''),
    P("python", "a", "eg", "chunk-boundary", "قسّم list لأجزاء بحجم موجب، وآخر جزء ينفع يبقى أصغر. ارفض الحجم صفر.",
      "اتحقق من الحجم قبل range. الحل بينشئ أجزاء جديدة؛ مبيعملش deep copy للعناصر نفسها.",
      '''def chunks(values, size):
    if size <= 0:
        raise ValueError("size must be positive")
    return [values[i:i+size] for i in range(0, len(values), size)]
assert chunks([1, 2, 3], 2) == [[1, 2], [3]]
assert chunks([], 2) == []
try:
    chunks([1], 0)
except ValueError:
    pass
else:
    raise AssertionError("zero accepted")''',
      follow=("ينفع أستخدمها مع generator حجمه ضخم؟", "مش بالشكل ده؛ الكود محتاج len وslicing وبيجمع كل النتيجة. للـ streaming استخدم iterator مع islice وطلّع chunk في كل مرة، مع نفس شرط الحجم الموجب.")),
    P("python", "i", "eg", "counter-ties", "هات تكرار الكلمات من list باستخدام standard library، ومتفترضش إن الكلمة الأكثر تكرارًا واحدة دايمًا.",
      "Counter بيحسب التكرارات. لو عايز كل المتعادلين، قارن بالقيمة القصوى بدل ما تاخد أول عنصر بس.",
      '''from collections import Counter
counts = Counter(["a", "b", "a", "b", "c"])
maximum = max(counts.values(), default=0)
winners = sorted(word for word, n in counts.items() if n == maximum)
assert winners == ["a", "b"]'''),
    P("python", "b", "eg", "split-whitespace", "عندي سطر فيه مسافات كتير وtabs. أقسّمه لكلمات من غير عناصر فاضية إزاي؟",
      "split من غير separator بيتعامل مع تسلسلات whitespace وبيتجاهل اللي على الأطراف.",
      '''assert "  a\t b  c  ".split() == ["a", "b", "c"]
assert "   ".split() == []'''),
    P("python", "i", "eg", "remove-suffix", "شيل الامتداد .txt لو موجود في آخر الاسم فقط، مش أي حروف شبهه.",
      "استخدم removesuffix في Python 3.9+. rstrip('.txt') بيشيل مجموعة حروف ومش لاحقة حرفية.",
      '''assert "report.txt".removesuffix(".txt") == "report"
assert "text".removesuffix(".txt") == "text"
assert "a.txt.bak".removesuffix(".txt") == "a.txt.bak"'''),
    P("sql", "i", "eg", "coalesce-sum", "عايز SUM يرجع صفر لو الجدول فاضي بدل NULL في SQLite.",
      "حط COALESCE على نتيجة SUM نفسها. وجود default جوه التعبير مش بيخلق صفوف لو المدخل فاضي.",
      '''CREATE TABLE costs(amount INTEGER);
SELECT COALESCE(SUM(amount),0) FROM costs;''', syntax="sql", rows=[[0]]),
    P("sql", "a", "eg", "join-fanout", "عندي طلب عليه سطرين items وتلات دفعات. بعد join المجموع اتضاعف. أصلّح إزاي؟",
      "الـ join عمل ست صفوف من دمج علاقتين one-to-many. اجمع items لكل order_id في subquery، واجمع payments لوحدها، وبعدين اربط الناتجين بالطلب. DISTINCT على المبلغ مش حل؛ مبالغ متساوية ممكن تكون عمليات مختلفة. اختبر طلب فيه أكتر من عنصر وأكتر من دفعة."),
    P("javascript", "b", "eg", "includes-value", "أتأكد إن array JavaScript فيها الرقم صفر، من غير غلط truthiness بتاع indexOf.",
      "includes بيرجع boolean، بعكس indexOf اللي ممكن يرجع صفر وهو مكان صحيح.",
      '''const assert = require('node:assert/strict');
assert.equal([0, 2].includes(0), true);
assert.equal([0, 2].includes(3), false);''', syntax="javascript"),
    P("javascript", "i", "eg", "optional-chain", "اقرأ اسم مدينة ممكن عنوانها ناقص، وارجع Unknown عند null أو undefined بس.",
      "اجمع optional chaining مع nullish coalescing. النص الفاضي هيفضل موجود حسب الشرط اللي طلبته.",
      '''const assert = require('node:assert/strict');
const city = user => user?.address?.city ?? 'Unknown';
assert.equal(city({}), 'Unknown');
assert.equal(city({address: {city: ''}}), '');''', syntax="javascript"),
    P("react", "a", "eg", "fetch-race", "في React، بحث قديم بيوصل بعد بحث جديد وبيكتب فوق نتايجه. أحدد السبب وأعالجه إزاي؟",
      "دي race بين الردود. اربط كل طلب برقم متزايد أو علامة cleanup، ومتحدّثش state إلا للطلب الحالي. AbortController يقلل شغل قديم لو المصدر بيدعم الإلغاء، بس حافظ على guard للنتيجة. اختبر الرد الجديد يخلص الأول، وبعده القديم، وكمان فكّ تركيب المكوّن.",
      follow=("هل debounce لوحده يحل السباق؟", "لأ؛ بيقلل عدد الطلبات لكنه مش بيضمن ترتيب اكتمال الطلبات اللي اتبعتت فعلًا. محتاج حراسة النتيجة حتى مع debounce.")),
    P("testing_unit", "i", "eg", "pytest-error-scope", "اختبار بيتوقع exception بس بينجح بسبب خطأ في setup قبل استدعاء الدالة. أظبطه إزاي؟",
      "طلّع setup بره نطاق توقع الخطأ، وخلي النطاق حوالين الاستدعاء المقصود بس. اختبر نوع exception المناسب ورسالة مستقرة لو جزء من العقد. كده فشل التجهيز مش هيتحسب نجاح للدالة."),
    P("python", "i", "eg", "floor-negative", "ليه -3 // 2 بتساوي -2 في Python مش -1؟ أثبت الفرق عن truncation.",
      "// بيقرب لأسفل ناحية السالب، مش ناحية الصفر. int للقسمة هنا بيوضح الفرق للأرقام الصغيرة، لكنه مش بديل دقيق للأعداد الضخمة بسبب التحويل لـ float.",
      '''assert -3 // 2 == -2
assert int(-3 / 2) == -1
assert (-3 // 2) * 2 + (-3 % 2) == -3'''),
    P("python", "b", "eg", "set-difference", "طلع IDs الموجودة في expected ومش موجودة في actual، بترتيب رقمي ثابت.",
      "فرق المجموعات مناسب لو التكرارات ملهاش معنى في العقد ده، وبعده sort لنتيجة ثابتة.",
      '''def missing(expected, actual):
    return sorted(set(expected) - set(actual))
assert missing([3, 1, 1, 2], [2, 4]) == [1, 3]'''),
    P("sql", "i", "eg", "union-all", "اجمع سجلين SQL مع الاحتفاظ بالتكرارات، بمثال يوضح UNION ALL.",
      "UNION ALL بيحتفظ بكل الصفوف. UNION بيحذف الصفوف المتطابقة، وده ممكن يضيّع أحداث صحيحة.",
      '''SELECT value FROM (SELECT 1 AS value UNION ALL SELECT 1 UNION ALL SELECT 2)
ORDER BY value;''', syntax="sql", rows=[[1],[1],[2]]),
    P("git", "i", "eg", "ignored-tracked", "حطيت ملف متتبع في .gitignore ولسه بيظهر في Git. ليه؟",
      ".gitignore بيمنع إضافة ملفات غير متتبعة، مش بيلغي تتبع القديم. لو المطلوب الاحتفاظ بالنسخة المحلية وإيقاف التتبع، راجع git rm --cached للمسار المحدد ثم راجع الـ staged diff. لو الملف فيه سر، إيقاف التتبع مش بيمسح تاريخ التعرض."),
    P("python", "a", "eg", "sentinel-missing", "إزاي أفرّق بين argument متبعتش وargument قيمته None من غير ما أحجز قيمة طبيعية؟",
      "استخدم sentinel object فريد وقارنه بـ is، مش ==.",
      '''MISSING = object()
def describe(value=MISSING):
    if value is MISSING: return "omitted"
    if value is None: return "null"
    return "value"
assert describe() == "omitted"
assert describe(None) == "null"
assert describe(0) == "value"'''),
    P("performance", "a", "eg", "membership-cost", "كود بيعمل x in list جوه loop كبير على IDs. إمتى set يساعد وإمتى ممكن يبقى مضيعة؟",
      "لو البحث كتير والعناصر hashable، بناء set مرة يحوّل البحث غالبًا من O(n) لـ O(1) في المتوسط مع ذاكرة إضافية. لو بحث واحد أو المدخل صغير جدًا، تكلفة البناء ممكن متستاهلش. قيس end-to-end بما فيه التحويل، ومتعملش set جوه كل لفة."),
    P("python", "i", "eg", "path-suffix", "هات امتداد آخر جزء من path وأثبت حالة ملف .tar.gz باستخدام pathlib.",
      "suffix بيدي آخر امتداد، وsuffixes بيدي القائمة كلها. متفترضش إن كل ما بعد أول نقطة هو النوع.",
      '''from pathlib import PurePosixPath
p = PurePosixPath("/tmp/archive.tar.gz")
assert p.suffix == ".gz"
assert p.suffixes == [".tar", ".gz"]'''),
    P("debugging", "a", "eg", "intermittent-test-order", "اختبار بينجح لوحده ويفشل لما يتشغل بعد اختبار تاني. أبدأ منين؟",
      "فتّش عن shared state: global cache، متغيرات بيئة، ملفات ثابتة، ساعة fake، أو mocks متشالتش. شغّل الزوج بالترتيبين وحدّد أول تغيير بيتسرب. الإصلاح يعزل حالة كل test ويعمل teardown مضمون، مش يفرض ترتيب اختبارات يخبي المشكلة."),
    P("python", "b", "eg", "partition-once", "افصل key=value على أول علامة يساوي بس، حتى لو القيمة نفسها فيها يساوي.",
      "partition بيفصل مرة واحدة وبيرجع علامة الفصل كمان؛ تقدر تميّز بيها غياب العلامة عن قيمة فاضية.",
      '''key, separator, value = "mode=a=b".partition("=")
assert (key, separator, value) == ("mode", "=", "a=b")
assert "mode".partition("=")[1] == ""
assert "mode=".partition("=")[1] == "="'''),
    # 75–85: MSA.
    P("python", "b", "ms", "min-empty", "أعد أصغر رقم في قائمة، أو None إذا كانت فارغة.",
      "استخدم وسيط default لتغطية الفراغ من دون استثناء أو افتراض قيمة دنيا مصطنعة.",
      '''assert min([4, 2, 9], default=None) == 2
assert min([], default=None) is None'''),
    P("algorithms", "i", "ms", "prefix-sums", "احسب مجموع المقطع نصف المفتوح [l,r) بكفاءة بعد تجهيز قائمة أعداد.",
      "أنشئ مجاميع بادئة بطول n+1؛ يصبح كل استعلام صالح O(1) بعد تجهيز O(n). يفترض المثال أن 0 <= l <= r <= n.",
      '''values = [2, -1, 4]
prefix = [0]
for value in values:
    prefix.append(prefix[-1] + value)
assert prefix[3] - prefix[1] == 3
assert prefix[2] - prefix[2] == 0'''),
    P("sql", "i", "ms", "case-buckets", "صنّف الدرجات إلى ناجح وراسب، واجعل الدرجة المفقودة غير معروفة.",
      "اختبر NULL صراحة قبل المقارنة كي لا تُصنّف البيانات المفقودة على أنها رسوب.",
      '''CREATE TABLE scores(id INTEGER, score INTEGER);
INSERT INTO scores VALUES (1,70),(2,40),(3,NULL);
SELECT id,CASE WHEN score IS NULL THEN 'unknown'
WHEN score>=50 THEN 'pass' ELSE 'fail' END FROM scores ORDER BY id;''', syntax="sql", rows=[[1,"pass"],[2,"fail"],[3,"unknown"]]),
    P("database_design", "a", "ms", "unique-null-policy", "هل يكفي قيد UNIQUE لمنع أكثر من سجل نشط لكل مستخدم عندما يوجد حقل deleted_at؟",
      "ليس بالضرورة. اختلاف دلالات NULL بين قواعد البيانات يؤثر في القيود المركبة. في PostgreSQL يمكن إنشاء فهرس فريد جزئي على user_id بشرط deleted_at IS NULL. حدّد المحرك والإصدار، واختبر إدخال سجلين نشطين بالتزامن وسجلات محذوفة متعددة."),
    P("accessibility", "i", "ms", "dialog-focus", "ما أهم اختبارات لوحة المفاتيح لنافذة حوار modal، لا مجرد شكلها؟",
      "تحقق من انتقال التركيز إلى موضع مناسب عند الفتح، وبقائه داخل الحوار أثناء فتحه، ووجود اسم واضح وزر إغلاق قابل للوصول. اختبر Escape وفق سياسة الحوار وإعادة التركيز إلى العنصر الذي فتحه. استخدم عنصر dialog أو مكتبة موثوقة مع اختبار قارئ شاشة، لا CSS وحده."),
    P("algorithms", "a", "ms", "cycle-toposort", "نفّذ ترتيبًا طوبولوجيًا لرسم موجّه، واكشف الدورات بدل إعادة قائمة ناقصة بصمت.",
      "احذف الرؤوس ذات الدرجة الداخلة صفر. إذا لم تُعالج جميع الرؤوس فهناك دورة؛ الزمن O(V+E) مع افتراض إدراج كل رأس في القاموس.",
      '''from collections import deque
def topo(graph):
    degree = {v: 0 for v in graph}
    for edges in graph.values():
        for v in edges: degree[v] += 1
    queue = deque(v for v, n in degree.items() if n == 0)
    result = []
    while queue:
        v = queue.popleft()
        result.append(v)
        for w in graph[v]:
            degree[w] -= 1
            if degree[w] == 0: queue.append(w)
    if len(result) != len(graph): raise ValueError("cycle")
    return result
assert topo({1: [2], 2: []}) == [1, 2]
try:
    topo({1: [1]})
except ValueError:
    pass
else:
    raise AssertionError("cycle missed")''',
      follow=("هل الترتيب الناتج وحيد دائمًا؟", "لا. قد تتاح عدة رؤوس بدرجة داخلة صفر في اللحظة نفسها. استخدم ترتيب اختيار ثابتًا إذا كانت قابلية إعادة الإنتاج مطلوبة، ولا تخلط ذلك مع صحة الترتيب الطوبولوجي.")),
    P("python", "i", "ms", "bisect-insert", "أدرج قيمة في قائمة مرتبة مع الحفاظ على الترتيب باستخدام المكتبة القياسية.",
      "insort يحدد الموضع بالبحث الثنائي، لكن تحريك عناصر القائمة يظل O(n)؛ لا تصف العملية كلها بأنها لوغاريتمية.",
      '''from bisect import insort
values = [1, 3, 3]
insort(values, 2)
assert values == [1, 2, 3, 3]'''),
    P("sql", "b", "ms", "deterministic-limit", "أعد أول سجلين بترتيب المعرّف، وليس أي سجلين تختارهما قاعدة البيانات.",
      "يحتاج LIMIT إلى ORDER BY صريح حتى يكون معنى الأول محددًا.",
      '''CREATE TABLE entries(id INTEGER PRIMARY KEY);
INSERT INTO entries VALUES (9),(1),(4);
SELECT id FROM entries ORDER BY id LIMIT 2;''', syntax="sql", rows=[[1],[4]]),
    P("testing_unit", "a", "ms", "property-sort", "اقترح خصائص لاختبار دالة ترتيب بدل الاكتفاء بمثال [3,1,2].",
      "تحقق من أن الناتج غير متناقص، ويحافظ على تعدد كل قيمة وطول المدخل، ولا يغير المصدر إذا كان العقد يمنع ذلك. اختبر الفراغ والتكرارات والأعداد السالبة ومدخلًا مرتبًا مسبقًا. خاصية عدم التناقص وحدها تسمح بحل خاطئ يعيد قائمة فارغة."),
    P("python", "i", "ms", "heap-top-k", "استخرج أكبر ثلاثة أعداد دون ترتيب القائمة كلها، وغطِّ حالة قلة العناصر.",
      "heapq.nlargest مناسب لاختيار عدد صغير من القيم، ويعيد الموجود فقط إن كان أقل من المطلوب.",
      '''import heapq
assert heapq.nlargest(3, [2, 9, 1, 7, 8]) == [9, 8, 7]
assert heapq.nlargest(3, [1]) == [1]
assert heapq.nlargest(3, []) == []'''),
    P("documentation", "i", "ms", "document-contract", "ما الذي ينبغي أن توثقه دالة تقسيم صفحات غير اسم معاملاتها؟",
      "وثّق ترتيب النتائج، وحجم الصفحة وحدوده، ومعنى المؤشر، والاستجابة عند انتهاء النتائج، والأخطاء المتوقعة. اذكر أثر إدخال أو حذف سجلات بين الطلبات، وهل الاتساق لقطة ثابتة أم عرض متغير. أضف مثالًا لصفحة أخيرة فارغة أو جزئية."),
    # 86–90: mixed Arabic/English technical register.
    P("react", "a", "mx", "functional-update", "عندي onClick فيه setCount(count + 1) مرتين، والـ count بيزيد مرة. أصلّح إيه؟",
      "الاستدعاءين بيقروا نفس snapshot من render واحد. لو المطلوب زيادتين، استخدم functional updater مرتين: setCount(c => c + 1). خليك pure جوه updater؛ متحطش network call فيه لأن React ممكن يعيد استدعاءه في التطوير لاكتشاف side effects."),
    P("sql", "a", "mx", "transaction-transfer", "في تحويل رصيد، debit نجح وcredit فشل. إيه الـ contract المطلوب؟",
      "الاتنين يبقوا في transaction واحدة مع rollback عند الفشل، وتحقق من الرصيد وقواعد التزامن داخلها. اختبر failure بعد الخصم وقبل الإضافة، وطلبات متزامنة، وقيمة سالبة. الـ transaction لوحدها مش بتحدد سياسة منع الرصيد السالب؛ محتاج شرط update أو locking مناسب للمحرك."),
    P("javascript", "b", "mx", "filter-boolean-loss", "filter(Boolean) شالت IDs قيمتها صفر. عايز أشيل null وundefined بس.",
      "اكتب predicate واضح بدل truthiness؛ الصفر والنص الفاضي هيفضلوا موجودين.",
      '''const assert = require('node:assert/strict');
const result = [0, null, '', undefined, 2].filter(x => x !== null && x !== undefined);
assert.deepEqual(result, [0, '', 2]);''', syntax="javascript"),
    P("debugging", "i", "mx", "source-map-trace", "الـ stack trace في production بيشاور على bundle minified. أبدأ التشخيص إزاي؟",
      "اربط الخطأ بنفس release artifact واستخدم source maps المطابقة له، مش أحدث build عندك. احتفظ بـ release ID في التقارير. راجع سياسة نشر الخرائط عشان متكشفش source غير مقصود، واختبر إن الرمز المعاد بناؤه بيرجع للسطر الصحيح."),
    P("performance", "a", "mx", "n-plus-one", "صفحة orders بتعمل query للطلبات وبعدين query للعميل لكل طلب. إزاي أثبت N+1 وأصلحه؟",
      "قِس عدد queries مع زيادة عدد الطلبات. استخدم join أو batch load للـ customer IDs حسب شكل البيانات. اختبر عدد queries ثابت تقريبًا، وعميل مش موجود، وتكرار نفس العميل. متحوّلش كل العلاقات لـ join ضخم يكرر الصفوف؛ راقب حجم النتيجة كمان."),
]
