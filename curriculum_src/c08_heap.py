from dsl import *
import heapq

problem(1046, mins=20, pre=["155"], badge="heapq & negatives",
  tool="""`heapq` turns a plain list into a **min-heap**: `heappush(h, x)` adds, `heappop(h)` removes the *smallest*, `h[0]` peeks. Both take O(log n).
  For a max-heap, the version that works on Python 3.10+ is to store negated numbers and negate again when reading.""",
  warm="""
  import heapq
  h = [-n for n in [2, 7, 4]]
  heapq.heapify(h)
  print(-heapq.heappop(h), -h[0])
  heapq.heappush(h, -9)
  print(-h[0])
  """,
  swift="Swift's standard library has no heap; swift-collections has `Heap`. In Python the functions belong to the module, not to the list.",
  desc="""You have stones with weights `stones`. In each round the two heaviest are smashed together: equal weights destroy both, otherwise a stone with the difference remains. Return the weight of the last stone, or 0 if none is left.""",
  cons=["1 ≤ len(stones) ≤ 30", "1 ≤ weight ≤ 1,000"],
  quiz=["`stones = [3, 3]`. What is returned?", "0, because both are destroyed", "3", "6", "Equal stones leave nothing, so the collection can become empty. Handle that case at the end."],
  hints=["You need the two largest items again and again, while the collection keeps changing. Sorting each time is wasteful.",
    "Put all stones in a max-heap. Pop two, push the difference if there is one, and repeat until at most one stone is left.",
    """```
    heap = negated weights, heapify
    while len(heap) > 1:
        first = -heappop, second = -heappop
        if first > second: heappush(-(first - second))
    return -heap[0] if heap else 0
    ```"""],
  brute="""
  class Solution:
      def lastStoneWeight(self, stones: list[int]) -> int:
          stones = sorted(stones)
          while len(stones) > 1:
              first, second = stones.pop(), stones.pop()
              if first != second:
                  stones.append(first - second)
                  stones.sort()
          return stones[0] if stones else 0
  """, slow="Sorts again after each round.",
  best="""
  import heapq


  class Solution:
      def lastStoneWeight(self, stones: list[int]) -> int:
          heap = «[-weight for weight in stones]¦negate, so the largest comes out first»
          heapq.heapify(heap)  # turns the list into a heap in O(n)
          while «len(heap) > 1¦are there two stones to smash?»:
              first = -heapq.heappop(heap)  # the heaviest
              second = «-heapq.heappop(heap)¦the second heaviest, as a positive number»
              if first > second:
                  heapq.heappush(heap, «second - first¦the negated difference»)  # -(first - second)
          return «-heap[0] if heap else 0¦the last stone, or 0»
  """,
  idiom="""`heapify` is O(n), which is better than n pushes. The minus signs are the price for using a min-heap as a max-heap; keep them right next to the heap calls.""",
  time="O(n log n)", space="O(n)", big="At most n - 1 rounds, each with up to three heap operations of O(log n).",
  wrong=[("O(n)", "O(1)"), ("O(n² log n)", "O(1)"), ("O(log n)", "O(n)")],
  take="Repeatedly need the largest of a changing collection: a heap with negated values.",
  vis=[([[2, 7, 4, 1, 8, 1]], 1, "8 and 7 leave 1, 4 and 2 leave 2, and so on."), ([[3, 3]], 0, "Both are destroyed."), ([[5]], 5, "Nothing to smash.")],
  hid=[("two different", [[10, 4]]), ("three equal", [[2, 2, 2]]), ("powers of two", [[1, 2, 4, 8]]), ("one heavy stone", [[1, 1, 1, 100]]), ("even count of equals", [[9, 9, 9, 9]]), ("30 stones", "[[random.randint(1, 1000) for _ in range(30)]]")])

@viz(1046, "Two heaviest out, difference in")
def _(v):
    h = [-x for x in [2, 7, 4, 1]]; heapq.heapify(h)
    v("The heap stores negated weights, so the smallest number belongs to the heaviest stone. It is always at the top.", heap(h, "heap (negated)", on=[0]))
    while len(h) > 1:
        a, b = -heapq.heappop(h), -heapq.heappop(h)
        v(f"Take out the two heaviest: {a} and {b}.", heap(h, "heap (negated)"), var(first=a, second=b))
        if a > b: heapq.heappush(h, b - a)
        v(f"{a} - {b} = {a - b}, so a stone of weight {a - b} goes back." if a > b else "They are equal, so both are destroyed.", heap(h, "heap (negated)", on=[h.index(b - a)] if a > b else None))
    v(f"One stone is left. Its weight is {-h[0]}." if h else "No stone is left. Return 0.", heap(h, "heap (negated)"))

