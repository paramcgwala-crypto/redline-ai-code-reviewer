"""30 planted bugs + 10 clean snippets. Prints bugs caught and false alarms."""
import reviewer

# (code, buggy line). ';;' separates lines.
BUGS = [
("def last(a):;;    return a[len(a)]",2),
("def avg(a):;;    return sum(a) / len(a) if a is not None else 0",2),
("def add(x, items=[]):;;    items.append(x);;    return items",1),
("def total(a):;;    s = 0;;    for i in range(1, len(a)):;;        s += a[i];;    return s",3),
("def find(db, name):;;    q = \"SELECT * FROM u WHERE name='\" + name + \"'\";;    return db.execute(q)",2),
("import os;;def ping(host):;;    os.system('ping ' + host)",3),
("def read(p):;;    f = open(p);;    return f.read()",2),
("def is_adult(age):;;    return age > 18  # 18 and above are adults",2),
("def run(s):;;    return eval(input(s))",2),
("def clean(a):;;    for x in a:;;        if x < 0:;;            a.remove(x);;    return a",4),
("import hashlib;;def store(pw):;;    return hashlib.md5(pw.encode()).hexdigest()",3),
("def get(d, k):;;    if k in d:;;        return d[k];;    return d[k]",4),
("def fact(n):;;    return n * fact(n - 1)",2),
("def same(a, b):;;    return a is b  # compare two strings by value",2),
("def save(x):;;    try:;;        x.save();;    except Exception:;;        pass",5),
("def pages(total, size):;;    return total // size  # include the last partial page",2),
("import pickle;;def load(request):;;    return pickle.loads(request.body)",3),
("def makers():;;    return [lambda: i for i in range(3)]  # returns 0, 1, 2",2),
("def half(a):;;    return a[len(a) / 2]",2),
("def can_edit(u):;;    return u.role == 'admin' or 'owner'",2),
("def largest(a):;;    best = 0  # a may be all negative;;    for x in a:;;        best = max(best, x);;    return best",2),
("def path(name):;;    return open('/srv/files/' + name).read()  # name from URL",2),
("def inc(c, lock):;;    lock.acquire();;    c.n += 1",2),
("def order(a):;;    a = a.sort();;    return a[0]",2),
("def money(a, b):;;    return a + b == 0.3  # float amounts",2),
("def top3(a):;;    return sorted(a)[:3]  # three largest",2),
("import requests;;def get(u):;;    return requests.get(u, verify=False)",3),
("async def main(job):;;    job.run_async()  # coroutine, result needed;;    return True",2),
("import random;;def reset_token():;;    return str(random.randint(0, 999999))",3),
("def parse(s):;;    n = int(s);;    if n is None:;;        return 0  # for bad input;;    return n",2),
]
CLEAN = [
"def add(a, b):;;    return a + b",
"def read(p):;;    with open(p) as f:;;        return f.read()",
"def avg(a):;;    return sum(a) / len(a) if a else 0",
"def find(db, n):;;    return db.execute('SELECT * FROM u WHERE name=?', (n,))",
"def add(x, items=None):;;    items = [] if items is None else items;;    items.append(x);;    return items",
"def last(a):;;    return a[-1] if a else None",
"def pages(t, size):;;    return (t + size - 1) // size",
"import secrets;;def token():;;    return secrets.token_urlsafe(32)",
"def inc(c, lock):;;    with lock:;;        c.n += 1",
"def evens(a):;;    return [x for x in a if x % 2 == 0]",
]

def diff(code):
    lines = code.split(";;")
    return f"--- a/x.py\n+++ b/x.py\n@@ -0,0 +1,{len(lines)} @@\n" + "\n".join("+" + l for l in lines)

if __name__ == "__main__":
    caught = false = 0
    for i, (code, line) in enumerate(BUGS, 1):
        found = reviewer.review(diff(code))["findings"]
        ok = any(abs(f["line"] - line) <= 1 for f in found)
        caught += ok
        false += sum(abs(f["line"] - line) > 1 for f in found)
        print(f"bug {i:2}: {'caught' if ok else 'MISSED'}")
        for f in found:
            if abs(f["line"] - line) > 1:
                print("   extra alarm, line", f["line"], "-", f["title"])
    for code in CLEAN:
        for f in reviewer.review(diff(code))["findings"]:
            false += 1
            print("   clean code pe alarm:", code.replace(";;", " | "), "->", f["title"])
    print(f"\nBugs caught: {caught}/{len(BUGS)}\nFalse alarms (manually verify): {false}")
