from dsl import *

problem(704, mins=20, pre=["167"], badge="// integer division",
  tool="""`(lo + hi) // 2` gives a whole number. With `/` you would get a float such as 3.0, and using that as an index raises TypeError.
  Python integers never overflow, so the usual warning about `lo + hi` does not apply.""",
  warm="""
  print((0 + 7) // 2, (0 + 7) / 2)
  items = [10, 20, 30]
  print(items[(0 + 2) // 2])
  """,
  swift="Swift needs `lo + (hi - lo) / 2` to avoid overflow. Python ints grow as needed.",
  desc="""`nums` is sorted in increasing order without repeats. Return the index of `target`, or -1 if it is not there. The solution must run in O(log n).""",
  cons=["1 ≤ len(nums) ≤ 10,000", "Sorted, all values different"],
  quiz=["Why is the loop condition `lo <= hi` and not `lo < hi`?", "When lo equals hi, one candidate is still unchecked", "To avoid an endless loop", "Because the list may be empty", "For a list with one element, lo and hi both start at 0. With `<` it would never be examined."],
  hints=["Open the list in the middle, as you would a dictionary. One look tells you which half to forget.",
    "Keep a range [lo, hi] that must contain the target if it exists. Compare the middle value and move one border past it.",
    """```
    lo = 0, hi = last index
    while lo <= hi:
        mid = (lo + hi) // 2
        if found: return mid
        if nums[mid] is too small: lo = mid + 1
        else: hi = mid - 1
    return -1
    ```
    The `+ 1` and `- 1` guarantee that the range shrinks."""],
  brute="""
  class Solution:
      def search(self, nums: list[int], target: int) -> int:
          for i, n in enumerate(nums):
              if n == target:
                  return i
          return -1
  """, slow="Checks up to every element: O(n). It ignores the sorted order.",
  best="""
  class Solution:
      def search(self, nums: list[int], target: int) -> int:
          lo, hi = 0, len(nums) - 1  # both ends are included
          while «lo <= hi¦is at least one candidate left?»:
              mid = «(lo + hi) // 2¦the middle as a whole number»
              if nums[mid] == target:
                  return mid
              if nums[mid] < target:
                  lo = «mid + 1¦mid is too small, so drop it and everything left of it»
              else:
                  hi = «mid - 1¦mid is too big, so drop it and everything right of it»
          return -1
  """,
  idiom="""The standard library offers `bisect.bisect_left(nums, target)`, which finds the insertion point. Being able to write the loop yourself is what the next problems need.""",
  time="O(log n)", space="O(1)", big="Each step halves the range. 10,000 elements need at most 14 steps.",
  wrong=[("O(n)", "O(1)"), ("O(n log n)", "O(1)"), ("O(log n)", "O(n)")],
  take="Sorted data and one target: halve the range until it is empty.",
  vis=[([[-4, 1, 3, 7, 9, 12], 9], 4, "9 is at index 4."), ([[-4, 1, 3, 7, 9, 12], 2], -1, "2 would sit between 1 and 3 but is missing."), ([[5], 5], 0, "One element, and it matches.")],
  hid=[("one element, missing", [[5], -5]), ("first", [[1, 2, 3, 4], 1]), ("last", [[1, 2, 3, 4], 4]), ("below everything", [[10, 20], 5]), ("above everything", [[10, 20], 25]), ("two elements", [[1, 3], 3]), ("large input", "[list(range(0, 20000, 2)), 13578]")])

@viz(704, "Halving the range")
def _(v):
    a, t = [-4, 1, 3, 7, 9, 12, 15], 9; lo, hi = 0, 6
    v(f"The target {t} must be inside the shaded range, if it exists.", arr(a, win=(lo, hi), lo=lo, hi=hi), var(target=t))
    while lo <= hi:
        m = (lo + hi) // 2
        if a[m] == t: v(f"nums[{m}] is {t}. Found it after looking at only a few values.", arr(a, win=(lo, hi), on=[m], lo=lo, mid=m, hi=hi), var(target=t)); return
        if a[m] < t: v(f"The middle value {a[m]} is smaller than {t}. Everything up to index {m} is too small, so move lo.", arr(a, win=(lo, hi), on=[m], lo=lo, mid=m, hi=hi), var(target=t)); lo = m + 1
        else: v(f"The middle value {a[m]} is larger than {t}. Everything from index {m} on is too big, so move hi.", arr(a, win=(lo, hi), on=[m], lo=lo, mid=m, hi=hi), var(target=t)); hi = m - 1

