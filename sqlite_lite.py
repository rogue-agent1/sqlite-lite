#!/usr/bin/env python3
"""Tiny SQL query engine over CSV. Zero dependencies."""
import re, sys, os

class Table:
    def __init__(self, name, columns, rows=None):
        self.name = name
        self.columns = list(columns)
        self.rows = list(rows or [])

    def insert(self, row):
        self.rows.append(list(row))

    def select(self, cols=None, where=None, order_by=None, limit=None):
        rows = self.rows
        if where:
            rows = [r for r in rows if where(dict(zip(self.columns, r)))]
        if order_by:
            idx = self.columns.index(order_by) if order_by in self.columns else 0
            rows = sorted(rows, key=lambda r: r[idx] if idx < len(r) else "")
        if limit:
            rows = rows[:limit]
        if cols:
            indices = [self.columns.index(c) for c in cols if c in self.columns]
            return [cols, [[r[i] for i in indices] for r in rows]]
        return [self.columns, rows]

    def update(self, updates, where=None):
        count = 0
        for r in self.rows:
            d = dict(zip(self.columns, r))
            if where and not where(d): continue
            for col, val in updates.items():
                if col in self.columns:
                    r[self.columns.index(col)] = val
            count += 1
        return count

    def delete(self, where=None):
        if where is None:
            n = len(self.rows); self.rows.clear(); return n
        before = len(self.rows)
        self.rows = [r for r in self.rows if not where(dict(zip(self.columns, r)))]
        return before - len(self.rows)

    @staticmethod
    def from_csv(path, name=None):
        with open(path) as f:
            lines = f.read().strip().splitlines()
        cols = lines[0].split(",")
        rows = [line.split(",") for line in lines[1:]]
        return Table(name or os.path.basename(path), cols, rows)

    def to_csv(self):
        lines = [",".join(str(c) for c in self.columns)]
        for r in self.rows:
            lines.append(",".join(str(v) for v in r))
        return "\n".join(lines)

class Database:
    def __init__(self):
        self.tables = {}

    def create_table(self, name, columns):
        t = Table(name, columns)
        self.tables[name] = t
        return t

    def __getitem__(self, name):
        return self.tables[name]

if __name__ == "__main__":
    db = Database()
    t = db.create_table("users", ["id","name","age"])
    t.insert([1, "Alice", 30])
    t.insert([2, "Bob", 25])
    t.insert([3, "Charlie", 35])
    cols, rows = t.select(where=lambda r: int(r["age"]) > 28)
    for r in rows:
        print(dict(zip(cols, r)))
