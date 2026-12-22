from dsl import *

problem(252, mins=20, pre=["217"], badge="sort by start & pairwise",
  tool="""Lists of lists are sorted by their first item, then by the second. After sorting, only neighbours need to be compared: `zip(items, items[1:])` gives all pairs of neighbours.""",
  warm="""
  items = sorted([[5, 6], [1, 4], [1, 2]])
  print(items)
  for a, b in zip(items, items[1:]):
      print(a, b)
  """,
  swift="Swift arrays of arrays are not Comparable; you would write `sorted { $0[0] < $1[0] }`.",
  desc="""`intervals` contains meetings `[start, end]`. Return whether one person can attend all of them. If one ends exactly when the next begins, that is not a conflict.""",
  cons=["0 ≤ len(intervals) ≤ 10,000", "start < end"],
  quiz=["Do [1, 5] and [5, 8] conflict?", "No, one ends when the other begins", "Yes, both contain 5", "Only if a third one is added", "The end does not count as part of the meeting."],
  hints=["In which order would you write the meetings in a calendar to see conflicts at once?",
    "Sort by start. Then a conflict exists exactly if some meeting begins before the previous one ends.",
    """```
    sort by start
    for each neighbouring pair a, b:
        if b starts before a ends: return False
    return True
    ```"""],
  brute="""
  class Solution:
      def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
          for i in range(len(intervals)):
              for j in range(i + 1, len(intervals)):
                  a, b = intervals[i], intervals[j]
                  if a[0] < b[1] and b[0] < a[1]:
                      return False
          return True
  """, slow="Compares every pair. The condition is worth remembering: two intervals overlap if each begins before the other ends.",
  best="""
  class Solution:
      def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
          meetings = «sorted(intervals)¦in order of their start»
          for first, second in «zip(meetings, meetings[1:])¦every meeting with its successor»:
              if «second[0] < first[1]¦does the next one begin too early?»:
                  return «False¦a conflict was found»
          return «True¦no conflict anywhere»
  """,
  idiom="""`sorted` leaves the caller's list unchanged, while `intervals.sort()` would change it. In Python 3.10+ `itertools.pairwise(meetings)` replaces the zip.""",
  time="O(n log n)", space="O(n)", big="Sorting dominates. The sorted copy needs O(n).",
  wrong=[("O(n)", "O(1)"), ("O(n²)", "O(n)"), ("O(log n)", "O(1)")],
  take="Overlaps: sort by start, then compare only neighbours.",
  vis=[([[[0, 30], [5, 10], [15, 20]]], False, "The first lasts until 30."), ([[[7, 10], [2, 4]]], True, "No overlap."), ([[]], True, "No meetings.")],
  hid=[("one", [[[1, 2]]]), ("touching", [[[1, 5], [5, 8]]]), ("equal", [[[3, 4], [3, 4]]]), ("one inside another", [[[1, 10], [3, 4]]]), ("unsorted conflict", [[[8, 11], [1, 3], [2, 5]]]), ("large input", "[[[i * 2, i * 2 + 2] for i in range(10000)]]")])

@viz(252, "Sort, then look at neighbours")
def _(v):
    a = [[9, 12], [1, 4], [11, 14], [5, 8]]
    v("Unsorted, any two meetings could conflict.", ivs([(s, e) for s, e in a], "meetings"))
    a.sort(); C = lambda on=(), done=(): ivs([(s, e, "active" if i in on else "done" if i in done else "") for i, (s, e) in enumerate(a)], "sorted by start")
    v("Sorted by start, it is enough to compare each meeting with the next.", C())
    for i in range(3):
        bad = a[i + 1][0] < a[i][1]
        v(f"{a[i + 1]} begins at {a[i + 1][0]}, and {a[i]} ends at {a[i][1]}. " + ("It begins too early: return False." if bad else "No conflict."), C([i, i + 1], range(i)))

