from dsl import *

problem(20, mins=20, pre=["217"], badge="list as a stack",
  tool="""A plain list is Python's stack: `append(x)` pushes, `pop()` removes and returns the last item, `stack[-1]` peeks at it.
  `pop()` on an empty list raises IndexError, so test `if stack:` first.""",
  warm="""
  stack = []
  stack.append("(")
  stack.append("[")
  print(stack[-1], stack.pop(), stack)
  print(bool([]), bool(["("]))
  """,
  swift="`stack[-1]` is `stack.last!` and `stack.pop()` is `removeLast()`. An empty list counts as False, so there is no `.isEmpty`.",
  desc="""The string `s` contains only the brackets `()[]{}`. Return `True` if every opening bracket is closed by the same type of bracket and in the right order.""",
  cons=["1 ≤ len(s) ≤ 10,000", "Only the six bracket characters"],
  quiz=["`s = \"((\"`: every character is a valid opener. What should be returned?", "False, because brackets are left open", "True, because nothing mismatched", "It should raise an error", "Finding no mismatch is not enough. At the end, no opener may still be waiting."],
  hints=["A closing bracket always belongs to the most recent bracket that is still open. Which structure hands back the most recent item?",
    "Push openers on a stack. For each closer, the top of the stack must be its partner. At the end the stack must be empty.",
    """```
    partner = {")": "(", "]": "[", "}": "{"}
    for ch in s:
        if ch is a closer:
            if the stack is empty or its top is not the partner: return False
            pop
        else: push ch
    return whether the stack is empty
    ```
    `if ch in partner` tests for a closer. `not stack` is True when it is empty."""],
  brute="""
  class Solution:
      def isValid(self, s: str) -> bool:
          size = -1
          while size != len(s):
              size = len(s)
              for pair in ("()", "[]", "{}"):
                  s = s.replace(pair, "")
          return s == ""
  """, slow="Deletes innermost pairs again and again. Deep nesting makes it O(n²).",
  best="""
  class Solution:
      def isValid(self, s: str) -> bool:
          partner = «{")": "(", "]": "[", "}": "{"}¦dict from closer to its opener»
          stack = []
          for ch in s:
              if ch in partner:  # `in` on a dict checks keys, so this means "is a closer"
                  if «not stack or stack[-1] != partner[ch]¦nothing open, or the wrong type on top?»:
                      return False
                  stack.pop()
              else:
                  «stack.append(ch)¦remember the opener»
          return «not stack¦True only if nothing is left open»
  """,
  idiom="""The dict replaces three `if` branches, and `not stack` reads better than `len(stack) == 0`.""",
  time="O(n)", space="O(n)", big="Each bracket is pushed and popped at most once. A string of only openers fills the stack.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="The most recent open item must close first: use a stack.",
  vis=[(["{[]}"], True, "The inner pair closes before the outer one."), (["(]"], False, "] cannot close (."), (["([)]"], False, "Each type balances, but the order is wrong.")],
  hid=[("one opener", ["("]), ("one closer", ["]"]), ("left open", ["(("]), ("side by side", ["()[]{}"]), ("closer comes first", [")("]), ("extra closer", ["())"]), ("deep nesting", "['(' * 5000 + ')' * 5000]")])

@viz(20, "Matching with a stack")
def _(v):
    s, st_ = "{[]()", []; partner = {")": "(", "]": "[", "}": "{"}
    v("Openers wait on the stack. The newest one must be closed first.", arr(s, "s"), stack("stack", st_))
    for i, ch in enumerate(s):
        if ch in partner:
            v(f"'{ch}' needs '{partner[ch]}' on top, and it is there. Pop it.", arr(s, "s", on=[i], done=range(i), i=i), stack("stack", st_, on=[len(st_) - 1])); st_.pop()
        else:
            st_.append(ch); v(f"'{ch}' opens something, so push it.", arr(s, "s", on=[i], done=range(i), i=i), stack("stack", st_, on=[len(st_) - 1]))
    v("The string ended but '{' is still waiting. The stack is not empty, so return False.", arr(s, "s", done=range(5)), stack("stack", st_, on=[0]))

