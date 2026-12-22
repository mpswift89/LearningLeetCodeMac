from dsl import *

problem(125, mins=20, pre=["Primer 2: Strings"], badge="str methods",
  tool="""Strings have test methods: `ch.isalnum()` is True for letters and digits, `ch.lower()` returns a lowercase copy.
  Strings are immutable, so `lower()` never changes the original. Use its return value.""",
  warm="""
  s = "A?"
  print(s[0].isalnum(), s[1].isalnum())
  print(s.lower(), s)
  """,
  swift="Swift needs `ch.isLetter || ch.isNumber`; Python has one method. `s[0]` works directly, without `String.Index`.",
  desc="""Ignore everything in the string `s` except letters and digits, and treat uppercase and lowercase as equal. Return `True` if what remains reads the same forwards and backwards.""",
  cons=["1 ≤ len(s) ≤ 200,000", "Printable ASCII characters"],
  quiz=["What is the answer for `\"?!\"`, which has no letters or digits?", "True, because an empty text reads the same both ways", "False, because there is nothing to compare", "It should raise an error", "After removing punctuation nothing is left. No mismatch can be found, so the result is True."],
  hints=["A palindrome mirrors around its centre: the first useful character must equal the last, the second must equal the second to last, and so on.",
    "Put one index at each end. Move each inward past characters that do not count, compare, and continue until they meet.",
    """```
    left = 0, right = last index
    while left < right:
        move left forward while it is not alphanumeric
        move right backward while it is not alphanumeric
        if the lowercase characters differ: return False
        step both inward
    return True
    ```
    Use `.isalnum()` and `.lower()`. The inner loops also need `left < right`."""],
  brute="""
  class Solution:
      def isPalindrome(self, s: str) -> bool:
          kept = ""
          for ch in s:
              if ch.isalnum():
                  kept = kept + ch.lower()
          return kept == kept[::-1]
  """, slow="Short and fine in practice, but it builds two extra strings of length n.",
  best="""
  class Solution:
      def isPalindrome(self, s: str) -> bool:
          left, right = «0, len(s) - 1¦first and last index»  # assigns two variables at once
          while left < right:
              while left < right and «not s[left].isalnum()¦skip characters that do not count»:
                  left += 1
              while left < right and not s[right].isalnum():
                  «right -= 1¦move inward from the right»  # Python has no -- operator
              if «s[left].lower() != s[right].lower()¦do they differ, ignoring case?»:
                  return False
              left += 1
              right -= 1
          return True
  """,
  idiom="""`kept == kept[::-1]` is the classic one-line palindrome test and a good thing to know. Two pointers give the same answer without storing anything.""",
  time="O(n)", space="O(1)", big="Each index only moves inward, so together they visit every character once. No copy of the string is made.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(n)"), ("O(log n)", "O(1)")],
  take="Comparing a sequence with its mirror image: one pointer at each end, moving inward.",
  vis=[(["Was it a car or a cat I saw?"], True, "Without spaces and case: wasitacaroracatisaw."), (["ab_a!"], True, "The underscore and ! are ignored, leaving aba."), (["hello"], False, "h and o differ immediately.")],
  hid=[("only punctuation", ["?!"]), ("single character", ["z"]), ("digit against letter", ["0P"]), ("mixed case pair", ["aA"]), ("even length mismatch", ["abca"]), ("punctuation at the ends", ["..level,,"]), ("large input", "['ab!' * 30000 + 'c' + '!ba' * 30000]")])