problem(703, mins=25, pre=["1046"], badge="heappushpop",
  tool="""Keep a heap at a fixed size: push the new item and pop the smallest whenever the heap gets too long. `heapq.heappushpop(h, x)` does both in one faster call.
  A min-heap of the k *largest* values has the k-th largest at its top.""",
  warm="""
  import heapq
  h = [4, 5, 8]
  heapq.heapify(h)
  print(heapq.heappushpop(h, 6), h[0])
  print(heapq.heappushpop(h, 1), h[0])
  """,
  swift="No direct counterpart in the standard library.",
  desc="""Write a class that is created with a number `k` and starting values `nums`. The method `add(val)` adds a value and returns the k-th largest of all values so far (equal values count separately).""",
  cons=["1 ≤ k ≤ 10,000", "There are always at least k values when a result is needed", "Up to 10,000 calls to add"],
  quiz=["k = 2 and the values are 5, 5, 3. What is the second largest?", "5", "3", "4", "Sorted from the top: 5, 5, 3. Equal values each take a place."],
  kind="design", cls="KthLargest",
  hints=["Which values can never matter again? If k values are larger, a small one is out for good.",
    "Keep only the k largest values in a min-heap. The smallest of these is the k-th largest overall, and it is at the top.",
    """```
    create: heapify the numbers; pop until only k are left
    add:    push the value; if there are more than k, pop the smallest
            return heap[0]
    ```
    Note that it is a *min*-heap although you are looking for large values."""],
  brute="""
  class KthLargest:
      def __init__(self, k: int, nums: list[int]):
          self.k = k
          self.nums = list(nums)

      def add(self, val: int) -> int:
          self.nums.append(val)
          return sorted(self.nums)[-self.k]
  """, slow="Keeps everything and sorts on every call.",
  best="""
  import heapq


  class KthLargest:
      def __init__(self, k: int, nums: list[int]):
          self.k = k
          self.heap = «list(nums)¦a copy, so the caller's list stays intact»
          heapq.heapify(self.heap)
          while «len(self.heap) > k¦are there more than k values?»:
              heapq.heappop(self.heap)  # too small to ever matter

      def add(self, val: int) -> int:
          «heapq.heappush(self.heap, val)¦put the new value in»
          if len(self.heap) > self.k:
              «heapq.heappop(self.heap)¦remove the smallest again»
          return «self.heap[0]¦the smallest of the k largest»
  """,
  idiom="""The heap acts as a gate with k places. `list(nums)` copies the list, which avoids surprising the caller when the heap reorders it.""",
  time="O(log k) per add", space="O(k)", big="The heap never holds more than k + 1 values. Creation costs O(n log n) at worst.",
  wrong=[("O(n log n) per add", "O(n)"), ("O(1) per add", "O(k)"), ("O(k) per add", "O(1)")],
  take="K-th largest in a stream: a min-heap of size k, with the answer on top.",
  vis=[([["KthLargest", "add", "add", "add", "add"], [[3, [4, 5, 8, 2]], [3], [5], [10], [9]]], [None, 4, 5, 5, 8], "After adding 3 the top three are 8, 5, 4."), ([["KthLargest", "add", "add"], [[1, []], [-3], [-5]]], [None, -3, -3], "With k = 1 it is always the maximum.")],
  hid=[("equal values", [["KthLargest", "add", "add"], [[2, [5, 5]], [5], [6]]]), ("one value missing at start", [["KthLargest", "add", "add"], [[2, [0]], [-1], [1]]]), ("negatives", [["KthLargest", "add", "add", "add"], [[3, [-10, -20, -30]], [-25], [-5], [0]]]), ("small values are ignored", [["KthLargest", "add", "add"], [[1, [100]], [1], [2]]]), ("increasing", [["KthLargest", "add", "add", "add"], [[2, [1, 2]], [3], [4], [5]]]), ("many calls", "[['KthLargest'] + ['add'] * 5000, [[50, list(range(100))]] + [[i] for i in range(5000)]]")])

@viz(703, "A gate with k places")
def _(v):
    h = [4, 5, 8]; heapq.heapify(h)
    v("k = 3. From 4, 5, 8, 2 only the three largest stay. The smallest of them, 4, is the third largest.", heap(h, "min-heap", on=[0]), var(k=3, answer=h[0]))
    for x in (3, 10, 6):
        heapq.heappush(h, x); v(f"Add {x}. Now there are four values, one too many.", heap(h, "min-heap", on=[h.index(x)]), var(k=3))
        out = heapq.heappop(h); v(f"Remove the smallest, {out}. The new top {h[0]} is the third largest.", heap(h, "min-heap", on=[0]), var(k=3, answer=h[0]))

