"""The Day 0 primer. Outputs are computed at build time."""


def sec(heading, text, code, cstyle=None):
    d = {"heading": heading, "text": text, "code": code}
    if cstyle: d["cStyleComparison"] = cstyle
    return d


def predict(prompt, code, wrong, explanation):
    return {"kind": "predict", "prompt": prompt, "code": code, "wrong": wrong, "explanation": explanation}


def fix(prompt, code, fixed, explanation):
    return {"kind": "fix", "prompt": prompt, "code": code, "fixedCode": fixed, "explanation": explanation}


MODULES = [
 {"id": 1, "title": "Your First Lines", "symbol": "text.alignleft", "badge": "Block Builder",
  "intro": "Python has no curly braces. Indentation decides what belongs together, and variables need no declaration.",
  "sections": [
   sec("Printing and comments", "`print(...)` shows values, separated by a space. Everything after `#` is a comment.", """
   # This line is ignored
   print("Hello")
   print("Two plus two is", 2 + 2)
   """, "No semicolons. One line is one statement."),
   sec("Variables and types", "A variable comes into being when you assign something to it. The *value* has a type, not the name. So the same name may later refer to something else.", """
   count = 3
   print(count, type(count))
   count = "three"
   print(count, type(count))
   """, "Swift: `var count = 3` fixes the type Int for good. Python has no `var`, `let` or `const`."),
   sec("Blocks: colon and indentation", "A line that opens a block ends with a colon. Everything that belongs to the block is indented by 4 spaces. The block ends where the indentation ends.", """
   temperature = 31
   if temperature > 30:
       print("hot")
       print("drink water")
   elif temperature > 15:
       print("pleasant")
   else:
       print("cold")
   print("done")
   """, "`{ }` becomes a colon plus indentation. `else if` is called `elif`."),
   sec("None", "`None` means “no value”. Check it with `is None`, not with `==`.", """
   result = None
   if result is None:
       print("nothing found yet")
   result = 0
   print(result is None)
   """, "Comparable to `nil` in Swift or `null` in C#. But every variable can be None; there are no optionals that must be unwrapped."),
   sec("Truthiness", "In an `if` every value counts as true or false. False are: `False`, `None`, `0`, `\"\"`, `[]`, `{}` and other empty containers. Everything else is true. `and`, `or` and `not` combine conditions.", """
   for value in [0, 7, "", "no", [], [0], None]:
       print(repr(value), bool(value))
   print(not [], True and False, True or False)
   """, "`&&`, `||` and `!` become `and`, `or` and `not`. `if items` replaces `if !items.isEmpty`."),
  ],
  "challenges": [
   predict("What does this print?", """
   x = 5
   if x > 10:
       print("A")
   print("B")
   """, ["A\nB", "Nothing", "A"], "Only the indented line belongs to the `if`. `print(\"B\")` always runs."),
   fix("This should print “empty”, but it does not even start. Repair it.", """
   items = []
   if not items
       print("empty")
   """, """
   items = []
   if not items:
       print("empty")
   """, "The colon at the end of the `if` line was missing."),
   predict("Watch out: which values are true?", """
   print(bool("False"), bool(0.0), bool([None]))
   """, ["False False False", "True False False", "False True True"], "A non-empty string is true, whatever it says. A list with one item is not empty either."),
  ]},
 {"id": 2, "title": "Strings", "symbol": "textformat", "badge": "String Slicer",
  "intro": "Strings are sequences of characters. You can read any part of them but never change them.",
  "sections": [
   sec("Creating and joining", "Single and double quotes mean the same. `+` joins, `*` repeats, `len` gives the length.", """
   name = "Ada"
   print("Hi " + name + "!")
   print("-" * 10)
   print(len(name))
   """, "There is no separate character type: one character is a string of length 1."),
   sec("f-strings", "Put an `f` in front of the quotes, and expressions in `{}` are inserted. After a colon you can give a format.", """
   price, n = 3.14159, 4
   print(f"{n} items cost {n * price:.2f}")
   print(f"{n:03d} {n:b}")
   """, "Swift: `\"\\(n) items\"`. C#: `$\"{n} items\"`."),
   sec("Index and slice", "`s[0]` is the first character and `s[-1]` the last. `s[a:b]` goes from a up to but not including b. A third number is the step: `s[::-1]` reverses.", """
   s = "python"
   print(s[0], s[-1])
   print(s[1:4], s[:2], s[2:])
   print(s[::2], s[::-1])
   """, "`s[1..<4]` in Swift, but without the detour through String.Index."),
   sec("Immutable", "`s[0] = \"J\"` is an error. Create a new string instead. Methods such as `replace` and `upper` also return a new one.", """
   s = "hello"
   t = "J" + s[1:]
   print(t, s)
   s.upper()
   print(s)
   s = s.upper()
   print(s)
   """),
   sec("split and join", "`split` turns text into a list, `join` turns a list into text. `join` belongs to the *separator*. For many parts, collect in a list and join at the end, which is much faster than `+=`.", """
   words = "red green blue".split()
   print(words)
   print(", ".join(words))
   print("".join(reversed("abc")))
   print("a" in "cat", "cat".find("t"), "42".isdigit())
   """, "`words.joined(separator: \", \")` in Swift: there the list comes first."),
  ],
  "challenges": [
   predict("What does this slice contain?", """
   s = "abcdef"
   print(s[1:-1])
   """, ["abcdef", "bcdef", "abcde"], "From index 1 up to but not including the last character."),
   fix("This should print “cat”, but it raises an error.", """
   s = "bat"
   s[0] = "c"
   print(s)
   """, """
   s = "bat"
   s = "c" + s[1:]
   print(s)
   """, "Strings cannot be changed. Build a new one from parts."),
   predict("Which text results?", """
   print("-".join(["a", "b", "c"]))
   """, ["-a-b-c", "a-b-c-", "abc"], "The separator stands only *between* the parts."),
  ]},
 {"id": 3, "title": "Lists", "symbol": "list.number", "badge": "List Keeper",
  "intro": "The list is the most important container: ordered, changeable, and as long as you like.",
  "sections": [
   sec("Reading and changing", "Index and slice work as with strings, but lists can be changed. A slice creates a new list.", """
   nums = [10, 20, 30, 40]
   nums[0] = 99
   print(nums, nums[-1], nums[1:3])
   print(len(nums), sum(nums), max(nums), 20 in nums)
   """, "Like a Swift array. `nums[-1]` replaces `nums.last!`, and an index outside raises an IndexError."),
   sec("append and pop", "`append` adds at the end and `pop` removes the last item and returns it. Both are O(1). `insert(0, x)` and `pop(0)` have to move everything and are O(n).", """
   stack = []
   stack.append("a")
   stack.append("b")
   print(stack.pop(), stack)
   stack.insert(0, "z")
   print(stack)
   stack += ["x", "y"]
   print(stack)
   """, "`append` and `removeLast()` in Swift."),
   sec("Sorting", "`sorted(a)` returns a new sorted list. `a.sort()` sorts in place and returns None. `key` takes a function that determines what to sort by; `lambda x: …` is a short function without a name.", """
   words = ["pear", "fig", "banana"]
   print(sorted(words))
   print(sorted(words, key=lambda w: len(w)))
   print(sorted(words, key=len, reverse=True))
   words.sort()
   print(words)
   """, "`words.sorted { $0.count < $1.count }` in Swift. Python takes a key per item, not a comparison of two."),
   sec("2D lists and their trap", "A grid is a list of rows. `[0] * n` is safe for one row. But `[[0] * n] * m` puts *the same* row in m times. Use a comprehension instead.", """
   m, n = 2, 3
   wrong = [[0] * n] * m
   wrong[0][0] = 7
   print("wrong", wrong)
   right = [[0] * n for _ in range(m)]
   right[0][0] = 7
   print("right", right)
   """, "`Array(repeating: row, count: m)` copies in Swift, because arrays are values there. In Python lists are references."),
  ],
  "challenges": [
   predict("What is the value of `result`?", """
   nums = [3, 1, 2]
   result = nums.sort()
   print(result)
   """, ["[1, 2, 3]", "[3, 1, 2]", "True"], "`sort()` changes the list and returns None. Use `sorted(nums)` if you need a result."),
   fix("Only the first row should get a 1. The output should be [[1, 0], [0, 0]].", """
   grid = [[0] * 2] * 2
   grid[0][0] = 1
   print(grid)
   """, """
   grid = [[0] * 2 for _ in range(2)]
   grid[0][0] = 1
   print(grid)
   """, "`* 2` around a list repeats the reference to the same row. The comprehension creates a new row each time."),
   predict("What is left in the list?", """
   a = [1, 2, 3, 4]
   a.pop()
   a.append(a.pop(0))
   print(a)
   """, ["[1, 2, 3]", "[4, 2, 3]", "[2, 3, 4, 1]"], "First the 4 goes. Then the 1 is taken from the front and appended at the end."),
  ]},
 {"id": 4, "title": "Tuples and Unpacking", "symbol": "square.split.2x1", "badge": "Unpacker",
  "intro": "Tuples are small, unchangeable groups. Together with unpacking they make Python code short.",
  "sections": [
   sec("Tuples", "Parentheses and commas make a tuple. It cannot be changed, and therefore it can be a dict key or be in a set. Tuples are compared item by item.", """
   point = (3, 4)
   print(point[0], len(point))
   print((1, 9) < (2, 0), (1, 2) < (1, 3))
   print({(0, 0), (0, 1)} == {(0, 1), (0, 0)})
   """, "Unlike in Swift, tuples can be used as dictionary keys here."),
   sec("Unpacking and swapping", "Several names on the left receive the items on the right. The right side is calculated completely first, so you can swap without a helper variable. `*rest` collects whatever is left.", """
   x, y = (3, 4)
   x, y = y, x
   print(x, y)
   first, *rest = [1, 2, 3, 4]
   print(first, rest)
   """, "`swap(&x, &y)` or `(x, y) = (y, x)` in Swift."),
   sec("range", "`range(n)` runs from 0 to n - 1. `range(a, b, step)` starts at a and stops before b.", """
   print(list(range(4)))
   print(list(range(2, 6)))
   print(list(range(5, 0, -2)))
   """, "`for (int i = 0; i < n; i++)` becomes `for i in range(n):`. In Swift `0..<n`."),
   sec("enumerate and zip", "`enumerate` supplies index and value, `zip` goes through several sequences in parallel and stops at the shortest.", """
   for i, ch in enumerate("ab"):
       print(i, ch)
   for name, age in zip(["Mia", "Tom"], [30, 25, 99]):
       print(name, age)
   """, "`\"ab\".enumerated()` and `zip(a, b)` exist in Swift too."),
  ],
  "challenges": [
   predict("Which values do a and b have?", """
   a, b = 1, 2
   a, b = b, a + b
   print(a, b)
   """, ["2 4", "1 3", "2 2"], "The right side is calculated with the old values: b = 2 and a + b = 3."),
   fix("This should print the numbers 1 to 5.", """
   print(list(range(1, 5)))
   """, """
   print(list(range(1, 6)))
   """, "The end of a range is not included."),
   predict("What does zip return?", """
   print(list(zip([1, 2, 3], "ab")))
   """, ["[(1, 'a'), (2, 'b'), (3, None)]", "[1, 'a', 2, 'b', 3]", "[(1, 2, 3), ('a', 'b')]"], "zip stops as soon as the shortest sequence ends."),
  ]},
 {"id": 5, "title": "Dicts and Sets", "symbol": "key.horizontal", "badge": "Key Master",
  "intro": "Dicts and sets find things in O(1). They are the most frequent tool in interview solutions.",
  "sections": [
   sec("Dict basics", "A dict maps keys to values. `d[key]` raises a KeyError if the key is missing, `d.get(key, default)` does not. `in` checks for the key.", """
   ages = {"Mia": 30, "Tom": 25}
   ages["Lea"] = 41
   print(ages["Mia"], ages.get("Max"), ages.get("Max", 0))
   print("Tom" in ages, len(ages))
   del ages["Tom"]
   print(ages)
   """, "In Swift `ages[\"Max\"]` returns an optional. In Python it raises an error, and `.get` is the safe version."),
   sec("Looping over a dict", "A `for` over a dict yields the keys. `items()` yields pairs and `values()` the values. The insertion order is preserved.", """
   stock = {"apple": 3, "pear": 0}
   for fruit, n in stock.items():
       print(fruit, n)
   print(list(stock), list(stock.values()))
   print(max(stock, key=stock.get))
   """, "Swift dictionaries have no fixed order; Python dicts do."),
   sec("Counting and grouping", "`get` with 0 is made for counting, and `setdefault` for grouping: it returns the existing value, or it stores the default first.", """
   counts = {}
   for ch in "banana":
       counts[ch] = counts.get(ch, 0) + 1
   print(counts)
   groups = {}
   for word in ["cat", "car", "dog"]:
       groups.setdefault(word[0], []).append(word)
   print(groups)
   """, "`counts[ch, default: 0] += 1` in Swift."),
   sec("Sets", "A set contains each value once. `add` inserts and `in` is O(1). `&`, `|` and `-` are intersection, union and difference. An empty set is `set()`, because `{}` is an empty dict.", """
   seen = set()
   seen.add(3)
   seen.add(3)
   print(seen, 3 in seen)
   a, b = {1, 2, 3}, {3, 4}
   print(a & b, a | b, a - b)
   print(len(set("banana")))
   """, "`a.intersection(b)` in Swift. `x in list` is O(n), `x in set` is O(1)."),
   sec("What can be a key?", "Keys must be unchangeable: numbers, strings and tuples work, lists do not.", """
   visited = {(0, 1): "yes"}
   print(visited[(0, 1)])
   try:
       visited[[0, 1]] = "no"
   except TypeError as error:
       print("TypeError:", error)
   """),
  ],
  "challenges": [
   predict("What does this print?", """
   d = {"a": 1}
   d["a"] = 5
   d["b"] = d.get("c", 7)
   print(d)
   """, ["{'a': 1, 'a': 5, 'b': 7}", "{'a': 5, 'b': None}", "{'a': 5, 'b': 7, 'c': 7}"], "A key exists only once, and `get` never inserts anything."),
   fix("Count the letters. Expected output: {'a': 2, 'b': 1}", """
   counts = {}
   for ch in "aba":
       counts[ch] += 1
   print(counts)
   """, """
   counts = {}
   for ch in "aba":
       counts[ch] = counts.get(ch, 0) + 1
   print(counts)
   """, "At the first occurrence the key does not exist yet. `get(ch, 0)` supplies the starting value."),
   predict("What type is this?", """
   x = {}
   print(type(x).__name__)
   """, ["set", "list", "NoneType"], "Empty braces are a dict. An empty set is written `set()`."),
  ]},
 {"id": 6, "title": "Functions", "symbol": "function", "badge": "Function Smith",
  "intro": "Functions are defined with `def`. Every solution in this course is a function in a class.",
  "sections": [
   sec("def and return", "Without `return` a function returns None. Several values can be returned as a tuple.", """
   def min_max(nums):
       return min(nums), max(nums)

   low, high = min_max([4, 1, 9])
   print(low, high)

   def silent():
       pass

   print(silent())
   """, "`func minMax(_ nums: [Int]) -> (Int, Int)` in Swift. `pass` is an empty body."),
   sec("Default values and names", "Parameters may have default values. When calling, you can give arguments by name, in any order.", """
   def greet(name, greeting="Hello", mark="!"):
       return f"{greeting}, {name}{mark}"

   print(greet("Ada"))
   print(greet("Ada", mark="?"))
   """, "In Swift argument names are part of the function. In Python they are optional when calling."),
   sec("Type hints", "Hints such as `nums: list[int]` and `-> int` help people and editors. Python does *not* check them. `Optional[X]` means “X or None” and is also written `X | None`.", """
   from typing import Optional

   def first(nums: list[int]) -> Optional[int]:
       return nums[0] if nums else None

   print(first([5, 6]), first([]))
   print(first("text"))
   """, "`Optional[int]` corresponds to `Int?` in Swift, but nobody forces you to unwrap it."),
   sec("Scope: nonlocal and global", "Inner functions can *read* outer variables. If they want to *assign* them, they need `nonlocal` (variable of the surrounding function) or `global` (variable of the file).", """
   def outer():
       count = 0

       def step():
           nonlocal count
           count += 1

       step()
       step()
       return count

   print(outer())
   """, "Swift closures may change outer variables without a keyword."),
   sec("Changing versus assigning", "A list that is passed is not copied. `items.append(…)` changes the caller's list and needs no `nonlocal`. `items = […]` only gives the local name a new list.", """
   def change(items):
       items.append(4)

   def replace(items):
       items = [0]

   nums = [1]
   change(nums)
   replace(nums)
   print(nums)
   """, "Like passing a class instance in Swift. Arrays there are values and need `inout`."),
  ],
  "challenges": [
   predict("What does this print?", """
   def f(x):
       x * 2

   print(f(4))
   """, ["8", "4", "Nothing"], "There is no `return`, so the result is None."),
   fix("The counter should be 2 at the end, but an UnboundLocalError occurs.", """
   def run():
       total = 0

       def add():
           total += 1

       add()
       add()
       return total

   print(run())
   """, """
   def run():
       total = 0

       def add():
           nonlocal total
           total += 1

       add()
       add()
       return total

   print(run())
   """, "Because of the assignment Python considers `total` local. `nonlocal` refers to the outer variable."),
   predict("How long is the list afterwards?", """
   def grow(items):
       items.append(1)
       items = []
       items.append(2)

   a = []
   grow(a)
   print(a)
   """, ["[]", "[2]", "[1, 2]"], "The first append changes the caller's list. After that the local name refers to a new list."),
  ]},
 {"id": 7, "title": "Loops and Comprehensions", "symbol": "repeat", "badge": "Loop Runner",
  "intro": "`for` goes through the items of a container, `while` runs as long as a condition is true.",
  "sections": [
   sec("for, break, continue", "`for x in items` yields the items themselves. `break` ends the loop, `continue` goes on to the next item.", """
   for n in [3, 8, 5, 12, 7]:
       if n % 2 == 1:
           continue
       if n > 10:
           break
       print(n)
   """, "There is no counting loop as in C. Use `range` or `enumerate` if you need the index."),
   sec("while", "Good for pointers that move towards each other. Python has no `++`; write `+= 1`.", """
   left, right = 0, 5
   while left < right:
       print(left, right)
       left += 1
       right -= 2
   """, "`i++` does not exist in Python. There is no `do … while` either; use `while True` with `break`."),
   sec("for … else", "The `else` after a loop runs only if the loop was *not* ended by `break`. Read it as “not found”.", """
   for target in (4, 9):
       for n in [2, 4, 6]:
           if n == target:
               print(target, "found")
               break
       else:
           print(target, "not found")
   """, "There is nothing like it in Swift or C#. You would use a flag there."),
   sec("Comprehensions", "They build a list, a set or a dict in one line: first the expression, then `for`, then an optional `if`.", """
   nums = [1, 2, 3, 4]
   print([n * n for n in nums])
   print([n for n in nums if n % 2 == 0])
   print({n: n * n for n in nums if n > 2})
   print({len(w) for w in ["a", "bb", "cc"]})
   print([[r * c for c in range(3)] for r in range(2)])
   """, "`nums.filter { $0 % 2 == 0 }.map { $0 * $0 }` is `[n * n for n in nums if n % 2 == 0]`."),
   sec("any, all, sum", "`any` is true if at least one is true, `all` if every one is. Without square brackets a *generator* is created: it calculates the items one by one and stops as early as possible.", """
   nums = [2, 4, 7]
   print(any(n > 6 for n in nums), all(n % 2 == 0 for n in nums))
   print(sum(n * n for n in nums))
   print(any([]), all([]))
   """, "`nums.contains { $0 > 6 }` and `nums.allSatisfy { … }` in Swift."),
  ],
  "challenges": [
   predict("What does the list contain?", """
   print([x * 2 for x in range(5) if x % 2])
   """, ["[0, 4, 8]", "[2, 6, 10]", "[1, 3]"], "`x % 2` is 1 (true) for odd numbers: 1 and 3. They are doubled."),
   fix("This should print “no even number”. Where does the else belong?", """
   for n in [1, 3, 5]:
       if n % 2 == 0:
           print("found")
           break
       else:
           print("no even number")
   """, """
   for n in [1, 3, 5]:
       if n % 2 == 0:
           print("found")
           break
   else:
       print("no even number")
   """, "The `else` must be at the level of `for`. Otherwise it belongs to the `if` and prints three times."),
   predict("What does this print?", """
   n = 10
   while n > 1:
       n //= 2
   print(n)
   """, ["0", "2", "5"], "10, 5, 2, 1. At 1 the condition is false."),
  ]},
 {"id": 8, "title": "The Standard Library", "symbol": "shippingbox", "badge": "Toolbox Owner",
  "intro": "Five modules cover almost everything you need for algorithms.",
  "sections": [
   sec("Counter and defaultdict", "`Counter` counts everything in a sequence. `defaultdict(list)` creates a missing value by itself. The argument is the *function* that creates the default value, so without parentheses.", """
   from collections import Counter, defaultdict

   c = Counter("banana")
   print(c["a"], c["x"], c.most_common(1))
   groups = defaultdict(list)
   groups["fruit"].append("fig")
   print(dict(groups))
   """, "`dict[key, default: []].append(x)` in Swift."),
   sec("deque", "A queue with O(1) at both ends: `append`, `appendleft`, `pop`, `popleft`. Use it for BFS, because `list.pop(0)` is O(n).", """
   from collections import deque

   q = deque([1, 2])
   q.append(3)
   q.appendleft(0)
   print(q.popleft(), q.pop(), list(q))
   """, "`Deque` comes with the swift-collections package, not with the standard library."),
   sec("heapq", "A heap gives the *smallest* item in O(log n). It works on an ordinary list. For the largest item store negative numbers. Tuples are compared by their first item.", """
   import heapq

   h = [5, 1, 8]
   heapq.heapify(h)
   heapq.heappush(h, 0)
   print(heapq.heappop(h), h[0])
   largest = [-n for n in [5, 1, 8]]
   heapq.heapify(largest)
   print(-heapq.heappop(largest))
   """, "C# has `PriorityQueue<T, P>`. In Python the functions belong to the module, not to the list."),
   sec("bisect", "Binary search in a sorted list. `bisect_left` gives the position *before* equal values, `bisect_right` the one *behind* them.", """
   from bisect import bisect_left, bisect_right

   a = [1, 3, 3, 7]
   print(bisect_left(a, 3), bisect_right(a, 3), bisect_left(a, 5))
   """),
   sec("Infinity and division", "`float(\"inf\")` or `math.inf` is larger than any number. `/` always gives a float. `//` rounds *down*, and `%` matches it, so the remainder is never negative for a positive divisor.", """
   import math

   print(min(math.inf, 5), float("-inf") < -10 ** 100)
   print(7 / 2, 7 // 2, 7 % 2)
   print(-7 // 2, -7 % 2, int(-7 / 2))
   """, "In Swift and C# -7 / 2 is -3 and -7 % 2 is -1, because they round towards zero. `int(a / b)` does the same in Python."),
  ],
  "challenges": [
   predict("Pay attention to the sign.", """
   print(-5 // 2, 5 // 2)
   """, ["-2 2", "-2.5 2.5", "-3 3"], "`//` rounds down: -2.5 becomes -3."),
   fix("The largest number should come out: 9.", """
   import heapq
   h = [4, 9, 2]
   heapq.heapify(h)
   print(heapq.heappop(h))
   """, """
   import heapq
   h = [-n for n in [4, 9, 2]]
   heapq.heapify(h)
   print(-heapq.heappop(h))
   """, "heapq always gives the smallest item. With negative values the largest one becomes the smallest."),
   predict("What remains in the queue?", """
   from collections import deque
   q = deque("abc")
   q.append(q.popleft())
   print("".join(q))
   """, ["abc", "cab", "bc"], "The a is removed from the front and appended at the end."),
  ]},
 {"id": 9, "title": "Classes and Recursion", "symbol": "point.3.connected.trianglepath.dotted", "badge": "Recursion Rider",
  "intro": "Linked lists and trees consist of small objects. Recursion is the natural way to walk through them.",
  "sections": [
   sec("Classes", "`__init__` is the constructor. `self` is the object itself and is the first parameter of every method. Attributes come into being when they are assigned.", """
   class Counter:
       def __init__(self, start=0):
           self.value = start

       def step(self):
           self.value += 1
           return self.value

   c = Counter(5)
   c.step()
   print(c.step(), c.value)
   """, "`self` must be written out both as a parameter and when accessing attributes. There is no `new`."),
   sec("Dunder methods", "Methods with double underscores plug into the language: `__repr__` for printing, `__eq__` for `==`, `__lt__` for sorting and heaps, `__len__` for `len`.", """
   class Box:
       def __init__(self, size):
           self.size = size

       def __lt__(self, other):
           return self.size < other.size

       def __repr__(self):
           return f"Box({self.size})"

   print(sorted([Box(3), Box(1)]))
   """, "Swift uses protocols: `Comparable`, `CustomStringConvertible`."),
   sec("ListNode and TreeNode", "These two classes are defined for you in the lessons. A node holds a value and references to others. None marks the end.", """
   class ListNode:
       def __init__(self, val=0, next=None):
           self.val = val
           self.next = next

   head = ListNode(1, ListNode(2, ListNode(3)))
   node = head
   while node:
       print(node.val, end=" ")
       node = node.next
   print()
   """, "`while node:` works because an object is true and None is false. `while let node` in Swift."),
   sec("Recursion", "A function calls itself with a smaller problem. There must be a *base case* that ends it. Trust that the smaller call works, and only combine the results.", """
   def total(nums):
       if not nums:
           return 0
       return nums[0] + total(nums[1:])

   print(total([1, 2, 3]))

   def countdown(n):
       if n == 0:
           return
       print(n, end=" ")
       countdown(n - 1)

   countdown(3)
   print()
   """, "Python stops at a depth of about 1,000 calls with a RecursionError. The lessons raise this limit."),
   sec("@cache", "`@cache` in front of a function remembers all results. This turns exponential recursion into a fast one. The arguments must be hashable. `lru_cache(maxsize=None)` is the older notation.", """
   from functools import cache

   @cache
   def fib(n):
       return n if n < 2 else fib(n - 1) + fib(n - 2)

   print(fib(50))
   """, "A decorator (`@…`) wraps a function, similar to a property wrapper in Swift."),
  ],
  "challenges": [
   predict("What is the result?", """
   def f(n):
       if n <= 1:
           return 1
       return n * f(n - 1)

   print(f(4))
   """, ["10", "4", "12"], "4 · 3 · 2 · 1 = 24, the factorial."),
   fix("This class should print 3. What is missing?", """
   class Adder:
       def __init__(self, n):
           self.n = n

       def add(x):
           return self.n + x

   print(Adder(1).add(2))
   """, """
   class Adder:
       def __init__(self, n):
           self.n = n

       def add(self, x):
           return self.n + x

   print(Adder(1).add(2))
   """, "Every method needs `self` as its first parameter."),
   predict("In which order are the numbers printed?", """
   def walk(n):
       if n == 0:
           return
       walk(n - 1)
       print(n, end=" ")

   walk(3)
   """, ["3 2 1 ", "0 1 2 3 ", "3 3 3 "], "`print` comes after the recursive call. So the deepest call prints first."),
  ]},
 {"id": 10, "title": "Traps", "symbol": "exclamationmark.triangle", "badge": "Trap Spotter",
  "intro": "These mistakes happen to everyone who comes from another language. Know them, and you will save hours.",
  "sections": [
   sec("Aliasing", "`b = a` does not copy a list. Both names refer to the same object. `is` checks for the same object, `==` for equal contents.", """
   a = [1, 2]
   b = a
   c = a[:]
   b.append(3)
   print(a, c)
   print(a is b, a is c, [1] == [1], [1] is [1])
   """, "Swift arrays behave like values. In Python only numbers, strings and tuples feel that way, because they cannot be changed."),
   sec("Shallow and deep copies", "`a[:]`, `a.copy()` and `list(a)` copy only the outer level. Inner lists are shared. `copy.deepcopy` copies everything.", """
   import copy

   grid = [[1, 2], [3, 4]]
   shallow = grid[:]
   deep = copy.deepcopy(grid)
   grid[0][0] = 99
   print(shallow[0][0], deep[0][0])
   """, "For a grid of numbers `[row[:] for row in grid]` is enough and faster."),
   sec("Changing while looping", "If you remove items from a list while looping over it, the loop skips some. With a dict it even raises an error. Loop over a copy or build a new list.", """
   nums = [1, 2, 2, 3]
   for n in nums:
       if n == 2:
           nums.remove(n)
   print("wrong:", nums)
   nums = [1, 2, 2, 3]
   nums = [n for n in nums if n != 2]
   print("right:", nums)
   """, "In Swift the loop runs over a copy of the array. C# raises an exception."),
   sec("Mutable default values", "A default value is created only *once*, when the function is defined. A list as a default is therefore shared by all calls. Use None and create the list inside.", """
   def wrong(x, items=[]):
       items.append(x)
       return items

   def right(x, items=None):
       if items is None:
           items = []
       items.append(x)
       return items

   print(wrong(1), wrong(2))
   print(right(1), right(2))
   """, "Swift evaluates default values anew at each call."),
   sec("Saving a list in the result", "In backtracking you change one `path` all the time. If you save it without copying, every entry in the result shows the same, final list.", """
   path, wrong, right = [], [], []
   for n in [1, 2]:
       path.append(n)
       wrong.append(path)
       right.append(path[:])
   print(wrong)
   print(right)
   """),
  ],
  "challenges": [
   predict("What does a contain?", """
   a = [1, 2, 3]
   b = a
   b[0] = 9
   print(a)
   """, ["[1, 2, 3]", "[9]", "[1, 2, 3, 9]"], "a and b are two names for the same list."),
   fix("Each call should start with an empty list. Expected output: [1] [2]", """
   def collect(x, out=[]):
       out.append(x)
       return out

   print(collect(1), collect(2))
   """, """
   def collect(x, out=None):
       if out is None:
           out = []
       out.append(x)
       return out

   print(collect(1), collect(2))
   """, "The default list is created only once and shared by all calls."),
   predict("Is the inner list copied?", """
   a = [[1], [2]]
   b = a.copy()
   b[0].append(5)
   b.append([3])
   print(a)
   """, ["[[1], [2]]", "[[1, 5], [2], [3]]", "[[1], [2], [3]]"], "The outer list is new, so the third entry is missing in a. The inner lists are shared, so the 5 is visible in a."),
  ]},
]