@viz(125, "Two ends moving inward")
def _(v):
    s = "Ta, cat"; l, r = 0, len(s) - 1
    v("One pointer starts at each end.", arr(s, "s", left=l, right=r))
    while l < r:
        if not s[l].isalnum():
            v(f"'{s[l]}' does not count, so move left past it.", arr(s, "s", on=[l], left=l, right=r)); l += 1; continue
        if not s[r].isalnum():
            v(f"'{s[r]}' does not count, so move right past it.", arr(s, "s", on=[r], left=l, right=r)); r -= 1; continue
        v(f"'{s[l]}' and '{s[r]}' match when case is ignored. Step both inward.", arr(s, "s", on=[l, r], done=list(range(l)) + list(range(r + 1, len(s))), left=l, right=r)); l += 1; r -= 1
    v("The pointers met without a mismatch, so this is a palindrome.", arr(s, "s", done=range(len(s)), left=l, right=r))

problem(167, mins=20, pre=["125", "1"], badge="while & pointers",
  tool="""Use `while` when you do not know the number of steps in advance. `while left < right:` repeats until the pointers meet.
  `elif` is Python's "else if", and there are no parentheses or braces around conditions.""",
  warm="""
  a, b = 0, 5
  while a < b:
      if a == 1:
          b -= 2
      else:
          a += 1
  print(a, b)
  """,
  swift="`elif` replaces `else if`. Swift's `while left < right { }` is the same loop.",
  desc="""`numbers` is sorted in increasing order. Find the two different positions whose values add up to `target` and return them as `[i, j]` with i < j, counting positions *from 1*. Exactly one pair exists. Use only constant extra memory.""",
  cons=["2 ≤ len(numbers) ≤ 30,000", "Sorted, may contain repeats and negatives", "O(1) extra space"],
  quiz=["`numbers = [1, 4]`, `target = 5`. What do you return?", "[1, 2]", "[0, 1]", "[1, 4]", "The problem counts from 1, so add 1 to both Python indexes when returning."],
  hints=["Because the list is sorted, a sum that is too small or too big tells you which end to change.",
    "Start with the smallest and the largest number. If the sum is too small, only a bigger left value can help. If it is too big, only a smaller right value can.",
    """```
    left = 0, right = last index
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target: return positions, counted from 1
        if total < target: left += 1
        else: right -= 1
    ```
    No dict is needed."""],
  brute="""
  class Solution:
      def twoSum(self, numbers: list[int], target: int) -> list[int]:
          for i in range(len(numbers)):
              for j in range(i + 1, len(numbers)):
                  if numbers[i] + numbers[j] == target:
                      return [i + 1, j + 1]
  """, slow="Ignores the fact that the list is sorted and tries every pair.",
  best="""
  class Solution:
      def twoSum(self, numbers: list[int], target: int) -> list[int]:
          left, right = 0, len(numbers) - 1
          while left < right:
              total = «numbers[left] + numbers[right]¦sum of the two ends»  # avoid the name sum: it is a built-in
              if total == target:
                  return «[left + 1, right + 1]¦positions counted from 1»
              if «total < target¦is the sum too small?»:
                  left += 1  # only a larger left value can raise the sum
              else:
                  «right -= 1¦only a smaller right value lowers the sum»
  """,
  idiom="""Compared with Two Sum's dict, the sorted order replaces the memory. Each comparison rules out one number for good.""",
  time="O(n)", space="O(1)", big="Every step moves one pointer inward, so there are at most n - 1 steps.",
  wrong=[("O(n)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n²)", "O(1)")],
  take="Sorted list and a target sum: start at both ends; too small moves left, too big moves right.",
  vis=[([[1, 3, 4, 8, 11], 12], [1, 5], "1 + 11 = 12, at positions 1 and 5."), ([[2, 5, 6, 9], 11], [1, 4], "2 + 9 = 11."), ([[-3, 0, 2, 7], 2], [2, 3], "0 + 2 = 2, at positions 2 and 3.")],
  hid=[("two elements", [[1, 4], 5]), ("equal values", [[3, 3], 6]), ("negatives", [[-10, -8, -2, -1], -9]), ("neighbours in the middle", [[1, 2, 5, 6, 20, 30], 11]), ("target zero", [[-5, -1, 0, 5], 0]), ("large input", "[list(range(0, 59998, 2)) + [100001, 100003], 200004]")])