problem(155, mins=30, pre=["20", "Primer 9: Classes"], badge="class & self",
  tool="""A class groups data with methods. `__init__` runs when you create an object and `self` is that object. Every method lists `self` first and stores data as `self.name`.
  Forgetting `self.` creates a local variable that disappears when the method ends.""",
  warm="""
  class Counter2:
      def __init__(self):
          self.n = 0
      def bump(self):
          self.n += 1
  c = Counter2()
  c.bump()
  c.bump()
  print(c.n)
  """,
  swift="`__init__` is `init`, and `self` is required everywhere, in the parameter list and on every access. There is no `new` keyword.",
  desc="""Build a stack class `MinStack` with `push(val)`, `pop()`, `top()` (read the newest value) and `getMin()` (read the smallest value currently stored). Every operation must run in O(1).""",
  cons=["pop, top and getMin are only called on a non-empty stack", "Up to 30,000 calls", "Values may repeat"],
  quiz=["You push 2, push 2, then pop. What must getMin return?", "2, because one 2 is still stored", "Nothing, because the minimum was removed", "Infinity", "Equal minimums must be recorded separately, or the first pop erases both."],
  kind="design", cls="MinStack",
  hints=["When you pop, the minimum must go back to what it was before the push. What if every item remembered the minimum at its own time?",
    "Store pairs: the value and the smallest value in the stack up to that point. The top pair always knows the current minimum.",
    """```
    push(val): smallest = min(val, previous minimum if there is one)
               append (val, smallest)
    pop():     remove the last pair
    top():     first part of the last pair
    getMin():  second part of the last pair
    ```
    Tuples such as `(val, smallest)` are read with `[0]` and `[1]`."""],
  brute="""
  class MinStack:
      def __init__(self):
          self.items = []

      def push(self, val: int) -> None:
          self.items.append(val)

      def pop(self) -> None:
          self.items.pop()

      def top(self) -> int:
          return self.items[-1]

      def getMin(self) -> int:
          return min(self.items)
  """, slow="`min(self.items)` scans the whole stack on every call.",
  best="""
  class MinStack:
      def __init__(self):
          self.stack = []  # pairs (value, smallest value up to here)

      def push(self, val: int) -> None:
          smallest = val
          if self.stack:
              smallest = «min(val, self.stack[-1][1])¦compare with the minimum so far»  # [-1] is the top pair, [1] its minimum
          self.stack.append(«(val, smallest)¦store both as a tuple»)

      def pop(self) -> None:
          «self.stack.pop()¦removes the value and its minimum together»

      def top(self) -> int:
          return self.stack[-1][0]

      def getMin(self) -> int:
          return «self.stack[-1][1]¦the minimum kept in the top pair»
  """,
  idiom="""Tuples let two values travel together without another class. Because each pair carries its own history, `pop` needs no repair work.""",
  time="O(1) per call", space="O(n)", big="Every method touches only the last item. Each stored value carries one extra number.",
  wrong=[("O(n) per call", "O(1)"), ("O(log n) per call", "O(n)"), ("O(1) per call", "O(1)")],
  take="Need an aggregate that survives pops? Store it alongside every stack item.",
  vis=[([["MinStack", "push", "push", "getMin", "pop", "getMin", "top"], [[], [5], [2], [], [], [], []]], [None, None, None, 2, None, 5, 5], "After removing 2 the minimum returns to 5."), ([["MinStack", "push", "push", "pop", "getMin"], [[], [2], [2], [], []]], [None, None, None, None, 2], "One of two equal minimums is still there.")],
  hid=[("single value", [["MinStack", "push", "top", "getMin"], [[], [-3], [], []]]), ("decreasing", [["MinStack", "push", "push", "push", "getMin", "pop", "getMin", "pop", "getMin"], [[], [3], [2], [1], [], [], [], [], []]]), ("increasing", [["MinStack", "push", "push", "push", "getMin", "top"], [[], [1], [2], [3], [], []]]), ("empty and refill", [["MinStack", "push", "pop", "push", "getMin"], [[], [1], [], [9], []]]), ("extreme values", [["MinStack", "push", "push", "getMin", "top"], [[], [2147483647], [-2147483648], [], []]]), ("many calls", "[['MinStack'] + ['push'] * 12000 + ['getMin'] * 12000, [[]] + [[i] for i in range(12000)] + [[] for _ in range(12000)]]")])