problem(74, mins=25, pre=["704"], badge="divmod()",
  tool="""`divmod(a, b)` returns the quotient and the remainder together: `divmod(7, 3)` is `(2, 1)`. It is handy for turning one number into a row and a column.
  `len(matrix)` is the number of rows, `len(matrix[0])` the number of columns.""",
  warm="""
  m = [[1, 2, 3], [4, 5, 6]]
  r, c = divmod(4, 3)
  print(r, c, m[r][c])
  print(len(m), len(m[0]))
  """,
  swift="Same as Swift's `quotientAndRemainder(dividingBy:)`, but short enough to use.",
  desc="""Each row of `matrix` is sorted from left to right, and each row starts with a number larger than the last number of the row before it. Return whether `target` is present, in O(log(rows × columns)).""",
  cons=["1 ≤ rows, columns ≤ 100"],
  quiz=["In a 3 × 4 matrix, which cell is number 6 when counting from 0 row by row?", "Row 1, column 2", "Row 2, column 1", "Row 1, column 3", "6 // 4 = 1 and 6 % 4 = 2."],
  hints=["If you wrote the rows one after another on a single line, what would the result look like?",
    "Treat the matrix as one sorted list of rows × columns numbers and run ordinary binary search. Convert the middle position into a row and a column.",
    """```
    lo = 0, hi = rows * cols - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        row, col = divmod(mid, cols)
        compare matrix[row][col] with target as usual
    return False
    ```
    Divide by the number of *columns*."""],
  brute="""
  class Solution:
      def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
          for row in matrix:
              for value in row:
                  if value == target:
                      return True
          return False
  """, slow="Looks at every cell.",
  best="""
  class Solution:
      def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
          rows, cols = len(matrix), len(matrix[0])
          lo, hi = 0, «rows * cols - 1¦the last position if all rows were joined»
          while lo <= hi:
              mid = (lo + hi) // 2
              row, col = «divmod(mid, cols)¦position to row and column»  # same as mid // cols, mid % cols
              value = matrix[row][col]
              if value == target:
                  return True
              if «value < target¦is the answer further right?»:
                  lo = mid + 1
              else:
                  hi = «mid - 1¦drop the right part»
          return False
  """,
  idiom="""No data is copied: only the *index* is flattened. `divmod` with unpacking names both parts in one line.""",
  time="O(log(m · n))", space="O(1)", big="Binary search over m · n positions with constant work per step.",
  wrong=[("O(m · n)", "O(1)"), ("O(m + n)", "O(1)"), ("O(m · log n)", "O(1)")],
  take="A matrix that is sorted end to end is just a sorted list: map mid to a cell with divmod.",
  vis=[([[[1, 4, 6, 9], [12, 15, 18, 20], [25, 30, 33, 40]], 18], True, "18 is in the second row."), ([[[1, 4, 6, 9], [12, 15, 18, 20], [25, 30, 33, 40]], 10], False, "10 would fall between the first two rows."), ([[[7]], 7], True, "A 1 × 1 matrix.")],
  hid=[("first cell", [[[1, 2], [3, 4]], 1]), ("last cell", [[[1, 2], [3, 4]], 4]), ("single row", [[[1, 3, 5]], 3]), ("single column", [[[1], [3], [5]], 4]), ("too small", [[[5, 6]], 1]), ("too big", [[[5, 6]], 9]), ("large input", "[[list(range(r * 100, r * 100 + 100)) for r in range(100)], 7777]")])