problem(973, mins=25, pre=["1046"], badge="tuples in a heap",
  tool="""Heaps and `sort` compare tuples element by element, so a heap of `(distance, x, y)` is ordered by distance. `heapq.nsmallest(k, items, key=...)` returns the k smallest directly.""",
  warm="""
  import heapq
  h = [(5, "far"), (1, "near"), (3, "mid")]
  heapq.heapify(h)
  print(heapq.heappop(h))
  print(heapq.nsmallest(2, [9, 1, 5], key=lambda n: -n))
  """,
  swift="Swift compares tuples of up to 6 elements with `<`, but they are not Comparable, so they do not fit generic heaps.",
  desc="""`points` contains points `[x, y]`. Return the `k` points closest to the origin (0, 0), in any order. The answer is unique.""",
  cons=["1 ≤ k ≤ len(points) ≤ 10,000", "Straight-line distance"],
  quiz=["Do you need the square root to compare distances?", "No, comparing the squares gives the same order", "Yes, otherwise the result is wrong", "Only for negative coordinates", "The square root keeps the order of non-negative numbers. Without it you stay with exact integers."],
  compare="unordered",
  hints=["You do not need all points in order, only the k best. What is the cheapest structure for “give me the next smallest”?",
    "Build a heap of (squared distance, point) for all points in O(n) and pop k times.",
    """```
    heap = [(x*x + y*y, x, y) for every point]
    heapify
    result = pop k times, keeping only [x, y]
    ```
    Unpack with `_, x, y = heapq.heappop(heap)`."""],
  brute="""
  class Solution:
      def kClosest(self, points: list[list[int]], k: int) -> list[list[int]]:
          return sorted(points, key=lambda p: p[0] ** 2 + p[1] ** 2)[:k]
  """, slow="One line and very readable. It sorts everything, O(n log n), although only k points are wanted.",
  best="""
  import heapq


  class Solution:
      def kClosest(self, points: list[list[int]], k: int) -> list[list[int]]:
          heap = [(«x * x + y * y¦squared distance», x, y) for x, y in points]  # unpacks each point
          «heapq.heapify(heap)¦turn the list into a heap in O(n)»
          result = []
          for _ in range(k):
              _, x, y = «heapq.heappop(heap)¦the closest remaining point»  # _ = distance, not needed
              result.append(«[x, y]¦back to a list»)
          return result
  """,
  idiom="""`heapq.nsmallest(k, points, key=...)` says the same in one line. For huge n and small k, a heap limited to k items would save memory.""",
  time="O(n + k log n)", space="O(n)", big="heapify is linear, followed by k pops of O(log n) each.",
  wrong=[("O(n log n)", "O(1)"), ("O(n · k)", "O(k)"), ("O(k)", "O(n)")],
  take="K smallest by some measure: heapify (measure, item) tuples and pop k times.",
  vis=[([[[1, 3], [-2, 2]], 1], [[-2, 2]], "Squares: 10 and 8."), ([[[3, 3], [5, -1], [-2, 4]], 2], [[3, 3], [-2, 4]], "Squares: 18, 26, 20."), ([[[0, 0]], 1], [[0, 0]], "The origin itself.")],
  hid=[("k is everything", [[[1, 0], [0, 2]], 2]), ("same point twice", [[[1, 1], [1, 1], [5, 5]], 2]), ("negatives", [[[-1, -1], [2, 2], [-3, 0]], 1]), ("on the axes", [[[0, 5], [4, 0], [0, -3]], 2]), ("large coordinates", [[[10000, 10000], [-9999, 9999]], 1]), ("large input", "[[[i, i + 1] for i in range(10000)][::-1], 100]")])

@viz(973, "Ordered by squared distance")
def _(v):
    p = [(3, 3), (5, -1), (-2, 4), (1, 6)]; h = [(x * x + y * y, x, y) for x, y in p]; res = []
    v("Compute the squared distance for each point. The square root is not needed for comparing.", arr([f"({x},{y})" for x, y in p], "points"), arr([d for d, _, _ in h], "x² + y²"))
    heapq.heapify(h); L = lambda: [f"{d}" for d, _, _ in h]
    v("heapify puts the smallest distance on top.", heap(L(), "heap (distances)", on=[0]), arr(res, "result"))
    for _ in range(2):
        d, x, y = heapq.heappop(h); res.append(f"({x},{y})"); v(f"Pop {d}, which belongs to ({x}, {y}).", heap(L(), "heap (distances)", on=[0]), arr(res, "result", on=[len(res) - 1]))
    v("k = 2 points are found. The rest never had to be sorted.", heap(L(), "heap (distances)"), arr(res, "result", done=range(2)))

