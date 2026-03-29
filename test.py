from sqlite_lite import Database
db = Database()
t = db.create_table("users", ["id","name","age"])
t.insert([1,"Alice","30"]); t.insert([2,"Bob","25"]); t.insert([3,"Charlie","35"])
_, rows = t.select(where=lambda r: int(r["age"]) > 28)
assert len(rows) == 2
_, rows2 = t.select(cols=["name"], order_by="name")
assert rows2[0][0] == "Alice"
assert t.update({"age": "31"}, where=lambda r: r["name"]=="Alice") == 1
assert t.delete(where=lambda r: r["name"]=="Bob") == 1
assert len(t.rows) == 2
print("SQL lite tests passed")