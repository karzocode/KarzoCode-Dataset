"""Pilot seeds - Software Engineering (13 records: 8 EN, 5 AR)."""

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="architecture", diff="intermediate", style="analytical", lang="en",
        group="swe-monolith-vs-micro", tags=["architecture", "tradeoffs", "team_size"],
        turns=[
            ("user", "Our startup has 4 developers and a Node app with about 30k lines. Should we split into microservices now?"),
            ("assistant", r"""No — not with four developers. A modular monolith is the right shape at your size, and the modularity work now is what makes a later split cheap.

**Why microservices hurt at 4 devs**

- Every service adds deploys, logs, tracing, service discovery, network failure modes and versioned contracts. You would be building infrastructure instead of the product.
- Cross-service features need distributed transactions or sagas. What is one database transaction today becomes eventual consistency plus compensation logic.
- With four people, on-call rotation for ten services means nobody sleeps.

**What "modular monolith" concretely means**

```text
src/
  modules/
    billing/       (routes, service, repo, types) — owns its tables
    projects/      (routes, service, repo, types)
    auth/
  shared/          (db pool, logger, http helpers)
```

Rules that make it real rather than aspirational:

1. A module may not import another module's repository or tables directly — only its public service interface.
2. Each module owns its schema; cross-module data goes through the interface, not a JOIN.
3. No shared "utils" dumping ground — that is where coupling goes to hide.
4. Enforce boundaries in CI (dependency-cruiser or eslint import rules), otherwise they erode in a month.

**When to actually split:** when one module needs to scale, deploy or fail independently of the rest, and you have the team to operate it. The usual trigger is a workload difference (e.g. video processing) or an organisational boundary (separate teams stepping on each other).

Until then, the split buys you complexity and sells you nothing.""")
        ],
        note="Argues against the asked-for architecture with concrete reasons, then gives enforceable modularity rules instead of vague advice.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="solid", diff="intermediate", style="technical", lang="en",
        group="swe-ocp-payment", tags=["solid", "design", "refactoring"],
        turns=[
            ("user", "How is this an Open/Closed violation?\n\nfunction charge(order) {\n  if (order.method === 'card') return chargeCard(order);\n  if (order.method === 'paypal') return chargePaypal(order);\n  if (order.method === 'wallet') return chargeWallet(order);\n}"),
            ("assistant", r"""It is open for modification, closed for nothing: every new payment method means editing (and retesting) this one function. That is the violation — the function must change for every new requirement, and it is a magnet for merge conflicts and giant switch statements.

Fix with a lookup table of handlers, so adding a method is additive:

```javascript
const handlers = {
  card: chargeCard,
  paypal: chargePaypal,
  wallet: chargeWallet,
};

function charge(order) {
  const handler = handlers[order.method];
  if (!handler) {
    throw new Error(`unsupported payment method: ${order.method}`);
  }
  return handler(order);
}
```

Now a new method is one entry. If handlers need shared setup (config, client, logger), register them once at startup instead of importing a module-level constant:

```javascript
function createPaymentService(deps) {
  const handlers = {
    card: (o) => chargeCard(o, deps.stripe),
    paypal: (o) => chargePaypal(o, deps.paypal),
  };
  return {
    charge(order) {
      const handler = handlers[order.method];
      if (!handler) throw new Error(`unsupported payment method: ${order.method}`);
      return handler(order);
    },
  };
}
```

One honest caveat: do not turn everything into a table. If the branches genuinely differ in flow (some need 3DS, some are async webhooks), a plain `switch` may be clearer. OCP earns its keep when new cases are frequent and independent.""")
        ],
        note="Shows the additive-registry fix and, importantly, when OCP is over-applied — avoids dogmatic SOLID advice.",
    ),
    # ------------------------------------------------------------------ EN 3
    dict(
        sub="design_patterns", diff="intermediate", style="technical", lang="en",
        group="swe-strategy-pattern", tags=["design_patterns", "typescript", "architecture"],
        turns=[
            ("user", "When should I use the Strategy pattern instead of just passing a function?"),
            ("assistant", r"""Pass a function when the behaviour is one small operation with one input and one output. Use a Strategy object when the behaviour comes with state, configuration, or several related operations that must stay consistent.

**Function is enough**

```javascript
const sortOrders = (orders, cmpFn) => [...orders].sort(cmpFn);
```

**Strategy earns its place**

```typescript
interface PricingStrategy {
  name: string;
  priceFor(item: Item, qty: number): number;
  describe(): string;
}

class StandardPricing implements PricingStrategy {
  name = "standard";
  priceFor(item: Item, qty: number): number { return item.price * qty; }
  describe(): string { return "list price"; }
}

class BulkPricing implements PricingStrategy {
  name = "bulk";
  constructor(private threshold = 10, private discount = 0.1) {}
  priceFor(item: Item, qty: number): number {
    const base = item.price * qty;
    return qty >= this.threshold ? base * (1 - this.discount) : base;
  }
  describe(): string { return `${this.discount * 100}% over ${this.threshold} units`; }
}
```

Notice what a bare function cannot carry: `threshold` and `discount` need somewhere to live, `describe()` is needed for the invoice and for admin UI, and `name` is persisted in the order record so historical invoices stay explainable.

Decision rule:

- One operation, no config, no need to name it later → function.
- Multiple operations on the same concept, configuration, or persisted identity → strategy.
- If you are writing a `Strategy` interface with exactly one method and no state, you probably wanted a function. That is the most common over-application.""")
        ],
        note="Gives the discriminating rule (state/config/persisted identity) and names the usual over-application failure.",
    ),
    # ------------------------------------------------------------------ EN 4
    dict(
        sub="code_review", diff="advanced", style="technical", lang="en",
        group="swe-review-transfer", tags=["code_review", "sql", "transactions"],
        turns=[
            ("user", "Can you review this before I merge?\n\nasync function transfer(fromId, toId, amount, db) {\n  const from = await db.query(`SELECT balance FROM accounts WHERE id = ${fromId}`);\n  if (from.balance < amount) throw new Error('insufficient');\n  await db.query(`UPDATE accounts SET balance = balance - ${amount} WHERE id = ${fromId}`);\n  await db.query(`UPDATE accounts SET balance = balance + ${amount} WHERE id = ${toId}`);\n}"),
            ("assistant", r"""No. There are four problems here, and two of them are data-loss class.

**1. SQL injection — blocking.** `fromId`, `amount` and `toId` are interpolated into SQL. `amount` as `0; DROP TABLE accounts` is a valid string. Use parameters:

```javascript
const from = await client.query("SELECT balance FROM accounts WHERE id = $1 FOR UPDATE", [fromId]);
```

**2. No transaction — blocking.** If the second `UPDATE` fails (row missing, connection drops, process restarts), money has left one account and never arrived. The whole transfer must be atomic:

```javascript
async function transfer(fromId, toId, amount, pool) {
  if (!Number.isInteger(amount) || amount <= 0) throw new Error("invalid amount");

  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const { rows } = await client.query(
      "SELECT balance FROM accounts WHERE id = $1 FOR UPDATE", [fromId]
    );
    if (rows.length === 0) throw new Error("source account not found");
    if (rows[0].balance < amount) throw new Error("insufficient funds");

    await client.query("UPDATE accounts SET balance = balance - $1 WHERE id = $2", [amount, fromId]);
    await client.query("UPDATE accounts SET balance = balance + $1 WHERE id = $2", [amount, toId]);
    await client.query("COMMIT");
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}
```

**3. Race condition.** Two concurrent transfers can both read the same balance and both pass the check, overdrawing the account. `FOR UPDATE` in step 2 serialises access to that row. Without it, the check is decorative.

**4. `amount` is never validated.** A negative amount reverses the flow of money; a float loses cents. Validate at the boundary and store integer minor units (cents).

The single most important line after the fixes is `FOR UPDATE` — it is what makes "check then update" safe. The transaction is what makes "two updates" safe. You need both.""")
        ],
        note="Four-tier review (injection, atomicity, race, validation) with ranked severity and the reason FOR UPDATE matters; teaches review order.",
    ),
    # ------------------------------------------------------------------ EN 5
    dict(
        sub="code_review", diff="advanced", style="analytical", lang="en",
        group="swe-review-transfer", tags=["code_review", "transactions", "followup"],
        turns=[
            ("user", "We don't really have concurrent transfers yet. Is FOR UPDATE still worth it?"),
            ("assistant", r"""Yes, but for a different reason than concurrency: `FOR UPDATE` costs you almost nothing, and "we don't have concurrency yet" stops being true the moment a retry, a cron job, an admin tool, or a second app instance touches the same rows.

Two things to be clear about:

- **What it protects:** the read-then-write window. It does not save you from missing transactions, and a transaction without it still allows the double-spend race.
- **What it costs:** it holds a row lock until `COMMIT`. If your code does network calls between `BEGIN` and `COMMIT`, you are holding that lock for the duration — keep the transaction short and never `await` an HTTP call inside it.

If you truly cannot take locks (e.g. very high write volume on one hot row), the alternative is an atomic conditional update instead of read-then-write:

```sql
UPDATE accounts
SET balance = balance - $1
WHERE id = $2 AND balance >= $1;
-- affected rows = 0 means insufficient funds; retry logic decides what to do
```

That removes the race without explicit locking, and it is a legitimate answer. What is not legitimate is keeping the check-then-update pattern and hoping. Decide explicitly, write the reason in the PR, and add a test that runs two transfers in parallel — that test is the only thing that keeps the guarantee from rotting.""")
        ],
        note="Follow-up that deepens rather than repeats: names what the lock does and does not protect, offers the atomic conditional update alternative, and asks for a concurrency test.",
    ),
    # ------------------------------------------------------------------ EN 6
    dict(
        sub="ci_cd", diff="intermediate", style="instructional", lang="en",
        group="swe-ci-pipeline", tags=["ci_cd", "github_actions", "deployment"],
        turns=[
            ("user", "What should a decent CI pipeline for a Node + Postgres app look like? Mine is just 'npm test'."),
            ("assistant", r"""Four stages, ordered so the cheapest failure is caught first. Here is a GitHub Actions version:

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
          cache: npm
      - run: npm ci
      - run: npm run lint
      - run: npx tsc --noEmit

  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: postgres
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready --health-interval 10s
          --health-timeout 5s --health-retries 5
    env:
      DATABASE_URL: postgres://postgres:postgres@localhost:5432/test
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: npm }
      - run: npm ci
      - run: npm run migrate
      - run: npm test -- --coverage
```

Then two more, on `main` only:

- **build**: produce an artifact (Docker image tagged with the commit SHA), which is what you deploy — never build on the server.
- **deploy**: run migrations, then swap the deployment; keep the previous image tag for one-click rollback.

Order matters: `npm ci` (lockfile-exact, faster and reproducible) instead of `npm install`; lint and typecheck before tests because they fail in seconds; a real Postgres service instead of mocking the database, because most "works locally" bugs are SQL and migration bugs.

What to leave out: coverage thresholds as a gate on day one. Get the pipeline green first, then ratchet coverage up."""),
            ("user", r"""Ours takes 12 minutes now that the test suite grew. How do I get it to about 4?"""),
            ("assistant", r"""Four changes, in order of payoff.

**1. Cache dependencies (2–4 min).** `cache: npm` on `setup-node` is the floor. Do not run `npm ci` in three separate jobs — combine lint + typecheck + test, or share `node_modules` via `actions/cache` keyed on `hashFiles('package-lock.json')`.

**2. Parallelise independent jobs (2–3 min).** `quality` (lint + tsc) and `test` do not depend on each other; the wall clock becomes the slower job rather than the sum. Do not shard tests across runners until one job exceeds ~5 minutes — setup cost eats the gain.

**3. Run only what changed (biggest win in a monorepo).** `turbo run test --filter='...[origin/main]'` or Nx affected. In a single package, split suites by directory and skip with `git diff --name-only`. (`jest --onlyChanged` is unreliable in CI because there is no previous commit state.)

**4. Fix or move the slow tests (1–2 min).** Find them first: `pytest --durations=10` or `jest --verbose`. Usual culprits: bcrypt cost 12 in tests (use cost 4 in the test env), real network calls, `sleep`-based retries, and per-test database setup instead of per-suite. Move genuine end-to-end tests to a nightly job.

Two anti-patterns: caching `node_modules` when the lockfile changed (silently stale deps) and adding runners to hide a six-minute suite. The suite time is a diagnostic — treat it as a bug report about your tests, not just about CI."""),
        ],
        note="Concrete working pipeline with stage ordering rationale and a real Postgres service; explicitly defers coverage gating.",
    ),
    # ------------------------------------------------------------------ EN 7
    dict(
        sub="deployment", diff="advanced", style="technical", lang="en",
        group="swe-zero-downtime-migration", tags=["deployment", "database", "migrations"],
        turns=[
            ("user", "I need to rename a column in Postgres on a live app with no downtime. Just ALTER TABLE RENAME, right?"),
            ("assistant", r"""Not directly. `ALTER TABLE ... RENAME COLUMN` is instant in Postgres, but the running app code still queries the old name — so every request between deploy and migration, or between migration and deploy, throws. With two app instances, there is no ordering that works.

Use expand/contract (a.k.a. parallel change) across three deploys:

**Deploy 1 — expand**
```sql
ALTER TABLE users ADD COLUMN email_address text;
-- keep it in sync while both names exist
CREATE OR REPLACE FUNCTION sync_email() RETURNS trigger AS $$
BEGIN
  IF NEW.email IS NOT NULL AND NEW.email_address IS NULL THEN
    NEW.email_address := NEW.email;
  ELSIF NEW.email_address IS NOT NULL AND NEW.email IS NULL THEN
    NEW.email := NEW.email_address;
  END IF;
  RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE TRIGGER users_email_sync BEFORE INSERT OR UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION sync_email();

UPDATE users SET email_address = email WHERE email_address IS NULL;
```
App code writes to both, reads from `email`.

**Deploy 2 — migrate reads**
Backfill any stragglers, then switch the app to read from `email_address` only, still writing both.

**Deploy 3 — contract**
```sql
DROP TRIGGER users_email_sync ON users;
ALTER TABLE users DROP COLUMN email;
```

Rules that keep this safe:

- Each step is compatible with the *previous* version of the app still running. That is the whole point.
- Backfill in batches (`WHERE email_address IS NULL LIMIT 5000` in a loop) rather than one huge `UPDATE`, which locks rows and bloats the table.
- Do not add `NOT NULL` to a new column without a `DEFAULT` on a big table; use a validated `CHECK` afterwards instead.
- Test the migration against a production-sized dump, not an empty schema.

It is three deploys instead of one. That is the price of not taking the site down."""),
            ("user", r"""What if deploy 2 fails halfway? Some writes went to one column only."""),
            ("assistant", r"""That is exactly what the sync trigger exists to prevent: with it in place, a write to either column is mirrored on the way in, so "halfway" cannot produce divergence.

Walk the failure:

- **Old instances** (still running) write only `email`; the trigger copies it into `email_address`.
- **New instances** write both; the trigger sees both populated and leaves the row alone.
- **A request that failed mid-deploy** wrote nothing at all, so there is nothing to reconcile.

The only genuine gap is between "create column" and "create trigger" in deploy 1 — close it by doing both in one transaction:

```sql
BEGIN;
ALTER TABLE users ADD COLUMN email_address text;
CREATE TRIGGER users_email_sync BEFORE INSERT OR UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION sync_email();
COMMIT;
```

Verify before contract:

```sql
SELECT count(*) FROM users WHERE email IS DISTINCT FROM email_address;
-- must be 0 before dropping either column
```

Two rules for the rollback case: never drop the old column in the same deploy that switches reads, and keep the backfill idempotent (`WHERE email_address IS NULL`) so re-running is safe. If the mismatch count will not reach zero, run the backfill again — a heroic rollback is how a rename becomes an incident."""),
        ],
        note="Full expand/contract with trigger, batching advice, and the lock-avoidance caveats; teaches the deploy-ordering principle explicitly.",
    ),
    # ------------------------------------------------------------------ EN 8
    dict(
        sub="modularity", diff="advanced", style="technical", lang="en",
        group="swe-add-feature-files", tags=["architecture", "multi_file", "express"],
        turns=[
            ("user", "We need to add 'archive project' to our Express app. The layout is routes/projects.js, services/projectService.js, repositories/projectRepo.js, db/migrations/, tests/. Where does everything go?"),
            ("assistant", r"""One layer at a time — each layer only knows the one below it.

**1. Migration** (`db/migrations/0042_add_archived_at.sql`)
```sql
ALTER TABLE projects ADD COLUMN archived_at timestamptz;
CREATE INDEX idx_projects_active ON projects (owner_id) WHERE archived_at IS NULL;
```
The partial index keeps every "active projects" query fast without indexing archived rows.

**2. Repository** (`repositories/projectRepo.js`) — SQL only, no business rules
```javascript
async function archive(id, ownerId, db) {
  const { rowCount } = await db.query(
    "UPDATE projects SET archived_at = now() WHERE id = $1 AND owner_id = $2 AND archived_at IS NULL",
    [id, ownerId]
  );
  return rowCount > 0;
}

async function findActiveByOwner(ownerId, db) {
  const { rows } = await db.query(
    "SELECT * FROM projects WHERE owner_id = $1 AND archived_at IS NULL ORDER BY created_at DESC",
    [ownerId]
  );
  return rows;
}

module.exports = { archive, findActiveByOwner };
```

**3. Service** (`services/projectService.js`) — rules live here
```javascript
async function archiveProject({ projectId, ownerId, db }) {
  const archived = await projectRepo.archive(projectId, ownerId, db);
  if (!archived) {
    throw new NotFoundError("project not found or already archived");
  }
  await auditLog.record({ action: "project.archived", projectId, ownerId });
}
```

**4. Route** (`routes/projects.js`) — HTTP concerns only
```javascript
router.post("/:id/archive", requireAuth, async (req, res, next) => {
  try {
    await projectService.archiveProject({
      projectId: Number(req.params.id),
      ownerId: req.user.id,
      db: req.app.locals.db,
    });
    res.status(204).end();
  } catch (err) { next(err); }
});
```

**5. Test** — one happy path, one "already archived", one "someone else's project"
```javascript
test("archiving twice returns 404 the second time", async () => {
  await request(app).post(`/projects/${id}/archive`).set(auth).expect(204);
  await request(app).post(`/projects/${id}/archive`).set(auth).expect(404);
});
```

Two details people miss: `owner_id` is in the `WHERE`, so authorisation is enforced in the query rather than after the fact; and `archived_at IS NULL` makes the operation idempotent-safe (second call changes nothing and returns 404 rather than silently succeeding).""")
        ],
        note="Multi-file feature implemented layer by layer with authz inside the SQL predicate and an idempotency decision; teaches file relationships.",
    ),
    # ------------------------------------------------------------------ AR 10
    dict(
        sub="clean_code", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="swe-clean-naming-ar", tags=["clean_code", "refactoring", "naming"],
        turns=[
            ("user", "الفانكشن دي شغالة بس حد قاللي الكود مش نضيف. إيه المشكلة بالظبط؟\n\nfunction d(a, b) {\n  let x = 0;\n  for (let i = 0; i < a.length; i++) {\n    if (a[i].s === 1) x += a[i].p * b;\n  }\n  return x;\n}"),
            ("assistant", r"""الكود بيشتغل فعلاً، لكنه مستحيل تتأكد إنه صح من غير ما تفتح باقي الملفات. المشكلة هنا في الأسماء مش في المنطق:

- `d` مش بتقول هي بتعمل إيه.
- `a`, `b`, `x`, `i` مش بتقول هي إيه.
- `s === 1` رقم سحري: مين عارف 1 معناها "مفعّل" ولا "مدفوع" ولا حاجة تانية.
- `p` كمان مش واضح.

نسخة مقروءة بنفس السلوك:

```javascript
const ORDER_STATUS = Object.freeze({
  ACTIVE: 1,
  CANCELLED: 2,
});

function calculateActiveOrderTotal(orders, taxRate) {
  let total = 0;
  for (const order of orders) {
    if (order.status === ORDER_STATUS.ACTIVE) {
      total += order.price * taxRate;
    }
  }
  return total;
}
```

الفرق مش جمالي: لو بكره الـ status اتغير من 1 لـ 3، هتعدّل في مكان واحد اسمه واضح. ولو حد تاني قرأ `calculateActiveOrderTotal(orders, 0.14)` فهم على طول إن 0.14 هي نسبة الضريبة.

نقطتين كمان: الاسم `taxRate` يوضّح إن المعامل نسبة مش مبلغ — ده كان أخطر لبس في النسخة القديمة. ولو الأسماء دي مش مطابقة للـ domain عندك، خد الأسماء من لغة البيزنس نفسها (`order.subtotal` مش `order.p`).

مش مطلوب تعليقات تشرح الكود؛ الأسماء الواضحة بتغني عنها.""")
        ],
        note="Egyptian clean-code pass: names, magic numbers, domain vocabulary; explicitly says the old code worked, so it separates clarity from correctness.",
    ),
    # ------------------------------------------------------------------ AR 11
    dict(
        sub="mvc", diff="beginner", style="instructional", lang="ar", dialect="msa",
        group="swe-mvc-explain", tags=["mvc", "architecture", "fundamentals"],
        turns=[
            ("user", "اشرح لي MVC ببساطة، وإيه اللي المفروض ميكونش جوه الـ Controller؟"),
            ("assistant", r"""MVC تقسيم للمسؤوليات حتى لا يعرف كل جزء أكثر مما يحتاج:

- **Model**: البيانات وقواعد العمل. في تطبيق ويب عملي يعني طبقتين: مستودع (repository) يتحدث مع قاعدة البيانات، وخدمة (service) تحتوي القواعد مثل "لا يمكن أرشفة مشروع مغلق".
- **View**: شكل العرض. HTML أو JSON إن كان API، ولا يحتوي أي منطق أعمال.
- **Controller**: يستقبل الطلب، يقرأ المدخلات، ينادي الخدمة، ويختار الاستجابة. ينسّق فقط.

ما يجب ألا يكون داخل الـ Controller:

- **استعلامات SQL**: تُنقل إلى المستودع. وجودها في الـ controller يجعلها غير قابلة لإعادة الاستخدام أو الاختبار بمعزل.
- **قواعد العمل**: "المستخدم لازم يكون مالك المشروع" قاعدة، مكانها الخدمة أو الاستعلام نفسه، لا الـ controller.
- **حساب معقد أو تحويل بيانات ضخم**: يُنقل إلى دالة مستقلة قابلة للاختبار.
- **مفاتيح أو إعدادات**: تُقرأ من البيئة في طبقة الإعداد، لا داخل الطلب.

الشكل العملي:

```text
route -> controller -> service -> repository -> database
                           |
                        audit/log
```

بهذا الشكل يصبح اختبار الخدمة ممكناً دون HTTP، واختبار الـ controller ممكناً دون قاعدة بيانات.

تحذير واقعي: MVC ليس هدفاً في حد ذاته. إن كان تطبيقك 300 سطر، فالتقسيم الكامل إلى خمس طبقات عبء لا فائدة منه. ابدأ بسيطاً، وافصل عندما يصبح الملف كبيراً فعلاً.""")
        ],
        note="MSA MVC explanation with concrete anti-patterns for controllers and an honest note that layering a 300-line app is overhead.",
    ),
    # ------------------------------------------------------------------ AR 12
    dict(
        sub="technical_debt", diff="intermediate", style="analytical", lang="ar", dialect="egyptian",
        group="swe-debt-priority-ar", tags=["technical_debt", "prioritization", "planning"],
        turns=[
            ("user", "عندنا ديون تقنية كتير: مفيش tests، كود قديم في module المدفوعات، ونسخة الـ Node قديمة. أبدأ بإيه؟"),
            ("assistant", r"""ابدأ بالحاجة اللي بتخليك مش قادر تعمل الحاجات التانية، مش بالحاجة اللي شكلها أسوأ في الـ lint.

**ترتيب مقترح:**

1. **نسخة الـ Node** — أرخص وأسرع مكسب. تحديثها بيقلل مشاكل الأمان وبيقفل باب مشاكل الـ packages. يوم واحد تقريباً لو المشروع مش متشعب.
2. **tests حوالين module المدفوعات** — مش إعادة كتابة، بس تغطية للسلوك الحالي قبل أي تعديل. دي بتشتري لك حق تغيير الكود بأمان.
3. **إعادة هيكلة المدفوعات** — بعد ما يبقى عندك شبكة أمان. بدون tests، الـ refactor ده مجرد مقامرة.

**ليه الترتيب ده؟** لأن التكلفة الحقيقية للدين التقني مش إنه "قبيح"، لكن إنه بيخلّي التغيير خطير. الـ tests بتقلل الخطر، فبتخلي باقي الدين أرخص في السداد.

**إزاي تبيع الكلام ده للمدير** (لأن ده غالباً العائق الحقيقي): ما تقولش "عايز أعمل refactor". قول "كل تغيير في المدفوعات بياخد 3 أيام بدل يوم، وعندنا 4 تغييرات الشهر الجاي". ده رقم، والرقم بيفتح باب النقاش.

**قاعدة عملية للاستمرار:** خصص 15–20% من كل sprint للدين، وما تحاولش تسدده كله في "شهر التنظيف". تحسين مستمر أفضل من مشروع كبير بيتوقف في نصه لأن فيه feature طارئ.

وفي الآخر: نوع من الدين مش مستحق السداد. لو module قديم شغال ومش هيتلمس، سيبك منه. الدين التقني في الكود اللي بتغيّره، مش في الكود اللي ثابت.""")
        ],
        note="Prioritises by unblocking value (security → safety net → refactor), gives the manager-facing framing, and says which debt to ignore.",
    ),
    # ------------------------------------------------------------------ AR 13
    dict(
        sub="observability", diff="intermediate", style="instructional", lang="ar", dialect="egyptian",
        group="swe-logging-ar", tags=["observability", "logging", "debugging"],
        turns=[
            ("user", "الـ logs بتاعتنا كلها console.log ومفيهاش فايدة وقت المشكلة. أعملها إزاي صح؟"),
            ("assistant", r"""ابدأ بثلاث قواعد: مستويات، سياق، ومنع الأسرار.

**1. مستويات بمعنى حقيقي**

- `error`: حاجة فشلت ومحتاجة تدخل. لو مش هتتصرف، متسجلهاش error.
- `warn`: مشكلة محتملة، النظام كمل.
- `info`: أحداث مهمة — طلب HTTP، عملية ناجحة، تغيير حالة.
- `debug`: تفاصيل تطوير، متشغلهاش في production.

**2. سياق في كل سطر**

```javascript
logger.info("project archived", {
  requestId: req.id,
  userId: req.user.id,
  projectId,
  durationMs,
});
```

بدون `requestId` مش هتعرف تربط السطور ببعضها في طلب واحد. وده أهم حقل في القايمة.

**3. ممنوع الأسرار والبيانات الشخصية**

ما تسجلش tokens, passwords, Authorization headers, ولا بيانات بطاقات. اعمل redaction function تمر بيها كل الـ logs.

**4. JSON مش نص حر**

JSON بيسهل البحث والفلترة في أي أداة، وبيخلي الحقول ثابتة الاسم.

**5. الأهم: log واحد لكل طلب في نهايته**

```javascript
logger.info("http_request", {
  method: req.method, path: req.path, status: res.statusCode,
  durationMs: Date.now() - start, requestId: req.id,
});
```

ده اللي بيوريك الـ p95 والـ errors من غير ما تفتح الكود.

أخيراً: log كتير = ضوضاء وتكلفة. السؤال لكل سطر: "لو ده حصل في production الساعة 3 الفجر، هل السطر ده هيساعدني؟" لو الإجابة لا، شيله.""")
        ],
        note="Logging discipline: levels, requestId correlation, redaction, structured JSON, one line per request; includes a noise-filter question.",
    ),
    # ------------------------------------------------------------------ AR 14
    dict(
        sub="architecture", diff="advanced", style="analytical", lang="ar", dialect="msa",
        group="swe-monorepo-ar", tags=["monorepo", "architecture", "tooling"],
        turns=[
            ("user", "هل الأفضل monorepo أم مستودعات منفصلة لفريق من 6 مطورين يعمل على تطبيق ويب و API مشترك؟"),
            ("assistant", r"""لفريق من ستة أشخاص يعمل على تطبيق و API بينهما عقد مشترك، monorepo هو الاختيار الافتراضي الأفضل، لكن بشرط واحد: أن توجد أدوات تفرض الحدود.

**مزايا monorepo في حالتك**

- تغيير في عقد الـ API وتحديث التطبيق في نفس الـ commit: لا نسخ إصدارات يدوي، ولا فترة تعمل فيها نسختان غير متوافقتين.
- إعادة استخدام الكود المشترك (الأنواع، التحقق من المدخلات) مباشرة بدل نشر حزمة خاصة لكل تعديل.
- CI واحد: تستطيع تشغيل اختبارات التطبيق فقط عند تغيير API، عبر تحديد المتأثرين بالتغيير.

**مخاطره الحقيقية**

- **الاقتران الخفي**: أن يستورد التطبيق ملفات داخلية من الـ API مباشرة. هنا يصبح التقسيم وهمياً، والحل قاعدة صارمة: التطبيق لا يستورد إلا من `packages/contracts` المخصصة للعقود.
- **بطء الـ CI** مع نمو المستودع. الحل أدوات مثل Nx أو Turborepo مع تنفيذ ما تأثر فقط، وليس تشغيل كل شيء دائماً.
- **صلاحيات غير دقيقة**: من يعمل على الواجهة يستطيع دفع تغييرات في الـ API. الحل CODEOWNERS ومراجعة إجبارية للمسارات الحساسة.

**متى تنفصل؟** إذا أصبحت الفرق مستقلة في دورات الإصدار، أو إذا احتاج أحد الأجزاء نشراً أو صلاحيات مختلفة. حينها يسهل استخراج تطبيق أو حزمة إلى مستودع مستقل، لأن الحدود كانت مفروضة أصلاً.

الخلاصة: لا تختر monorepo لأنه موضة، بل لأنه يزيل مشكلة حقيقية عندك اليوم — وهي تزامن العقد بين التطبيق والـ API.""")
        ],
        note="Conditioned recommendation with enforced-boundary rules and the real failure modes (hidden coupling, CI time, permissions).",
    ),
]