problem(56, mins=30, pre=["252"], badge="changing the last item",
  tool="""`merged[-1]` is the last item. If it is a list, you can change it directly: `merged[-1][1] = 9`. This would not be possible with a tuple.""",
  warm="""
  merged = [[1, 3]]
  merged[-1][1] = max(merged[-1][1], 6)
  merged.append([8, 9])
  print(merged)
  """,
  swift="`merged[merged.count - 1][1] = 9` in Swift.",
  desc="""Merge all overlapping `[start, end]` intervals and return the remaining ones. Intervals that only touch, such as [1, 4] and [4, 5], are merged as well.""",
  cons=["1 ≤ len(intervals) ≤ 10,000", "start ≤ end"],
  quiz=["What results from [1, 10] and [2, 3]?", "[1, 10]", "[1, 3]", "[2, 10]", "The second one lies completely inside the first. Therefore use the maximum of both ends."],
  compare="unordered",
  hints=["If the intervals are sorted by start, with which of the merged ones can the next interval overlap?",
    "Only with the last one. If it begins before or at the end of the last one, extend that end. Otherwise a new interval begins.",
    """```
    sort by start
    merged = [first interval]
    for start, end in the rest:
        if start <= merged[-1][1]: merged[-1][1] = max(old end, end)
        else: append [start, end]
    ```"""],
  brute="""
  class Solution:
      def merge(self, intervals: list[list[int]]) -> list[list[int]]:
          result = []
          for start, end in intervals:
              apart = []
              for a, b in result:
                  if a <= end and start <= b:
                      start, end = min(start, a), max(end, b)
                  else:
                      apart.append([a, b])
              result = apart + [[start, end]]
          return result
  """, slow="Without sorting each new interval is compared with all previous ones: O(n²).",
  best="""
  class Solution:
      def merge(self, intervals: list[list[int]]) -> list[list[int]]:
          merged = []
          for start, end in «sorted(intervals)¦in order of their start»:
              if merged and «start <= merged[-1][1]¦does it overlap with the last one?»:
                  merged[-1][1] = «max(merged[-1][1], end)¦the later end wins»
              else:
                  «merged.append([start, end])¦a new, separate interval»
          return merged
  """,
  idiom="""`for start, end in ...` unpacks each interval, which is easier to read than `x[0]` and `x[1]`. `[start, end]` creates a new list, so the input is not changed.""",
  time="O(n log n)", space="O(n)", big="Sorting dominates; the pass afterwards is linear.",
  wrong=[("O(n)", "O(1)"), ("O(n²)", "O(1)"), ("O(n log n)", "O(1)")],
  take="Merge intervals: sort by start and extend the last one with max(ends).",
  vis=[([[[1, 3], [2, 6], [8, 10], [15, 18]]], [[1, 6], [8, 10], [15, 18]], "The first two overlap."), ([[[1, 4], [4, 5]]], [[1, 5]], "Touching is enough."), ([[[1, 2]]], [[1, 2]], "One interval.")],
  hid=[("one inside another", [[[1, 10], [2, 3]]]), ("unsorted", [[[5, 6], [1, 2], [2, 4]]]), ("chain", [[[1, 3], [3, 5], [5, 7]]]), ("all apart", [[[1, 2], [4, 5]]]), ("equal", [[[1, 2], [1, 2]]]), ("point", [[[3, 3], [1, 4]]]), ("large input", "[(lambda s: [[x, x + random.randint(0, 9)] for x in s])([random.randint(0, 50000) for _ in range(5000)])]")])

@viz(56, "Extending the last one")
def _(v):
    a = sorted([[1, 3], [2, 6], [4, 5], [8, 10], [10, 12]]); m = []
    v("The intervals are sorted by start.", ivs([(s, e) for s, e in a], "intervals"))
    for i, (s, e) in enumerate(a):
        if m and s <= m[-1][1]: o = m[-1][1]; m[-1][1] = max(o, e); t = f"[{s}, {e}] begins at {s}, not after the last end {o}. Extend: the end is max({o}, {e}) = {m[-1][1]}."
        else: t = f"[{s}, {e}] " + (f"begins after {m[-1][1]}, so it is a new interval." if m else "is the first one."); m.append([s, e])
        v(t, ivs([(x, y, "active" if k == i else "done" if k < i else "") for k, (x, y) in enumerate(a)], "intervals"), ivs([(x, y, "active" if k == len(m) - 1 else "") for k, (x, y) in enumerate(m)], "merged"))