@viz(155, "Each item remembers its minimum")
def _(v):
    s = []
    v("Every stack item is a pair: (value, smallest value so far).", stack("stack", s), var(getMin="-"))
    for x in [5, 7, 2]:
        m = min(x, s[-1][1]) if s else x; s.append((x, m))
        v(f"Push {x}. The smallest so far is {m}, so store the pair ({x}, {m}).", stack("stack", s, on=[len(s) - 1]), var(top=x, getMin=m))
    s.pop()
    v("Pop removes (2, 2). The pair below already knows that the minimum is 5, so nothing is recalculated.", stack("stack", s, on=[len(s) - 1]), var(top=s[-1][0], getMin=s[-1][1]))

problem(150, mins=25, pre=["20"], badge="int(a / b)",
  tool="""Python has two divisions: `/` always gives a float and `//` rounds *down*, so `-7 // 2` is -4. To cut toward zero as C and Swift do, write `int(-7 / 2)`, which is -3.
  When popping two operands, the first pop is the *right* one.""",
  warm="""
  print(7 // 2, -7 // 2)
  print(int(-7 / 2))
  print(int("-12") + 2)
  """,
  swift="Swift's `/` on Ints cuts toward zero (-7 / 2 is -3). Python's `//` gives -4. This difference causes many bugs.",
  desc="""`tokens` is an arithmetic expression in postfix order, where each operator follows its two operands: `["2", "3", "+"]` means 2 + 3. Operators are `+ - * /`. Division drops the fraction (cuts toward zero). Return the result.""",
  cons=["1 ≤ len(tokens) ≤ 10,000", "The expression is always valid", "No division by zero", "Numbers may be negative, such as \"-11\""],
  quiz=["What is `[\"3\", \"8\", \"-\"]`?", "-5", "5", "11", "The left operand comes first: 3 - 8. The first pop returns 8, which is the right operand."],
  hints=["An operator always applies to the two most recent results.",
    "Push numbers. At an operator, pop two values, combine them and push the result. One value is left at the end.",
    """```
    for token in tokens:
        if it is an operator:
            right = pop, left = pop
            push the result of left OP right
        else: push int(token)
    return the only value left
    ```
    For division use `int(left / right)`."""],
  brute="""
  class Solution:
      def evalRPN(self, tokens: list[str]) -> int:
          items = list(tokens)
          while len(items) > 1:
              i = next(k for k, t in enumerate(items) if t in ("+", "-", "*", "/"))
              a, b, op = int(items[i - 2]), int(items[i - 1]), items[i]
              if op == "+":
                  value = a + b
              elif op == "-":
                  value = a - b
              elif op == "*":
                  value = a * b
              else:
                  value = abs(a) // abs(b) * (1 if (a >= 0) == (b >= 0) else -1)
              items[i - 2 : i + 1] = [str(value)]
          return int(items[0])
  """, slow="Finds the first operator, rewrites the list and starts again from the beginning.",
  best="""
  class Solution:
      def evalRPN(self, tokens: list[str]) -> int:
          stack = []
          for token in tokens:
              if token not in {"+", "-", "*", "/"}:
                  stack.append(«int(token)¦text to number»)  # int("-11") handles the sign
                  continue
              right = «stack.pop()¦the operand pushed last»
              left = stack.pop()
              if token == "+":
                  stack.append(left + right)
              elif token == "-":
                  stack.append(«left - right¦order matters here»)
              elif token == "*":
                  stack.append(left * right)
              else:
                  stack.append(«int(left / right)¦divide, then cut toward zero»)  # // would round -7/2 to -4
          return «stack[0]¦the single value left»
  """,
  idiom="""Testing against a set of operators avoids `isdigit()`, which returns False for "-11". Handling numbers first with `continue` keeps the operator branch flat.""",
  time="O(n)", space="O(n)", big="Each token causes a constant number of pushes and pops. The stack holds at most about half of the tokens.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Operators act on the latest results: evaluate with a stack, and pop the right operand first.",
  vis=[([["2", "3", "+", "4", "*"]], 20, "(2 + 3) × 4."), ([["3", "8", "-"]], -5, "3 - 8, not 8 - 3."), ([["-7", "2", "/"]], -3, "-3.5 cut toward zero.")],
  hid=[("single number", [["42"]]), ("negative number", [["-11"]]), ("small negative quotient", [["1", "-3", "/"]]), ("nested", [["5", "1", "2", "+", "4", "*", "+", "3", "-"]]), ("long mix", [["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]]), ("division order", [["2", "9", "/"]]), ("large input", "[['1'] * 5000 + ['+'] * 4999]")])

@viz(150, "Numbers wait, operators combine")
def _(v):
    t, s = ["2", "3", "+", "4", "*"], []
    for i, x in enumerate(t):
        if x in "+-*/":
            r, l = s.pop(), s.pop(); val = l + r if x == "+" else l * r
            v(f"'{x}' takes the two newest values: {l} {x} {r} = {val}. Push the result back.", arr(t, "tokens", on=[i], done=range(i), i=i), stack("stack", s + [val], on=[len(s)]), var(left=l, right=r)); s.append(val)
        else:
            s.append(int(x)); v(f"{x} is a number, so push it and wait for an operator.", arr(t, "tokens", on=[i], done=range(i), i=i), stack("stack", s, on=[len(s) - 1]))
    v("The one value left is the answer.", arr(t, "tokens", done=range(5)), stack("stack", s, on=[0]))

problem(739, mins=30, pre=["20", "239"], badge="while stack and …",
  tool="""`and` stops at the first False value. In `while stack and temps[stack[-1]] < t:` the second half is never evaluated when the stack is empty, so there is no IndexError.
  The order matters: put the safety check first.""",
  warm="""
  stack = [4, 2]
  while stack and stack[-1] < 9:
      stack.pop()
  print(stack)
  """,
  swift="Short-circuit `&&` works the same way. Python writes the word `and`.",
  desc="""`temperatures[i]` is the temperature on day i. For every day, return how many days you must wait for a warmer one, or 0 if no warmer day follows.""",
  cons=["1 ≤ len(temperatures) ≤ 100,000", "30 ≤ temperature ≤ 100"],
  quiz=["`[50, 50, 60]`: what is the answer for day 0?", "2, because an equal temperature is not warmer", "1, because the next day is at least as warm", "0", "Only strictly higher counts, so day 0 waits for the 60."],
  hints=["Think of each day as a question waiting for an answer. One warm day can answer several waiting days at once. Which gets answered first?",
    "Keep a stack of days that are still waiting. Their temperatures never increase from bottom to top. A new day answers every waiting day on top that is colder.",
    """```
    answer = zeros; stack of indexes
    for i, t in enumerate(temperatures):
        while the stack is not empty and the day on top is colder than t:
            j = pop
            answer[j] = i - j
        push i
    ```
    Days still on the stack at the end keep their 0."""],
  brute="""
  class Solution:
      def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
          n = len(temperatures)
          answer = []
          for i in range(n):
              wait = 0
              for j in range(i + 1, n):
                  if temperatures[j] > temperatures[i]:
                      wait = j - i
                      break
              answer.append(wait)
          return answer
  """, slow="In a long cooling period every day looks through all the days after it.",
  best="""
  class Solution:
      def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
          answer = «[0] * len(temperatures)¦a zero for every day»
          waiting = []  # indexes of days without an answer yet, never getting warmer
          for i, t in enumerate(temperatures):
              while waiting and «temperatures[waiting[-1]] < t¦is the newest waiting day colder?»:
                  j = «waiting.pop()¦this day has its answer now»
                  answer[j] = «i - j¦days between them»
              «waiting.append(i)¦today starts waiting»
          return answer
  """,
  idiom="""Storing indexes instead of temperatures gives both facts: `temperatures[j]` for comparing and `i - j` for the distance. This is called a monotonic stack.""",
  time="O(n)", space="O(n)", big="The while loop looks nested, but each day is pushed once and popped at most once, so at most 2n steps in total.",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n)", "O(1)")],
  take="“Next greater element”: a stack of unanswered indexes, popped when something larger arrives.",
  vis=[([[70, 68, 65, 72, 71]], [3, 2, 1, 0, 0], "The 72 on day 3 answers three earlier days."), ([[50, 50, 60]], [2, 1, 0], "Equal is not warmer."), ([[90, 80, 70]], [0, 0, 0], "It never gets warmer.")],
  hid=[("one day", [[55]]), ("warming", [[30, 40, 50]]), ("all equal", [[60, 60, 60]]), ("zigzag", [[70, 60, 75, 55, 80]]), ("warm at the end", [[40, 39, 38, 100]]), ("mixed", [[73, 74, 75, 71, 69, 72, 76, 73]]), ("large, never warmer", "[[100] * 50000]")])

@viz(739, "Days waiting for a warmer one")
def _(v):
    t = [70, 68, 65, 72, 71]; a, w = [0] * 5, []
    v("The stack holds days that have not found a warmer day.", arr(t, "temperatures"), stack("waiting (day)", w), arr(a, "answer"))
    for i, x in enumerate(t):
        while w and t[w[-1]] < x:
            j = w.pop(); a[j] = i - j
            v(f"Day {i} ({x}°) is warmer than day {j} ({t[j]}°). Day {j} waited {i} - {j} = {i - j}.", arr(t, "temperatures", on=[i, j], i=i, j=j), stack("waiting (day)", w), arr(a, "answer", on=[j]))
        w.append(i)
        v(f"Day {i} now waits for something warmer than {x}°.", arr(t, "temperatures", on=[i], i=i), stack("waiting (day)", w, on=[len(w) - 1]), arr(a, "answer"))
    v("The days left on the stack never got warmer, so they keep 0.", arr(t, "temperatures"), stack("waiting (day)", w), arr(a, "answer", done=range(5)))

problem(853, mins=35, pre=["739"], badge="zip() & reverse=True",
  tool="""`zip(a, b)` pairs items from two lists: `zip([1, 2], [5, 6])` gives (1, 5), (2, 6). `sorted(pairs, reverse=True)` sorts from largest to smallest.
  Tuples are compared by their first element, then by their second.""",
  warm="""
  cars = sorted(zip([4, 9, 1], [2, 3, 5]), reverse=True)
  print(cars)
  for pos, speed in cars:
      print(pos, speed)
  """,
  swift="`zip` exists in Swift too. `sorted(reverse=True)` is `.sorted(by: >)`, and Python can compare tuples of any length.",
  desc="""Cars drive along a one-lane road toward mile `target`. Car i starts at `position[i]` with speed `speed[i]`. A car cannot overtake: when it catches a slower one, both continue together at the slower speed as one *fleet*. Meeting exactly at the target also counts. Return how many fleets arrive.""",
  cons=["1 ≤ n ≤ 100,000", "All starting positions are different", "Speeds are positive"],
  quiz=["Two cars reach the target at exactly the same moment. How many fleets is that?", "1", "2", "0", "Catching up at the finish line still counts as one fleet, so compare with > rather than ≥."],
  hints=["Ignore collisions for a moment. If a car drove alone, how long would it need? When does it catch the car ahead?",
    "Handle cars from the one closest to the target backwards. A car whose lone travel time is not longer than that of the fleet ahead will join it. Otherwise it starts a new fleet.",
    """```
    fleets = 0, slowest = 0
    for each (pos, spd), closest to the target first:
        time = (target - pos) / spd
        if time > slowest:
            fleets += 1
            slowest = time
    return fleets
    ```
    Use `sorted(zip(position, speed), reverse=True)`."""],
  brute="""
  class Solution:
      def carFleet(self, target: int, position: list[int], speed: list[int]) -> int:
          n = len(position)
          leaders = 0
          for i in range(n):
              mine = (target - position[i]) / speed[i]
              blocked = False
              for j in range(n):
                  if position[j] > position[i] and (target - position[j]) / speed[j] >= mine:
                      blocked = True
              if not blocked:
                  leaders += 1
          return leaders
  """, slow="Compares every car with every other car ahead of it.",
  best="""
  class Solution:
      def carFleet(self, target: int, position: list[int], speed: list[int]) -> int:
          fleets = 0
          slowest = 0  # arrival time of the fleet directly ahead
          for pos, spd in «sorted(zip(position, speed), reverse=True)¦(position, speed) pairs, closest to target first»:
              time = «(target - pos) / spd¦hours needed if the road were empty»  # / keeps the fraction
              if «time > slowest¦too slow to catch the fleet ahead?»:
                  fleets += 1
                  «slowest = time¦this car now leads the next fleet»
          return fleets
  """,
  idiom="""This is a stack problem in which only the top matters, so a single variable replaces the stack. `zip` keeps each speed attached to its position during sorting.""",
  time="O(n log n)", space="O(n)", big="Sorting dominates. The sweep afterwards is linear. The sorted list of pairs takes O(n) memory.",
  wrong=[("O(n)", "O(1)"), ("O(n²)", "O(1)"), ("O(n log n)", "O(1)")],
  take="Things that catch up and merge: sort by position, sweep from the front, compare arrival times.",
  vis=[([12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]], 3, "10 and 8 meet at 12. 5 and 3 meet at 6. 0 arrives alone."), ([10, [3], [3]], 1, "One car, one fleet."), ([100, [0, 2, 4], [4, 2, 1]], 1, "Everyone ends up behind the slow car in front.")],
  hid=[("meet at the line", [10, [6, 8], [2, 1]]), ("never meet", [10, [0, 5], [1, 5]]), ("equal speeds", [20, [1, 2, 3], [2, 2, 2]]), ("unsorted input", [10, [2, 6, 4], [3, 1, 1]]), ("fraction matters", [10, [0, 1], [10, 9]]), ("large input", "[1000000, list(range(5000)), [random.randint(1, 1000) for _ in range(5000)]]")])

@viz(853, "Arrival times from front to back")
def _(v):
    target = 12; cars = sorted(zip([10, 8, 0, 5, 3], [2, 4, 1, 1, 3]), reverse=True); times = []; slow = f = 0
    v("Sort the cars so that the one closest to the target comes first.", arr([f"{p}, v{s}" for p, s in cars], "cars (position, speed)"), var(target=target))
    for i, (p, s) in enumerate(cars):
        t = (target - p) / s
        new = t > slow
        times.append(f"{t:g} h")
        why = f"slower than the {slow:g} h of the fleet ahead, so it never catches up and leads a new fleet" if new else f"not slower than the {slow:g} h of the fleet ahead, so it catches up and merges"
        if new: slow = t; f += 1
        v(f"The car at {p} needs {t:g} h alone. That is {why}.", arr([f"{a}, v{b}" for a, b in cars], "cars (position, speed)", on=[i], done=range(i), i=i), arr(times, "arrival time"), var(slowest=f"{slow:g}", fleets=f))

problem(22, mins=35, pre=["20", "Primer 9: Recursion"], badge="nested functions",
  tool="""A function can be defined inside another one and use its variables. It is a convenient way to write a recursive helper without passing everything along.
  Reading or calling `.append` on an outer list works directly. Only *assigning* a new value needs `nonlocal`.""",
  warm="""
  def outer():
      found = []
      def visit(text):
          if len(text) == 2:
              found.append(text)
              return
          visit(text + "a")
          visit(text + "b")
      visit("")
      return found
  print(outer())
  """,
  swift="Like a nested `func` that captures variables. Python needs `nonlocal x` before assigning to an outer variable; Swift does not.",
  desc="""Given a number `n`, return all strings made of `n` pairs of round brackets that are correctly balanced, in any order.""",
  cons=["1 ≤ n ≤ 8"],
  quiz=["While building a string, when may you add a `)`?", "Only when fewer ) than ( have been used", "Whenever ) is still available", "Only after all ( are placed", "A closer needs an opener that is still unmatched. Otherwise a prefix like `)` could never be repaired."],
  compare="unordered",
  hints=["Build the string one bracket at a time. At each point there are at most two choices, and you can tell immediately if one is hopeless.",
    "Recurse with the text so far and the number of openers and closers used. Add ( while fewer than n are used. Add ) while closers < openers.",
    """```
    build(text, opened, closed):
        if the text has 2 * n characters: save it, return
        if opened < n:      build(text + "(", opened + 1, closed)
        if closed < opened: build(text + ")", opened, closed + 1)
    ```
    Write `build` as a nested function that appends to a `result` list."""],
  brute="""
  from itertools import product


  class Solution:
      def generateParenthesis(self, n: int) -> list[str]:
          def balanced(text):
              depth = 0
              for ch in text:
                  depth += 1 if ch == "(" else -1
                  if depth < 0:
                      return False
              return depth == 0

          return ["".join(p) for p in product("()", repeat=2 * n) if balanced(p)]
  """, slow="Creates all 2^(2n) strings and throws most of them away.",
  best="""
  class Solution:
      def generateParenthesis(self, n: int) -> list[str]:
          result = []

          def build(text, opened, closed):  # can use n and result from outside
              if «len(text) == 2 * n¦are all brackets placed?»:
                  result.append(text)
                  return
              if «opened < n¦is another ( allowed?»:
                  build(«text + "(", opened + 1, closed¦the arguments after adding (»)
              if «closed < opened¦is there an opener to close?»:
                  build(text + ")", opened, closed + 1)

          «build("", 0, 0)¦start with nothing placed»
          return result
  """,
  idiom="""`text + "("` creates a *new* string, so each branch has its own copy and nothing needs to be undone. With a list you would have to pop after each call, which is the backtracking pattern you meet later.""",
  time="O(4ⁿ / √n)", space="O(n)", big="The number of balanced strings is the Catalan number, roughly 4ⁿ / (n√n), and each has 2n characters. The recursion is at most 2n deep, not counting the output.",
  wrong=[("O(n²)", "O(n)"), ("O(2ⁿ)", "O(1)"), ("O(n!)", "O(n)")],
  take="Generating valid combinations: only take a step that can still lead to a valid result.",
  vis=[([2], ["(())", "()()"], "The only two arrangements of two pairs."), ([1], ["()"], "One pair has one arrangement.")],
  hid=[("n = 3", [3]), ("n = 4", [4]), ("n = 5", [5]), ("n = 6", [6]), ("n = 8", [8])])

@viz(22, "Two choices, with rules")
def _(v):
    n = 2; labels, edges, res = ["start"], [], []
    v("Start with an empty text. Each level of the tree adds one bracket.", ntree(labels, edges, "choices", on=[0]), var(n=n))
    def go(t, o, c, parent, path):
        if len(t) == 2 * n:
            res.append(t); v(f"“{t}” has {2 * n} characters, so it is complete. Save it and go back to the last open choice.", ntree(labels, edges, "choices", on=[parent], done=path), calls(path_text(t), "text at each depth"), arr(res, "result", on=[len(res) - 1])); return
        for ch, ok, why in (("(", o < n, f"{o} of {n} openers used, so ( is allowed"), (")", c < o, f"{c} closed is fewer than {o} opened, so ) is allowed")):
            if ok:
                labels.append(t + ch); edges.append((parent, len(labels) - 1)); me = len(labels) - 1
                v(f"At “{t or 'empty'}”: {why}.", ntree(labels, edges, "choices", on=[me], done=path + [parent]), calls(path_text(t + ch), "text at each depth"), arr(res, "result"))
                go(t + ch, o + (ch == "("), c + (ch == ")"), me, path + [parent])
    def path_text(t): return ["“" + t[:i] + "”" for i in range(len(t) + 1)]
    go("", 0, 0, 0, [])

problem(84, mins=50, pre=["739"], badge="enumerate(x + [0])",
  tool="""`heights + [0]` creates a *new* list with one extra item. The original stays unchanged. Such an artificial last item is called a sentinel, and it saves you from writing a second clean-up loop.""",
  warm="""
  h = [3, 5]
  for i, x in enumerate(h + [0]):
      print(i, x)
  print(h)
  """,
  swift="`h + [0]` works the same way in Swift.",
  desc="""`heights` describes bars that stand side by side, each one unit wide. Return the area of the largest rectangle that fits inside the outline of the bars.""",
  cons=["1 ≤ len(heights) ≤ 100,000", "0 ≤ heights[i] ≤ 10,000"],
  quiz=["What is the answer for `[2, 2, 2]`?", "6", "2", "4", "A rectangle can span bars of equal height: 3 wide × 2 high."],
  hints=["The largest rectangle is exactly as tall as one of its bars. For each bar, how far can it stretch before hitting something shorter?",
    "Keep a stack of bars with increasing heights. When a shorter bar arrives, the taller ones on the stack cannot stretch further, so compute their areas as you pop them.",
    """```
    stack of (start index, height); best = 0
    for i, h in enumerate(heights + [0]):
        start = i
        while the top is taller than h:
            start, top = pop
            best = max(best, top * (i - start))
        push (start, h)
    ```
    The new bar inherits `start` from the last popped bar, because everything it popped was taller."""],
  brute="""
  class Solution:
      def largestRectangleArea(self, heights: list[int]) -> int:
          best = 0
          for i in range(len(heights)):
              lowest = heights[i]
              for j in range(i, len(heights)):
                  lowest = min(lowest, heights[j])
                  best = max(best, lowest * (j - i + 1))
          return best
  """, slow="Tries every range of bars.",
  best="""
  class Solution:
      def largestRectangleArea(self, heights: list[int]) -> int:
          best = 0
          stack = []  # (leftmost index this height reaches, height), heights increasing
          for i, h in enumerate(«heights + [0]¦add a final bar of height 0»):  # forces every bar off the stack
              start = i
              while stack and «stack[-1][1] > h¦is the bar on top taller than h?»:
                  start, top = «stack.pop()¦unpack its start and height»
                  best = max(best, «top * (i - start)¦height times width»)
              stack.append(«(start, h)¦h stretches back over the bars it removed»)
          return best
  """,
  idiom="""The sentinel 0 replaces a second loop for the bars left over at the end. `start, top = stack.pop()` unpacks the tuple into named parts.""",
  time="O(n)", space="O(n)", big="Every bar is pushed once and popped once. In a rising staircase all bars wait on the stack.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n)", "O(1)")],
  take="Largest rectangle: when a lower bar arrives, the taller bars have found their right edge. Pop and measure.",
  vis=[([[2, 1, 5, 6, 2, 3]], 10, "Bars 5 and 6 allow a rectangle 2 wide and 5 high."), ([[2, 2, 2]], 6, "All three bars together."), ([[4]], 4, "A single bar.")],
  hid=[("zero height", [[0]]), ("gap of zero", [[3, 0, 3]]), ("increasing", [[1, 2, 3, 4, 5]]), ("decreasing", [[5, 4, 3, 2, 1]]), ("valley", [[4, 1, 4]]), ("wide and low", [[1, 1, 1, 1, 3]]), ("large input", "[list(range(1, 20001))]")])

@viz(84, "A lower bar closes the taller ones")
def _(v):
    h = [2, 1, 5, 6, 2]; s, best = [], 0
    v("The stack holds bars that can still stretch to the right, as (start, height). A final 0 will close everything.", arr(h + [0], "heights + [0]"), stack("stack", s), var(best=best))
    for i, x in enumerate(h + [0]):
        start = i
        while s and s[-1][1] > x:
            start, top = s.pop(); area = top * (i - start); best = max(best, area)
            v(f"Height {x} stops the bar of height {top}. It reached from index {start} to {i - 1}: {top} × {i - start} = {area}.", arr(h + [0], "heights + [0]", win=(start, i - 1), on=[i], i=i), stack("stack", s), var(area=area, best=best))
        s.append((start, x))
        v(f"Push height {x} with start {start}." + (" It stretches back over the taller bars just removed." if start < i else ""), arr(h + [0], "heights + [0]", on=[i], start=start, i=i) if start != i else arr(h + [0], "heights + [0]", on=[i], i=i), stack("stack", s, on=[len(s) - 1]), var(best=best))