@viz(74, "One sorted line, folded into rows")
def _(v):
    m, t = [[1, 4, 6, 9], [12, 15, 18, 20], [25, 30, 33, 40]], 18; lo, hi = 0, 11
    flat = [(i // 4, i % 4) for i in range(12)]
    v("Read row by row, all 12 numbers are in increasing order. Search them as one list.", grid(m, "matrix", dep=flat), var(target=t, lo=lo, hi=hi))
    while lo <= hi:
        mid = (lo + hi) // 2; r, c = divmod(mid, 4); x = m[r][c]
        msg = f"mid = {mid} → row {mid} // 4 = {r}, column {mid} % 4 = {c}. The value {x} "
        if x == t: v(msg + "is the target.", grid(m, "matrix", on=[(r, c)], dep=flat[lo:hi + 1]), var(target=t, lo=lo, mid=mid, hi=hi)); return
        v(msg + (f"is below {t}, so drop everything up to it." if x < t else f"is above {t}, so drop everything after it."), grid(m, "matrix", on=[(r, c)], dep=flat[lo:hi + 1]), var(target=t, lo=lo, mid=mid, hi=hi))
        if x < t: lo = mid + 1
        else: hi = mid - 1

problem(875, mins=30, pre=["704"], badge="math.ceil & sum()",
  tool="""Round up with `math.ceil(a / b)`, or stay in integers with `(a + b - 1) // b`. `sum(expression for x in items)` adds up a value for each item without building a list.""",
  warm="""
  import math
  print(math.ceil(7 / 3), (7 + 3 - 1) // 3)
  piles = [3, 6, 7]
  print(sum(math.ceil(p / 4) for p in piles))
  """,
  swift="`sum(f(p) for p in piles)` is `piles.reduce(0) { $0 + f($1) }`.",
  desc="""Koko eats bananas from the heaps in `piles` and has `h` hours. She picks a speed of k bananas per hour. Each hour she eats from one pile only; if fewer than k are left there, she finishes it and waits for the next hour. Return the smallest whole k that lets her finish in time.""",
  cons=["1 ≤ len(piles) ≤ h", "1 ≤ piles[i] ≤ 1,000,000,000"],
  quiz=["`piles = [30, 11]` and `h = 2`. What speed is needed?", "30", "21", "20", "With two hours and two piles, each pile must be finished within one hour, so the largest pile decides."],
  hints=["You are not searching in `piles`. You are searching among possible speeds. If speed 5 is enough, what do you know about speed 6?",
    "Feasible speeds form a pattern: no, no, no, yes, yes, yes. Binary search for the first yes between 1 and max(piles).",
    """```
    lo = 1, hi = max(piles)
    while lo < hi:
        k = (lo + hi) // 2
        hours = sum of ceil(pile / k) over all piles
        if hours <= h: hi = k        # works, try slower
        else: lo = k + 1             # too slow
    return lo
    ```
    Keep k in the range when it works, so use `hi = k`, not `k - 1`."""],
  brute="""
  class Solution:
      def minEatingSpeed(self, piles: list[int], h: int) -> int:
          k = 1
          while sum((p + k - 1) // k for p in piles) > h:
              k += 1
          return k
  """, slow="Tries every speed from 1. With piles up to a billion this may take a billion rounds.",
  best="""
  class Solution:
      def minEatingSpeed(self, piles: list[int], h: int) -> int:
          lo, hi = «1, max(piles)¦slowest and fastest useful speed»
          while lo < hi:  # stops when one speed is left
              k = (lo + hi) // 2
              hours = «sum((p + k - 1) // k for p in piles)¦total hours, rounding each pile up»  # integer ceiling
              if «hours <= h¦is this speed fast enough?»:
                  hi = «k¦k works, so keep it as a candidate»
              else:
                  lo = «k + 1¦k is too slow, so drop it»
          return lo
  """,
  idiom="""`(p + k - 1) // k` rounds up without floats, so it stays exact for huge numbers. A generator inside `sum()` avoids a temporary list.""",
  time="O(n · log m)", space="O(1)", big="m is the largest pile. There are log m speeds to test, and each test adds up n piles.",
  wrong=[("O(n · m)", "O(1)"), ("O(n log n)", "O(1)"), ("O(log n)", "O(1)")],
  take="“Smallest value that works”: binary search on the answer when working stays true above it.",
  vis=[([[3, 6, 7, 11], 8], 4, "Hours at speed 4: 1 + 2 + 2 + 3 = 8."), ([[30, 11], 2], 30, "One hour per pile."), ([[5], 5], 1, "One banana an hour is enough.")],
  hid=[("one pile, one hour", [[9], 1]), ("plenty of time", [[4, 4], 100]), ("tight", [[30, 11, 23, 4, 20], 5]), ("one spare hour", [[30, 11, 23, 4, 20], 6]), ("equal piles", [[8, 8, 8], 6]), ("huge pile", [[1000000000], 2]), ("large input", "[[random.randint(1, 10**9) for _ in range(10000)], 20000]")])

@viz(875, "Searching among speeds")
def _(v):
    p, h = [3, 6, 7, 11], 8; lo, hi = 1, 11; sp = list(range(1, 12))
    v("Possible speeds run from 1 to the largest pile. Slow ones fail, fast ones work. Find the first that works.", arr(p, "piles"), arr(sp, "speed k", win=(0, 10), lo=lo - 1, hi=hi - 1), var(h=h))
    while lo < hi:
        k = (lo + hi) // 2; hrs = [-(-x // k) for x in p]; total = sum(hrs)
        v(f"Speed {k} takes {' + '.join(map(str, hrs))} = {total} hours. " + (f"That fits in {h}, so {k} may be the answer, but try slower." if total <= h else f"That is more than {h}, so {k} and everything slower fail."), arr(hrs, "hours per pile"), arr(sp, "speed k", win=(lo - 1, hi - 1), on=[k - 1], lo=lo - 1, k=k - 1, hi=hi - 1), var(h=h, hours=total))
        if total <= h: hi = k
        else: lo = k + 1
    v(f"One speed is left: {lo}. It is the slowest that works.", arr(p, "piles"), arr(sp, "speed k", on=[lo - 1], lo=lo - 1), var(h=h))

problem(153, mins=25, pre=["704"], badge="negative indexes",
  tool="""`nums[-1]` is the last item, `nums[-2]` the one before it. There is no need for `nums[len(nums) - 1]`.
  An accidental negative index does not crash. It silently reads from the end, which can hide bugs.""",
  warm="""
  nums = [4, 5, 1]
  print(nums[-1], nums[-3])
  print(nums[0] > nums[-1])
  """,
  swift="A negative index crashes in Swift. In Python it counts from the end.",
  desc="""A sorted list of different numbers was cut at some point and its two parts were swapped, for example `[4, 5, 6, 1, 2]`. It may also be unchanged. Return the smallest number in O(log n).""",
  cons=["1 ≤ len(nums) ≤ 5,000", "All values are different"],
  quiz=["What does your method have to return for `[1, 2, 3]`, which was not rotated?", "1, the first element", "3, the last element", "It cannot occur", "A rotation by 0 is allowed. Comparing with the right end handles this case without extra code."],
  hints=["The list consists of a high part followed by a low part. The answer is where the low part begins. How can one comparison tell you which part mid is in?",
    "Compare the middle value with the value at the right end. If it is larger, the drop lies to the right of mid. Otherwise the minimum is at mid or to its left.",
    """```
    lo = 0, hi = last index
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]: lo = mid + 1
        else: hi = mid
    return nums[lo]
    ```
    Do not compare with the left end: it fails on lists that are not rotated."""],
  brute="""
  class Solution:
      def findMin(self, nums: list[int]) -> int:
          smallest = nums[0]
          for n in nums:
              if n < smallest:
                  smallest = n
          return smallest
  """, slow="Reads everything, O(n), and never uses the ordering.",
  best="""
  class Solution:
      def findMin(self, nums: list[int]) -> int:
          lo, hi = 0, len(nums) - 1
          while «lo < hi¦more than one candidate left?»:
              mid = (lo + hi) // 2
              if «nums[mid] > nums[hi]¦is mid in the high part?»:
                  lo = «mid + 1¦the minimum is to the right of mid»
              else:
                  hi = «mid¦mid itself may be the minimum»
          return nums[lo]
  """,
  idiom="""`min(nums)` is the obvious one-liner and is O(n). The binary search uses the same "first yes" shape as Koko: the question is "am I already in the low part?".""",
  time="O(log n)", space="O(1)", big="The range halves each time.",
  wrong=[("O(n)", "O(1)"), ("O(n log n)", "O(1)"), ("O(log n)", "O(n)")],
  take="Rotated sorted list: compare mid with the right end to see which side the drop is on.",
  vis=[([[4, 5, 6, 1, 2]], 1, "The low part starts at index 3."), ([[1, 2, 3]], 1, "Not rotated."), ([[2, 1]], 1, "Two elements, rotated once.")],
  hid=[("single", [[8]]), ("minimum is last", [[2, 3, 4, 5, 1]]), ("minimum is second", [[9, 1, 2, 3, 4]]), ("negatives", [[3, 5, -7, -2, 0]]), ("even length", [[5, 6, 7, 8, 1, 2]]), ("large input", "[list(range(2500, 5000)) + list(range(2500))]")])

@viz(153, "Which side is the drop on?")
def _(v):
    a = [6, 8, 9, 1, 2, 4]; lo, hi = 0, 5
    v("A high part is followed by a low part. We look for the start of the low part.", arr(a, win=(lo, hi), lo=lo, hi=hi))
    while lo < hi:
        m = (lo + hi) // 2
        if a[m] > a[hi]: v(f"{a[m]} > {a[hi]}: mid is in the high part, so the minimum lies to its right.", arr(a, win=(lo, hi), on=[m, hi], lo=lo, mid=m, hi=hi)); lo = m + 1
        else: v(f"{a[m]} ≤ {a[hi]}: from mid to hi everything is in order, so the minimum is mid or to its left.", arr(a, win=(lo, hi), on=[m, hi], lo=lo, mid=m, hi=hi)); hi = m
    v(f"One candidate is left: {a[lo]}.", arr(a, on=[lo], lo=lo))

problem(33, mins=35, pre=["153"], badge="chained comparisons",
  tool="""Python lets you chain comparisons as in mathematics: `low <= x < high` means `low <= x and x < high`, and x is evaluated once.""",
  warm="""
  x = 7
  print(5 <= x < 10)
  print(5 <= x < 7)
  print(1 < 3 < 2)
  """,
  swift="Swift needs `low <= x && x < high` or `(low..<high).contains(x)`.",
  desc="""`nums` is a sorted list of different numbers that may have been rotated, for example `[5, 7, 9, 1, 3]`. Return the index of `target`, or -1. Aim for O(log n).""",
  cons=["1 ≤ len(nums) ≤ 5,000", "All values are different"],
  quiz=["In `[6, 7, 1, 2, 3]` you look at the middle value 1. Which side is fully sorted?", "The right side: 1, 2, 3", "The left side: 6, 7, 1", "Neither", "In a rotated list at least one half around mid is always in order. Here 1 ≤ 3, so it is the right one."],
  hints=["Cut a rotated list anywhere and at least one half is still in order. In an ordered half, two comparisons tell you whether the target is inside.",
    "Find out which half is sorted. If the target lies between the ends of that half, continue there. Otherwise continue in the other half.",
    """```
    while lo <= hi:
        mid = ...; if found return mid
        if nums[lo] <= nums[mid]:                    # left half sorted
            if nums[lo] <= target < nums[mid]: go left
            else: go right
        else:                                        # right half sorted
            if nums[mid] < target <= nums[hi]: go right
            else: go left
    return -1
    ```
    The `<=` in the first test matters when lo equals mid."""],
  brute="""
  class Solution:
      def search(self, nums: list[int], target: int) -> int:
          return nums.index(target) if target in nums else -1
  """, slow="Two linear scans, although the list is almost sorted.",
  best="""
  class Solution:
      def search(self, nums: list[int], target: int) -> int:
          lo, hi = 0, len(nums) - 1
          while lo <= hi:
              mid = (lo + hi) // 2
              if nums[mid] == target:
                  return mid
              if «nums[lo] <= nums[mid]¦is the left half in order?»:  # <= because lo may equal mid
                  if «nums[lo] <= target < nums[mid]¦is the target inside the left half?»:
                      hi = mid - 1
                  else:
                      lo = mid + 1
              else:  # then the right half is in order
                  if «nums[mid] < target <= nums[hi]¦is the target inside the right half?»:
                      lo = «mid + 1¦continue on the right»
                  else:
                      hi = mid - 1
          return -1
  """,
  idiom="""Chained comparisons make the range tests read like the drawing on paper. Two separate binary searches (first the pivot, then the target) are also O(log n) but longer.""",
  time="O(log n)", space="O(1)", big="Each step discards half of the range.",
  wrong=[("O(n)", "O(1)"), ("O(log² n)", "O(1)"), ("O(n log n)", "O(1)")],
  take="Searching a rotated list: one half is always sorted, so test whether the target lies in that half.",
  vis=[([[5, 7, 9, 1, 3], 1], 3, "1 is at index 3."), ([[5, 7, 9, 1, 3], 6], -1, "6 is not in the list."), ([[1, 2, 3], 3], 2, "Works without rotation too.")],
  hid=[("single, found", [[4], 4]), ("single, missing", [[4], 0]), ("two elements", [[3, 1], 1]), ("first element", [[4, 5, 6, 7, 0, 1, 2], 4]), ("last element", [[4, 5, 6, 7, 0, 1, 2], 2]), ("in the high part", [[4, 5, 6, 7, 0, 1, 2], 6]), ("large input", "[list(range(3000, 5000)) + list(range(3000)), 2999]")])

@viz(33, "One half is always in order")
def _(v):
    a, t = [6, 8, 9, 11, 1, 3, 4], 1; lo, hi = 0, 6
    while lo <= hi:
        m = (lo + hi) // 2
        if a[m] == t: v(f"nums[{m}] = {t}. Return {m}.", arr(a, win=(lo, hi), on=[m], lo=lo, mid=m, hi=hi), var(target=t)); return
        if a[lo] <= a[m]:
            inside = a[lo] <= t < a[m]
            v(f"{a[lo]} ≤ {a[m]}, so the left half is in order.", arr(a, win=(lo, m), on=[m], lo=lo, mid=m, hi=hi), var(target=t))
            v(f"{t} is {'inside' if inside else 'not inside'} the range {a[lo]} to {a[m]}, so continue on the {'left' if inside else 'right'}.", arr(a, win=(lo, m - 1) if inside else (m + 1, hi), on=[m], lo=lo, mid=m, hi=hi), var(target=t))
            if inside: hi = m - 1
            else: lo = m + 1
        else:
            inside = a[m] < t <= a[hi]
            v(f"{a[lo]} > {a[m]}, so the right half is the one in order. {t} is {'inside' if inside else 'not inside'} it.", arr(a, win=(m, hi), on=[m], lo=lo, mid=m, hi=hi), var(target=t))
            if inside: lo = m + 1
            else: hi = m - 1

problem(981, mins=30, pre=["704", "49"], badge="bisect module",
  tool="""`bisect_right(a, x)` returns the position after all items ≤ x in a sorted list, using binary search. Subtract 1 to get the last item ≤ x.
  `key=` lets it look at one part of each item (Python 3.10+).""",
  warm="""
  from bisect import bisect_right
  times = [2, 5, 9]
  print(bisect_right(times, 5), bisect_right(times, 4), bisect_right(times, 1))
  print(times[bisect_right(times, 7) - 1])
  """,
  swift="Swift's standard library has no equivalent. You would write the binary search by hand.",
  desc="""Build a class `TimeMap`. `set(key, value, timestamp)` stores a value for a key at a moment in time. `get(key, timestamp)` returns the value stored for that key at the latest moment not after `timestamp`, or `""` if there is none.""",
  cons=["Timestamps of set calls always increase", "Up to 200,000 calls", "Keys and values are non-empty strings"],
  quiz=["A key was set only at time 10. What does `get(key, 9)` return?", "\"\", because nothing existed yet", "The value from time 10", "It raises KeyError", "You may look back but never into the future."],
  kind="design", cls="TimeMap",
  hints=["For each key you have a history that is already sorted, because time only moves forward.",
    "Use a dict from key to a list of (timestamp, value). To answer get, binary search for the last timestamp that is not too late.",
    """```
    set: append (timestamp, value) to the key's list
    get:
        i = number of entries with timestamp <= the given one
        if i is 0: return ""
        return the value of entry i - 1
    ```
    Use `defaultdict(list)` and `bisect_right(entries, timestamp, key=...)`."""],
  brute="""
  class TimeMap:
      def __init__(self):
          self.log = []

      def set(self, key: str, value: str, timestamp: int) -> None:
          self.log.append((key, value, timestamp))

      def get(self, key: str, timestamp: int) -> str:
          for k, value, t in reversed(self.log):
              if k == key and t <= timestamp:
                  return value
          return ""
  """, slow="One long log for all keys, scanned backwards on every get.",
  best="""
  from bisect import bisect_right
  from collections import defaultdict


  class TimeMap:
      def __init__(self):
          self.history = «defaultdict(list)¦key -> list of entries»  # each list is sorted by time

      def set(self, key: str, value: str, timestamp: int) -> None:
          self.history[key].append(«(timestamp, value)¦a pair, time first»)

      def get(self, key: str, timestamp: int) -> str:
          entries = self.history[key]
          i = «bisect_right(entries, timestamp, key=lambda e: e[0])¦how many entries are not too late?»  # lambda picks the time
          return «entries[i - 1][1] if i else ""¦value of the last valid entry, or empty»  # i == 0 means none
  """,
  idiom="""`bisect` is binary search that has already been tested for you. Without the `if i` check, `entries[-1]` would quietly return the *newest* entry, a typical negative-index bug.""",
  time="O(log n) per get", space="O(n)", big="set appends in O(1). get searches the key's sorted history. All entries are kept.",
  wrong=[("O(n) per get", "O(n)"), ("O(1) per get", "O(n)"), ("O(log n) per get", "O(1)")],
  take="Latest entry not after a moment: keep a sorted history per key and use bisect_right - 1.",
  vis=[([["TimeMap", "set", "get", "get", "set", "get", "get"], [[], ["mood", "calm", 1], ["mood", 1], ["mood", 3], ["mood", "happy", 4], ["mood", 4], ["mood", 9]]], [None, None, "calm", "calm", None, "happy", "happy"], "At time 3 the latest entry is still the one from time 1."), ([["TimeMap", "set", "get", "get"], [[], ["a", "x", 10], ["a", 9], ["b", 20]]], [None, None, "", ""], "Too early, and an unknown key.")],
  hid=[("exact and between", [["TimeMap", "set", "set", "set", "get", "get", "get", "get"], [[], ["k", "a", 10], ["k", "b", 20], ["k", "c", 30], ["k", 10], ["k", 15], ["k", 29], ["k", 30]]]), ("two keys", [["TimeMap", "set", "set", "get", "get"], [[], ["x", "1", 1], ["y", "2", 2], ["x", 5], ["y", 1]]]), ("only gets", [["TimeMap", "get"], [[], ["none", 1]]]), ("same value again", [["TimeMap", "set", "set", "get"], [[], ["k", "v", 1], ["k", "v", 2], ["k", 2]]]), ("far future", [["TimeMap", "set", "get"], [[], ["k", "old", 1], ["k", 10000000]]]), ("many calls", "[['TimeMap'] + ['set'] * 10000 + ['get'] * 10000, [[]] + [['k', 'v%d' % i, i * 2 + 1] for i in range(10000)] + [['k', i] for i in range(1, 10001)]]")])

@viz(981, "Binary search in a key's history")
def _(v):
    h = [(1, "calm"), (4, "happy"), (8, "tired")]
    lab = [f"{t}: {x}" for t, x in h]
    v("Each set call appends (time, value). Time only moves forward, so the list is sorted.", mp("history", {"mood": lab}), arr(lab, "history[\"mood\"]"))
    for q in (6, 0, 8):
        i = sum(t <= q for t, _ in h)
        v(f"get(\"mood\", {q}): bisect_right counts {i} entr{'y' if i == 1 else 'ies'} with a time ≤ {q}.", arr(lab, "history[\"mood\"]", win=(0, i - 1), i=i), var(timestamp=q, i=i))
        v(f"The last of them is entry {i - 1}: “{h[i - 1][1]}”." if i else "There is no earlier entry, so return an empty string. Without this check, index -1 would return the newest value.", arr(lab, "history[\"mood\"]", on=[i - 1] if i else None), var(timestamp=q, result=h[i - 1][1] if i else '""'))

problem(4, mins=60, pre=["704", "875"], badge="conditional expressions",
  tool="""`value_if_true if condition else value_if_false` picks one of two values. It is useful for guarding an index: `a[i] if i < len(a) else float("inf")`.
  Only the chosen side is evaluated, so the index cannot fail.""",
  warm="""
  a = [4, 9]
  for i in range(3):
      x = a[i] if i < len(a) else float("inf")
      print(x)
  """,
  swift="This is `condition ? a : b` with the condition in the middle.",
  desc="""`nums1` and `nums2` are two sorted lists. Return the median of all their numbers taken together: the middle value, or the average of the two middle values if the total count is even. Aim for O(log(m + n)).""",
  cons=["0 ≤ m, n ≤ 1,000 and m + n ≥ 1", "One list may be empty"],
  quiz=["What is the median of `[1, 2]` and `[3, 4]`?", "2.5", "2", "3", "With four numbers the median is the average of the second and third: (2 + 3) / 2."],
  compare="float",
  hints=["The median splits all numbers into a lower half and an upper half of equal size. If you decide how many of the lower half come from the first list, the second list's share is fixed.",
    "Binary search that share in the shorter list. A split is right when the largest number on the left of each list is not greater than the smallest number on the right of the other list.",
    """```
    make a the shorter list; half = (m + n + 1) // 2
    lo = 0, hi = len(a)
    loop:
        i = (lo + hi) // 2;  j = half - i
        a_left, a_right = values around cut i   (-inf / inf at the borders)
        b_left, b_right = values around cut j
        if a_left > b_right: hi = i - 1
        elif b_left > a_right: lo = i + 1
        else: the cut is right -> compute the median
    ```
    Odd total: max(a_left, b_left). Even total: average with min(a_right, b_right)."""],
  brute="""
  class Solution:
      def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:
          merged = sorted(nums1 + nums2)
          mid = len(merged) // 2
          if len(merged) % 2:
              return merged[mid]
          return (merged[mid - 1] + merged[mid]) / 2
  """, slow="Merging everything is simple and good enough in practice, but it is not logarithmic.",
  best="""
  class Solution:
      def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:
          a, b = «sorted((nums1, nums2), key=len)¦the shorter list first»  # key=len compares lengths
          total = len(a) + len(b)
          half = (total + 1) // 2  # size of the lower half
          lo, hi = 0, len(a)
          while True:  # a valid cut always exists, so we always return
              i = (lo + hi) // 2  # how many of a go into the lower half
              j = «half - i¦the rest of the lower half comes from b»
              a_left = a[i - 1] if i > 0 else float("-inf")
              a_right = «a[i] if i < len(a) else float("inf")¦value right of the cut, or infinity»
              b_left = b[j - 1] if j > 0 else float("-inf")
              b_right = b[j] if j < len(b) else float("inf")
              if «a_left > b_right¦did we take too many from a?»:
                  hi = i - 1
              elif b_left > a_right:
                  lo = «i + 1¦take more from a»
              else:
                  low = max(a_left, b_left)
                  if total % 2:  # odd: 1 counts as True
                      return low
                  return «(low + min(a_right, b_right)) / 2¦average of the two middle values»
  """,
  idiom="""Infinity at the borders removes all special cases for empty sides. Searching the shorter list guarantees that j never becomes negative.""",
  time="O(log min(m, n))", space="O(1)", big="Only the shorter list is searched, and its range halves every step.",
  wrong=[("O(m + n)", "O(m + n)"), ("O(log m · log n)", "O(1)"), ("O((m + n) log(m + n))", "O(1)")],
  take="Median of two sorted lists: binary search the cut so that both left sides are ≤ both right sides.",
  vis=[([[1, 3], [2]], 2, "Together 1, 2, 3."), ([[1, 2], [3, 4]], 2.5, "(2 + 3) / 2."), ([[], [5]], 5, "One list is empty.")],
  hid=[("both have one", [[1], [2]]), ("no overlap", [[10, 11, 12], [1, 2]]), ("equal values", [[1, 1], [1, 1]]), ("negatives", [[-5, 3, 6], [-2, -1, 8, 9]]), ("very different sizes", [[4], [1, 2, 3, 5, 6, 7, 8]]), ("empty and even", [[], [2, 3]]), ("large input", "[list(range(0, 2000, 2)), list(range(1, 2000, 2))]")])

@viz(4, "Finding the right cut")
def _(v):
    a, b = [7, 8, 9], [1, 2, 3, 4]; half = 4; lo, hi = 0, 3; inf = float("inf")
    v("Choose how many numbers of the shorter list a belong to the lower half. b supplies the rest. The lower half needs 4 numbers.", arr(a, "a"), arr(b, "b"), var(half=half, lo=lo, hi=hi))
    while True:
        i = (lo + hi) // 2; j = half - i
        al = a[i - 1] if i else -inf; ar = a[i] if i < 3 else inf; bl = b[j - 1] if j else -inf; br = b[j] if j < 4 else inf
        pa, pb = arr(a, "a", win=(0, i - 1), i=i), arr(b, "b", win=(0, j - 1), j=j)
        v(f"Try i = {i} from a and j = {j} from b. The shaded numbers form the lower half.", pa, pb, var(a_left=al, a_right=ar, b_left=bl, b_right=br))
        if al > br: v(f"{text(al)} from a is larger than {text(br)}, which was left out of b. Take fewer from a.", pa, pb, var(a_left=al, b_right=br)); hi = i - 1
        elif bl > ar: v(f"{text(bl)} from b is larger than {text(ar)}, which was left out of a. Take more from a.", pa, pb, var(b_left=bl, a_right=ar)); lo = i + 1
        else:
            v(f"Both left values are ≤ both right values, so the cut is right. Seven numbers in total, so the median is max({text(al)}, {text(bl)}) = {max(al, bl)}.", pa, pb, var(median=max(al, bl))); return