@viz(167, "The sum tells you which end to move")
def _(v):
    a, t = [1, 3, 4, 8, 11], 11; l, r = 0, 4
    v(f"Start with the smallest and largest values. Target is {t}.", arr(a, "numbers", left=l, right=r), var(target=t))
    while l < r:
        s = a[l] + a[r]
        if s == t:
            v(f"{a[l]} + {a[r]} = {t}. Return positions {l + 1} and {r + 1}, counted from 1.", arr(a, "numbers", on=[l, r], left=l, right=r), var(target=t, total=s)); return
        if s < t:
            v(f"{a[l]} + {a[r]} = {s} is too small. Even the largest partner cannot save {a[l]}, so drop it.", arr(a, "numbers", on=[l, r], left=l, right=r), var(target=t, total=s)); l += 1
        else:
            v(f"{a[l]} + {a[r]} = {s} is too big. Even the smallest partner is too much for {a[r]}, so drop it.", arr(a, "numbers", on=[l, r], left=l, right=r), var(target=t, total=s)); r -= 1

problem(15, mins=40, pre=["167"], badge="list.sort()",
  tool="""`nums.sort()` sorts in place and returns None. `sorted(nums)` returns a new sorted list and leaves the original alone.
  Writing `nums = nums.sort()` is a classic mistake: it stores None.""",
  warm="""
  a = [3, 1, 2]
  b = sorted(a)
  print(a, b)
  print(a.sort(), a)
  """,
  swift="Same pair as Swift's `sort()` and `sorted()`.",
  desc="""From the list `nums`, find every combination of three values, taken from three different positions, that adds up to 0. Each combination of *values* may appear only once in the result. Order does not matter.""",
  cons=["3 ≤ len(nums) ≤ 3,000", "Values may repeat and may be negative"],
  quiz=["What is the answer for `[0, 0, 0, 0]`?", "[[0, 0, 0]]", "Four copies of [0, 0, 0]", "[]", "There are four ways to choose the positions, but all give the same values, so the triplet is listed once."],
  compare="unorderedDeep",
  hints=["Fix one number. What remains is a two-number problem you have already solved.",
    "Sort the list. For each number, run the two-pointer search on the part to its right with target `-number`. Sorting also puts equal values together, so duplicates can be skipped.",
    """```
    sort nums
    for each index i:
        skip if nums[i] equals the previous value
        left = i + 1, right = end
        while left < right:
            too small -> left += 1;  too big -> right -= 1
            zero -> record it, left += 1,
                    and keep moving left while it repeats the value just used
    ```
    `continue` skips to the next i. You can stop once `nums[i] > 0`."""],
  brute="""
  class Solution:
      def threeSum(self, nums: list[int]) -> list[list[int]]:
          found = set()
          n = len(nums)
          for i in range(n):
              for j in range(i + 1, n):
                  for k in range(j + 1, n):
                      if nums[i] + nums[j] + nums[k] == 0:
                          found.add(tuple(sorted((nums[i], nums[j], nums[k]))))
          return [list(t) for t in found]
  """, slow="Three nested loops: 3,000 numbers give 4.5 billion triples.",
  best="""
  class Solution:
      def threeSum(self, nums: list[int]) -> list[list[int]]:
          «nums.sort()¦sort in place»  # returns None, so do not assign it
          result = []
          for i, first in enumerate(nums):
              if first > 0:
                  break  # three positive numbers cannot sum to zero
              if «i > 0 and first == nums[i - 1]¦same first value as last time?»:
                  continue  # its triplets are already recorded
              left, right = «i + 1, len(nums) - 1¦the ends of the part after i»
              while left < right:
                  total = first + nums[left] + nums[right]
                  if total < 0:
                      left += 1
                  elif total > 0:
                      right -= 1
                  else:
                      result.append([first, nums[left], nums[right]])
                      left += 1
                      while «left < right and nums[left] == nums[left - 1]¦still on the value just used?»:
                          left += 1  # skip duplicates of the second number
          return result
  """,
  idiom="""Sorting does two jobs: it enables the two-pointer search and it makes duplicates neighbours, so no set of tuples is needed.""",
  time="O(n²)", space="O(1)", big="Sorting is O(n log n). For each of n first numbers the pointers cross the rest once, giving O(n²). This ignores the output and the memory used by the sort itself.",
  wrong=[("O(n³)", "O(1)"), ("O(n log n)", "O(1)"), ("O(n²)", "O(n²)")],
  take="Three numbers with a target: sort, fix one, then use two pointers on the rest.",
  vis=[([[-3, 1, 2, 0, 3]], [[-3, 1, 2], [-3, 0, 3]], "Two different combinations sum to 0."), ([[1, 2, 3]], [], "All positive, so the sum is never 0."), ([[0, 0, 0, 0]], [[0, 0, 0]], "The same values are listed only once.")],
  hid=[("minimum, no answer", [[1, 0, 1]]), ("duplicates of the second number", [[-2, 0, 0, 2, 2]]), ("repeated first number", [[-1, -1, 2, -1, 0, 1]]), ("all negative", [[-5, -4, -3]]), ("double use needs two copies", [[-4, 2, 5, -1]]), ("mixed", [[-4, -2, -2, -2, 0, 1, 2, 2, 2, 3, 3, 4, 4, 6, 6]]), ("large input", "[[random.randint(-300, 300) for _ in range(900)]]")])