problem(215, mins=25, pre=["703"], badge="heapq.nlargest",
  tool="""`heapq.nlargest(k, nums)` returns the k largest values in descending order. The k-th largest is its last element, `[-1]`.
  Sorting costs O(n log n); a heap with k places costs O(n log k).""",
  warm="""
  import heapq
  nums = [3, 9, 4, 7]
  print(heapq.nlargest(2, nums))
  print(heapq.nlargest(2, nums)[-1], sorted(nums)[-2])
  """,
  swift="`nums.sorted(by: >).prefix(k)` in Swift.",
  desc="""Return the k-th largest number in the unsorted list `nums`. Equal numbers count separately. Try to avoid sorting the whole list.""",
  cons=["1 ≤ k ≤ len(nums) ≤ 100,000"],
  quiz=["`nums = [7, 7, 6]`, k = 2. What is the answer?", "7", "6", "There is none", "In sorted order 7, 7, 6 the second place is again 7."],
  hints=["Imagine a competition with k places on the podium. Each new number has to beat the weakest one on it.",
    "Keep a min-heap with at most k numbers. Push each number, and if there are more than k, pop the smallest.",
    """```
    heap = []
    for n in nums:
        push n
        if len(heap) > k: pop
    return heap[0]
    ```"""],
  brute="""
  class Solution:
      def findKthLargest(self, nums: list[int], k: int) -> int:
          remaining = list(nums)
          for _ in range(k - 1):
              remaining.remove(max(remaining))
          return max(remaining)
  """, slow="Searches for the maximum k times: O(n · k).",
  best="""
  import heapq


  class Solution:
      def findKthLargest(self, nums: list[int], k: int) -> int:
          heap = []  # the k largest numbers seen so far
          for n in nums:
              «heapq.heappush(heap, n)¦let the number onto the podium»
              if «len(heap) > k¦is the podium too full?»:
                  «heapq.heappop(heap)¦the smallest has to go»
          return «heap[0]¦the weakest of the k largest»
  """,
  idiom="""`sorted(nums)[-k]` is perfectly fine in real code. Quickselect reaches O(n) on average, but it can degrade to O(n²) with an unlucky choice of pivot.""",
  time="O(n log k)", space="O(k)", big="n pushes into a heap that never holds more than k + 1 numbers.",
  wrong=[("O(n · k)", "O(1)"), ("O(k log n)", "O(1)"), ("O(log n)", "O(k)")],
  take="K-th largest of a list: push everything through a min-heap that keeps only k items.",
  vis=[([[3, 2, 1, 5, 6, 4], 2], 5, "6 is first, 5 second."), ([[7, 7, 6], 2], 7, "Equal numbers count separately."), ([[1], 1], 1, "Only one number.")],
  hid=[("k = n gives the minimum", [[4, 2, 9], 3]), ("k = 1 gives the maximum", [[4, 2, 9], 1]), ("negatives", [[-1, -5, -3], 2]), ("all equal", [[2, 2, 2, 2], 3]), ("mixed", [[3, 2, 3, 1, 2, 4, 5, 5, 6], 4]), ("large input", "[[random.randint(-10000, 10000) for _ in range(50000)], 20000]")])

@viz(215, "Only k places on the podium")
def _(v):
    a, k = [3, 2, 1, 5, 6], 2; h = []
    for i, n in enumerate(a):
        heapq.heappush(h, n)
        if len(h) > k:
            full = list(h); out = heapq.heappop(h)
            v(f"Push {n}. Three numbers are too many, so the smallest, {out}, is removed.", arr(a, on=[i], done=range(i), i=i), heap(h, "min-heap (k = 2)", on=[0]), var(removed=out))
        else: v(f"Push {n}. There is still room.", arr(a, on=[i], done=range(i), i=i), heap(h, "min-heap (k = 2)"))
    v(f"All numbers are read. The heap holds the two largest, and its top {h[0]} is the second largest.", arr(a, done=range(5)), heap(h, "min-heap (k = 2)", on=[0]))