problem(57, mins=30, pre=["56"], badge="three-phase loop",
  tool="""Three `while` loops with the same index `i` can divide a list into three sections: before, within and after. Each continues where the last one stopped.
  `result += items[i:]` appends all remaining items.""",
  warm="""
  nums, i = [1, 2, 6, 7, 9], 0
  while i < len(nums) and nums[i] < 5:
      i += 1
  print(nums[:i], nums[i:])
  """,
  swift="`result += items[i...]` in Swift.",
  desc="""`intervals` is sorted by start and has no overlaps. Insert `newInterval` and merge whatever overlaps with it. Return the resulting list, again sorted. Touching counts as overlapping.""",
  cons=["0 ≤ len(intervals) ≤ 10,000", "Sorted and without overlaps"],
  quiz=["What is the result if `intervals` is empty?", "[newInterval]", "[]", "None", "There is nothing to compare, so only the new one remains."],
  hints=["The list consists of three sections in relation to the new interval. Which ones?",
    "Everything that ends before the new one: copy. Everything that overlaps: merge into the new one. Everything after it: copy.",
    """```
    i = 0
    while intervals[i] ends before start: copy it, i += 1
    while intervals[i] begins at or before end:
        start = min(start, its start); end = max(end, its end); i += 1
    append [start, end]
    append the rest
    ```
    Every loop also has to check `i < len(intervals)`."""],
  brute="""
  class Solution:
      def insert(self, intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
          merged = []
          for start, end in sorted(intervals + [newInterval]):
              if merged and start <= merged[-1][1]:
                  merged[-1][1] = max(merged[-1][1], end)
              else:
                  merged.append([start, end])
          return merged
  """, slow="Appends, sorts and uses Merge Intervals: O(n log n). Simple and often good enough, but the given order is not used.",
  best="""
  class Solution:
      def insert(self, intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
          start, end = newInterval
          result, i, n = [], 0, len(intervals)
          while i < n and «intervals[i][1] < start¦does it end before the new one?»:
              result.append(intervals[i])
              i += 1
          while i < n and «intervals[i][0] <= end¦does it begin before the new one ends?»:
              start = «min(start, intervals[i][0])¦the earlier start»
              end = «max(end, intervals[i][1])¦the later end»
              i += 1
          result.append([start, end])
          return result + «intervals[i:]¦everything behind it»
  """,
  idiom="""Three simple loops are easier to verify than one loop with many conditions. If the slice is empty at the end, `+` adds nothing.""",
  time="O(n)", space="O(n)", big="Each interval is looked at once. The result needs O(n).",
  wrong=[("O(n log n)", "O(1)"), ("O(log n)", "O(1)"), ("O(n²)", "O(n)")],
  take="Insert into sorted intervals: copy before, merge the overlap, copy after.",
  vis=[([[[1, 3], [6, 9]], [2, 5]], [[1, 5], [6, 9]], "Overlaps only with the first."), ([[[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]], [[1, 2], [3, 10], [12, 16]], "Three are merged."), ([[], [5, 7]], [[5, 7]], "Empty list.")],
  hid=[("at the front", [[[5, 6]], [1, 2]]), ("at the end", [[[1, 2]], [5, 6]]), ("inside", [[[1, 9]], [3, 4]]), ("around everything", [[[2, 3], [5, 6]], [1, 9]]), ("touching", [[[1, 2], [5, 6]], [2, 5]]), ("in a gap", [[[1, 2], [8, 9]], [4, 5]]), ("large input", "[[[i * 3, i * 3 + 1] for i in range(5000)], [600, 9000]]")])

@viz(57, "Before, overlapping, after")
def _(v):
    a = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 14]]; s, e = 4, 8; R = []; i = 0
    I = lambda on, done: ivs([(x, y, "active" if k in on else "done" if k in done else "") for k, (x, y) in enumerate(a)] + [(s, e, "active")], "intervals (last row: new)")
    v("[4, 8] is to be inserted. It is shown in the last row.", I([], []))
    while a[i][1] < s: R.append(a[i]); v(f"{a[i]} ends before {s}. Copy it unchanged.", I([i], range(i)), arr(R, "result")); i += 1
    while i < 5 and a[i][0] <= e: o = a[i]; s, e = min(s, o[0]), max(e, o[1]); v(f"{o} overlaps. The new interval grows to [{s}, {e}].", I([i], range(i)), arr(R, "result")); i += 1
    R.append([s, e]); v(f"{a[i]} begins after {e}. Append the merged interval [{s}, {e}].", I([], range(i)), arr(R, "result", on=[len(R) - 1]))
    R += a[i:]; v("Append the rest unchanged.", I([], range(5)), arr(R, "result", done=range(len(R))))

