"""90 further programming scenarios; no translated or parameter-swapped t01 rows."""
from functools import partial
from .. import E
P = partial(E, "t02")

EXAMPLES = [
    P("python", "i", "en", "stream-chunks", "Yield fixed-size batches from an iterator without collecting the entire input. Reject non-positive sizes.",
      "Take one bounded slice at a time. Auxiliary memory is O(size); finite or infinite sources are supported as long as consumers stop appropriately.",
      '''from itertools import islice
def batches(source, size):
    if size <= 0: raise ValueError("positive size required")
    iterator = iter(source)
    while True:
        batch = list(islice(iterator, size))
        if not batch: return
        yield batch
assert list(batches(iter(range(5)), 2)) == [[0, 1], [2, 3], [4]]
assert list(batches([], 2)) == []''',
      follow=("Why doesn't batches([], 0) raise until I iterate it?", "Calling a generator function creates a generator without running its body. Validation occurs on iteration. Use an outer ordinary function returning an inner generator if immediate call-time validation is required.")),
    P("python", "i", "en", "cache-mutable-result", "A cached function returns a list and callers mutate it. Show an immutable cached result with a fresh caller list.",
      "Cache an immutable tuple and copy at the public boundary. Otherwise callers can corrupt the object reused for future calls.",
      '''from functools import lru_cache
@lru_cache(maxsize=8)
def cached(n):
    return tuple(range(n))
def values(n):
    return list(cached(n))
a = values(3)
a.append(99)
assert values(3) == [0, 1, 2]'''),
    P("python", "a", "en", "async-semaphore", "Limit active async operations to two and verify the peak with cooperative tasks.",
      "Put the awaited work inside the semaphore scope. This limits active operations but creating millions of tasks would still consume memory; use a bounded worker queue at that scale.",
      '''import asyncio
async def main():
    semaphore = asyncio.Semaphore(2)
    active = peak = 0
    async def job():
        nonlocal active, peak
        async with semaphore:
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0)
            active -= 1
    await asyncio.gather(*(job() for _ in range(6)))
    return peak
assert asyncio.run(main()) == 2''',
      follow=("Does this cap requests per second?", "No. It limits concurrency. A rate limit needs time-based accounting, and a queue needs capacity and overload behaviour. Fast operations can pass through a two-slot semaphore at a high rate.")),
    P("python", "b", "en", "all-empty", "Explain why all([]) is true and show a nonempty-all-positive predicate.",
      "all means no element violates the predicate; an empty collection has no counterexample. Check non-emptiness separately when required.",
      '''def nonempty_positive(values):
    return bool(values) and all(x > 0 for x in values)
assert all([]) is True
assert nonempty_positive([]) is False
assert nonempty_positive([1, 2]) is True'''),
    P("python", "i", "en", "groupby-adjacent", "Explain why itertools.groupby creates repeated groups for a,b,a and show global grouping with sorting.",
      "groupby combines adjacent runs, not all equal keys. Sort first only when changing group order is allowed.",
      '''from itertools import groupby
values = ["a", "b", "a"]
runs = [(key, list(group)) for key, group in groupby(values)]
assert runs == [("a", ["a"]), ("b", ["b"]), ("a", ["a"])]
assert [(k, list(g)) for k, g in groupby(sorted(values))] == [("a", ["a", "a"]), ("b", ["b"]) ]'''),
    P("python", "b", "en", "round-ties", "Show Python's rounding of exact halfway values and warn against assuming all decimal fractions are exact floats.",
      "round uses ties-to-even for these exact halfway floats. Decimal display expectations may differ when a fraction isn't exactly representable.",
      '''assert round(2.5) == 2
assert round(3.5) == 4
assert round(-2.5) == -2'''),
    P("python", "i", "en", "total-seconds", "Extract elapsed seconds from a timedelta spanning more than a day, including a negative example.",
      "Use total_seconds; the seconds attribute is only the normalised within-day component.",
      '''from datetime import timedelta
assert timedelta(days=2, seconds=3).total_seconds() == 172803
assert timedelta(seconds=-1).total_seconds() == -1
assert timedelta(seconds=-1).seconds == 86399'''),
    P("python", "a", "en", "dataclass-order-key", "Sort jobs by priority then insertion sequence, never comparing opaque payload objects.",
      "Mark payload compare=False so tie-breaking uses only explicit order fields. Sequence must be unique when stable queue order matters.",
      '''from dataclasses import dataclass, field
@dataclass(order=True)
class Job:
    priority: int
    sequence: int
    payload: object = field(compare=False)
first = Job(1, 0, object())
second = Job(1, 1, object())
assert sorted([second, first]) == [first, second]''',
      follow=("Can I reuse sequence numbers for different queued jobs?", "Then equal ordering fields no longer encode arrival order. Assign a monotonic sequence for queued entries, and handle wraparound if your representation is bounded.")),
    P("python", "b", "en", "bytes-text", "Convert UTF-8 bytes to text and back without treating byte count as character count.",
      "Decode at the input boundary and encode at the output boundary. UTF-8 can use multiple bytes per code point.",
      '''text = "مرحبا"
raw = text.encode("utf-8")
assert raw.decode("utf-8") == text
assert len(raw) > len(text)'''),
    P("python", "a", "en", "incremental-decoder", "Decode UTF-8 when a multibyte character is split across network chunks.",
      "Use an incremental decoder; decoding each chunk separately can reject a valid split sequence. final=True also checks for an incomplete ending.",
      '''import codecs
raw = "€!".encode("utf-8")
decoder = codecs.getincrementaldecoder("utf-8")()
parts = [decoder.decode(raw[:1]), decoder.decode(raw[1:], final=True)]
assert "".join(parts) == "€!"''',
      follow=("Should errors='ignore' fix malformed input?", "It silently drops data and can change identifiers or content. Define a rejection or replacement policy explicitly and record decoding errors where appropriate; don't use ignore as an unexplained repair.")),
    P("python", "i", "en", "deque-queue", "Implement FIFO queue operations without list.pop(0).",
      "deque.popleft avoids shifting the entire list for each removal.",
      '''from collections import deque
queue = deque(["first", "second"])
queue.append("third")
assert queue.popleft() == "first"
assert list(queue) == ["second", "third"]'''),
    P("python", "i", "en", "list-remove-iteration", "Filter negative integers out of a list without skipping adjacent negatives; keep the original unchanged.",
      "Build a new list instead of deleting while iterating over the changing sequence.",
      '''source = [-2, -1, 0, 3]
result = [x for x in source if x >= 0]
assert result == [0, 3]
assert source == [-2, -1, 0, 3]'''),
    P("python", "i", "en", "dataclass-frozen-nested", "Does frozen=True make a dataclass's nested list immutable? Demonstrate the limitation.",
      "It blocks assigning fields, not mutating referenced objects. Use immutable nested types if that is the contract.",
      '''from dataclasses import dataclass
@dataclass(frozen=True)
class Box:
    values: list
box = Box([])
box.values.append(1)
assert box.values == [1]'''),
    P("python", "a", "en", "queue-task-done", "Why can queue.join hang after workers report that all jobs were processed?",
      "Every successful get needs one task_done, including sentinel items if they were put on that queue. Use finally around processing, and ensure shutdown doesn't leave unfinished items. join tracks unfinished accounting, not whether the queue happens to look empty.",
      follow=("Can I call task_done twice to compensate?", "No. Over-decrementing raises ValueError and hides the accounting bug. Pair each successful get with exactly one completion notification and test failure paths and shutdown.")),
    P("python", "b", "en", "dict-view-snapshot", "Show that dict.keys() is a live view while list(dict) is a snapshot.",
      "Choose a snapshot when later dictionary mutation shouldn't alter the collected keys.",
      '''mapping = {"a": 1}
view = mapping.keys()
snapshot = list(mapping)
mapping["b"] = 2
assert set(view) == {"a", "b"}
assert snapshot == ["a"]'''),
    P("python", "i", "en", "regex-fullmatch", "Validate an ASCII label of 1–8 lowercase letters, not a valid substring inside invalid text.",
      "Use fullmatch with an explicit ASCII range and length bound. This contract intentionally excludes non-ASCII letters.",
      '''import re
def valid(text):
    return re.fullmatch(r"[a-z]{1,8}", text) is not None
assert valid("hello")
assert not valid("hello!")
assert not valid("")
assert not valid("a" * 9)'''),
    P("python", "a", "en", "optimistic-version", "Demonstrate a compare-and-update version check in SQLite to detect stale edits.",
      "Include the expected version in the UPDATE predicate and inspect rowcount. A zero count means missing or stale; choose the public error contract separately.",
      '''import sqlite3
with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE docs(id INTEGER PRIMARY KEY, body TEXT, version INTEGER)")
    db.execute("INSERT INTO docs VALUES (1, 'old', 1)")
    first = db.execute("UPDATE docs SET body=?,version=version+1 WHERE id=? AND version=?", ("new",1,1))
    assert first.rowcount == 1
    stale = db.execute("UPDATE docs SET body=?,version=version+1 WHERE id=? AND version=?", ("lost",1,1))
    assert stale.rowcount == 0
    assert db.execute("SELECT body,version FROM docs").fetchone() == ("new",2)''',
      follow=("Should I automatically overwrite after a version conflict?", "Not unless the domain explicitly allows last-write-wins. Return the conflict and let the client refresh, merge, or ask the user. Blind retry with a fresh version discards the protection.")),
    P("python", "i", "en", "mock-lookup-site", "A unittest.mock patch of library.send doesn't affect module_under_test.send. Why?",
      "If the module used from library import send, it holds its own binding. Patch where the function is looked up, such as module_under_test.send, and keep the patch scope narrow. Prefer an injected callable when the boundary should be explicit."),
    # 19–28: JavaScript.
    P("javascript", "b", "en", "object-hasown", "Distinguish an own property from an inherited property in JavaScript.",
      "Object.hasOwn checks ownership without trusting an object's own hasOwnProperty method.",
      '''const assert = require('node:assert/strict');
const object = Object.create({inherited: 1});
object.own = undefined;
assert.equal(Object.hasOwn(object, 'own'), true);
assert.equal(Object.hasOwn(object, 'inherited'), false);''', syntax="javascript"),
    P("javascript", "i", "en", "reduce-empty", "Make a sum reducer work on an empty numeric array.",
      "Supply an explicit initial value. Without it reduce throws on empty input.",
      '''const assert = require('node:assert/strict');
const sum = values => values.reduce((total, value) => total + value, 0);
assert.equal(sum([]), 0);
assert.equal(sum([2, -1]), 1);''', syntax="javascript"),
    P("javascript", "a", "en", "microtask-order", "Demonstrate synchronous code running before a resolved Promise's then callback, without timers.",
      "Promise reactions run as microtasks after the current synchronous stack completes.",
      '''const assert = require('node:assert/strict');
const events = [];
const complete = Promise.resolve().then(() => events.push('microtask'));
events.push('sync');
complete.then(() => assert.deepEqual(events, ['sync', 'microtask'])).catch(error => { console.error(error); process.exitCode = 1; });''', syntax="javascript",
      follow=("Does that guarantee ordering against all Node callbacks?", "No. Node also has nextTick and multiple event-loop phases, and execution context matters. This example proves only the synchronous-versus-Promise ordering shown; don't generalise it into a universal callback schedule.")),
    P("nodejs", "i", "en", "event-once", "Register a Node event listener that runs only once and test repeated emission.",
      "Use once for one-shot listeners; also consider cleanup when an expected event may never arrive.",
      '''const assert = require('node:assert/strict');
const {EventEmitter} = require('node:events');
const emitter = new EventEmitter();
let calls = 0;
emitter.once('ready', () => calls++);
emitter.emit('ready'); emitter.emit('ready');
assert.equal(calls, 1);
assert.equal(emitter.listenerCount('ready'), 0);''', syntax="javascript"),
    P("javascript", "i", "en", "this-binding", "A detached method loses its receiver. Demonstrate a deliberate bound callback.",
      "Bind the receiver when creating the callback, rather than relying on its future call site.",
      '''const assert = require('node:assert/strict');
const object = {value: 7, read() { return this.value; }};
const callback = object.read.bind(object);
assert.equal(callback(), 7);''', syntax="javascript"),
    P("javascript", "a", "en", "structured-clone", "Clone a supported nested JavaScript data object so changing the clone doesn't change the source.",
      "structuredClone handles many structured data types and cycles, but not functions. Don't substitute JSON serialisation without accepting its type losses.",
      '''const assert = require('node:assert/strict');
const source = {values: [1], created: new Date('2025-01-01T00:00:00Z')};
const copy = structuredClone(source);
copy.values.push(2);
assert.deepEqual(source.values, [1]);
assert.equal(copy.created instanceof Date, true);''', syntax="javascript",
      follow=("Can I clone a DOM node or a function this way?", "No. Those aren't supported structured-clone values. Define a serialisable data boundary rather than assuming arbitrary application objects can be deep-cloned.")),
    P("javascript", "b", "en", "find-absent", "Find the first matching record and handle absence without reading a field on undefined.",
      "find returns undefined on no match. Optional chaining plus a deliberate fallback covers that case.",
      '''const assert = require('node:assert/strict');
const name = ([{id: 1, name: 'A'}].find(row => row.id === 2))?.name ?? 'missing';
assert.equal(name, 'missing');''', syntax="javascript"),
    P("javascript", "i", "en", "flatmap-array", "Flatten each input into zero or two outputs, preserving order.",
      "flatMap flattens one returned array level; return an empty array for excluded items.",
      '''const assert = require('node:assert/strict');
const result = [1, 2, 3].flatMap(x => x % 2 ? [x, x * 10] : []);
assert.deepEqual(result, [1, 10, 3, 30]);''', syntax="javascript"),
    P("javascript", "a", "en", "safe-integer-boundary", "Validate integer IDs represented as JavaScript numbers without accepting unsafe precision.",
      "Number.isInteger alone accepts integers beyond exact representation. Use Number.isSafeInteger and a domain range; use strings or BigInt for larger IDs with a documented wire format.",
      '''const assert = require('node:assert/strict');
const validId = value => Number.isSafeInteger(value) && value > 0;
assert.equal(validId(42), true);
assert.equal(validId(2 ** 53), false);
assert.equal(validId('42'), false);
assert.equal(validId(0), false);''', syntax="javascript",
      follow=("Can I pass BigInt directly to JSON.stringify?", "Not without a custom conversion; it throws by default. A decimal string wire format avoids precision loss, but validate its syntax and bounds when parsing it.")),
    P("javascript", "i", "en", "finally-return", "Why should cleanup in finally avoid return? Demonstrate how it overrides a successful result.",
      "A return in finally replaces the earlier return, and can also suppress an exception. Keep cleanup separate from result selection.",
      '''const assert = require('node:assert/strict');
function misleading() { try { return 1; } finally { return 2; } }
assert.equal(misleading(), 2);''', syntax="javascript"),
    # 29–38: SQL constraints, transactions, queries.
    P("sqlite", "b", "en", "check-constraint", "Prevent negative stock at the database layer with a SQLite CHECK and test rejection.",
      "Enforce the invariant in the schema as well as input validation, so every writer faces the same rule.",
      '''import sqlite3
with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE stock(n INTEGER NOT NULL CHECK(n >= 0))")
    try:
        db.execute("INSERT INTO stock VALUES (-1)")
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("negative stock accepted")
    assert db.execute("SELECT COUNT(*) FROM stock").fetchone() == (0,)'''),
    P("sqlite", "a", "en", "foreign-key-enable", "Enable foreign-key checks on a SQLite connection and prove an orphan insert fails.",
      "Enable enforcement before starting a transaction and verify the setting; each connection needs the policy.",
      '''import sqlite3
with sqlite3.connect(":memory:") as db:
    db.execute("PRAGMA foreign_keys=ON")
    assert db.execute("PRAGMA foreign_keys").fetchone() == (1,)
    db.executescript("CREATE TABLE p(id INTEGER PRIMARY KEY); CREATE TABLE c(pid INTEGER REFERENCES p(id));")
    try:
        db.execute("INSERT INTO c VALUES (99)")
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("orphan accepted")''',
      follow=("Can I switch the pragma on halfway through an open transaction?", "Don't rely on that: changing foreign_keys within a transaction has no effect in SQLite. Configure and verify the connection before beginning work.")),
    P("sql", "i", "en", "lag-difference", "Calculate each reading's change from the previous reading, retaining NULL for the first row.",
      "LAG exposes the previous row under an explicit ordering; a unique ID removes timestamp tie ambiguity.",
      '''CREATE TABLE readings(id INTEGER PRIMARY KEY, value INTEGER);
INSERT INTO readings VALUES (1,10),(2,7),(3,12);
SELECT id,value-LAG(value) OVER(ORDER BY id) FROM readings ORDER BY id;''', syntax="sql", rows=[[1,None],[2,-3],[3,5]]),
    P("sql", "i", "en", "conditional-aggregate", "Count paid and pending invoices in one SQL query.",
      "Use conditional aggregation; each row contributes only to its matching category.",
      '''CREATE TABLE invoices(status TEXT);
INSERT INTO invoices VALUES ('paid'),('paid'),('pending');
SELECT SUM(CASE WHEN status='paid' THEN 1 ELSE 0 END),
SUM(CASE WHEN status='pending' THEN 1 ELSE 0 END) FROM invoices;''', syntax="sql", rows=[[2,1]]),
    P("sqlite", "a", "en", "savepoint-partial", "Undo one optional step while keeping earlier work in the same SQLite transaction.",
      "Use a savepoint and roll back to it. Releasing the savepoint doesn't commit an enclosing transaction.",
      '''CREATE TABLE steps(id INTEGER);
BEGIN;
INSERT INTO steps VALUES (1);
SAVEPOINT optional_step;
INSERT INTO steps VALUES (2);
ROLLBACK TO optional_step;
RELEASE optional_step;
COMMIT;
SELECT id FROM steps;''', syntax="sql", rows=[[1]],
      follow=("Does ROLLBACK TO remove the savepoint itself?", "No. In SQLite it restores state to the savepoint and leaves that savepoint active; release it when you're done. An outer rollback still undoes the whole transaction.")),
    P("sql", "b", "en", "integer-division", "Compute a fractional ratio in SQLite rather than truncating integer division.",
      "Promote an operand to real and guard a zero denominator explicitly. Choose a different numeric representation if exact decimal arithmetic is required.",
      '''SELECT 1.0*1/2, 1.0*1/NULLIF(0,0);''', syntax="sql", rows=[[0.5,None]]),
    P("sql", "i", "en", "self-join-manager", "List staff with their manager name, retaining staff with no manager.",
      "Join the table to itself using aliases and a left join for missing managers.",
      '''CREATE TABLE staff(id INTEGER PRIMARY KEY, name TEXT, manager_id INTEGER);
INSERT INTO staff VALUES (1,'Lead',NULL),(2,'Dev',1);
SELECT s.name,m.name FROM staff s LEFT JOIN staff m ON m.id=s.manager_id ORDER BY s.id;''', syntax="sql", rows=[["Lead",None],["Dev","Lead"]]),
    P("sql", "a", "en", "keyset-desc", "Page newest-first by decreasing integer ID. Test the second page without OFFSET.",
      "Use id < last_seen_id with ORDER BY id DESC. This requires a unique non-null ordering key and does not promise snapshot membership.",
      '''CREATE TABLE posts(id INTEGER PRIMARY KEY);
INSERT INTO posts VALUES (1),(2),(3),(4),(5);
SELECT id FROM posts WHERE id<4 ORDER BY id DESC LIMIT 2;''', syntax="sql", rows=[[3],[2]]),
    P("sql", "i", "en", "exists-no-fanout", "Return each author who has a book, without repeating authors with multiple books.",
      "Use EXISTS when you only need membership. Joining full child rows introduces unnecessary multiplicity.",
      '''CREATE TABLE authors(id INTEGER PRIMARY KEY);
CREATE TABLE books(author_id INTEGER);
INSERT INTO authors VALUES (1),(2);
INSERT INTO books VALUES (1),(1);
SELECT id FROM authors a WHERE EXISTS(SELECT 1 FROM books b WHERE b.author_id=a.id);''', syntax="sql", rows=[[1]]),
    P("sql", "a", "en", "half-open-time", "Design a timestamp query for one day without assuming the final millisecond is 23:59:59.999.",
      "Use timestamp >= start AND timestamp < next_start with parameters of the correct timestamp type. Derive day boundaries in the intended timezone, including daylight-saving changes. Avoid wrapping the indexed column in a date conversion unless the index supports that expression."),
    # 39–54: framework boundaries and algorithms.
    P("react", "i", "en", "controlled-input", "A React input switches from uncontrolled to controlled after fetching data. What initial state avoids it?",
      "For a controlled text input, initialise the value to an empty string and keep it a string throughout its life. Handle onChange consistently; normalise null data at the boundary rather than switching the component's control mode."),
    P("react", "a", "en", "effect-cleanup-listener", "A React subscription fires twice after remounting. How should the effect manage listener lifetime?",
      "Subscribe in the effect and return an unsubscribe function for that exact subscription. Dependencies must include values used to select the source. Test mount, cleanup, remount, and changing sources; development Strict Mode can reveal missing cleanup rather than being the bug itself.",
      follow=("Can I hide it with a ref that only allows the first effect?", "That can skip needed subscriptions after real remounts or source changes. Fix setup/cleanup symmetry instead of bypassing the lifecycle check.")),
    P("nextjs", "a", "en", "server-client-boundary", "A Next.js Server Component imports code that reads window at module load. Why can rendering fail?",
      "The module may execute on the server, where window doesn't exist. Keep browser-only work behind the client boundary and an appropriate client lifecycle, or use a browser-only dynamic import when needed. A filename or a runtime guard in a different module doesn't automatically move imported side effects."),
    P("html_css", "i", "en", "grid-minmax", "Three CSS grid columns overflow because a child contains long unbroken content. Explain minmax(0,1fr).",
      "A plain 1fr track can retain a content-based minimum. repeat(3,minmax(0,1fr)) allows tracks to shrink below that minimum; the child still needs an appropriate wrap or overflow policy. Test zoom and narrow widths rather than clipping all overflow globally."),
    P("rest_api", "a", "en", "precondition-etag", "How can HTTP conditional updates prevent silently overwriting another editor's change?",
      "Return a representation version in an ETag and require If-Match on update. Compare and write atomically; reject stale versions, commonly with 412 Precondition Failed. Define whether missing preconditions are rejected and how clients recover. ETags need not reveal database internals.",
      follow=("Can I compare the version in application code then update unconditionally?", "That leaves a race between comparison and write. Carry the version into the atomic storage update or use the appropriate transaction/lock semantics.")),
    P("accessibility", "i", "en", "error-association", "A form shows red borders on invalid fields. What is missing for accessible error handling?",
      "Use text errors associated with fields, such as aria-describedby, and expose invalid state appropriately. Explain how to fix the value and provide a useful focus path after submission. Don't rely on colour alone, and test the actual screen-reader and keyboard experience."),
    P("typescript", "i", "en", "discriminated-union", "How should a TypeScript API represent loading, success, and failure without contradictory boolean flags?",
      "Use a discriminated union with a single status field and only the data valid for that status. Narrow on status before reading data or error, and use an exhaustive check to catch newly added variants. Runtime data still requires validation."),
    P("debugging", "a", "en", "memory-retention", "Heap usage rises after every route navigation. How do I distinguish a memory leak from temporary allocation?",
      "Reproduce a fixed navigation loop, allow comparable idle/collection opportunities, and compare retained objects across heap snapshots. Inspect retaining paths for listeners, timers, subscriptions, and caches. A single high allocation peak is not proof of a leak; measure post-cycle retention and avoid recording sensitive heap data unnecessarily."),
    P("linux_cli", "i", "en", "subprocess-argv", "Run a child Python process with a literal argument containing spaces and shell punctuation, without shell interpretation.",
      "Pass an argument list with shell=False, the default. Each list element stays one argument; still validate which program and options are allowed.",
      r'''import subprocess, sys
value = "a b; literal"
result = subprocess.run([sys.executable, "-I", "-c", "import sys; print(sys.argv[1])", value], capture_output=True, text=True, check=True)
assert result.stdout == value + "\n"'''),
    P("python", "a", "en", "atomic-replace", "Write a file through a temporary sibling and replace the destination, avoiding partial readers on one filesystem.",
      "Replace only after closing the completed temporary file. Atomic visibility is not the same as crash durability; production durability may require fsync and directory handling appropriate to the OS.",
      '''from pathlib import Path
from tempfile import TemporaryDirectory
import os
with TemporaryDirectory() as directory:
    target = Path(directory) / "result.txt"
    temporary = target.with_name("result.tmp")
    temporary.write_text("complete", encoding="utf-8")
    os.replace(temporary, target)
    assert target.read_text(encoding="utf-8") == "complete"
    assert not temporary.exists()''',
      follow=("Is that fixed .tmp filename safe for concurrent writers?", "No. This isolated demonstration has one writer. Production writers need uniquely created temporary siblings, defined conflict semantics, cleanup on failure, and any required permissions/durability controls.")),
    P("git", "i", "en", "bisect-reproducer", "I know one good and one bad Git revision. What makes bisect useful rather than guesswork?",
      "Use a reproducible predicate that returns pass or fail for the same behaviour at each revision. Separate setup failures from actual regression failures, skip untestable revisions deliberately, and save unrelated work before checking revisions. The result is only as reliable as the predicate."),
    P("npm_pnpm", "b", "en", "dependency-scope", "Is putting a package in devDependencies a guarantee that its code never reaches a browser bundle?",
      "No. Bundling follows imports and build configuration, not just dependency labels. A development dependency imported by shipped code may be bundled. Inspect the production artifact and use runtime/development classification to express installation intent, not as a security boundary."),
    P("algorithms", "a", "en", "sliding-max", "Return each length-k sliding window maximum in O(n), rejecting invalid k.",
      "Maintain indexes in a decreasing deque; expire indexes outside the window. Each index enters and leaves at most once.",
      '''from collections import deque
def maxima(values, k):
    if not 1 <= k <= len(values): raise ValueError("invalid window")
    queue, result = deque(), []
    for i, value in enumerate(values):
        while queue and queue[0] <= i-k: queue.popleft()
        while queue and values[queue[-1]] <= value: queue.pop()
        queue.append(i)
        if i >= k-1: result.append(values[queue[0]])
    return result
assert maxima([1,3,-1,-3,5,3,6,7],3) == [3,3,5,5,6,7]
assert maxima([2],1) == [2]''',
      follow=("Why store indexes rather than only values?", "Indexes let you expire exactly the element leaving the window, even with repeated equal values. Value-only queues require additional multiplicity bookkeeping to avoid dropping a still-valid duplicate.")),
    P("algorithms", "a", "en", "dijkstra-guard", "Implement shortest distances for a directed graph with nonnegative weights, rejecting negative edges.",
      "Use a min-heap and ignore stale entries. This version expects every vertex to be a dictionary key; negative edges need a different algorithm.",
      '''import heapq
from itertools import count
def distances(graph, start):
    if any(w < 0 for edges in graph.values() for _, w in edges):
        raise ValueError("negative edge")
    sequence = count()
    best, heap = {start: 0}, [(0, next(sequence), start)]
    while heap:
        cost, _, node = heapq.heappop(heap)
        if cost != best[node]: continue
        for nxt, weight in graph[node]:
            new = cost + weight
            if new < best.get(nxt, float("inf")):
                best[nxt] = new
                heapq.heappush(heap, (new, next(sequence), nxt))
    return best
assert distances({1:[(2,4),(3,1)],3:[(2,1)],2:[]},1) == {1:0,2:2,3:1}
assert distances({0:[("a",1),(2,1)],"a":[],2:[]},0) == {0:0,"a":1,2:1}
try:
    distances({1:[(2,-1)],2:[]},1)
except ValueError:
    pass
else:
    raise AssertionError("negative weight accepted")'''),
    P("data_structures", "i", "en", "union-find", "Implement disjoint-set connectivity with path compression and union by size.",
      "Union roots, not arbitrary nodes. The combination gives near-constant amortised operations for a sequence of valid-index operations.",
      '''class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
    def find(self, x):
        while x != self.parent[x]:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b: return False
        if self.size[a] < self.size[b]: a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        return True
sets = DSU(4)
assert sets.union(0,1)
assert not sets.union(1,0)
assert sets.find(0) == sets.find(1)
assert sets.find(0) != sets.find(2)'''),
    P("algorithms", "i", "en", "longest-unique", "Find the longest substring length without repeated code points in O(n).",
      "Move the left boundary forward past the last occurrence, never backward. This counts code points, not grapheme clusters.",
      '''def longest(text):
    left = result = 0
    last = {}
    for right, ch in enumerate(text):
        left = max(left, last.get(ch, -1) + 1)
        last[ch] = right
        result = max(result, right - left + 1)
    return result
assert longest("abba") == 2
assert longest("") == 0
assert longest("abcabcbb") == 3'''),
    # 55–74: Egyptian Arabic.
    P("python", "b", "eg", "unpack-star", "افصل أول وآخر قيمة عن الوسط في list طولها اتنين على الأقل.",
      "starred unpacking بيجمع الوسط في list، وممكن تطلع فاضية لو فيه عنصرين بس.",
      '''first, *middle, last = [1,2,3,4]
assert (first, middle, last) == (1,[2,3],4)
first, *middle, last = [1,2]
assert middle == []'''),
    P("python", "i", "eg", "format-padding", "اعرض رقم صحيح موجب في أربع خانات بأصفار على الشمال، من غير ما تقص الأرقام الكبيرة.",
      "عرض التنسيق حد أدنى مش حد أقصى؛ الرقم الأكبر مش بيتقص.",
      '''assert f"{7:04d}" == "0007"
assert f"{12345:04d}" == "12345"'''),
    P("python", "a", "eg", "decimal-rounding", "عايز 2.675 تتقرب لخانتين حسب ROUND_HALF_UP، مش أعتمد على float.",
      "ابدأ من نص عشري وحدد سياسة التقريب صراحة؛ دي قاعدة business مش اختيار عشوائي.",
      '''from decimal import Decimal, ROUND_HALF_UP
value = Decimal("2.675").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
assert value == Decimal("2.68")''',
      follow=("أحوّل الـ float اللي وصلني لـ Decimal وخلاص؟", "التحويل مش بيرجع الدقة اللي اتفقدت قبلها. الأفضل تمثيل عشري نصي أو وحدات صحيحة من أول الحد الخارجي، وتوثيق سياسة التعامل مع float لو لازم تقبله.")),
    P("python", "i", "eg", "chain-generators", "عدّي على iterable أول وبعده التاني من غير ما تجمعهم في list كبيرة.",
      "itertools.chain بيستهلك كل مصدر بالتتابع وبشكل كسول.",
      '''from itertools import chain
combined = chain(iter([1,2]), iter([3]))
assert list(combined) == [1,2,3]'''),
    P("python", "b", "eg", "dict-inversion-loss", "إمتى قلب dict بالمفاتيح والقيم يضيّع بيانات؟ وريني المثال وبديل يحفظ الكل.",
      "لو قيم متكررة بقت مفاتيح، آخر قيمة هتكتب فوق اللي قبلها. اجمع المفاتيح الأصلية في قوائم.",
      '''from collections import defaultdict
source = {"a": 1, "b": 1}
reverse = defaultdict(list)
for key, value in source.items(): reverse[value].append(key)
assert dict(reverse) == {1:["a","b"]}'''),
    P("sql", "a", "eg", "like-escape", "بحث LIKE المفروض يدور على underscore حرفي، مش wildcard. اعمل مثال SQLite.",
      "استخدم ESCAPE صريح. في التطبيق مرّر قيمة البحث كـ parameter، وافصل escaping نمط LIKE عن ربط parameters.",
      '''CREATE TABLE labels(name TEXT);
INSERT INTO labels VALUES ('a_b'),('acb');
SELECT name FROM labels WHERE name LIKE 'a!_b' ESCAPE '!';''', syntax="sql", rows=[["a_b"]]),
    P("sql", "i", "eg", "dense-rank-ties", "عايز ترتيب درجات يحافظ على التعادل ومن غير فجوة في الرتبة التالية.",
      "DENSE_RANK يدي نفس الرتبة للتعادل ويزود واحدة بعده. ROW_NUMBER بيفصل المتعادلين وRANK ممكن يسيب فجوات.",
      '''CREATE TABLE points(id INTEGER, score INTEGER);
INSERT INTO points VALUES (1,90),(2,90),(3,80);
SELECT id,DENSE_RANK() OVER(ORDER BY score DESC) FROM points ORDER BY id;''', syntax="sql", rows=[[1,1],[2,1],[3,2]]),
    P("javascript", "b", "eg", "array-at", "هات آخر عنصر في array JavaScript، ولو فاضية يطلع undefined.",
      "at(-1) بيقرا من الآخر ومش بيغيّر المصفوفة؛ محتاج runtime بيدعمه.",
      '''const assert = require('node:assert/strict');
assert.equal([1,2].at(-1), 2);
assert.equal([].at(-1), undefined);''', syntax="javascript"),
    P("javascript", "i", "eg", "every-some", "اختبر شرط: فيه عنصر سالب واحد على الأقل، وكل العناصر أرقام finite.",
      "some لاختبار الوجود وevery لاختبار الكل. الاتنين بيوقفوا بدري لما النتيجة تتحدد.",
      '''const assert = require('node:assert/strict');
const valid = xs => xs.some(x => x < 0) && xs.every(Number.isFinite);
assert.equal(valid([1,-2]), true);
assert.equal(valid([]), false);
assert.equal(valid([-1,NaN]), false);''', syntax="javascript"),
    P("react", "a", "eg", "usememo-correctness", "المكوّن بيشتغل صح بس مع useMemo، ومن غيره بيبوظ. ده تحسين أداء طبيعي؟",
      "لأ. دور على mutation أو اعتماد غلط على هوية object أو effect مش مضبوط. useMemo لتحسين قابل للقياس، مش ضمان لحفظ الحالة أو side effects. اعزل الحساب كدالة pure، واختبر إعادة التنفيذ بنفس المدخلات قبل ما تقرر إن caching هو الحل.",
      follow=("أزود empty dependency array عشان النتيجة تثبت؟", "ده ممكن يجمّد قيم قديمة. حدّد كل المدخلات المستخدمة، وافصل الحالة الفعلية في state أو ref حسب معناها بدل ما تخبّي مشكلة الصحة في dependencies ناقصة.")),
    P("testing_unit", "i", "eg", "mock-overfit", "اختبار بيفحص إن private helper اتنادى تلات مرات وبيكسر مع refactor سليم. أحسّنه إزاي؟",
      "اختبر المخرجات والسلوك الخارجي بدل تفاصيل التنفيذ، إلا لو عدد النداءات نفسه جزء من عقد زي حدّ requests. خلّي test يثبت النتيجة والحالات الطرفية؛ ممكن refactor يغيّر توزيع الدوال من غير ما يغيّر السلوك المطلوب."),
    P("python", "i", "eg", "is-vs-equality", "ليه أقارن النصوص بـ == مش is؟ اديني مثال مبيعتمدش على string interning.",
      "== للمحتوى وis لهوية الكائن. استخدم مثال بقائمة جديدة عشان فرق الهوية يبقى صريح؛ interning مش عقد تعتمد عليه للنصوص.",
      '''a = ["x"]
b = list(a)
assert a == b
assert a is not b
assert None is None'''),
    P("python", "b", "eg", "negative-index-boundary", "آخر عنصر في list ينفع بـ[-1]، بس أحمي حالة الفراغ إزاي من غير exception؟",
      "اختبر وجود عناصر قبل الفهرسة، وحدد default واضح للفراغ.",
      '''def last_or_none(values):
    return values[-1] if values else None
assert last_or_none([0]) == 0
assert last_or_none([]) is None'''),
    P("sql", "i", "eg", "anti-duplicate-pairs", "اعرض كل زوج مختلف من IDs مرة واحدة، من غير الزوج مع نفسه ولا تكرار معكوس.",
      "self join بشرط a.id < b.id بيختار اتجاه واحد، مع افتراض IDs فريدة.",
      '''CREATE TABLE nodes(id INTEGER PRIMARY KEY);
INSERT INTO nodes VALUES (1),(2),(3);
SELECT a.id,b.id FROM nodes a JOIN nodes b ON a.id<b.id ORDER BY a.id,b.id;''', syntax="sql", rows=[[1,2],[1,3],[2,3]]),
    P("git", "i", "eg", "rename-detection", "Git مش عارض rename زي ما متوقع بعد تعديل كبير في الملف. هل المحتوى ضاع؟",
      "مش بالضرورة. Git بيستنتج rename من تشابه المحتوى، مش بيسجّل عملية نقل كهوية دائمة. راجع diff بالأسماء والمحتوى وحدود اكتشاف التشابه. متغيّرش الشغل لمجرد شكل العرض قبل ما تتأكد إن الملف القديم والجديد والتعديلات محسوبين صح."),
    P("python", "a", "eg", "bool-int-validation", "دالة بتقبل integer موجب، بس True عدى من isinstance(x,int). أمنع boolean إزاي؟",
      "bool subclass من int. لو العقد عايز built-in int فقط، استخدم type(x) is int مع شرط المدى؛ ده هيرفض subclasses التانية كمان عن قصد.",
      '''def valid_count(value):
    return type(value) is int and value > 0
assert valid_count(2)
assert not valid_count(True)
assert not valid_count(0)
assert not valid_count(2.0)'''),
    P("performance", "a", "eg", "quadratic-concat", "بكوّن output كبير بـ result = result + chunk في loop. إزاي أراجع التكلفة؟",
      "مع sequence بيُنسخ كل مرة، الحجم المتراكم بيتنسخ مرارًا وممكن توصل لتكلفة تربيعية. للنصوص اجمع أجزاء ثم join، أو اكتب stream لو الحجم كبير. قيس الذاكرة والوقت مع أحجام متزايدة، ومتستنتجش التعقيد من مثال صغير أو optimisation خاص بالـ runtime."),
    P("python", "i", "eg", "json-nonfinite", "عايز JSON قياسي يرفض NaN بدل ما يكتب literal غير قياسي.",
      "استخدم allow_nan=False عند التصدير، وخطّط لرفض أو معالجة القيمة قبل الرد للمستخدم.",
      '''import json
try:
    json.dumps({"value": float("nan")}, allow_nan=False)
except ValueError:
    pass
else:
    raise AssertionError("nonfinite JSON accepted")
assert json.loads(json.dumps({"value": 2})) == {"value": 2}'''),
    P("debugging", "a", "eg", "timezone-boundary", "اختبار النهارده بيفشل بعد نص الليل في بلد تانية. أظبط إيه؟",
      "حدد هل المعنى يوم محلي ولا UTC، ومرّر clock وtimezone بدل قراءة الساعة ضمنيًا. اختبر قبل وبعد حد اليوم في المنطقة المقصودة، ومتثبتش test بتغيير التاريخ المتوقع كل يوم. وقت السيرفر مش بالضرورة منطقة المستخدم."),
    P("python", "b", "eg", "divmod-parts", "قسّم عدد ثواني صحيح غير سالب لدقايق وثواني باقيين.",
      "divmod بيرجع ناتج القسمة الصحيحة والباقي مع بعض. العقد هنا للأعداد غير السالبة.",
      '''minutes, seconds = divmod(125,60)
assert (minutes, seconds) == (2,5)
assert divmod(0,60) == (0,0)'''),
    # 75–85: MSA.
    P("python", "b", "ms", "tuple-single", "كيف أُنشئ tuple من عنصر واحد بدل وضع أقواس حول القيمة فقط؟",
      "الفاصلة هي التي تنشئ tuple أحادي العنصر؛ الأقواس وحدها لا تكفي.",
      '''value = (7,)
assert isinstance(value, tuple) and len(value) == 1
assert (7) == 7'''),
    P("algorithms", "i", "ms", "balanced-brackets", "تحقق من توازن الأقواس الثلاثة ()[]{} مع تجاهل بقية الأحرف.",
      "استخدم مكدسًا؛ كل قوس إغلاق يجب أن يطابق آخر قوس فتح. الزمن O(n) والذاكرة O(n) في أسوأ الحالات.",
      '''def balanced(text):
    stack = []
    closes = {')':'(', ']':'[', '}':'{'}
    for ch in text:
        if ch in '([{': stack.append(ch)
        elif ch in closes:
            if not stack or stack.pop() != closes[ch]: return False
    return not stack
assert balanced("a([]){x}")
assert not balanced("([)]")
assert not balanced("(")
assert balanced("")'''),
    P("sql", "i", "ms", "cte-reuse", "استخدم CTE لتجميع إنفاق العملاء ثم اختيار من تجاوز مجموعهم ١٠٠.",
      "سمِّ التجميع أولًا لتوضيح مستوى الصفوف؛ لا تفترض أن CTE يفرض materialization في كل محرك.",
      '''CREATE TABLE purchases(customer INTEGER, amount INTEGER);
INSERT INTO purchases VALUES (1,60),(1,50),(2,20);
WITH totals AS (SELECT customer,SUM(amount) AS total FROM purchases GROUP BY customer)
SELECT customer,total FROM totals WHERE total>100;''', syntax="sql", rows=[[1,110]]),
    P("cpp", "a", "ms", "vector-invalidation", "لماذا قد يصبح iterator قديمًا بعد push_back على std::vector؟",
      "قد تعيد زيادة السعة تخصيص الذاكرة فتبطل المؤشرات والمراجع وiterators إلى العناصر. reserve يقلل إعادة التخصيص ضمن سعة معروفة لكنه لا يجعل كل عمليات التعديل آمنة. لا تستخدم iterator قديمًا؛ أعد الحصول عليه بعد العملية وراجع قواعد الإبطال الخاصة بكل عملية."),
    P("c", "a", "ms", "sizeof-parameter", "لماذا لا يعطيني sizeof(array_parameter) طول المصفوفة داخل دالة C؟",
      "معامل المصفوفة في توقيع الدالة يُعدَّل إلى مؤشر؛ sizeof يقيس المؤشر في هذا الموضع. مرّر طولًا صريحًا مع المؤشر، وتحقق من الحدود قبل الوصول. حساب sizeof(arr)/sizeof(arr[0]) يصلح عند وجود المصفوفة الفعلية في النطاق، لا مؤشر إلى أول عنصر."),
    P("testing_unit", "a", "ms", "metamorphic-parser", "اقترح اختبارًا تحويليًا لمُسلسل ومحلل بيانات، دون افتراض أن النص الناتج يساوي النص الأصلي حرفيًا.",
      "اختبر parse(serialize(value)) == value للقيم المدعومة، مع تعريف المساواة بدقة. قد يتغير ترتيب مفاتيح أو فراغات النص، لذا لا يلزم تطابق النصوص. اختبر كذلك رفض الأنواع غير المدعومة وحدود الأعداد؛ خاصية الدوران وحدها لا تكشف خطأين متوافقين في الطرفين.",
      follow=("هل أكتفي بإعادة تمرير مخرجاتي إلى محللي؟", "لا. أضف أمثلة مرجعية مستقلة ومتجهات توافق من المواصفة. قد يتفق المحلل والمُسلسل على صيغة خاطئة لا يقبلها أي نظام آخر.")),
    P("python", "i", "ms", "namedtuple-unpack", "أعد زوجًا مسمى يمكن قراءة حقوله وفكّه إلى متغيرين.",
      "NamedTuple يمنح أسماء للحقول مع سلوك tuple؛ تلميحات الأنواع لا تتحقق من المدخلات في وقت التشغيل تلقائيًا.",
      '''from typing import NamedTuple
class Point(NamedTuple):
    x: int
    y: int
point = Point(2,3)
a,b = point
assert point.x == a == 2
assert b == 3'''),
    P("sql", "b", "ms", "between-inclusive", "أثبت أن BETWEEN يشمل الطرفين في SQL.",
      "BETWEEN يقابل >= و<= للحدين العاديين؛ انتبه لذلك عند تصميم نوافذ زمنية متجاورة.",
      '''CREATE TABLE values_table(n INTEGER);
INSERT INTO values_table VALUES (1),(2),(3),(4);
SELECT n FROM values_table WHERE n BETWEEN 2 AND 3 ORDER BY n;''', syntax="sql", rows=[[2],[3]]),
    P("java", "i", "ms", "java-equals", "لماذا لا أقارن محتوى String في Java باستخدام ==؟",
      "== يقارن هوية المراجع، بينما equals يقارن محتوى النص. قد تخفي string interning المشكلة في أمثلة صغيرة. عند احتمال null، استخدم Objects.equals(a,b) أو اجعل null غير مسموح به في العقد؛ لا تستبدل المقارنة بتخمين عن طريقة تخصيص النص."),
    P("python", "i", "ms", "statistics-median", "احسب وسيط عدد زوجي من القيم وبيّن أنه ليس بالضرورة عنصرًا من المدخل.",
      "الوسيط في هذه الحالة متوسط القيمتين الوسطيتين بعد الترتيب. حدّد سياسة الفراغ بدل تمريره دون معالجة.",
      '''from statistics import median
assert median([1,9,2,4]) == 3
assert median([7]) == 7'''),
    P("documentation", "i", "ms", "error-taxonomy", "كيف أوثق أخطاء مكتبة بحيث لا يعتمد المستخدم على نص exception المتغير؟",
      "حدّد أنواع الاستثناءات أو رموز الأخطاء المستقرة، وظروف حدوثها، وما إذا كانت العملية قد أحدثت أثرًا قبل الفشل. اجعل الرسالة البشرية للتشخيص، لا بروتوكولًا للتحكم. وضّح ما يمكن إعادة محاولته وما يحتاج تعديل المدخل أو حالة النظام."),
    # 86–90: mixed register.
    P("react", "a", "mx", "external-store-tearing", "عندي external store بيتغير بره React وبقرأه مباشرة في render. ليه ده ممكن يطلع UI غير متسق؟",
      "القراءة المباشرة مش بتضمن subscription أو snapshot متسق مع concurrent rendering. راجع useSyncExternalStore بواجهتي subscribe وgetSnapshot، وخلي snapshot ثابت الهوية طالما الحالة متغيرتش. اختبر الاشتراك والإلغاء والتحديث أثناء render، ومع SSR حدّد getServerSnapshot المناسب."),
    P("postgres", "a", "mx", "deadlock-retry", "معاملتين PostgreSQL بيحدّثوا نفس الصفوف بترتيب عكسي وبيحصل deadlock. أعمل إيه؟",
      "وحّد ترتيب الحصول على locks وقلّل مدة transaction، وافحص تقرير الـ deadlock لتأكيد الموارد. جهّز retry محدود للمعاملة كاملة بعد rollback، مع backoff مناسب. متعيدش آخر statement بس في transaction فاشلة، ومتكررّش side effect خارجي من غير حماية تكرار."),
    P("javascript", "b", "mx", "array-copy-splice", "عايز نسخة من جزء array من غير ما أمسح من الأصل. أستخدم slice ولا splice؟",
      "slice بيطلع نسخة سطحية ومبيشيلش من الأصل. splice بيعدل المصفوفة نفسها.",
      '''const assert = require('node:assert/strict');
const source = [1,2,3];
assert.deepEqual(source.slice(1,3), [2,3]);
assert.deepEqual(source, [1,2,3]);''', syntax="javascript"),
    P("debugging", "i", "mx", "flaky-random-seed", "الـ randomized test فشل ومش عارف أعيده. إيه اللي أسجله من غير ما أخبي المشكلة؟",
      "سجّل seed والمدخل المصغّر اللي سبب الفشل وإصدار الـ generator لو مؤثر. شغّل إعادة إنتاج ثابتة كـ regression، وفضل شغّل اختبارات عشوائية إضافية. تثبيت seed واحد للأبد لوحده ممكن يخلي مسارات تانية متتغطاش."),
    P("performance", "a", "mx", "benchmark-warmup", "benchmark بيقول إن أول request أبطأ بعشر مرات. أكتب المتوسط وخلاص؟",
      "افصل cold start عن steady state، وحدد عدد العينات والـ warm-up والبيئة. اعرض توزيع latency مش متوسط بس، وراقب caching وJIT وفتح الاتصالات. لو المستخدم بيتأثر بأول request، متشيلوش من التقرير كأنه ضوضاء؛ قِس الحالتين بوضوح."),
]