@viz(15, "Fix one, squeeze the rest")
def _(v):
    a = sorted([-3, 1, 2, 0, 3, -3]); res = []
    v("After sorting, equal values sit next to each other.", arr(a), arr(res, "result"))
    for i, f in enumerate(a[:3]):
        if i and f == a[i - 1]:
            v(f"{f} was already used as the first number. Skip it to avoid repeating triplets.", arr(a, on=[i], i=i), arr(res, "result")); continue
        l, r = i + 1, len(a) - 1
        while l < r:
            t = f + a[l] + a[r]
            if t == 0:
                res.append([f, a[l], a[r]])
                v(f"{f} + {a[l]} + {a[r]} = 0. Record it and move left on.", arr(a, on=[i, l, r], i=i, left=l, right=r), arr(res, "result")); l += 1
            elif t < 0:
                v(f"{f} + {a[l]} + {a[r]} = {t} is below 0, so a larger left value is needed.", arr(a, on=[i, l, r], i=i, left=l, right=r), arr(res, "result")); l += 1
            else:
                v(f"{f} + {a[l]} + {a[r]} = {t} is above 0, so a smaller right value is needed.", arr(a, on=[i, l, r], i=i, left=l, right=r), arr(res, "result")); r -= 1
    v("The next first number is positive, so no later triplet can sum to 0. Stop.", arr(a, on=[3], i=3), arr(res, "result", done=range(len(res))))