problem(621, mins=35, pre=["1046", "347"], badge="max(d.values())",
  tool="""A dict's counts are available as `counts.values()`. Combine it with `max()` and `sum()`: `sum(1 for c in counts.values() if c == top)` counts how many keys reach the maximum.""",
  warm="""
  from collections import Counter
  counts = Counter("AAABBBC")
  top = max(counts.values())
  print(top, sum(1 for c in counts.values() if c == top))
  """,
  swift="`counts.values.max()!` and `counts.values.filter { $0 == top }.count`.",
  desc="""A machine processes `tasks`, given as letters, one per time slot. Between two tasks with the *same* letter there must be at least `n` other slots, which can hold other tasks or stay idle. You choose the order. Return the smallest number of slots needed.""",
  cons=["1 ≤ len(tasks) ≤ 10,000", "0 ≤ n ≤ 100", "Letters A to Z"],
  quiz=["`tasks = [A, A, A]`, n = 2. How many slots?", "7", "9", "3", "A _ _ A _ _ A. After the last A no pause is needed."],
  hints=["Which letter causes the idle slots? Place it first and look at the gaps it creates.",
    "The most frequent letter creates (top - 1) blocks of length n + 1. At the end comes one slot for each letter that is equally frequent. If there are more tasks than that, no idle time is needed.",
    """```
    counts = Counter(tasks); top = highest count
    ties = number of letters with that count
    frame = (top - 1) * (n + 1) + ties
    return max(len(tasks), frame)
    ```"""],
  brute="""
  import heapq
  from collections import Counter, deque


  class Solution:
      def leastInterval(self, tasks: list[str], n: int) -> int:
          heap = [-c for c in Counter(tasks).values()]
          heapq.heapify(heap)
          waiting = deque()
          time = 0
          while heap or waiting:
              time += 1
              if heap:
                  left = heapq.heappop(heap) + 1
                  if left:
                      waiting.append((time + n, left))
              if waiting and waiting[0][0] == time:
                  heapq.heappush(heap, waiting.popleft()[1])
          return time
  """, slow="A simulation with a max-heap and a waiting queue. Worth knowing, because it also works when you have to output the actual order.",
  best="""
  from collections import Counter


  class Solution:
      def leastInterval(self, tasks: list[str], n: int) -> int:
          counts = «Counter(tasks)¦how often each letter occurs»
          top = «max(counts.values())¦the highest count»
          ties = «sum(1 for c in counts.values() if c == top)¦how many letters reach it»
          frame = «(top - 1) * (n + 1) + ties¦full blocks plus the last partial one»
          return max(«len(tasks)¦never fewer slots than tasks», frame)  # extra tasks fill the gaps or lengthen the blocks
  """,
  idiom="""The formula replaces the simulation because the exact order does not matter. When you use a formula, test it on the smallest cases: n = 0 gives (top - 1) + ties ≤ len(tasks).""",
  time="O(n)", space="O(1)", big="n is the number of tasks. Counting is linear, and there are at most 26 different letters.",
  wrong=[("O(n log n)", "O(n)"), ("O(n²)", "O(1)"), ("O(26!)", "O(26)")],
  take="Scheduling with cooldown: the most frequent task builds the frame, (top - 1)(n + 1) + ties.",
  vis=[([["A", "A", "A", "B", "B", "B"], 2], 8, "A B _ A B _ A B."), ([["A", "C", "A", "B", "D", "B"], 1], 6, "Enough other tasks, so no idle time."), ([["A", "A", "A"], 2], 7, "A _ _ A _ _ A.")],
  hid=[("no cooldown", [["A", "A", "B"], 0]), ("single task", [["Z"], 100]), ("all different", [["A", "B", "C", "D"], 5]), ("three ties", [["A", "A", "B", "B", "C", "C"], 3]), ("many fillers", [["A", "A", "A", "B", "C", "D", "E", "F", "G"], 2]), ("large input", "[[random.choice('AAAABC') for _ in range(5000)], 7]")])

@viz(621, "The most frequent task builds the frame")
def _(v):
    v("Tasks: A ×3, B ×3, C ×1, with n = 2. A is among the most frequent, so place it first.", mp("counts", {"A": 3, "B": 3, "C": 1}, "A"))
    g = [["A", "_", "_"], ["A", "_", "_"], ["A", "", ""]]
    v("Between two A's there are 2 slots. This gives 2 complete blocks of length n + 1 = 3, and a last row.", grid(g, "schedule (read row by row)", on=[(0, 0), (1, 0), (2, 0)]), var(top=3))
    for r in range(3): g[r][1] = "B"
    v("B is equally frequent, so it also appears in the last row. That makes ties = 2.", grid(g, "schedule (read row by row)", on=[(0, 1), (1, 1), (2, 1)], done=[(0, 0), (1, 0), (2, 0)]), var(top=3, ties=2))
    g[0][2] = "C"
    v("C fills one gap. One slot stays idle.", grid(g, "schedule (read row by row)", on=[(0, 2)], dep=[(1, 2)]), var(frame="(3-1)×(2+1)+2 = 8"))
    v("8 slots are needed. With more fillers the frame would overflow, and then the answer is simply the number of tasks.", grid(g, "schedule (read row by row)", done=[(r, c) for r in range(3) for c in range(3) if g[r][c].isalpha()]), var(result=8))