problem(253, mins=35, pre=["252", "1046"], badge="two sorted lists",
  tool="""Start and end times may be sorted *separately* if only the number of simultaneous events matters. A generator with sorted: `sorted(x[0] for x in items)`.""",
  warm="""
  items = [[0, 30], [5, 10], [15, 20]]
  print(sorted(x[0] for x in items))
  print(sorted(x[1] for x in items))
  """,
  swift="`items.map { $0[0] }.sorted()` in Swift.",
  desc="""`intervals` contains meetings `[start, end]`. Return the smallest number of rooms that is needed so that no two meetings are in the same room at the same time. A room that becomes free at time t can be used again at t.""",
  cons=["0 ≤ len(intervals) ≤ 10,000", "start < end"],
  quiz=["[1, 5], [5, 8] and [8, 9]: how many rooms?", "1", "2", "3", "Each one begins just when the previous one ends."],
  hints=["The number of rooms is the largest number of meetings that take place at the same time. When does this number change?",
    "At each start it rises by 1, at each end it falls by 1. Sort starts and ends separately and go through the starts: if the earliest end is not later, a room is free.",
    """```
    starts, ends = both sorted
    rooms = e = 0
    for start in starts:
        if start >= ends[e]: e += 1        # reuse the room
        else: rooms += 1                   # open a new room
    return rooms
    ```"""],
  brute="""
  import heapq


  class Solution:
      def minMeetingRooms(self, intervals: list[list[int]]) -> int:
          ends = []
          for start, end in sorted(intervals):
              if ends and ends[0] <= start:
                  heapq.heapreplace(ends, end)
              else:
                  heapq.heappush(ends, end)
          return len(ends)
  """, slow="Not slower: a heap holds the end time of each room. This version also tells you which room becomes free.",
  best="""
  class Solution:
      def minMeetingRooms(self, intervals: list[list[int]]) -> int:
          starts = «sorted(start for start, end in intervals)¦all start times in order»
          ends = «sorted(end for start, end in intervals)¦all end times in order»
          rooms = e = 0
          for start in starts:
              if «start >= ends[e]¦has the earliest meeting ended already?»:
                  «e += 1¦its room is used again»
              else:
                  «rooms += 1¦all rooms are occupied»
          return rooms
  """,
  idiom="""It does not matter *which* meeting ends, only that one does. That is why the pairs may be separated.""",
  time="O(n log n)", space="O(n)", big="Sorting twice, then one pass.",
  wrong=[("O(n)", "O(1)"), ("O(n²)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Largest number of simultaneous intervals: sort starts and ends separately and compare.",
  vis=[([[[0, 30], [5, 10], [15, 20]]], 2, "The second and third can share a room."), ([[[7, 10], [2, 4]]], 1, "One after the other."), ([[]], 0, "No meetings.")],
  hid=[("one", [[[1, 2]]]), ("touching", [[[1, 5], [5, 8], [8, 9]]]), ("all at the same time", [[[1, 4], [1, 4], [1, 4]]]), ("staircase", [[[1, 4], [2, 5], [3, 6], [4, 7]]]), ("nested", [[[1, 10], [2, 9], [3, 8]]]), ("large input", "[[(lambda a: [a, a + random.randint(1, 100)])(random.randint(0, 5000)) for _ in range(5000)]]")])

@viz(253, "Is a room free?")
def _(v):
    a = sorted([[0, 9], [1, 3], [2, 5], [4, 7], [6, 8]]); S = [x for x, _ in a]; E = sorted(y for _, y in a); r = e = 0
    v("Sort the start times and the end times separately.", ivs([(x, y) for x, y in a], "meetings"), arr(S, "starts"), arr(E, "ends", e=0), var(rooms=0))
    for i, s in enumerate(S):
        if s >= E[e]: m = f"Start {s}: the earliest end is {E[e]}, so a room has become free. Use it again."; e += 1
        else: r += 1; m = f"Start {s}: the earliest end is only {E[e]}. No room is free, so open room {r}."
        v(m, ivs([(x, y, "active" if x == s else "") for x, y in a], "meetings", marker=s), arr(S, "starts", on=[i], done=range(i)), arr(E, "ends", done=range(e), e=e), var(rooms=r))
    v(f"{r} rooms are enough.", ivs([(x, y) for x, y in a], "meetings"), var(rooms=r))

problem(435, mins=30, pre=["252", "55"], badge="sort by end",
  tool="""`key=lambda x: x[1]` sorts by the second item. What you sort by is often the most important decision in a greedy algorithm: here the *end* and not the start.""",
  warm="""
  items = [[1, 9], [2, 3], [4, 5]]
  print(sorted(items, key=lambda x: x[1]))
  """,
  swift="`items.sorted { $0[1] < $1[1] }` in Swift.",
  desc="""Return how many `intervals` have to be removed at least so that the remaining ones do not overlap. Intervals that only touch do not overlap.""",
  cons=["1 ≤ len(intervals) ≤ 100,000", "start < end"],
  quiz=["[1, 10], [2, 3], [4, 5]: which should be removed?", "Only [1, 10]", "[2, 3] and [4, 5]", "None", "Then two intervals remain instead of one."],
  hints=["Ask the opposite: how many intervals can remain? Which one should you keep first?",
    "The one that ends first, because it leaves the most space. Then always the next one that begins after that end.",
    """```
    sort by end
    kept = 0; free_from = -infinity
    for start, end in intervals:
        if start >= free_from:
            kept += 1; free_from = end
    return len(intervals) - kept
    ```"""],
  brute="""
  class Solution:
      def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
          items = sorted(intervals)
          dp = [1] * len(items)
          for i in range(len(items)):
              for j in range(i):
                  if items[j][1] <= items[i][0]:
                      dp[i] = max(dp[i], dp[j] + 1)
          return len(items) - max(dp)
  """, slow="DP as in Longest Increasing Subsequence: O(n²).",
  best="""
  class Solution:
      def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
          kept = 0
          free_from = «float("-inf")¦the calendar is empty»
          for start, end in sorted(intervals, key=«lambda x: x[1]¦by the end time»):
              if «start >= free_from¦does it fit behind the last one kept?»:
                  «kept += 1¦keep this interval»
                  free_from = «end¦occupied until here»
          return len(intervals) - kept
  """,
  idiom="""This is the classic activity selection problem. Sorting by start would fail on [1, 10], [2, 3], [4, 5].""",
  time="O(n log n)", space="O(n)", big="Sorting dominates.",
  wrong=[("O(n)", "O(1)"), ("O(n²)", "O(n)"), ("O(2ⁿ)", "O(n)")],
  take="Keep as many intervals as possible: sort by end and take each one that still fits.",
  vis=[([[[1, 2], [2, 3], [3, 4], [1, 3]]], 1, "Without [1, 3] nothing overlaps."), ([[[1, 2], [1, 2], [1, 2]]], 2, "Only one can stay."), ([[[1, 2], [2, 3]]], 0, "They only touch.")],
  hid=[("one", [[[5, 6]]]), ("one long", [[[1, 10], [2, 3], [4, 5]]]), ("negatives", [[[-5, -1], [-3, 0], [0, 4]]]), ("chain", [[[1, 3], [2, 4], [3, 5], [4, 6]]]), ("nested", [[[1, 9], [2, 8], [3, 7]]]), ("large input", "[[(lambda a: [a, a + random.randint(1, 50)])(random.randint(-5000, 5000)) for _ in range(5000)]]")])

@viz(435, "Whoever ends first may stay")
def _(v):
    a = sorted([[1, 6], [2, 3], [3, 5], [4, 8], [6, 9], [7, 8]], key=lambda x: x[1]); k = 0; f = 0; K, X = [], []
    I = lambda on=None: ivs([(s, e, "active" if i == on else "done" if i in K else "") for i, (s, e) in enumerate(a)], "sorted by end", marker=f or None)
    v("Sort by the end. An early end leaves the most room for the others.", I())
    for i, (s, e) in enumerate(a):
        if s >= f: k += 1; m = f"[{s}, {e}] begins at or after {f}. Keep it; now everything up to {e} is occupied." if K else f"[{s}, {e}] ends first of all. Keep it."; f = e; K.append(i); v(m, I(i), var(kept=k, free_from=f))
        else: X.append(i); v(f"[{s}, {e}] begins before {f} and overlaps. Remove it.", I(i), var(kept=k, free_from=f))
    v(f"{k} intervals remain, so {6 - k} are removed.", I(), var(kept=k, removed=6 - k))

problem(1851, mins=50, pre=["253", "215"], badge="offline queries",
  tool="""If the order of the queries does not matter for the calculation, sort them first. `sorted(set(queries))` also removes repeats. The results are kept in a dict and put in the original order at the end.""",
  warm="""
  queries = [5, 1, 5]
  answer = {q: q * 10 for q in sorted(set(queries))}
  print(answer)
  print([answer[q] for q in queries])
  """,
  swift="`Set(queries).sorted()` in Swift.",
  desc="""`intervals` contains `[left, right]`, and both ends belong to the interval. Its size is right - left + 1. For every number in `queries` return the size of the *smallest* interval that contains it, or -1 if there is none.""",
  cons=["1 ≤ number of intervals, queries ≤ 100,000", "1 ≤ values ≤ 10⁷"],
  quiz=["How large is the interval [4, 4]?", "1", "0", "4", "Both ends count: 4 - 4 + 1."],
  hints=["If you process the queries from small to large, which intervals become relevant, and which are finished for good?",
    "Sort intervals and queries. For each query add all intervals that begin by then to a heap ordered by size. Remove from the top whatever has already ended. The top is the answer.",
    """```
    sort intervals by start
    for q in the sorted queries:
        push (size, right) of all intervals with left <= q
        while the top of the heap has right < q: pop it
        answer[q] = size at the top, or -1
    return the answers in the original order
    ```"""],
  brute="""
  class Solution:
      def minInterval(self, intervals: list[list[int]], queries: list[int]) -> list[int]:
          return [min((right - left + 1 for left, right in intervals if left <= q <= right), default=-1) for q in queries]
  """, slow="Checks every interval for every query. One readable line, but O(n · q).",
  best="""
  import heapq


  class Solution:
      def minInterval(self, intervals: list[list[int]], queries: list[int]) -> list[int]:
          intervals = sorted(intervals)
          heap, i, answer = [], 0, {}  # heap of (size, right end)
          for q in «sorted(set(queries))¦every different query, from small to large»:
              while i < len(intervals) and «intervals[i][0] <= q¦has this interval begun?»:
                  left, right = intervals[i]
                  heapq.heappush(heap, («right - left + 1¦size with both ends», right))
                  i += 1
              while heap and «heap[0][1] < q¦did the smallest one end already?»:
                  «heapq.heappop(heap)¦it is of no use for later queries either»
              answer[q] = «heap[0][0] if heap else -1¦size of the smallest one, or -1»
          return [answer[q] for q in queries]
  """,
  idiom="""Expired intervals may stay deeper in the heap. They are removed only when they come to the top. This is called lazy deletion, and you know it from Dijkstra.""",
  time="O(n log n + q log q)", space="O(n + q)", big="Both lists are sorted, and every interval enters and leaves the heap at most once.",
  wrong=[("O(n · q)", "O(1)"), ("O(n + q)", "O(n)"), ("O(q log n)", "O(1)")],
  take="Many point queries on intervals: sort both, keep a heap by size, and drop expired ones at the top.",
  vis=[([[[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5]], [3, 3, 1, 4], "4 lies in [4, 4], which has size 1."), ([[[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22]], [2, -1, 4, 6], "19 is in no interval."), ([[[5, 5]], [1]], [-1], "Too small.")],
  hid=[("same query twice", [[[1, 3]], [2, 2]]), ("both ends count", [[[2, 6]], [2, 6]]), ("behind everything", [[[1, 2]], [9]]), ("expired one hides another", [[[1, 2], [1, 9]], [5]]), ("unsorted", [[[6, 7], [1, 10], [3, 4]], [7, 3, 9]]), ("large input", "[[(lambda a: [a, a + random.randint(0, 300)])(random.randint(1, 9000)) for _ in range(3000)], [random.randint(1, 9500) for _ in range(3000)]]")])

@viz(1851, "Smallest open interval on top")
def _(v):
    import heapq
    a = sorted([[1, 4], [2, 4], [3, 6], [4, 4]]); h = []; i = 0; ans = {}
    I = lambda q: ivs([(l, r + 1, "active" if l <= q <= r else "") for l, r in a], "intervals (both ends included)", marker=q)
    v("The intervals are sorted by start, the queries by value: 2, 4, 5, 7.", ivs([(l, r + 1) for l, r in a], "intervals (both ends included)"))
    for q in (2, 4, 5, 7):
        new = []
        while i < 4 and a[i][0] <= q: l, r = a[i]; heapq.heappush(h, (r - l + 1, r)); new.append(a[i]); i += 1
        gone = []
        while h and h[0][1] < q: gone.append(heapq.heappop(h))
        ans[q] = h[0][0] if h else -1
        v(f"Query {q}: " + (f"add {', '.join(map(str, new))}. " if new else "") + (f"Remove {len(gone)} interval(s) that ended before {q}. " if gone else "") + (f"The smallest has size {ans[q]}." if h else "No interval contains it, so -1."), I(q), heap([f"{s} to {r}" for s, r in h], "heap: size, right end"), mp("answer", dict(ans), q))