problem(11, mins=25, pre=["167"], badge="min() / max()",
  tool="""`min(a, b)` and `max(a, b)` accept two or more values, or one list. They often replace an `if`.
  `best = max(best, area)` means "keep the larger of the two".""",
  warm="""
  heights = [4, 9, 2]
  print(min(4, 9), max(heights))
  best = 10
  best = max(best, 7)
  print(best)
  """,
  swift="Same functions. For a list, Python writes `max(items)` where Swift writes `items.max()!`.",
  desc="""`height[i]` is the height of a vertical wall at position i. Choose two walls. Together with the ground they hold water up to the *shorter* wall, over the distance between them. Return the largest area possible.""",
  cons=["2 ≤ len(height) ≤ 100,000", "0 ≤ height[i] ≤ 10,000"],
  quiz=["Walls of height 3 and 8 stand 5 positions apart. How much do they hold?", "15", "40", "27.5", "The water spills over the shorter wall: 3 × 5 = 15."],
  hints=["The area is width × shorter wall. Start with the greatest width. From then on width only shrinks, so what has to grow?",
    "Keep a pointer at each end. Moving the taller wall can never help, because the shorter one still limits the height. So always move the shorter one.",
    """```
    left = 0, right = last index, best = 0
    while left < right:
        area = (right - left) * shorter height
        best = max(best, area)
        move the pointer at the shorter wall
    return best
    ```
    Use `min(...)` for the shorter wall."""],
  brute="""
  class Solution:
      def maxArea(self, height: list[int]) -> int:
          best = 0
          for i in range(len(height)):
              for j in range(i + 1, len(height)):
                  best = max(best, (j - i) * min(height[i], height[j]))
          return best
  """, slow="Checks every pair of walls.",
  best="""
  class Solution:
      def maxArea(self, height: list[int]) -> int:
          left, right = 0, len(height) - 1  # the widest container
          best = 0
          while left < right:
              area = (right - left) * «min(height[left], height[right])¦the shorter wall limits the water»
              best = «max(best, area)¦remember the largest so far»
              if «height[left] < height[right]¦is the left wall the shorter one?»:
                  left += 1  # this wall can never do better: any other partner is closer
              else:
                  right -= 1
          return best
  """,
  idiom="""The code is as short as the brute force; only the argument is new. Every pair skipped is one that provably cannot beat what was already measured.""",
  time="O(n)", space="O(1)", big="One pointer moves at every step until they meet, so n - 1 steps in total.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n)", "O(n)")],
  take="Width shrinks as you move inward, so always give up the shorter side.",
  vis=[([[3, 7, 2, 6, 4]], 12, "Two pairs tie: 3 and 4 give 3 × 4 = 12, and 7 and 4 give 4 × 3 = 12."), ([[1, 1]], 1, "Width 1, height 1."), ([[1, 8, 6, 2, 9, 4]], 24, "Walls 8 and 9 are 3 apart: 8 × 3 = 24.")],
  hid=[("a zero wall", [[0, 5]]), ("all zero", [[0, 0, 0]]), ("equal heights", [[5, 5, 5, 5]]), ("increasing", [[1, 2, 3, 4, 5]]), ("decreasing", [[5, 4, 3, 2, 1]]), ("tall pair inside", [[1, 2, 100, 100, 2, 1]]), ("large input", "[[random.randint(0, 10000) for _ in range(20000)]]")])

@viz(11, "Always move the shorter wall")
def _(v):
    h = [3, 7, 2, 6, 4]; l, r, best = 0, 4, 0
    while l < r:
        a = (r - l) * min(h[l], h[r]); best = max(best, a)
        side = "left" if h[l] < h[r] else "right"
        v(f"Width {r - l} × shorter wall {min(h[l], h[r])} = {a}. The {side} wall limits this container and every narrower one it could form, so move it.", arr(h, "height", win=(l, r), on=[l, r], left=l, right=r), var(area=a, best=best))
        if h[l] < h[r]: l += 1
        else: r -= 1
    v(f"The pointers met. The best area is {best}.", arr(h, "height", left=l), var(best=best))