problem(355, mins=45, pre=["23", "973", "981"], badge="defaultdict(set)",
  tool="""Different defaults fit different jobs: `defaultdict(list)` for histories, `defaultdict(set)` for relations. `set.discard(x)` removes x and stays silent if it is missing.
  When heap entries carry extra information, put what should be compared first in the tuple.""",
  warm="""
  from collections import defaultdict
  follows = defaultdict(set)
  follows[1].add(2)
  follows[1].discard(9)
  print(follows[1], follows[7])
  print(follows[1] | {1})
  """,
  swift="`a | b` is `a.union(b)`. Reading a missing key of a defaultdict *creates* it, unlike Swift's `d[key, default: []]`.",
  desc="""Build a small `Twitter` class. `postTweet(user, tweetId)` publishes. `follow(a, b)` and `unfollow(a, b)` change whom user a follows. `getNewsFeed(user)` returns the up to 10 newest tweet ids by the user and everyone they follow, newest first.""",
  cons=["Tweet ids are unique", "Up to 30,000 calls", "Unfollowing somebody you do not follow has no effect"],
  quiz=["A user follows nobody and has posted once. What is in the feed?", "Their own tweet", "Nothing", "An error occurs", "Your own tweets always belong to your feed, so add the user to the set of followed people when reading."],
  kind="design", cls="Twitter",
  hints=["Every user has a list of tweets that is already sorted by time. The feed is the beginning of a merge of these lists.",
    "Store (time, id) per user. For the feed, put the newest tweet of each followed user in a heap. Pop the newest overall, then push the next older tweet of the same user. Stop after 10.",
    """```
    postTweet: append (time, id); time -= 1       # smaller = newer
    getNewsFeed:
        heap = for each followed user and self: newest tweet + where it came from
        while heap and fewer than 10 results:
            pop the newest; add its id
            if this user has an older tweet: push it
    ```
    A time that counts down makes heapq's min-heap return the newest first."""],
  brute="""
  class Twitter:
      def __init__(self):
          self.tweets = []
          self.pairs = set()

      def postTweet(self, userId: int, tweetId: int) -> None:
          self.tweets.append((userId, tweetId))

      def getNewsFeed(self, userId: int) -> list[int]:
          feed = [t for u, t in self.tweets if u == userId or (userId, u) in self.pairs]
          return feed[::-1][:10]

      def follow(self, followerId: int, followeeId: int) -> None:
          self.pairs.add((followerId, followeeId))

      def unfollow(self, followerId: int, followeeId: int) -> None:
          self.pairs.discard((followerId, followeeId))
  """, slow="Filters all tweets of all users for every feed.",
  best="""
  import heapq
  from collections import defaultdict


  class Twitter:
      def __init__(self):
          self.time = 0  # counts down: a smaller number means newer
          self.tweets = «defaultdict(list)¦user -> list of (time, id)»
          self.following = «defaultdict(set)¦user -> set of followed users»

      def postTweet(self, userId: int, tweetId: int) -> None:
          self.tweets[userId].append((self.time, tweetId))
          self.time -= 1

      def getNewsFeed(self, userId: int) -> list[int]:
          heap = []
          for user in «self.following[userId] | {userId}¦everyone followed, plus the user»:  # | joins two sets
              if self.tweets[user]:
                  i = len(self.tweets[user]) - 1  # index of this user's newest tweet
                  time, tweet = self.tweets[user][i]
                  heap.append((time, tweet, user, i))
          heapq.heapify(heap)
          feed = []
          while «heap and len(feed) < 10¦tweets left and feed not full?»:
              _, tweet, user, i = «heapq.heappop(heap)¦the newest tweet of all»
              feed.append(tweet)
              if «i > 0¦does this user have an older tweet?»:
                  time, tweet = self.tweets[user][i - 1]
                  heapq.heappush(heap, (time, tweet, user, i - 1))
          return feed

      def follow(self, followerId: int, followeeId: int) -> None:
          self.following[followerId].add(followeeId)

      def unfollow(self, followerId: int, followeeId: int) -> None:
          self.following[followerId].«discard(followeeId)¦remove, but do not fail if missing»
  """,
  idiom="""This is Merge k Sorted Lists with a heap, stopped after 10 results. The tuple carries `user` and `i` so that we know where the next older tweet is.""",
  time="O(f + 10 log f) per feed", space="O(t + r)", big="f is the number of followed users. Posting and following are O(1). Stored are all tweets t and all follow relations r.",
  wrong=[("O(t log t) per feed", "O(1)"), ("O(1) per feed", "O(t)"), ("O(t²) per feed", "O(t)")],
  take="Newest items from many sorted sources: a heap with one candidate per source.",
  vis=[([["Twitter", "postTweet", "getNewsFeed", "follow", "postTweet", "getNewsFeed", "unfollow", "getNewsFeed"], [[], [1, 50], [1], [1, 2], [2, 60], [1], [1, 2], [1]]], [None, None, [50], None, None, [60, 50], None, [50]], "After unfollowing, tweet 60 disappears from the feed."), ([["Twitter", "getNewsFeed"], [[], [3]]], [None, []], "Nothing has been posted.")],
  hid=[("more than ten", [["Twitter"] + ["postTweet"] * 12 + ["getNewsFeed"], [[]] + [[1, i] for i in range(12)] + [[1]]]), ("following yourself", [["Twitter", "follow", "postTweet", "getNewsFeed"], [[], [1, 1], [1, 5], [1]]]), ("unfollow a stranger", [["Twitter", "postTweet", "unfollow", "getNewsFeed"], [[], [1, 5], [1, 2], [1]]]), ("mixed order", [["Twitter", "postTweet", "postTweet", "postTweet", "follow", "getNewsFeed", "getNewsFeed"], [[], [1, 10], [2, 5], [1, 7], [2, 1], [2], [1]]]), ("follow is one-way", [["Twitter", "follow", "postTweet", "getNewsFeed", "getNewsFeed"], [[], [1, 2], [2, 9], [1], [2]]]), ("many posts and feeds", "[['Twitter'] + ['follow'] * 50 + ['postTweet'] * 5000 + ['getNewsFeed'] * 300, [[]] + [[0, i] for i in range(1, 51)] + [[i % 51, i] for i in range(5000)] + [[0] for _ in range(300)]]")])

