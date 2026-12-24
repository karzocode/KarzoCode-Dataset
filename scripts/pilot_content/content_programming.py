"""Pilot seeds - Programming & Development (28 records: 17 EN, 11 AR).

Authoring conventions
  * answers lead with the fix/answer, then the reason
  * code is complete enough to run; no pseudo-placeholders
  * Egyptian Arabic stays natural and keeps English technical terms
  * every record carries a review note describing what it teaches
"""

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="javascript", diff="intermediate", style="technical", lang="en",
        group="js-debounce", tags=["javascript", "events", "performance"],
        turns=[
            ("user", "How do I stop this search input from firing a request on every keystroke?"),
            ("assistant", r"""Wrap the handler in a debounce: it delays the call until the user has stopped typing for N milliseconds.

```javascript
function debounce(fn, delay = 300) {
  let timer;
  return function debounced(...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}

const search = debounce(async (query) => {
  if (!query.trim()) return;
  const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
  render(await res.json());
}, 300);

input.addEventListener("input", (e) => search(e.target.value));
```

Two things this fixes and one it does not:

- Only the last keystroke of a burst triggers a request.
- `clearTimeout` on the previous call is the whole trick; without it you just add delay.
- It does not cancel in-flight requests. If responses can arrive out of order, compare a request counter or use `AbortController` so a slow old response cannot overwrite a new one."""),
            ("user", r"""Show me the AbortController version. I do want stale responses cancelled, not just ignored."""),
            ("assistant", r"""Abort the previous request every time a new one starts:

```javascript
function createSearch(input, render) {
  let controller = null;

  const run = debounce(async (query) => {
    if (!query.trim()) return;

    controller?.abort();                 // cancel the request already in flight
    controller = new AbortController();

    try {
      const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`, {
        signal: controller.signal,
      });
      render(await res.json());
    } catch (err) {
      if (err.name === "AbortError") return;   // expected, not a failure
      showError(err);
    }
  }, 300);

  input.addEventListener("input", (e) => run(e.target.value));
}
```

Three details that matter:

- The `catch` must special-case `AbortError`, otherwise every keystroke logs a scary exception for a request you cancelled on purpose.
- Order is: abort the old request, then create the new controller, then fetch. Reversing it aborts the call you just made.
- Create the controller per call (as above), not at module level, or two search boxes will cancel each other.

Keep the debounce as well. Debounce limits how many requests you *start*; abort cancels the ones already running. Alone, debounce still wastes server work during a burst, and alone, abort fires one request per keystroke."""),
        ],
        note="Teaches debounce implementation plus the race condition it does not solve; tests whether the answer stops at the meme solution.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="javascript", diff="intermediate", style="instructional", lang="en",
        group="js-event-loop", tags=["javascript", "async", "fundamentals"],
        turns=[
            ("user", "Why does this print 1 3 2 and not 1 2 3?\n\nconsole.log(1);\nsetTimeout(() => console.log(2), 0);\nconsole.log(3);"),
            ("assistant", r"""Because `setTimeout` never runs "immediately" — it queues a macrotask, and the current synchronous script must finish first.

Order of events:

1. `console.log(1)` runs on the call stack.
2. `setTimeout(..., 0)` hands the callback to the timer phase. Zero means "as soon as possible after the current work", not "now".
3. `console.log(3)` runs, still on the stack.
4. The stack empties, then the event loop picks up queued work. Microtasks first (promise callbacks), then macrotasks (timers).

So: `1 3 2`. And if a promise is involved it lands between them:

```javascript
console.log("a");
setTimeout(() => console.log("b"), 0);
Promise.resolve().then(() => console.log("c"));
console.log("d");
// a d c b
```

Practical rule: never treat `setTimeout(fn, 0)` as synchronous ordering. If you need ordering guarantees, use `await` and promise chaining, not timer tricks.""")
        ],
        note="Corrects a very common misconception (0ms means now) and gives the microtask/macrotask rule with a verified output order.",
    ),
    # ------------------------------------------------------------------ EN 3
    dict(
        sub="debugging", diff="intermediate", style="technical", lang="en",
        group="js-async-loop", tags=["javascript", "async", "debugging"],
        turns=[
            ("user", "This logs 'done' before the uploads finish. What's wrong?\n\nasync function uploadAll(files) {\n  files.forEach(async (f) => {\n    await upload(f);\n  });\n  console.log('done');\n}"),
            ("assistant", r"""`forEach` ignores the promise its callback returns, so nothing awaits the uploads. The loop finishes instantly and `console.log('done')` fires.

Fix with `Promise.all` if the uploads are independent:

```javascript
async function uploadAll(files) {
  await Promise.all(files.map((f) => upload(f)));
  console.log("done");
}
```

Use a sequential loop only when order or rate limits matter:

```javascript
async function uploadAll(files) {
  for (const f of files) {
    await upload(f);
  }
  console.log("done");
}
```

The rule behind both: `await` only waits where it appears. `forEach`/`map` with an async callback creates promises nobody holds, so errors inside them also escape your `try/catch`. `Promise.all` fixes that too — but note it rejects on the first failure, so if you want partial success, use `Promise.allSettled` and report which files failed.""")
        ],
        note="Diagnoses the async-in-forEach trap, gives both parallel and sequential fixes, and mentions error-propagation and allSettled nuance.",
    ),
    # ------------------------------------------------------------------ EN 4
    dict(
        sub="refactoring", diff="intermediate", style="technical", lang="en",
        group="js-callback-refactor", tags=["javascript", "refactoring", "async"],
        turns=[
            ("user", "Can you clean this up? It's callback soup.\n\nfunction getUser(id, cb) {\n  db.query('SELECT * FROM users WHERE id = ?', [id], function (err, rows) {\n    if (err) return cb(err);\n    if (!rows.length) return cb(new Error('not found'));\n    cb(null, rows[0]);\n  });\n}"),
            ("assistant", r"""Yes. Wrap the callback API once with `util.promisify`-style logic, then the rest of the codebase becomes flat `async/await`:

```javascript
function getUser(id) {
  return new Promise((resolve, reject) => {
    db.query("SELECT * FROM users WHERE id = ?", [id], (err, rows) => {
      if (err) return reject(err);
      if (!rows.length) return reject(new Error(`user ${id} not found`));
      resolve(rows[0]);
    });
  });
}
```

Callers become readable and errors propagate normally:

```javascript
try {
  const user = await getUser(42);
  console.log(user.email);
} catch (err) {
  console.error(err.message);
}
```

If your `db` library exposes `db.promise()` (mysql2 does), skip the wrapper entirely and use `const [rows] = await db.promise().query(...)`. The important part is that the promise is created exactly once, at the boundary — do not mix callback and promise styles in the same function, because then errors get reported twice or swallowed.""")
        ],
        note="Teaches promisifying at the boundary instead of nesting, and warns against mixing callback and promise styles in one function.",
    ),
    # ------------------------------------------------------------------ EN 5
    dict(
        sub="react", diff="intermediate", style="technical", lang="en",
        group="react-effect-cleanup", tags=["react", "hooks", "performance"],
        turns=[
            ("user", "My component gets slower the more I navigate around the app. Someone said it's a memory leak in useEffect. How do I check?"),
            ("assistant", r"""The usual cause is an effect that subscribes to something and never unsubscribes, so listeners and timers pile up on every mount. Check in DevTools: mount and unmount the component a few times, then look for duplicate listeners or a growing timer count.

The fix is the cleanup function:

```jsx
useEffect(() => {
  const onResize = () => setWidth(window.innerWidth);
  window.addEventListener("resize", onResize);

  const id = setInterval(pollStatus, 5000);

  return () => {
    window.removeEventListener("resize", onResize);
    clearInterval(id);
  };
}, []);
```

Three rules that prevent most of these leaks:

1. Every subscription (`addEventListener`, `setInterval`, WebSocket, observer) needs a matching teardown in the returned function.
2. A fetch that sets state after unmount is not a leak but is still a bug — guard it with an `AbortController` or an `ignore` flag.
3. An empty dependency array means "mount once". If the effect reads props or state, list them, or you are closing over stale values.

If you omit the cleanup, each navigation adds one more listener: the old component is gone but its callback still holds its state, which is exactly the leak."""),
            ("user", r"""I added the cleanup and it still grows. What else can hold onto the component?"""),
            ("assistant", r"""Then the retention is elsewhere. In order of how often I see them:

1. **A fetch that resolves after unmount.** Not a leak in the classic sense, but the closure stays alive until the promise settles:
   ```jsx
   useEffect(() => {
     const ctrl = new AbortController();
     fetch(url, { signal: ctrl.signal })
       .then((r) => r.json())
       .then(setData)
       .catch(() => {});
     return () => ctrl.abort();
   }, [url]);
   ```
2. **A WebSocket or SSE connection** closed only on a "disconnect" event that never arrives. Its reconnect timer must also stop in cleanup.
3. **An external emitter** — a store, a global bus, `window.postMessage` — needs the same paired `removeEventListener`.
4. **A dependency array that changes identity every render** (`[{}]`, `[() => {}]`, `[items.map(...)]`). The effect re-subscribes on every render: listener count stays flat while allocations climb.
5. **A `useRef` holding DOM nodes or big arrays** after unmount, when something else still references the ref.

To prove which one instead of guessing: DevTools → Memory → heap snapshot, navigate away and back, snapshot again, then filter for "Detached HTMLElement" and objects retained by your component name. Real leaks show detached nodes *growing*; an effect that re-runs shows churn without growth.

Paste the effect and I'll tell you which of the five it is."""),
        ],
        note="Gives a diagnosis procedure, correct cleanup code, and the stale-closure dependency rule; distinguishes leak from setState-after-unmount.",
    ),
    # ------------------------------------------------------------------ EN 6
    dict(
        sub="python", diff="beginner", style="technical", lang="en",
        group="py-dedupe-order", tags=["python", "collections", "basics"],
        turns=[
            ("user", "I need to remove duplicates from a list but keep the original order. Converting to a set scrambles it."),
            ("assistant", r"""A set has no order, so use one only for the membership check and keep the list:

```python
def dedupe(items):
    seen = set()
    out = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        out.append(item)
    return out

dedupe([3, 1, 3, 2, 1])  # [3, 1, 2]
```

For hashable items (str, int, tuple) this one-liner does the same thing, because `dict` keeps insertion order since Python 3.7:

```python
list(dict.fromkeys([3, 1, 3, 2, 1]))  # [3, 1, 2]
```

Both are O(n). The version with `seen` is the one to fall back on when your items are unhashable (dicts, lists): convert them to a hashable key first, for example `key = (row["id"], row["email"])` and dedupe on that, keeping the first full record.""")
        ],
        note="Order-preserving dedupe, with the dict.fromkeys shortcut and the unhashable-items case, which is where beginners get stuck.",
    ),
    # ------------------------------------------------------------------ EN 7
    dict(
        sub="sql", diff="intermediate", style="technical", lang="en",
        group="sql-n-plus-one", tags=["sql", "performance", "postgres"],
        turns=[
            ("user", "My page loads 20 posts and each author name, but it takes 4 seconds. Someone mentioned N+1. What does that mean here?"),
            ("assistant", r"""N+1 means one query for the list, then one query per row — 1 + 20 = 21 round trips for a page that needs one.

```sql
-- the 1
SELECT id, title, author_id FROM posts ORDER BY created_at DESC LIMIT 20;

-- then 20 times, once per post:
SELECT name FROM users WHERE id = ?;
```

Two reliable fixes:

```sql
-- join, when you need the author anyway
SELECT p.id, p.title, u.name AS author
FROM posts p
JOIN users u ON u.id = p.author_id
ORDER BY p.created_at DESC
LIMIT 20;
```

```python
# or two queries and stitch in memory: one for posts, one IN (...) for the authors
posts = db.execute("SELECT id, title, author_id FROM posts ORDER BY created_at DESC LIMIT 20").fetchall()
author_ids = {p["author_id"] for p in posts}
authors = db.execute(
    "SELECT id, name FROM users WHERE id = ANY(%s)", (list(author_ids),)
).fetchall()
```

Check whether this is really the cause before optimising: turn on query logging and count the statements for one page load. If you do join, make sure `users.id` is indexed (primary keys are) and that `posts` has an index for the ordering:

```sql
CREATE INDEX idx_posts_created_at ON posts (created_at DESC);
```""")
        ],
        note="Explains N+1 with the query count, gives join and batched-IN fixes, and insists on measuring with query logs first.",
    ),
    # ------------------------------------------------------------------ EN 8
    dict(
        sub="typescript", diff="advanced", style="technical", lang="en",
        group="ts-result-union", tags=["typescript", "types", "api"],
        turns=[
            ("user", "How do I type an API call in TypeScript so I'm forced to handle the error case instead of forgetting try/catch?"),
            ("assistant", r"""Return a discriminated union instead of throwing, and TypeScript will refuse to compile code that ignores the failure branch:

```typescript
type Result<T> =
  | { ok: true; data: T }
  | { ok: false; error: string; status?: number };

async function getJson<T>(url: string): Promise<Result<T>> {
  try {
    const res = await fetch(url);
    if (!res.ok) {
      return { ok: false, error: `HTTP ${res.status}`, status: res.status };
    }
    return { ok: true, data: (await res.json()) as T };
  } catch (err) {
    return { ok: false, error: err instanceof Error ? err.message : "network error" };
  }
}

const result = await getJson<{ name: string }>("/api/user/42");

if (!result.ok) {
  // result.data does not exist here; result.error does
  console.error(result.error);
} else {
  console.log(result.data.name); // narrows to the success branch
}
```

The `ok` field is the discriminant: `if (!result.ok)` narrows the type, so `result.data` is unreachable and `result.error` is required. `status` is optional, which is why it sits on the failure branch only.

One caveat: the `as T` cast trusts the server. If the response shape matters, validate it (zod: `schema.parse(json)`) and return `{ ok: false, error: "invalid response" }` when it does not match — otherwise you get runtime `undefined` in a happily typed variable.""")
        ],
        note="Discriminated union pattern with narrowing, plus the honest caveat that a cast does not validate runtime data.",
    ),
    # ------------------------------------------------------------------ EN 9
    dict(
        sub="git", diff="intermediate", style="technical", lang="en",
        group="git-reflog-recover", tags=["git", "version_control", "recovery"],
        turns=[
            ("user", "I did git reset --hard and lost a commit I hadn't pushed. Am I doomed?"),
            ("assistant", r"""No. The commit object still exists, `reset --hard` just moved the branch pointer away from it. `git reflog` records where HEAD has been:

```bash
git reflog
# 9f2c1ab HEAD@{0}: reset: moving to HEAD~1
# 41d7e90 HEAD@{1}: commit: add payment retry logic

git branch rescue 41d7e90     # or: git reset --hard 41d7e90
git log --oneline rescue
```

Two cautions:

- Recovered commits are only reachable by hash until you attach a branch or tag. Do that first, before running anything else that rewrites history.
- `git reflog` is local and expires (90 days by default for reachable entries). If the machine is gone, the commit is gone.

If the commit was never made (you only edited files), the reflog will not help — then it is `git fsck --lost-found` or an editor's local history, which is much less reliable.""")
        ],
        note="Correct recovery procedure with the reflog, plus the realistic limits (uncommitted work cannot be recovered this way).",
    ),
    # ------------------------------------------------------------------ EN 10
    dict(
        sub="npm_pnpm", diff="beginner", style="instructional", lang="en",
        group="npm-vs-pnpm", tags=["npm", "pnpm", "tooling"],
        turns=[
            ("user", "What is the actual difference between npm and pnpm? Is it worth switching?"),
            ("assistant", r"""Both install packages from the npm registry. The difference is how they store them on disk.

- **npm** copies each package into `node_modules`, so five projects with React means five copies. `package-lock.json` pins the exact tree.
- **pnpm** keeps one content-addressed store (`~/.pnpm-store`) and links packages into `node_modules` from it. Ten projects share one copy of React on disk, and installs are usually faster.

The practical differences you will feel:

| | npm | pnpm |
|---|---|---|
| disk usage | higher | much lower |
| install speed | fine | usually faster on warm cache |
| phantom dependencies | often work | fail loudly, because only declared deps are linked |
| lockfile | `package-lock.json` | `pnpm-lock.yaml` |
| monorepo workspaces | works | tighter and stricter |

The strictness is the real reason to switch: pnpm stops your code from importing a package you never declared, which npm often allows by accident. That bug usually shows up in production.

Do not mix package managers in one repo — delete `node_modules` and the other lockfile when you switch, otherwise both trees exist and debugging becomes guesswork.""")
        ],
        note="Accurate npm-vs-pnpm comparison focused on the behaviour that bites (phantom dependencies), with the don't-mix-managers warning.",
    ),
    # ------------------------------------------------------------------ EN 11
    dict(
        sub="linux_cli", diff="intermediate", style="technical", lang="en",
        group="linux-find-xargs", tags=["linux", "shell", "cli"],
        turns=[
            ("user", "How do I find every .log file under /var/app older than 7 days and delete them, safely?"),
            ("assistant", r"""Print the list first, then delete the exact same list:

```bash
find /var/app -type f -name '*.log' -mtime +7 -print
```

When the output looks right, act on it with `-delete` (no piping, no quoting traps):

```bash
find /var/app -type f -name '*.log' -mtime +7 -delete
```

For anything `find` cannot do itself, use `-exec ... +` rather than `xargs`:

```bash
find /var/app -type f -name '*.log' -mtime +7 -exec gzip {} +
```

Why `-print` first: a wrong path in a `find ... -delete` is unrecoverable. Also note `-mtime +7` means *more than* 7 full days, not "since last Tuesday" — check with `-mtime +7 -printf '%TY-%Tm-%Td %p\n'` if the boundary matters.

Avoid `find ... | xargs rm` unless you use `-print0` and `xargs -0`: filenames with spaces will otherwise split into several arguments and you will delete the wrong files.""")
        ],
        note="Teaches dry-run-first discipline, -delete vs -exec +, and the -print0/xargs -0 quote trap; safety-oriented.",
    ),
    # ------------------------------------------------------------------ EN 12
    dict(
        sub="testing_unit", diff="intermediate", style="technical", lang="en",
        group="pytest-parametrize", tags=["python", "testing", "pytest"],
        turns=[
            ("user", "Show me a decent pytest setup for a slugify function, including edge cases."),
            ("assistant", r"""Parametrize the behaviour table, keep one test for each rule, and use `tmp_path` for anything touching files:

```python
# slugify.py
import re


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")
```

```python
# test_slugify.py
import pytest
from slugify import slugify


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Hello World", "hello-world"),
        ("  Spaces  around  ", "spaces-around"),
        ("Already-Slugged", "already-slugged"),
        ("Multiple___underscores", "multiple-underscores"),
        ("100% pure", "100-pure"),
        ("", ""),
        ("!!!", ""),
    ],
)
def test_slugify(raw, expected):
    assert slugify(raw) == expected


@pytest.mark.parametrize("raw", ["مرحبا بالعالم", "naïve café"])
def test_non_ascii_is_not_silently_mangled(raw):
    result = slugify(raw)
    # current implementation strips non-ASCII letters; this documents that limit
    assert result == "" or result.isascii()
```

Run it with `pytest -q`, and `pytest --maxfail=1 -x` while iterating.

Two points worth noticing: the `""` and `"!!!"` cases pin down what an empty result means instead of leaving it undefined, and the non-ASCII test documents a real limitation (Arabic input becomes an empty slug) rather than pretending it works. If you need Arabic support, that test is where the requirement becomes visible.""")
        ],
        note="Tests include empty and non-ASCII inputs and deliberately document a limitation instead of hiding it; teaches parametrize style.",
    ),
    # ------------------------------------------------------------------ EN 13
    dict(
        sub="fastapi", diff="advanced", style="technical", lang="en",
        group="fastapi-jwt-guard", tags=["python", "fastapi", "auth"],
        turns=[
            ("user", "How do I protect a FastAPI route with a JWT and get the current user into the handler?"),
            ("assistant", r"""Use an `HTTPBearer` dependency that decodes the token once, then depend on it:

```python
import jwt  # PyJWT
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

app = FastAPI()
bearer = HTTPBearer(auto_error=False)
SECRET = "load-from-env"  # never hard-code this in real code
ALGORITHM = "HS256"


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing token")
    try:
        payload = jwt.decode(creds.credentials, SECRET, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid token")
    return {"id": payload["sub"], "role": payload.get("role", "user")}


@app.get("/me")
def me(user: dict = Depends(get_current_user)) -> dict:
    return user
```

Key decisions, briefly:

- `algorithms=[ALGORITHM]` is required. If you let the token pick the algorithm, `alg: none` becomes an attack.
- `auto_error=False` plus explicit 401s gives you a consistent error body; the built-in default returns 403, which is the wrong status for a missing credential.
- Decode in the dependency, not in each handler, so a route cannot forget it.
- Role checks go in a second dependency (`require_role("admin")`), not in the token itself — a token proves identity, authorisation is checked per request against your data."""),
            ("user", r"""How do I add an admin-only route using the same dependency pattern?"""),
            ("assistant", r"""Add a dependency factory that builds on `get_current_user`:

```python
from fastapi import Depends, HTTPException, status


def require_role(required: str):
    def checker(user: dict = Depends(get_current_user)) -> dict:
        roles = user.get("roles", [user.get("role", "user")])
        if required not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "insufficient permissions")
        return user
    return checker


@app.delete("/users/{user_id}", dependencies=[Depends(require_role("admin"))])
def delete_user(user_id: int) -> dict:
    ...
```

Why this shape:

- **403, not 401.** The token is valid and the identity is known; the user simply is not allowed. Clients retry on 401 and should not retry on 403.
- The factory keeps routes declarative and makes privileged endpoints greppable: `grep -r 'require_role('` lists every one of them.
- Roles inside the token are a cached decision. If permissions are revoked, the old token carries the old role until it expires — keep token lifetimes short, or resolve the role server-side for destructive actions.

Avoid `if user["role"] == "admin"` scattered inside handlers. It works, and then somebody adds the next endpoint without it."""),
        ],
        note="Includes the alg confusion guard, correct 401 vs 403 distinction, and separates authentication from authorisation.",
    ),
    # ------------------------------------------------------------------ EN 14
    dict(
        sub="c", diff="advanced", style="technical", lang="en",
        group="c-strcpy-overflow", tags=["clang", "memory", "security"],
        turns=[
            ("user", "Why is this dangerous and how do I fix it properly?\n\nvoid greet(const char *name) {\n    char buf[16];\n    strcpy(buf, name);\n    printf(\"hi %s\\n\", buf);\n}"),
            ("assistant", r"""`strcpy` copies until the source's null terminator with no idea how big `buf` is. A name longer than 15 characters writes past the array — stack corruption, and with attacker-controlled input, a classic overwrite primitive.

Minimal fix:

```c
void greet(const char *name) {
    char buf[16];
    snprintf(buf, sizeof buf, "%s", name);
    printf("hi %s\n", buf);
}
```

`snprintf` always null-terminates and truncates instead of overflowing. If silent truncation is not acceptable, detect it:

```c
int n = snprintf(buf, sizeof buf, "%s", name);
if (n < 0 || (size_t)n >= sizeof buf) {
    fprintf(stderr, "name too long\n");
    return;
}
```

`strncpy` is not the fix people think it is: it truncates without a null terminator when the source is exactly `sizeof(buf)` bytes. If you must use it, set the last byte yourself:

```c
strncpy(buf, name, sizeof buf - 1);
buf[sizeof buf - 1] = '\0';
```

Choose based on intent: truncate quietly (`snprintf`), reject too-long input (length check first), or avoid the fixed buffer entirely with `asprintf`/`strdup` and free it. The only wrong answer is an unchecked copy.""")
        ],
        note="Correct overflow diagnosis, explains why strncpy is not a safe drop-in, and gives three fixes by intent.",
    ),
    # ------------------------------------------------------------------ EN 15
    dict(
        sub="java", diff="advanced", style="technical", lang="en",
        group="java-equals-hashcode", tags=["java", "oop", "collections"],
        turns=[
            ("user", "My HashSet contains a user but contains(new User(1, \"sara\")) returns false. Why?"),
            ("assistant", r"""Because you did not override `equals` and `hashCode`, so `Set` compares object identity, not field values. Two separate instances with the same id are different keys.

```java
import java.util.Objects;

public final class User {
    private final long id;
    private final String name;

    public User(long id, String name) {
        this.id = id;
        this.name = name;
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof User other)) return false;
        return id == other.id;              // identity is the id, not the name
    }

    @Override
    public int hashCode() {
        return Objects.hash(id);            // must use the same fields as equals
    }
}
```

Points that matter:

- The contract: `a.equals(b)` implies `a.hashCode() == b.hashCode()`. Break it and `HashSet`/`HashMap` lookups fail even though the objects are "equal".
- Use the same fields in both methods. Using `name` in `equals` and `id` in `hashCode` is a bug that only appears with collisions.
- Keep the fields `final` (or never mutate them while the object is in a set). Mutating a field used by `hashCode` makes the entry unreachable — it stays in the bucket it was inserted into.
- If identity really should be the memory address, then `contains` returning false is correct and you should key your set by id (`Map<Long, User>`) instead.""")
        ],
        note="Explains the equals/hashCode contract, the mutable-key trap, and when identity semantics are actually correct.",
    ),
    # ------------------------------------------------------------------ EN 16
    dict(
        sub="html_css", diff="intermediate", style="technical", lang="en",
        group="css-form-responsive", tags=["css", "html", "accessibility", "responsive"],
        turns=[
            ("user", "Give me a responsive signup form that also doesn't fail an accessibility check."),
            ("assistant", r"""Layout with grid, and put accessibility in the markup rather than patching it later:

```html
<form class="signup" novalidate>
  <div class="field">
    <label for="email">Email</label>
    <input id="email" name="email" type="email" autocomplete="email"
           required aria-describedby="email-help" />
    <p id="email-help" class="help">We only use it for receipts.</p>
  </div>

  <div class="field">
    <label for="password">Password</label>
    <input id="password" name="password" type="password"
           autocomplete="new-password" minlength="12" required />
  </div>

  <button type="submit">Create account</button>
  <p role="status" aria-live="polite" class="feedback"></p>
</form>
```

```css
.signup {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  max-width: 640px;
}

.field { display: grid; gap: 0.35rem; }
label { font-weight: 600; }
.help { font-size: 0.875rem; color: #444; margin: 0; }
input:focus-visible, button:focus-visible { outline: 3px solid #1a73e8; outline-offset: 2px; }
button { padding: 0.7rem 1rem; min-height: 44px; }
```

Why each piece is there:

- `label for` + matching `id`: screen readers and clicking the label both work. A placeholder is not a label.
- `aria-describedby` links the hint text, so it is read out with the field instead of being decorative.
- `role="status" aria-live="polite"` announces validation messages without stealing focus.
- `min-height: 44px` meets the touch-target guideline; `:focus-visible` keeps keyboard users oriented.
- `autocomplete` values are what password managers need; `new-password` prevents autofilling the old one.

Do not use `outline: none` without a replacement — that single line is the most common keyboard-accessibility failure.""")
        ],
        note="Accessible form with real reasoning per attribute (label, describedby, live region, focus ring, touch target, autocomplete).",
    ),
    # ------------------------------------------------------------------ EN 17
    dict(
        sub="rest_api", diff="intermediate", style="technical", lang="en",
        group="rest-status-codes", tags=["api", "rest", "design"],
        turns=[
            ("user", "Which HTTP status codes should my CRUD API actually return? I keep guessing between 400, 404, 422 and 409."),
            ("assistant", r"""Rule of thumb: the code answers *whose fault is it and what kind*.

| Situation | Code |
|---|---|
| malformed JSON, missing required field | `400 Bad Request` |
| well-formed but semantically invalid (`end_date` before `start_date`) | `422 Unprocessable Content` |
| not authenticated / bad token | `401 Unauthorized` |
| authenticated but not allowed | `403 Forbidden` |
| resource does not exist | `404 Not Found` |
| duplicate key / conflicting state (email taken) | `409 Conflict` |
| created | `201 Created` + `Location` header |
| deleted, no body | `204 No Content` |
| rate limited | `429` + `Retry-After` |
| server crashed | `500` |

Two habits that remove most of the guessing:

1. **Consistent error body**, so clients parse one shape:

```json
{
  "error": {
    "code": "validation_failed",
    "message": "end_date must be after start_date",
    "fields": { "end_date": "must be after start_date" }
  }
}
```

2. **Never return 200 with `{"success": false}`.** It breaks caching, monitoring and every HTTP client's retry logic.

One more: `PUT` replaces the whole resource and must be idempotent; `PATCH` changes part of it. If you find yourself using `PUT` for a partial update, that is what `PATCH` is for.""")
        ],
        note="Decision table plus the two conventions that prevent most status-code arguments; flags the 200-with-success-false anti-pattern.",
    ),

    # ------------------------------------------------------------------ AR 18
    dict(
        sub="javascript", diff="beginner", style="technical", lang="ar", dialect="egyptian",
        group="js-var-let-closure", tags=["javascript", "basics", "closures"],
        turns=[
            ("user", "ليه لما بستخدم var جوه for loop الكل بيطبع نفس الرقم؟"),
            ("assistant", r"""لأن `var` مالهاش block scope، بتتعمل مرة واحدة للـ loop كلها، فالـ closure بيشوف آخر قيمة وصلت لها المتغير بعد ما الـ loop خلصت.

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0); // 3 3 3
}

for (let i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0); // 0 1 2
}
```

الفرق إن `let` بتعمل binding جديد لكل iteration، فكل callback بيقفل على نسخته. لو مضطر تستخدم `var` (كود قديم مثلاً)، الحل إنك تعمل scope جديد بإنك تلفّ الكود في function:

```javascript
for (var i = 0; i < 3; i++) {
  (function (j) {
    setTimeout(() => console.log(j), 0);
  })(i);
}
```

القاعدة العملية: `const` افتراضياً، و`let` لو القيمة هتتغير، و`var` مش محتاجها في كود جديد خالص.""")
        ],
        note="Egyptian explanation of function vs block scope with the classic loop closure bug and both fixes.",
    ),
    # ------------------------------------------------------------------ AR 19
    dict(
        sub="python", diff="beginner", style="technical", lang="ar", dialect="msa",
        group="py-comprehension", tags=["python", "basics", "readability"],
        turns=[
            ("user", "ما الفرق بين list comprehension وحلقة for العادية؟ ومتى أستخدم أيهما؟"),
            ("assistant", r"""كلاهما ينتج نفس القائمة، لكن list comprehension أوضح عندما تكون العملية تحويلاً بسيطاً لعناصر مجموعة.

```python
# حلقة for
squares = []
for n in range(10):
    squares.append(n * n)

# list comprehension
squares = [n * n for n in range(10)]
```

المقارنة العملية:

- **الوضوح:** comprehension أفضل عندما يكون التعبير قصيراً وشرطه بسيطاً: `[x for x in items if x.active]`.
- **التعقيد:** إذا احتجت أكثر من شرط متشابك أو أكثر من خطوة تحويل، فالحلقة العادية أسهل في القراءة والصيانة، ويمكنك إضافة تعليق أو طباعة تشخيصية داخلها.
- **الأداء:** comprehension أسرع قليلاً لأنها تُنفذ في C، لكن الفرق لا يذكر أمام تكلفة أي عملية I/O.
- **الذاكرة:** كلاهما يبني القائمة كاملة؛ إذا كانت البيانات ضخمة استخدم generator expression: `sum(n * n for n in range(10**7))`.
- **الأخطاء:** لا تضع أكثر من comprehension متداخلين في سطر واحد، فالتصحيح يصبح مؤلماً.

الخلاصة: comprehension للتحويل أو التصفية في خطوة واحدة، وحلقة for عندما يوجد منطق حقيقي.""")
        ],
        note="MSA comparison across clarity, performance, memory and error handling; includes when NOT to use comprehensions.",
    ),
    # ------------------------------------------------------------------ AR 20
    dict(
        sub="fastapi", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="fastapi-422-debug", tags=["python", "fastapi", "debugging"],
        turns=[
            ("user", "الـ endpoint بيرجع 422 وأنا مش فاهم السبب، الـ body شكله صح"),
            ("assistant", r"""422 معناها إن JSON وصل سليم لكنه ما طابقش الـ schema اللي انت معرفها في Pydantic. اقرأ `detail` في الـ response، هو بيقولك اسم الحقل بالظبط، مش محتاج تخمّن.

جرّب كده:

```bash
curl -i -X POST http://localhost:8000/users \
  -H 'Content-Type: application/json' \
  -d '{"name": "sara", "age": "twenty"}'
```

الـ response هيبقى فيه:

```json
{"detail": [{"type": "int_parsing", "loc": ["body", "age"],
             "msg": "Input should be a valid integer, unable to parse string as an integer"}]}
```

`loc` بيقولك `body.age`، وده بيحل 90% من الحالات. الأسباب الشائعة:

1. نوع البيانات غلط: `"age": "20"` بدل `20`.
2. الحقل مطلوب ومش موجود، أو اسمه مختلف (`user_name` بدل `username`).
3. `datetime` بصيغة مش ISO، أو `date` فيها وقت زيادة.
4. ترسل form-data والـ endpoint مستني JSON.

لو الحقل اختياري، خليه `Optional[str] = None`، ولو عايز تقبل نص ويتحول لرقم، استخدم `field_validator`. وفي كل الأحوال متحولش تخلّي الـ endpoint يقبل `dict` عشان "تخلص" — كده بتضيّع الفاليديشن كله."""),
            ("user", r"""الـ age اتحل، بس دلوقتي حقل datetime بيرجع invalid datetime. بعتله القيمة 2026-12-01 10:30 ورفضها"""),
            ("assistant", r"""المشكلة إن `datetime` في Pydantic بيتوقع صيغة ISO 8601، والمسافة بين التاريخ والوقت مقبولة في بعض الحالات لكن الأأمن تستخدم `T`:

```json
{"created_at": "2026-12-01T10:30:00"}
```

ولو الحقل ليه timezone (وده الأفضل دايماً):

```json
{"created_at": "2026-12-01T10:30:00+02:00"}
```

تلات نقط مهمة:

1. **بدون timezone** السيرفر بيفترض UTC، فلو العميل بيبعت توقيت القاهرة من غير `+02:00` التاريخ هيتسجل غلط بساعتين **من غير أي خطأ** — وده أخطر من الـ 422 نفسه لأنه بيمر بصمت.
2. لو مضطر تقبل صيغة تانية (زي `01/12/2026`)، اعمل `field_validator`:

```python
from datetime import datetime
from pydantic import BaseModel, field_validator

class Event(BaseModel):
    created_at: datetime

    @field_validator("created_at", mode="before")
    @classmethod
    def parse_dmy(cls, value):
        if isinstance(value, str) and "/" in value:
            return datetime.strptime(value, "%d/%m/%Y %H:%M")
        return value
```

3. في الداتابيز استخدم `timestamptz` مش `timestamp`، وإلا المنطقة الزمنية بتضيع وانت مش واخد بالك.

جرّب تبعت `T` الأول، ولو لسه فيه خطأ ابعت الـ `detail` زي ما هو وأنا أحدد الحقل بالظبط."""),
        ],
        note="Teaches reading FastAPI's detail/loc instead of guessing, lists the four common causes, and rejects the dict escape hatch.",
    ),
    # ------------------------------------------------------------------ AR 21
    dict(
        sub="mongodb", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="mongo-aggregate-orders", tags=["mongodb", "aggregation", "database"],
        turns=[
            ("user", "عايز أجيب إجمالي مبيعات كل يوزر الشهر اللي فات، مرتب من الأعلى للأقل، من كولكشن orders فيه docs شكلها {user_id, items: [{price, qty}], created_at}"),
            ("assistant", r"""استخدم aggregation pipeline: فلترة بالتاريخ الأول (عشان تستفيد من الـ index)، بعدها احسب إجمالي كل order، بعدها اجمع لكل يوزر.

```javascript
db.orders.aggregate([
  {
    $match: {
      created_at: {
        $gte: ISODate("2026-11-01T00:00:00Z"),
        $lt: ISODate("2026-12-01T00:00:00Z")
      }
    }
  },
  {
    $project: {
      user_id: 1,
      total: {
        $sum: {
          $map: {
            input: "$items",
            as: "item",
            in: { $multiply: ["$$item.price", "$$item.qty"] }
          }
        }
      }
    }
  },
  { $group: { _id: "$user_id", revenue: { $sum: "$total" }, orders: { $sum: 1 } } },
  { $sort: { revenue: -1 } },
  { $limit: 100 }
])
```

نقط مهمة:

- `$match` على `created_at` لازم يكون أول stage وليه index: `db.orders.createIndex({ created_at: 1 })`. من غيره الـ pipeline هيقرأ الكولكشن كله.
- `$sum` مع `$map` بيجمع أسعار العناصر داخل الـ order الواحد؛ الفرق بينه وبين `$sum: 1` في `$group` إن التاني بيعدّ الـ orders.
- التاريخ استخدمت فيه UTC. لو الـ app بيحسب الشهر بتوقيت القاهرة، احسب بداية ونهاية الشهر في التطبيق وابعتهم UTC، وإلا النتيجة هتختلف ساعة أو ساعتين.
- لو عايز بيانات اليوزر نفسه (الاسم)، ضيف `$lookup` بعد الـ `$group`، بس خد بالك إنه أغلى عملية في الـ pipeline.""")
        ],
        note="Real aggregation pipeline with index advice, projection before grouping, and a timezone warning Egyptian developers hit often.",
    ),
    # ------------------------------------------------------------------ AR 22
    dict(
        sub="sql", diff="intermediate", style="technical", lang="ar", dialect="msa",
        group="sql-join-vs-subquery", tags=["sql", "mysql", "performance"],
        turns=[
            ("user", "أي أفضل: JOIN أم subquery لاستخراج المستخدمين الذين لديهم طلبات هذا الشهر؟"),
            ("assistant", r"""في هذه الحالة `EXISTS` أو `JOIN` مع `DISTINCT`، وليس subquery داخل `SELECT`. الفرق ليس في الشكل بل في ما يُنفَّذ فعلياً.

```sql
-- الأفضل: يتوقف عند أول طلب لكل مستخدم
SELECT u.id, u.name
FROM users u
WHERE EXISTS (
    SELECT 1 FROM orders o
    WHERE o.user_id = u.id
      AND o.created_at >= '2026-12-01'
);

-- بديل مفهوم بنفس النتيجة
SELECT DISTINCT u.id, u.name
FROM users u
JOIN orders o ON o.user_id = u.id
WHERE o.created_at >= '2026-12-01';
```

ما يجب تجنبه:

```sql
-- correlated subquery داخل SELECT: يُنفَّذ مرة لكل صف
SELECT u.id,
       (SELECT COUNT(*) FROM orders o WHERE o.user_id = u.id) AS order_count
FROM users u;
```

الأسباب العملية:

- `EXISTS` يتوقف بمجرد العثور على صف مطابق، لذا هو الأرخص عندما يهمك وجود السجل لا عدده.
- `JOIN` + `DISTINCT` يضاعف الصفوف ثم يزيل التكرار، وهو مقبول هنا لأن العدد صغير، لكنه يصبح مكلفاً مع جداول كبيرة.
- للعدّ استخدم `JOIN ... GROUP BY` أو `LEFT JOIN` مع تجميع مسبق، لا subquery مرتبطاً.

وأهم من ذلك: نفّذ `EXPLAIN` على بيانات حقيقية. يحتاج الاستعلام إلى فهرس `orders(user_id, created_at)`، وبدونه ستكون كل الصيغ بطيئة.""")
        ],
        note="MSA explanation that separates presence-check from counting, with EXPLAIN-first discipline and the required composite index.",
    ),
    # ------------------------------------------------------------------ AR 23
    dict(
        sub="react", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="react-state-batching", tags=["react", "state", "debugging"],
        turns=[
            ("user", "لما بنادي setCount(count + 1) تلات مرات، العداد بيزيد واحد بس. ليه؟"),
            ("assistant", r"""لأن React بتجمّع التحديثات (batching)، وكل `setCount(count + 1)` بيقرأ نفس قيمة `count` القديمة من الـ render الحالي. النتيجة آخر تحديث بس هو اللي بيفضل.

الحل: النسخة الوظيفية من الـ setter:

```jsx
function Counter() {
  const [count, setCount] = useState(0);

  function addThree() {
    setCount((c) => c + 1);
    setCount((c) => c + 1);
    setCount((c) => c + 1);
  }

  return <button onClick={addThree}>count: {count}</button>;
}
```

الفرق: `setCount(count + 1)` بتبعت **قيمة ثابتة**، و`setCount(c => c + 1)` بتبعت **دالة** React بتنفذها على أحدث قيمة بعد كل تحديث، فالتلاتة بيتجمعوا صح.

نفس القاعدة تنطبق على أي حالة مشتقة من الحالة السابقة، زي تبديل boolean أو إضافة عنصر لمصفوفة:

```jsx
setItems((prev) => [...prev, newItem]);
```

ملاحظة أخيرة: لو الكود بيقرأ `count` بعد `setCount` في نفس الدالة، هيشوف القيمة القديمة، لأن التغيير مش بيحصل قبل الـ re-render."""),
            ("user", r"""طيب لو عايز أضيف عنصر للـ array وأستخدمه فوراً في نفس الدالة؟"""),
            ("assistant", r"""مش هتقدر تقرأ الـ state الجديد فوراً — ده جزء من تصميم React مش عيب فيه. الحل إنك تشتغل على القيمة الجديدة نفسها:

```jsx
function addItem(newItem) {
  setItems((prev) => {
    const next = [...prev, newItem];
    saveToServer(next);      // استخدم next، مش items
    return next;
  });
}
```

تلات بدائل حسب اللي محتاجه:

1. **تحسب القيمة بنفسك**: `const next = [...items, newItem]`، تستخدم `next`، وبعدها `setItems(next)`. مناسب لو العملية بسيطة.
2. **`useEffect`**: لو محتاج حاجة تحصل بعد ما الـ DOM يتحدّث فعلاً:

```jsx
useEffect(() => {
  if (items.length > 0) scrollToBottom();
}, [items]);
```

3. **`useRef`**: لو محتاج تحتفظ بآخر قيمة من غير re-render. خد بالك إن الـ ref مش بيسبب تحديث للواجهة، فلو الواجهة معتمدة عليه هتفضل قديمة.

الخطأ اللي لازم تتجنبه:

```jsx
setItems([...items, newItem]);
console.log(items);   // لسه القيمة القديمة
```

ولو لقيت نفسك محتاج "أضيف وبعدين أعمل حاجة" بشكل متكرر، فده مؤشر إن الحالة محتاجة تتحط في مكان تاني (reducer أو custom hook) بدل تسلسل أوامر بعد الـ setter."""),
        ],
        note="Explains batching and functional updates, extends the rule to arrays/booleans, and warns about reading state right after setting it.",
    ),
    # ------------------------------------------------------------------ AR 24
    dict(
        sub="php", diff="intermediate", style="technical", lang="ar", dialect="msa",
        group="php-pdo-validation", tags=["php", "security", "validation"],
        turns=[
            ("user", "كيف أكتب معالجة نموذج تسجيل آمنة في PHP مع التحقق من المدخلات؟"),
            ("assistant", r"""استخدم PDO مع الاستعلامات المُعاملة (prepared statements)، وتحقق من المدخلات قبل الوصول إلى قاعدة البيانات، ولا تُخرج رسالة الخطأ الخام للمستخدم.

```php
<?php
declare(strict_types=1);

$errors = [];
$email = filter_input(INPUT_POST, "email", FILTER_VALIDATE_EMAIL) ?? "";
$password = $_POST["password"] ?? "";

if ($email === "") {
    $errors[] = "بريد إلكتروني غير صالح";
}
if (strlen($password) < 12) {
    $errors[] = "كلمة المرور يجب أن تكون 12 حرفاً على الأقل";
}

if ($errors === []) {
    $pdo = new PDO(
        "mysql:host=localhost;dbname=app;charset=utf8mb4",
        getenv("DB_USER"),
        getenv("DB_PASS"),
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
    );

    try {
        $stmt = $pdo->prepare(
            "INSERT INTO users (email, password_hash) VALUES (:email, :hash)"
        );
        $stmt->execute([
            ":email" => $email,
            ":hash"  => password_hash($password, PASSWORD_DEFAULT),
        ]);
        header("Location: /welcome", true, 303);
        exit;
    } catch (PDOException $e) {
        error_log($e->getMessage());   // في السجل فقط
        $errors[] = "تعذر إنشاء الحساب";
    }
}
```

أسباب كل قرار:

- `prepare` ثم `execute` بمعاملات منفصلة يمنع SQL injection لأن القيم لا تُفسَّر كأجزاء من الاستعلام.
- `password_hash` مع `PASSWORD_DEFAULT` يستخدم خوارزمية بطيئة ومقاومة، بخلاف `md5` أو `sha1`.
- `error_log` يحفظ التفاصيل للمطور، بينما المستخدم يرى رسالة عامة لا تكشف بنية الجداول.
- `charset=utf8mb4` ضروري للعربية والإيموجي، وبدونه قد يتحول النص إلى `?`.
- بيانات الاتصال من متغيرات البيئة، لا مكتوبة في الملف.""")
        ],
        note="Secure PHP signup: prepared statements, password_hash, error_log vs user message, utf8mb4, credentials from env.",
    ),
    # ------------------------------------------------------------------ AR 25
    dict(
        sub="cpp", diff="advanced", style="technical", lang="ar", dialect="msa",
        group="cpp-dangling-ref", tags=["cpp", "memory", "references"],
        turns=[
            ("user", "هذا الكود يعطي قيمًا عشوائية أحيانًا. لماذا؟\n\nconst std::string& get_name() {\n    std::string name = \"karzo\";\n    return name;\n}"),
            ("assistant", r"""لأن الدالة تُرجع مرجعًا إلى متغير محلي. المتغير `name` يُدمَّر عند نهاية الدالة، والمرجع يبقى مشيرًا إلى ذاكرة لم تعد مملوكة — سلوك غير معرّف، لذلك ترى قيمًا صحيحة أحيانًا وعشوائية أحيانًا أخرى.

ثلاثة حلول حسب المقصود:

```cpp
// 1) أرجع بالقيمة: أبسط وأأمن، والنسخ هنا رخيص
std::string get_name() {
    return "karzo";              // NRVO، لا نسخ فعلي
}

// 2) أرجع مرجعًا لشيء يعيش أطول من الدالة
const std::string& get_default_name() {
    static const std::string name = "karzo";
    return name;
}

// 3) المُنشئ يستقبل المرجع ويُخزَّن في الكائن
class User {
public:
    explicit User(const std::string& name) : name_(name) {}
    const std::string& name() const { return name_; }   // مرجع لعضو، آمن
private:
    std::string name_;
};
```

القاعدة: لا تُرجع مرجعًا أو مؤشرًا إلى متغير محلي أو إلى عنصر داخل حاوية محلية. المترجم يحذّرك عادةً بخيار `-Wreturn-local-addr`، ومن المفيد تفعيل `-Wall -Wextra` دائمًا، لكن التحذير ليس مضمونًا في كل الحالات، لذا اعتمد على القاعدة نفسها.""")
        ],
        note="MSA diagnosis of returning a reference to a local, with three fixes and the compiler-flag habit; avoids claiming the warning always fires.",
    ),
    # ------------------------------------------------------------------ AR 26
    dict(
        sub="git", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="git-merge-conflict", tags=["git", "version_control", "workflow"],
        turns=[
            ("user", "الـ merge عمل conflict في 3 ملفات ومش عارف أبدأ منين"),
            ("assistant", r"""ابدأ بالصورة الكاملة قبل ما تفتح أي ملف:

```bash
git status                 # الملفات المتعارضة بالاسم
git diff --name-only --diff-filter=U
```

بعد كده افتح كل ملف ودوّر على العلامات:

```text
<<<<<<< HEAD
const timeout = 300;
=======
const timeout = 500;
>>>>>>> feature/retry
```

`HEAD` هو نسختك الحالية، والجزء التاني جاي من الفرع اللي بتدمجه. الحل مش إنك تختار واحد منهم، الحل إنك تكتب النسخة الصح — وأحياناً تكون مزيج أو حذف الاتنين.

خطوات عملية:

1. حل تعارض واحد في كل مرة، وابدأ بأصغر ملف.
2. شيل العلامات التلاتة كلها (`<<<<<<<`, `=======`, `>>>>>>>`)، ملف فيه علامة متبقية = كود مكسور.
3. `git add <file>` بعد ما تحل كل ملف، ده بيقول لـ git إن التعارض اتحل.
4. `git commit` من غير ما تكتب رسالة — git جاهز برسالة merge جاهزة.
5. شغّل الاختبارات قبل الـ push، لأن التعارض غالباً بيخبّي خطأ منطقي مش syntax error.

لو التعقيد كبير: `git merge --abort` يرجعك للحالة قبل الـ merge بالكامل، وبعدها تقدر تجرب `git rebase` أو تحل على مراحل أصغر. ولو محتاج تشوف نسخة أي طرف كاملة: `git show :2:path/to/file` (نسختك) و`:3:` (نسختهم)."""),
            ("user", r"""طيب أزاي أشوف كل التغييرات اللي جت من الفرع التاني قبل ما أبدأ أحل؟"""),
            ("assistant", r"""شوف الفرق من ناحية الفرع التاني قبل أي حل:

```bash
git log --oneline HEAD..feature/retry      # الكوميتات اللي جاية منهم بس
git log --oneline feature/retry..HEAD      # اللي عندك ومش عندهم
git diff HEAD...feature/retry              # كل تغييراتهم من لحظة التفرع
```

الفرق بين نقطتين وتلات نقط هو المفتاح هنا:

- `git diff A..B` مقارنة مباشرة بين الحالتين، وهتلاقي فيها اختلافاتك راجعة كأنها تغييرات منهم.
- `git diff A...B` بيعرض التغييرات اللي حصلت في B من نقطة التفرع، وده اللي انت عايزه عشان تفهم "هم عملوا إيه".

وللتعارضات نفسها:

```bash
git diff --name-only --diff-filter=U    # الملفات المتعارضة
git log --merge -p -- path/to/file      # الكوميتات من الفرعين اللي سببت التعارض
```

`git log --merge` هو الأمر اللي أغلب الناس مش بتعرفه: بيوريك نية كل طرف في نفس الملف، فبتختار بفهم مش بتخمين.

خطوة أخيرة مفيدة: بعد ما تحل كل حاجة و`git add`، راجع `git diff --cached` قبل الـ commit — بيكشف أخطاء الحل اللي مش بتظهر في التعارض نفسه (كود اتكرر، أو سطر اتنسى من النسختين)."""),
        ],
        note="Conflict resolution workflow with mark meanings, verification steps, the leftover-marker trap, and abort/rebase options.",
    ),
    # ------------------------------------------------------------------ AR 27
    dict(
        sub="performance", diff="advanced", style="technical", lang="ar", dialect="egyptian",
        group="py-string-concat", tags=["python", "performance", "profiling"],
        turns=[
            ("user", "عندي function بتجمع تقرير نصي كبير وبتاخد 30 ثانية، فيها loop بيعمل result += line. أعمل إيه؟"),
            ("assistant", r"""`result += line` جوه loop على strings معناها إنك بتبني string جديد كل مرة وتنسخ القديم كله، فالتكلفة بتزيد تربيعياً مع عدد السطور. الحل إنك تجمع في list وتعمل join مرة واحدة:

```python
# بطيء: O(n^2) في إجمالي عدد الحروف
result = ""
for line in lines:
    result += line + "\n"

# سريع: O(n)
result = "\n".join(lines)
```

قبل ما تعدّل، قيس عشان تعرف المشكلة فين فعلاً:

```bash
python -m cProfile -s cumtime report.py | head -20
```

ولو التقرير كبير جداً بحيث حتى `join` بياخد ذاكرة كتير، اكتب على الملف على دفعات:

```python
with open("report.txt", "w", encoding="utf-8") as fh:
    for chunk in chunks(lines, size=1000):
        fh.write("\n".join(chunk))
        fh.write("\n")
```

نقط مهمة:

- لو العناصر نفسها مش strings (أرقام مثلاً)، ما تعملش `str()` جوه الـ join مباشرة وتنسى الفاصل؛ حوّلها الأول بـ generator: `"\n".join(str(x) for x in values)`.
- 30 ثانية غالباً مش بسبب الـ string بس. شوف لو فيه I/O أو استعلامات قاعدة بيانات جوه نفس الـ loop، ده بيبقى أغلى بكتير.
- لو محتاج تحسين مستمر، `io.StringIO` بديل معقول، لكنه مش أسرع من `join` في معظم الحالات.""")
        ],
        note="Identifies quadratic string concat, insists on profiling first, and warns that the real cost may be I/O inside the loop.",
    ),
    # ------------------------------------------------------------------ AR 28
    dict(
        sub="algorithms", diff="beginner", style="technical", lang="ar", dialect="msa",
        group="algo-two-sum", tags=["algorithms", "hash_map", "interview"],
        turns=[
            ("user", "اشرح لي حل Two Sum ولماذا الحل السريع أفضل من الحلقة المزدوجة"),
            ("assistant", r"""المطلوب: إيجاد رقمين في مصفوفة مجموعهما هدف معيّن، وإرجاع موضعيهما.

الحل البسيط يجرّب كل زوج، وهو صحيح لكنه بطيء:

```python
def two_sum_slow(nums, target):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []
```

عدد الأزواج يقارب n²/2، لذا التعقيد O(n²): مصفوفة من 100 ألف عنصر تعني مليارات المقارنات.

الحل السريع يخزّن ما رآه في قاموس، فيصبح البحث عن المكمّل عملية O(1) في المتوسط:

```python
def two_sum(nums, target):
    seen = {}                      # value -> index
    for i, value in enumerate(nums):
        need = target - value
        if need in seen:
            return [seen[need], i]
        seen[value] = i
    return []
```

التعقيد الزمني O(n) والمساحة O(n). ولماذا يعمل بشكل صحيح: عند الوصول إلى العنصر i نكون قد خزّنا كل العناصر السابقة، فإذا كان مكمّل `nums[i]` قد ظهر من قبل فسنجده فورًا.

حالتان يجب الانتباه إليهما: التكرار (`[3, 3]` مع الهدف 6 يعمل لأننا نضيف العنصر بعد الفحص)، والأرقام السالبة (لا مشكلة، الفرق عملية حسابية عادية). السؤال التالي المنطقي: ماذا لو كانت المصفوفة مرتبة؟ عندها يمكن حلّها بمؤشرين ومساحة O(1).""")
        ],
        note="Two Sum: brute force to hash-map transition with complexity reasoning, duplicate handling, and a pointer to the sorted variant.",
    ),
]
