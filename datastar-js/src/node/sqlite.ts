// `bun:sqlite` on Node (resolved here by src/node/hooks.ts): the subset of its Database and
// Statement the app uses, on node:sqlite, so the 70 call sites stay unchanged. What differs from
// node:sqlite and matters here:
// - db.query(sql) caches statements by SQL text and returns the same object (src/db/timing.ts
//   relies on it); db.prepare(sql) compiles a new one each time.
// - get() returns null for a missing row (node:sqlite: undefined).
// - undefined binds as NULL and booleans as 1/0 (node:sqlite throws).
// - db.transaction(fn) returns a function that runs fn in BEGIN/COMMIT, nested calls in a savepoint.
// - Opened like Bun's: foreign keys off until PRAGMA foreign_keys = ON, double-quoted string
//   literals allowed (node:sqlite flips both defaults).
import { DatabaseSync, type SQLInputValue, type StatementSync } from "node:sqlite";

type Params = unknown[];

function bindValue(value: unknown): SQLInputValue {
  if (value === undefined) return null;
  if (typeof value === "boolean") return value ? 1 : 0;
  return value as SQLInputValue;
}

function bind(params: Params): SQLInputValue[] | [Record<string, SQLInputValue>] {
  const [first] = params;
  if (
    params.length === 1 &&
    first !== null &&
    typeof first === "object" &&
    !ArrayBuffer.isView(first) &&
    !(first instanceof ArrayBuffer)
  ) {
    const named: Record<string, SQLInputValue> = {};
    for (const [key, value] of Object.entries(first)) named[key] = bindValue(value);
    return [named];
  }
  return params.map(bindValue);
}

export class Statement {
  readonly #stmt: StatementSync;

  constructor(stmt: StatementSync) {
    this.#stmt = stmt;
  }

  get(...params: Params) {
    return this.#stmt.get(...(bind(params) as SQLInputValue[])) ?? null;
  }

  all(...params: Params) {
    return this.#stmt.all(...(bind(params) as SQLInputValue[]));
  }

  run(...params: Params) {
    return this.#stmt.run(...(bind(params) as SQLInputValue[]));
  }

  values(...params: Params) {
    this.#stmt.setReturnArrays(true);
    try {
      return this.#stmt.all(...(bind(params) as SQLInputValue[]));
    } finally {
      this.#stmt.setReturnArrays(false);
    }
  }
}

export class Database {
  readonly #db: DatabaseSync;
  readonly #cache = new Map<string, Statement>();
  #savepoints = 0;

  constructor(
    filename: string,
    options: { create?: boolean; readonly?: boolean; safeIntegers?: boolean } = {},
  ) {
    this.#db = new DatabaseSync(filename, {
      readOnly: options.readonly ?? false,
      readBigInts: options.safeIntegers ?? false,
      enableForeignKeyConstraints: false,
      enableDoubleQuotedStringLiterals: true,
    });
  }

  exec(sql: string): void {
    this.#db.exec(sql);
  }

  query(sql: string): Statement {
    let stmt = this.#cache.get(sql);
    if (!stmt) {
      stmt = this.prepare(sql);
      this.#cache.set(sql, stmt);
    }
    return stmt;
  }

  prepare(sql: string): Statement {
    return new Statement(this.#db.prepare(sql));
  }

  transaction<A extends unknown[], R>(fn: (...args: A) => R): (...args: A) => R {
    return (...args: A) => {
      if (!this.#db.isTransaction) {
        this.#db.exec("BEGIN");
        try {
          const result = fn(...args);
          this.#db.exec("COMMIT");
          return result;
        } catch (error) {
          if (this.#db.isTransaction) this.#db.exec("ROLLBACK");
          throw error;
        }
      }
      const name = `bun_sqlite_sp${++this.#savepoints}`;
      this.#db.exec(`SAVEPOINT ${name}`);
      try {
        const result = fn(...args);
        this.#db.exec(`RELEASE ${name}`);
        return result;
      } catch (error) {
        this.#db.exec(`ROLLBACK TO ${name}`);
        this.#db.exec(`RELEASE ${name}`);
        throw error;
      } finally {
        this.#savepoints--;
      }
    };
  }

  close(): void {
    this.#db.close();
  }
}