@viz(355, "One candidate per person")
def _(v):
    tw = {"Ana": [(-1, 11), (-4, 14)], "Ben": [(-2, 12), (-5, 15)], "Cleo": [(-3, 13)]}
    show = {u: [f"#{i}@{-t}" for t, i in x] for u, x in tw.items()}
    v("Ana follows Ben and Cleo. Each person's tweets are sorted by time (id@time).", mp("tweets", show))
    h = [(x[-1][0], x[-1][1], u, len(x) - 1) for u, x in tw.items()]; heapq.heapify(h); feed = []
    L = lambda: [f"{t} #{i} {u}" for t, i, u, _ in h]
    v("Put only the newest tweet of each person in the heap. Time counts down, so the smallest number is the newest.", heap(L(), "heap", on=[0]), arr(feed, "feed"))
    while h:
        _, i, u, k = heapq.heappop(h); feed.append(i)
        if k: heapq.heappush(h, (*tw[u][k - 1], u, k - 1))
        v(f"Pop tweet {i} by {u}. " + (f"{u}'s next older tweet takes its place in the heap." if k else f"{u} has no older tweets."), heap(L(), "heap", on=[0] if h else None), arr(feed, "feed", on=[len(feed) - 1]))

problem(295, mins=45, pre=["1046", "4"], badge="two heaps",
  tool="""Two heaps can hold the lower and the upper half of the data. The largest small number and the smallest large number are then both at the top of a heap.
  `heapq.heappushpop(h, x)` pushes x and returns the smallest, so an item can move from one heap to the other in one step.""",
  warm="""
  import heapq
  low, high = [-1, -2], [5, 8]
  heapq.heapify(low)
  print(-low[0], high[0], (-low[0] + high[0]) / 2)
  """,
  swift="`/` between two ints gives a float in Python: 7 / 2 is 3.5. In Swift you would convert to Double first.",
  desc="""Build a class `MedianFinder`. `addNum(num)` takes in a number and `findMedian()` returns the median of all numbers so far: the middle one, or the average of the two middle ones.""",
  cons=["Up to 50,000 calls", "findMedian is only called when there is at least one number"],
  quiz=["The numbers 1 and 2 were added. What does findMedian return?", "1.5", "1", "2", "With an even count the median is the average of the two middle numbers."],
  kind="design", cls="MedianFinder", compare="float",
  hints=["You only ever look at the middle. Could you keep the data in two halves so that the border between them is always within reach?",
    "A max-heap holds the smaller half, a min-heap the larger half. Keep their sizes equal, or let the lower half have one more. The median is at the top.",
    """```
    addNum: push num to low (negated)
            move the largest of low over to high
            if high is now larger than low: move the smallest of high back
    findMedian: low is larger -> its top
                otherwise     -> average of both tops
    ```
    Sending every number through both heaps keeps the halves correctly divided."""],
  brute="""
  from bisect import insort


  class MedianFinder:
      def __init__(self):
          self.values = []

      def addNum(self, num: int) -> None:
          insort(self.values, num)

      def findMedian(self) -> float:
          n = len(self.values)
          return (self.values[(n - 1) // 2] + self.values[n // 2]) / 2
  """, slow="A sorted list with `insort`: finding the place is fast, but inserting shifts up to n items.",
  best="""
  import heapq


  class MedianFinder:
      def __init__(self):
          self.low = []  # smaller half as a max-heap (negated values)
          self.high = []  # larger half as a min-heap

      def addNum(self, num: int) -> None:
          heapq.heappush(self.low, «-num¦negated, because low is a max-heap»)
          heapq.heappush(self.high, «-heapq.heappop(self.low)¦move the largest of the lower half over»)
          if «len(self.high) > len(self.low)¦is the upper half too large?»:
              heapq.heappush(self.low, «-heapq.heappop(self.high)¦move the smallest one back»)

      def findMedian(self) -> float:
          if len(self.low) > len(self.high):
              return «-self.low[0]¦the middle number, sign restored»
          return «(-self.low[0] + self.high[0]) / 2¦average of the two middle numbers»
  """,
  idiom="""Three unconditional steps are easier to trust than comparing the number with both tops. The cost stays O(log n).""",
  time="O(log n) per add", space="O(n)", big="Each addNum makes at most five heap operations. findMedian only reads the tops, O(1).",
  wrong=[("O(n) per add", "O(n)"), ("O(1) per add", "O(n)"), ("O(n log n) per add", "O(1)")],
  take="Running median: a max-heap for the lower half, a min-heap for the upper half.",
  vis=[([["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], [[], [1], [2], [], [3], []]], [None, None, None, 1.5, None, 2], "First (1 + 2) / 2, then the middle number 2."), ([["MedianFinder", "addNum", "findMedian"], [[], [-7], []]], [None, None, -7], "A single number.")],
  hid=[("decreasing", [["MedianFinder", "addNum", "findMedian", "addNum", "findMedian", "addNum", "findMedian"], [[], [9], [], [5], [], [1], []]]), ("equal numbers", [["MedianFinder", "addNum", "addNum", "addNum", "findMedian"], [[], [4], [4], [4], []]]), ("negatives and positives", [["MedianFinder", "addNum", "addNum", "addNum", "addNum", "findMedian"], [[], [-1], [100], [-50], [3], []]]), ("zeros", [["MedianFinder", "addNum", "addNum", "findMedian"], [[], [0], [0], []]]), ("jumping around", [["MedianFinder", "addNum", "addNum", "addNum", "addNum", "addNum", "findMedian"], [[], [6], [10], [2], [6], [5], []]]), ("many calls", "[['MedianFinder'] + ['addNum', 'findMedian'] * 5000, [[]] + [x for i in range(5000) for x in ([(i * 7919) % 10007], [])]]")])

@viz(295, "Two halves, two tops")
def _(v):
    lo, hi = [], []
    v("low holds the smaller half as a max-heap (shown negated), high holds the larger half.", heap(lo, "low (negated)"), heap(hi, "high"))
    for x in (5, 2, 9, 4):
        heapq.heappush(lo, -x); m = -heapq.heappop(lo); heapq.heappush(hi, m); back = None
        if len(hi) > len(lo): back = heapq.heappop(hi); heapq.heappush(lo, -back)
        med = -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
        v(f"Add {x}: it enters low, then the largest of low ({m}) moves to high." + (f" high would be larger, so {back} moves back." if back is not None else " Both halves now have the same size."), heap(lo, "low (negated)", on=[0]), heap(hi, "high", on=[0] if hi else None))
        v(f"The median is {med:g}: " + ("low has one more number, so its top is the middle." if len(lo) > len(hi) else f"the average of the two tops {-lo[0]} and {hi[0]}."), heap(lo, "low (negated)", on=[0]), heap(hi, "high", on=[0] if hi and len(lo) == len(hi) else None), var(median=f"{med:g}"))