problem(42, mins=40, pre=["11", "238"], badge="multiple assignment",
  tool="""Python can assign several variables in one line: `left_max = right_max = 0` gives both the same value, and `a, b = 1, 2` gives each its own.
  The first form is safe for numbers but not for lists: `a = b = []` makes both names share one list.""",
  warm="""
  a = b = 0
  a += 5
  print(a, b)
  x = y = []
  x.append(1)
  print(x, y)
  """,
  swift="In Swift arrays are copied on assignment. In Python both names point to the same list.",
  desc="""`height` describes a row of bars, each one unit wide. Rain falls and collects in the dips between higher bars. Return how many units of water stay trapped.""",
  cons=["1 ≤ len(height) ≤ 20,000", "0 ≤ height[i] ≤ 100,000"],
  quiz=["How much water stays on the bars `[1, 2, 3]`?", "0, because it runs off the left side", "3", "1", "Water needs a higher bar on both sides. On a staircase, no bar has one on the left."],
  hints=["Look at a single bar. The water above it reaches the lower of two values: the tallest bar to its left and the tallest bar to its right.",
    "Move two pointers inward and keep the tallest bar seen from each side. The side with the smaller maximum is already decided, because something at least as tall exists on the other side.",
    """```
    left, right at the ends; left_max = right_max = 0
    while left <= right:
        if left_max <= right_max:
            left_max = max(left_max, height[left])
            water += left_max - height[left];  left += 1
        else:
            the same for the right side
    ```
    Updating the maximum first keeps the difference from going negative."""],
  brute="""
  class Solution:
      def trap(self, height: list[int]) -> int:
          water = 0
          for i in range(len(height)):
              level = min(max(height[: i + 1]), max(height[i:]))
              water += level - height[i]
          return water
  """, slow="Finds both maxima again for each bar.",
  best="""
  class Solution:
      def trap(self, height: list[int]) -> int:
          left, right = 0, len(height) - 1
          left_max = right_max = 0  # tallest bar seen from each side
          water = 0
          while «left <= right¦until every bar is handled»:
              if «left_max <= right_max¦which side is already decided?»:
                  left_max = «max(left_max, height[left])¦update the tallest on the left»
                  water += «left_max - height[left]¦depth above this bar»  # 0 when this bar is the tallest
                  left += 1
              else:
                  right_max = max(right_max, height[right])
                  water += right_max - height[right]
                  right -= 1
          return water
  """,
  idiom="""An easier O(n) version stores two lists of maxima (as in Product of Array Except Self). Two pointers keep only the two numbers that matter at each moment.""",
  time="O(n)", space="O(1)", big="Each bar is processed once, from whichever side is decided first.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Water level = the smaller of the two side maxima, so process the side whose maximum is smaller.",
  vis=[([[3, 0, 2, 0, 4]], 7, "Depths 3, 1 and 3 between the outer bars."), ([[1, 2, 3]], 0, "Everything runs off."), ([[4, 2, 0, 3, 2, 5]], 9, "Depths 2, 4, 1 and 2.")],
  hid=[("single bar", [[5]]), ("flat", [[2, 2, 2]]), ("simple cup", [[2, 0, 2]]), ("mountain", [[1, 3, 5, 3, 1]]), ("two basins", [[5, 1, 5, 0, 5]]), ("classic mix", [[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]]), ("all zero", [[0, 0, 0]]), ("large input", "[[random.randint(0, 100000) for _ in range(20000)]]")])

@viz(42, "The lower side is already decided")
def _(v):
    h = [3, 0, 2, 0, 4]; l, r, lm, rm, w = 0, 4, 0, 0, 0; depth = ["·"] * 5
    v("Track the tallest bar seen from each side. The side with the smaller maximum can be settled.", arr(h, "height", left=l, right=r), arr(depth, "water"), var(left_max=lm, right_max=rm, water=w))
    while l <= r:
        if lm <= rm:
            old = lm; lm = max(lm, h[l]); depth[l] = lm - h[l]; w += depth[l]; i = l
            msg = f"left_max {old} ≤ right_max {rm}, so settle the left bar. It holds {lm} - {h[l]} = {depth[l]}."; l += 1
        else:
            old = rm; rm = max(rm, h[r]); depth[r] = rm - h[r]; w += depth[r]; i = r
            msg = f"right_max {old} is smaller than left_max {lm}, so settle the right bar. It holds {rm} - {h[r]} = {depth[r]}."; r -= 1
        v(msg, arr(h, "height", on=[i], left=l, right=r), arr(depth, "water", on=[i]), var(left_max=lm, right_max=rm, water=w))
