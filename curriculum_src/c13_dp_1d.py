from dsl import *

problem(70, mins=25, pre=["104"], badge="tuple assignment",
  tool="""`a, b = b, a + b` calculates the right side completely before anything is assigned. This moves a window of two values forward without a helper variable.""",
  warm="""
  a, b = 1, 1
  for _ in range(5):
      a, b = b, a + b
      print(a, end=" ")
  print()
  """,
  swift="Swift can do this with tuples too: `(a, b) = (b, a + b)`.",
  desc="""A staircase has `n` steps. You climb 1 or 2 steps at a time. Return in how many different ways you can reach the top.""",
  cons=["1 ≤ n ≤ 45"],
  quiz=["How many ways are there for n = 3?", "3", "2", "4", "1+1+1, 1+2 and 2+1."],
  hints=["You stand at the top. From which steps can your last move have come?",
    "The last move came from step n - 1 or n - 2. So ways(n) = ways(n - 1) + ways(n - 2). Calculate from the bottom up instead of recursively.",
    """```
    before, here = 1, 1            # ways to reach step 0 and step 1
    repeat n - 1 times:
        before, here = here, before + here
    return here
    ```
    This is **dynamic programming**: solve small cases first, and build the next one from them."""],
  brute="""
  class Solution:
      def climbStairs(self, n: int) -> int:
          if n <= 1:
              return 1
          return self.climbStairs(n - 1) + self.climbStairs(n - 2)
  """, slow="Calculates the same steps again and again. At n = 45 that is over a billion calls. With `@cache` in front it would be fast.",
  best="""
  class Solution:
      def climbStairs(self, n: int) -> int:
          before, here = «1, 1¦one way each to reach step 0 and step 1»
          for _ in range(«n - 1¦how many steps are left above step 1?»):
              before, here = «here, before + here¦move up one step»
          return «here¦ways to reach the top»
  """,
  idiom="""Each value depends only on the last two, so a complete list is unnecessary. The numbers are the Fibonacci sequence.""",
  time="O(n)", space="O(1)", big="One addition per step and two variables.",
  wrong=[("O(2ⁿ)", "O(n)"), ("O(n)", "O(n)"), ("O(n²)", "O(1)")],
  take="Count ways: add the ways of all states from which the last move can come.",
  vis=[([3], 3, "1+1+1, 1+2, 2+1."), ([1], 1, "One step."), ([2], 2, "1+1 or 2.")],
  hid=[("four", [4]), ("five", [5]), ("ten", [10]), ("twenty", [20]), ("maximum", [45])])

@viz(70, "Adding the last two")
def _(v):
    d = [1, 1]
    v("There is one way to stand at the bottom and one way to reach step 1.", arr(d, "ways per step", on=[0, 1]))
    for i in range(2, 7):
        d.append(d[-1] + d[-2]); v(f"Step {i} is reached from step {i - 1} ({d[i - 1]} ways) or step {i - 2} ({d[i - 2]} ways): {d[i]} in total.", arr(d, "ways per step", on=[i], win=(i - 2, i - 1)), var(before=d[i - 1], here=d[i]))
    v("Only the last two values are ever needed, so two variables are enough.", arr(d, "ways per step", done=[6]), var(result=d[6]))

problem(746, mins=25, pre=["70"], badge="modeling a state",
  tool="""Before writing a DP, say in one sentence what a value means: “`here` is the lowest cost to stand on step i”. Then the formula almost writes itself.
  `min(a, b)` chooses the cheaper way.""",
  warm="""
  cost = [4, 1, 7]
  before, here = 0, 0
  for i in range(2, 4):
      before, here = here, min(here + cost[i - 1], before + cost[i - 2])
      print(i, here)
  """,
  swift="Same logic in Swift.",
  desc="""`cost[i]` is the price for stepping off stair i. After paying you climb one or two stairs. You may begin on stair 0 or stair 1 for free. Return the lowest price for getting past the last stair.""",
  cons=["2 ≤ len(cost) ≤ 1,000", "0 ≤ cost[i] ≤ 999"],
  quiz=["`cost = [10, 15]`. What is the result?", "10", "15", "25", "Start on stair 0, pay 10 and climb two stairs. The top is behind the last stair."],
  hints=["The goal is not the last stair but the place behind it. From which stairs do you get there?",
    "Lowest cost to stand on i = the smaller of (cost to stand on i - 1, plus cost[i - 1]) and (cost to stand on i - 2, plus cost[i - 2]).",
    """```
    before, here = 0, 0            # standing on stairs 0 and 1 is free
    for i from 2 to len(cost):     # len(cost) is the top
        before, here = here, min(here + cost[i-1], before + cost[i-2])
    return here
    ```"""],
  brute="""
  class Solution:
      def minCostClimbingStairs(self, cost: list[int]) -> int:
          def cheapest(i):
              if i < 2:
                  return 0
              return min(cheapest(i - 1) + cost[i - 1], cheapest(i - 2) + cost[i - 2])

          return cheapest(len(cost))
  """, slow="The same formula without a memory solves the same stairs exponentially often.",
  best="""
  class Solution:
      def minCostClimbingStairs(self, cost: list[int]) -> int:
          before, here = «0, 0¦both starting stairs are free»
          for i in range(2, «len(cost) + 1¦the top is one behind the last stair»):
              one_step = «here + cost[i - 1]¦coming from the stair directly below»
              two_steps = «before + cost[i - 2]¦coming from two stairs below»
              before, here = here, «min(one_step, two_steps)¦the cheaper way»
          return here
  """,
  idiom="""Named intermediate values such as `one_step` make a DP formula readable. The interpreter hardly notices the additional variable.""",
  time="O(n)", space="O(1)", big="One comparison per stair.",
  wrong=[("O(2ⁿ)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n²)", "O(n)")],
  take="Cheapest way through steps: take the minimum over all possible last moves.",
  vis=[([[10, 15, 20]], 15, "Start on stair 1 and take two."), ([[1, 100, 1, 1, 1, 100, 1, 1, 100, 1]], 6, "Avoid all the 100s."), ([[10, 15]], 10, "From stair 0 over both.")],
  hid=[("free", [[0, 0, 0]]), ("rising", [[1, 2, 3, 4, 5]]), ("expensive start", [[999, 1, 1, 999]]), ("three equal", [[5, 5, 5]]), ("zeros between", [[0, 7, 0, 7, 0]]), ("large input", "[[random.randint(0, 999) for _ in range(1000)]]")])

@viz(746, "Two ways to every stair")
def _(v):
    c = [10, 15, 20, 5]; d = [0, 0]
    v("Standing on stair 0 or 1 costs nothing.", arr(c, "cost"), arr(d, "cheapest to stand on i"))
    for i in range(2, 5):
        a, b = d[i - 1] + c[i - 1], d[i - 2] + c[i - 2]; d.append(min(a, b))
        v(f"{'The top' if i == 4 else f'Stair {i}'}: from {i - 1} it costs {d[i - 1]} + {c[i - 1]} = {a}, from {i - 2} it costs {d[i - 2]} + {c[i - 2]} = {b}. Take {min(a, b)}.", arr(c, "cost", win=(i - 2, i - 1)), arr(d, "cheapest to stand on i", on=[i]), var(one_step=a, two_steps=b))
    v(f"The lowest price to get past the last stair is {d[-1]}.", arr(d, "cheapest to stand on i", done=[4]))

problem(198, mins=30, pre=["746"], badge="take or skip",
  tool="""Many DP problems ask at each item: take it or skip it? Two variables hold the best result up to the previous item and the one before.""",
  warm="""
  nums = [5, 1, 1, 5]
  before, best = 0, 0
  for n in nums:
      before, best = best, max(best, before + n)
      print(n, best)
  """,
  swift="Same logic in Swift.",
  desc="""`nums[i]` is the amount of money in house i of a street. An alarm goes off if two *neighbouring* houses are robbed. Return the largest amount you can take without an alarm.""",
  cons=["1 ≤ len(nums) ≤ 100", "0 ≤ nums[i] ≤ 400"],
  quiz=["`nums = [5, 1, 1, 5]`. What is the best amount?", "10", "6", "7", "Skip two houses in a row: 5 + 5. Taking every second house is not always best."],
  hints=["Look at the last house. There are two cases: you rob it or you do not. What remains in each case?",
    "best up to i = max(best up to i - 1, best up to i - 2 + nums[i]). Skip the house or take it.",
    """```
    before, best = 0, 0
    for money in nums:
        before, best = best, max(best, before + money)
    return best
    ```"""],
  brute="""
  class Solution:
      def rob(self, nums: list[int]) -> int:
          def best(i):
              if i >= len(nums):
                  return 0
              return max(best(i + 1), nums[i] + best(i + 2))

          return best(0)
  """, slow="Tries both options at every house: exponential.",
  best="""
  class Solution:
      def rob(self, nums: list[int]) -> int:
          before, best = 0, 0  # best result without and with the previous house in reach
          for money in nums:
              skip = «best¦leave this house, keep the best result so far»
              take = «before + money¦the previous house must be left out»
              before, best = «best, max(skip, take)¦move on by one house»
          return «best¦after the last house»
  """,
  idiom="""Starting with 0, 0 needs no special cases for one or two houses.""",
  time="O(n)", space="O(1)", big="One decision per house, two variables.",
  wrong=[("O(2ⁿ)", "O(n)"), ("O(n²)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Choose without neighbours: max(skip = best so far, take = best before the neighbour + value).",
  vis=[([[1, 2, 3, 1]], 4, "1 + 3."), ([[2, 7, 9, 3, 1]], 12, "2 + 9 + 1."), ([[5, 1, 1, 5]], 10, "Two skipped in a row.")],
  hid=[("one house", [[7]]), ("two houses", [[2, 9]]), ("all equal", [[4, 4, 4, 4, 4]]), ("zeros", [[0, 0, 0]]), ("big in the middle", [[1, 1, 50, 1, 1]]), ("large input", "[[random.randint(0, 400) for _ in range(100)]]")])

@viz(198, "Take it or skip it")
def _(v):
    a = [2, 7, 9, 3, 1]; b, m = 0, 0
    v("best is the best amount so far. before is the best amount without the directly previous house.", arr(a, "houses"), var(before=0, best=0))
    for i, x in enumerate(a):
        s, t = m, b + x; nb, nm = m, max(s, t)
        v(f"House {i} with {x}: skip gives {s}, take gives {b} + {x} = {t}. {'Take it' if t > s else 'Skip it'}.", arr(a, "houses", on=[i], done=range(i)), var(before=b, best=m, skip=s, take=t)); b, m = nb, nm
    v(f"After the last house the best amount is {m}.", arr(a, "houses", done=[0, 2, 4]), var(result=m))

problem(213, mins=30, pre=["198"], badge="reusing a function",
  tool="""Slices make sub-problems simple: `nums[1:]` is everything without the first item, `nums[:-1]` everything without the last. A helper function can then be called for both.""",
  warm="""
  nums = [2, 3, 2]
  print(nums[1:], nums[:-1])
  one = [7]
  print(one[1:], one[:-1])
  """,
  swift="`nums.dropFirst()` and `nums.dropLast()` in Swift.",
  desc="""As in House Robber, but the houses stand in a *circle*: the first and the last are neighbours as well. Return the largest amount you can take without robbing two neighbouring houses.""",
  cons=["1 ≤ len(nums) ≤ 100", "0 ≤ nums[i] ≤ 1,000"],
  quiz=["`nums = [2, 3, 2]`. What is the best amount?", "3", "4", "5", "The two 2s are neighbours in the circle."],
  hints=["Which two houses can never both be robbed? What does that mean for the cases to consider?",
    "At least one of the first and the last house stays untouched. Solve the straight street twice: without the first house and without the last. Take the better result.",
    """```
    street(houses): the solution of House Robber
    if there is only one house: return it
    return max(street(nums[1:]), street(nums[:-1]))
    ```"""],
  brute="""
  class Solution:
      def rob(self, nums: list[int]) -> int:
          n = len(nums)
          if n == 1:
              return nums[0]

          def best(i, first_taken):
              if i >= n:
                  return 0
              result = best(i + 1, first_taken)
              if not (i == n - 1 and first_taken):
                  result = max(result, nums[i] + best(i + 2, first_taken or i == 0))
              return result

          return best(0, False)
  """, slow="Tries all choices and remembers whether the first house was taken. Exponential.",
  best="""
  class Solution:
      def rob(self, nums: list[int]) -> int:
          def street(houses):  # House Robber on a straight street
              before, best = 0, 0
              for money in houses:
                  before, best = best, «max(best, before + money)¦skip or take»
              return best

          if «len(nums) == 1¦is there just one house?»:
              return nums[0]
          return max(«street(nums[1:])¦without the first house», «street(nums[:-1])¦without the last house»)
  """,
  idiom="""A single house needs its own case, because both slices would be empty. Reducing a new problem to a solved one is often better than a new formula.""",
  time="O(n)", space="O(n)", big="Two passes. The slices copy the list; with index limits O(1) space would be possible.",
  wrong=[("O(n²)", "O(1)"), ("O(2ⁿ)", "O(n)"), ("O(n log n)", "O(n)")],
  take="Circle instead of line: solve it twice, once without the first and once without the last element.",
  vis=[([[2, 3, 2]], 3, "Only the middle house."), ([[1, 2, 3, 1]], 4, "1 + 3."), ([[5]], 5, "One house.")],
  hid=[("two houses", [[4, 9]]), ("both ends large", [[9, 1, 1, 9]]), ("all equal", [[3, 3, 3, 3, 3]]), ("zeros", [[0, 0]]), ("three houses", [[1, 2, 3]]), ("large input", "[[random.randint(0, 1000) for _ in range(100)]]")])

@viz(213, "One circle, two streets")
def _(v):
    a = [6, 1, 2, 7, 4]
    v("House 0 and house 4 are neighbours in the circle, so at least one of them must be left out.", arr(a, "circle", on=[0, 4]))
    res = []
    for off, part, name in ((1, a[1:], "without house 0"), (0, a[:-1], "without house 4")):
        b = m = 0; hist = []
        for x in part: b, m = m, max(m, b + x); hist.append(m)
        res.append(m)
        v(f"The street {name} is the ordinary House Robber.", arr(a, "circle", win=(off, off + 3)), arr(part, name))
        v(f"Its best amounts, house by house: {hist}. The result is {m}.", arr(part, name), arr(hist, "best so far", on=[3]), var(result=m))
    v(f"The answer is the better one: max({res[0]}, {res[1]}) = {max(res)}.", arr(a, "circle", done=[0, 3]), var(first=res[0], second=res[1], answer=max(res)))

problem(647, mins=30, pre=["125"], badge="expand around center",
  tool="""A palindrome is symmetrical around its center. A center is either one character or the gap between two: `(i, i)` and `(i, i + 1)`. So a text of length n has 2n - 1 centers.""",
  warm="""
  s = "aba"
  for i in range(len(s)):
      for left, right in ((i, i), (i, i + 1)):
          print((left, right), end=" ")
  print()
  """,
  swift="Indexing a Swift string is awkward; convert it to an Array first. In Python `s[i]` is O(1).",
  desc="""Return how many contiguous parts of the string `s` are palindromes, that is, read the same in both directions. Equal parts at different positions count separately.""",
  cons=["1 ≤ len(s) ≤ 1,000", "Lowercase letters"],
  quiz=["What is the result for `s = \"aa\"`?", "3", "2", "1", "The first a, the second a, and aa."],
  hints=["How can one palindrome be used to find a longer one?",
    "For each possible center, extend to the left and to the right as long as both characters are equal. Each successful step is one palindrome.",
    """```
    expand(left, right):
        count = 0
        while both are inside and s[left] == s[right]:
            count += 1; left -= 1; right += 1
        return count
    sum of expand(i, i) + expand(i, i + 1) over all i
    ```"""],
  brute="""
  class Solution:
      def countSubstrings(self, s: str) -> int:
          count = 0
          for i in range(len(s)):
              for j in range(i + 1, len(s) + 1):
                  if s[i:j] == s[i:j][::-1]:
                      count += 1
          return count
  """, slow="Reverses and compares each of the n² parts: O(n³).",
  best="""
  class Solution:
      def countSubstrings(self, s: str) -> int:
          def expand(left, right):  # number of palindromes with this center
              count = 0
              while «left >= 0 and right < len(s)¦are both positions inside?» and «s[left] == s[right]¦is it still symmetrical?»:
                  count += 1
                  «left -= 1¦one to the left»
                  right += 1
              return count

          return sum(expand(i, i) + «expand(i, i + 1)¦centers between two letters» for i in range(len(s)))
  """,
  idiom="""The bounds check must come before the comparison, because `and` stops at the first False. Otherwise s[-1] would silently read the last letter.""",
  time="O(n²)", space="O(1)", big="2n - 1 centers, and each can expand up to n / 2 steps.",
  wrong=[("O(n)", "O(n)"), ("O(n³)", "O(1)"), ("O(n log n)", "O(1)")],
  take="Palindromic parts: expand around all 2n - 1 centers.",
  vis=[(["abc"], 3, "Only the single letters."), (["aaa"], 6, "3 × a, 2 × aa, 1 × aaa."), (["aba"], 4, "a, b, a and aba.")],
  hid=[("one letter", ["z"]), ("even palindrome", ["abba"]), ("two words", ["racecar"]), ("no repeats", ["abcdef"]), ("alternating", ["ababab"]), ("large input", "['a' * 1000]")])

@viz(647, "Growing around a center")
def _(v):
    s = "abba"; n = 0
    v("Each letter and each gap between two letters can be a center.", arr(s, "s"), var(count=0))
    for i in range(4):
        for l, r in ((i, i), (i, i + 1)):
            if r >= 4: continue
            if s[l] != s[r]: v(f"The gap between {l} and {r}: {s[l]} and {s[r]} differ, so there is no palindrome here.", arr(s, "s", on=[l, r]), var(count=n)); continue
            while l >= 0 and r < 4 and s[l] == s[r]:
                n += 1; v(f"“{s[l:r + 1]}” is a palindrome. Count it and extend by one on each side.", arr(s, "s", win=(l, r), left=l, right=r), var(count=n)); l -= 1; r += 1
    v(f"All centers are processed: {n} palindromes.", arr(s, "s", done=range(4)), var(count=n))

problem(5, mins=30, pre=["647"], badge="max(key=len)",
  tool="""`max(a, b, key=len)` returns the longest of several strings. If two have the same length, the first one wins.""",
  warm="""
  best = ""
  for part in ["a", "bab", "aba"]:
      best = max(best, part, key=len)
  print(best)
  """,
  swift="`[a, b].max { $0.count < $1.count }` in Swift.",
  desc="""Return the longest contiguous part of the string `s` that reads the same forwards and backwards. If several have the same length, any of them is accepted.""",
  cons=["1 ≤ len(s) ≤ 1,000", "Letters and digits"],
  quiz=["What is a correct answer for `s = \"babad\"`?", "\"bab\" or \"aba\"", "Only \"bab\"", "\"babab\"", "Both have length 3 and occur in the string."],
  compare="palindrome",
  hints=["You already know how to visit all palindromes. What do you need to remember now instead of the number?",
    "Expand around every center as far as possible. The largest palindrome of each center is enough; keep the longest one.",
    """```
    expand(left, right):
        while inside and s[left] == s[right]: move both outwards
        return s[left + 1:right]
    best = longest of best, expand(i, i), expand(i, i + 1) over all i
    ```
    After the loop both positions are one step too far outside."""],
  brute="""
  class Solution:
      def longestPalindrome(self, s: str) -> str:
          for length in range(len(s), 0, -1):
              for i in range(len(s) - length + 1):
                  part = s[i : i + length]
                  if part == part[::-1]:
                      return part
  """, slow="Tests all parts from long to short: O(n³).",
  best="""
  class Solution:
      def longestPalindrome(self, s: str) -> str:
          def expand(left, right):
              while left >= 0 and right < len(s) and s[left] == s[right]:
                  left -= 1
                  «right += 1¦one further to the right»
              return «s[left + 1 : right]¦both are one step too far outside»

          best = ""
          for i in range(len(s)):
              best = max(best, «expand(i, i)¦odd length», «expand(i, i + 1)¦even length», key=«len¦compare by length»)
          return best
  """,
  idiom="""Slices make it possible to return the text itself; no start and length have to be stored. There is an O(n) method (Manacher), but nobody expects it in an interview.""",
  time="O(n²)", space="O(n)", big="2n - 1 centers with up to n / 2 steps. The slices need O(n).",
  wrong=[("O(n)", "O(1)"), ("O(n³)", "O(n)"), ("O(n log n)", "O(n)")],
  take="Longest palindrome: the widest expansion over all centers.",
  vis=[(["babad"], "bab", "“aba” is accepted as well."), (["cbbd"], "bb", "Even length."), (["x"], "x", "One letter.")],
  hid=[("everything", ["racecar"]), ("no repeats", ["abc"]), ("at the end", ["xyzzy"]), ("all equal", ["aaaa"]), ("digits", ["a1221b"]), ("long even one", ["qabccbat"]), ("large input", "['ab' * 500]")])

@viz(5, "Keep the longest")
def _(v):
    s = "cabbad"; best = ""
    v("Expand around every center and keep the longest result.", arr(s, "s"), var(best="“”"))
    for i in range(6):
        for l, r in ((i, i), (i, i + 1)):
            while l >= 0 and r < 6 and s[l] == s[r]: l -= 1; r += 1
            p = s[l + 1:r]
            if len(p) > len(best): best = p; v(f"The center at {i if (r - l) % 2 == 0 else f'{i}|{i + 1}'} gives “{p}”. That is longer than before, so keep it.", arr(s, "s", win=(l + 1, r - 1)), var(best=f"“{best}”"))
            elif p and l + 1 != r - 1 or i == 1 and p: v(f"The center at {i} gives only “{p}”, which is not longer.", arr(s, "s", win=(l + 1, r - 1)), var(best=f"“{best}”"))
    v(f"The longest palindrome is “{best}”.", arr(s, "s", done=range(1, 5)), var(best=f"“{best}”"))

problem(91, mins=35, pre=["70", "17"], badge="int(s[i-1:i+1])",
  tool="""Numbers can be read from slices: `int("226"[0:2])` is 22. `10 <= x <= 26` checks both limits at once and automatically excludes "06", because `int("06")` is 6.""",
  warm="""
  s = "2067"
  for i in range(1, len(s)):
      pair = s[i - 1:i + 1]
      print(pair, 10 <= int(pair) <= 26)
  """,
  swift="`Int(...)` in Swift returns an optional; `int(...)` in Python raises an error for invalid text.",
  desc="""Letters are encoded as numbers: A = 1, B = 2, …, Z = 26. A string `s` of digits may have several meanings, since the borders between the numbers are missing. Return in how many ways it can be decoded. Codes with a leading zero such as "06" are not valid.""",
  cons=["1 ≤ len(s) ≤ 100", "Only digits, possibly with leading zeros"],
  quiz=["How many ways are there for `s = \"10\"`?", "1", "2", "0", "Only J (10). A single 0 is not a letter."],
  hints=["Similar to Climbing Stairs: the last letter was encoded by one digit or by two. When is each of them allowed?",
    "ways(i) = ways(i - 1) if the last digit is not 0, plus ways(i - 2) if the last two digits form a number from 10 to 26.",
    """```
    before, here = 1, 1 if s[0] is not "0" else 0
    for i from 1 to the end:
        new = 0
        if s[i] != "0": new += here
        if 10 <= int(s[i-1:i+1]) <= 26: new += before
        before, here = here, new
    return here
    ```"""],
  brute="""
  class Solution:
      def numDecodings(self, s: str) -> int:
          def ways(i):
              if i == len(s):
                  return 1
              if s[i] == "0":
                  return 0
              result = ways(i + 1)
              if i + 1 < len(s) and int(s[i : i + 2]) <= 26:
                  result += ways(i + 2)
              return result

          return ways(0)
  """, slow="Decodes the same endings again and again: exponential.",
  best="""
  class Solution:
      def numDecodings(self, s: str) -> int:
          before = 1  # one way to decode nothing
          here = «0 if s[0] == "0" else 1¦a leading zero has no meaning»
          for i in range(1, len(s)):
              new = 0
              if «s[i] != "0"¦can this digit stand alone?»:
                  new += «here¦ways up to the previous digit»
              if «10 <= int(s[i - 1 : i + 1]) <= 26¦do the last two digits form a letter?»:
                  new += «before¦ways up to two digits earlier»
              before, here = here, new
          return here
  """,
  idiom="""If a zero cannot be combined, `new` stays 0, and this 0 carries through to the end. No special exit is needed.""",
  time="O(n)", space="O(1)", big="Each digit is processed once with two checks.",
  wrong=[("O(2ⁿ)", "O(n)"), ("O(n²)", "O(1)"), ("O(26ⁿ)", "O(1)")],
  take="Splitting a string into codes: ways(i) is the sum of ways before each valid last code.",
  vis=[(["226"], 3, "2|2|6, 22|6 and 2|26."), (["12"], 2, "AB or L."), (["06"], 0, "No code begins with 0.")],
  hid=[("only zero", ["0"]), ("ten", ["10"]), ("27 is too large", ["27"]), ("zero after 3", ["30"]), ("double zero", ["100"]), ("zeros inside", ["2101"]), ("many ways", ["1111111111"]), ("large input", ["11" * 22])])

@viz(91, "One digit or two?")
def _(v):
    s = "22610"; d = [1, 1]
    v("There is one way to decode nothing and one way for the first digit.", arr(s, "s", on=[0]), arr(d, "ways (index = number of digits)"))
    for i in range(1, 5):
        a = d[i] if s[i] != "0" else 0; p = int(s[i - 1:i + 1]); b = d[i - 1] if 10 <= p <= 26 else 0; d.append(a + b)
        v((f"{s[i]} alone is a letter: {a} ways. " if s[i] != "0" else "0 alone is not a letter. ") + (f"{p} is a letter as well: {b} more." if b else f"{p:02d} is not between 10 and 26.") + f" Total {a + b}.", arr(s, "s", win=(i - 1, i), on=[i]), arr(d, "ways (index = number of digits)", on=[i + 1]), var(one_digit=a, two_digits=b))
    v(f"There are {d[-1]} ways to decode the whole string.", arr(d, "ways (index = number of digits)", done=[5]))

problem(322, mins=40, pre=["746"], badge="float('inf') as unreachable",
  tool="""`[0] + [float("inf")] * amount` is the usual start for “minimum” tables: 0 for the empty case, infinity for “not reachable yet”. `inf + 1` stays inf.""",
  warm="""
  dp = [0] + [float("inf")] * 3
  print(dp)
  print(min(dp[3] + 1, 5), dp[1] + 1 == dp[1])
  """,
  swift="In Swift `Int.max + 1` crashes. In Python infinity is safe to add to.",
  desc="""`coins` contains the values of coins, and there are as many as you like of each. Return the smallest number of coins that add up exactly to `amount`, or -1 if that is impossible.""",
  cons=["1 ≤ len(coins) ≤ 12", "0 ≤ amount ≤ 10,000"],
  quiz=["`coins = [1, 3, 4]`, amount = 6. Always taking the largest coin gives 4 + 1 + 1. Is that best?", "No, 3 + 3 needs only two coins", "Yes, three coins are the minimum", "It is impossible", "Greedy fails here. All amounts have to be considered."],
  hints=["Suppose you already know the best number of coins for all smaller amounts. How do you find it for `amount`?",
    "The last coin has some value c. Then the number is 1 + best(amount - c). Try all coins and take the minimum, from small amounts to large ones.",
    """```
    dp = [0] + [infinity] * amount
    for a from 1 to amount:
        for c in coins:
            if c <= a: dp[a] = min(dp[a], dp[a - c] + 1)
    return dp[amount], or -1 if it is infinity
    ```"""],
  brute="""
  class Solution:
      def coinChange(self, coins: list[int], amount: int) -> int:
          def fewest(rest):
              if rest == 0:
                  return 0
              return min((1 + fewest(rest - c) for c in coins if c <= rest), default=float("inf"))

          best = fewest(amount)
          return -1 if best == float("inf") else best
  """, slow="Tries every order of coins: exponential.",
  best="""
  class Solution:
      def coinChange(self, coins: list[int], amount: int) -> int:
          INF = float("inf")
          dp = «[0] + [INF] * amount¦0 coins for amount 0, everything else unknown»  # dp[a]: fewest coins for amount a
          for a in range(1, «amount + 1¦up to and including the amount»):
              for coin in coins:
                  if «coin <= a¦does the coin fit?»:
                      dp[a] = min(dp[a], «dp[a - coin] + 1¦this coin plus the best for the rest»)
          return «-1 if dp[amount] == INF else dp[amount]¦impossible, or the number»
  """,
  idiom="""The outer loop runs over amounts and the inner one over coins. For “fewest coins” the order does not matter; for counting combinations (Coin Change II) it will.""",
  time="O(amount · coins)", space="O(amount)", big="For each amount all coins are tried once.",
  wrong=[("O(coins log coins)", "O(1)"), ("O(coins^amount)", "O(amount)"), ("O(amount²)", "O(coins)")],
  take="Fewest pieces for a total: dp[a] = 1 + min(dp[a - piece]); greedy is not reliable.",
  vis=[([[1, 2, 5], 11], 3, "5 + 5 + 1."), ([[2], 3], -1, "Only even amounts."), ([[1], 0], 0, "Nothing to pay.")],
  hid=[("greedy fails", [[1, 3, 4], 6]), ("exactly one coin", [[7, 3], 7]), ("coin too large", [[5], 3]), ("unsorted", [[5, 1, 2], 9]), ("greedy ends in a dead end", [[5, 4], 8]), ("large amount", [[186, 419, 83, 408], 6249]), ("only ones", [[1], 1000])])

@viz(322, "Amount by amount")
def _(v):
    c = [1, 3, 4]; inf = float("inf"); d = [0] + [inf] * 6
    v("0 coins are enough for amount 0. All others are unknown.", arr(d, "dp", on=[0]), arr(c, "coins"))
    for a in range(1, 7):
        o = [(d[a - x] + 1, x) for x in c if x <= a]; d[a], x = min(o)
        v(f"Amount {a}: " + ", ".join(f"coin {y} gives dp[{a - y}] + 1 = {k}" for k, y in o) + f". The best is {d[a]}.", arr(d, "dp", on=[a], win=None, done=[a - x]), arr(c, "coins", on=[c.index(x)]), var(best=d[a]))
    v("6 needs 2 coins: 3 + 3. Always taking the largest would have needed three.", arr(d, "dp", done=[6, 3, 0]))

problem(152, mins=35, pre=["198", "238"], badge="tracking min and max",
  tool="""`max` and `min` accept any number of arguments. With `high, low = max(a, b, c), min(a, b, c)` both are calculated from the *old* values.""",
  warm="""
  high, low, n = 6, -8, -2
  high, low = max(n, high * n, low * n), min(n, high * n, low * n)
  print(high, low)
  """,
  swift="Same in Swift with a tuple assignment.",
  desc="""Return the largest product that a contiguous, non-empty part of `nums` can have. The numbers may be negative or 0.""",
  cons=["1 ≤ len(nums) ≤ 20,000", "-10 ≤ nums[i] ≤ 10"],
  quiz=["`nums = [-2, 3, -4]`. What is the largest product?", "24", "3", "12", "All three together: two negatives make a positive."],
  hints=["For sums it is enough to know the best result so far. What can happen to a very *small* product when a negative number follows?",
    "For each position keep the largest and the smallest product that ends there. The new values come from three candidates: the number alone, times the largest, times the smallest.",
    """```
    best = high = low = nums[0]
    for n in the rest:
        candidates = n, high * n, low * n
        high, low = largest, smallest candidate
        best = max(best, high)
    ```
    A zero resets everything, because then n = 0 is itself a candidate."""],
  brute="""
  class Solution:
      def maxProduct(self, nums: list[int]) -> int:
          best = nums[0]
          for i in range(len(nums)):
              product = 1
              for j in range(i, len(nums)):
                  product *= nums[j]
                  best = max(best, product)
          return best
  """, slow="Multiplies from every start to every end: O(n²).",
  best="""
  class Solution:
      def maxProduct(self, nums: list[int]) -> int:
          best = high = low = nums[0]  # high and low: extreme products ending here
          for n in «nums[1:]¦all numbers after the first»:
              candidates = («n¦start again here», high * n, «low * n¦a negative number turns the smallest into the largest»)
              high, low = max(candidates), «min(candidates)¦it may become useful later»
              best = «max(best, high)¦best product anywhere»
          return best
  """,
  idiom="""The tuple `candidates` is calculated once from the old values. Two separate lines `high = ...` and `low = ...` with the formula would use the new `high` by mistake.""",
  time="O(n)", space="O(1)", big="One pass with three variables. The slice copies the list, which can be avoided with an index loop.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(2ⁿ)", "O(n)")],
  take="Largest product: carry both the largest and the smallest product ending here.",
  vis=[([[2, 3, -2, 4]], 6, "2 · 3."), ([[-2, 0, -1]], 0, "Zero is better than any negative number."), ([[-2, 3, -4]], 24, "All of them.")],
  hid=[("one negative", [[-3]]), ("one negative among others", [[2, -5, 3]]), ("zeros separate", [[2, 3, 0, 4, 2]]), ("three negatives", [[-1, -2, -3]]), ("minimum turns", [[2, -5, -2, -4, 3]]), ("only zeros", [[0, 0]]), ("larger", "[[random.choice([-2, -1, 1, 2, 0]) for _ in range(400)]]")])

@viz(152, "The smallest may become the largest")
def _(v):
    a = [2, 3, -2, 4, -1]; h = l = b = a[0]
    v("high and low are the largest and smallest product of a part that ends here.", arr(a, "nums", on=[0]), var(high=h, low=l, best=b))
    for i in range(1, 5):
        n = a[i]; c = (n, h * n, l * n); s = f"{n}, {h} · {n} = {c[1]}, {l} · {n} = {c[2]}"; h, l = max(c), min(c); b = max(b, h)
        v(f"Candidates: {s}. " + ("The negative number swaps the roles of large and small." if n < 0 else "Keep the largest and the smallest."), arr(a, "nums", on=[i], done=range(i)), arr(list(c), "candidates", on=[c.index(h)]), var(high=h, low=l, best=b))
    v(f"The largest product is {b}. It uses the very small -48 from the step before.", arr(a, "nums", done=range(5)), var(best=b))

problem(139, mins=35, pre=["322", "208"], badge="any() with slices",
  tool="""`s[j:i] in words` tests whether a part of a string is in a set. Together with `any(...)` this expresses “is there a cut that works?” in one line.""",
  warm="""
  words = {"lunch", "box"}
  s = "lunchbox"
  print([j for j in range(len(s)) if s[j:] in words])
  print(any(s[j:] in words for j in range(len(s))))
  """,
  swift="`words.contains(String(chars[j..<i]))` in Swift.",
  desc="""Return whether the string `s` can be cut completely into words from `wordDict`. Each word may be used any number of times.""",
  cons=["1 ≤ len(s) ≤ 300", "1 ≤ len(wordDict) ≤ 1,000", "Words with 1 to 20 letters, all different"],
  quiz=["`s = \"cars\"`, words [\"car\", \"ca\", \"rs\"]. Is it possible?", "Yes, as ca + rs", "No, after car only s remains", "No, the words overlap", "If you always take the longest word, you miss the right cut."],
  hints=["When can the first i letters be cut? What must be true of the last word?",
    "dp[i] says whether the first i letters can be cut. That is the case if there is a cut j with dp[j] true and s[j:i] a word.",
    """```
    words = set(wordDict)
    dp = [True] + [False] * len(s)
    for i from 1 to len(s):
        dp[i] = is there a j < i with dp[j] and s[j:i] in words
    return dp[len(s)]
    ```"""],
  brute="""
  class Solution:
      def wordBreak(self, s: str, wordDict: list[str]) -> bool:
          if not s:
              return True
          return any(s.startswith(w) and self.wordBreak(s[len(w) :], wordDict) for w in wordDict)
  """, slow="Tries all cuts and examines the same endings repeatedly: exponential for texts like aaaa…b.",
  best="""
  class Solution:
      def wordBreak(self, s: str, wordDict: list[str]) -> bool:
          words = «set(wordDict)¦fast membership test»
          longest = max(map(len, words))
          dp = «[True] + [False] * len(s)¦the empty beginning is always possible»  # dp[i]: can s[:i] be cut?
          for i in range(1, len(s) + 1):
              for j in range(«max(0, i - longest)¦no word is longer than this», i):
                  if «dp[j] and s[j:i] in words¦beginning works and the rest is a word»:
                      dp[i] = True
                      «break¦one way is enough»
          return «dp[len(s)]¦the whole string»
  """,
  idiom="""Limiting j to the longest word turns O(n²) cuts into O(n · 20). `max(map(len, words))` finds the length without a loop.""",
  time="O(n · L²)", space="O(n)", big="L is the length of the longest word: for each of n positions there are L cuts, and each slice costs up to L.",
  wrong=[("O(2ⁿ)", "O(n)"), ("O(n)", "O(1)"), ("O(n · words!)", "O(n)")],
  take="Can it be cut into words? dp[i] is true if some dp[j] is true and s[j:i] is a word.",
  vis=[(["leetcode", ["leet", "code"]], True, "leet + code."), (["catsandog", ["cats", "dog", "sand", "and", "cat"]], False, "og always remains."), (["cars", ["car", "ca", "rs"]], True, "ca + rs.")],
  hid=[("one word", ["a", ["a"]]), ("not at all", ["b", ["a"]]), ("used repeatedly", ["appleapple", ["apple", "pen"]]), ("nested words", ["aaaaaaa", ["aaaa", "aaa"]]), ("rest is missing", ["abcd", ["a", "abc", "b", "cd"]]), ("almost", ["goalspecial", ["go", "goal", "goals", "special"]]), ("many a's, b at the end", "['a' * 280 + 'b', ['a' * k for k in range(1, 15)]]")])

@viz(139, "Which beginnings can be cut?")
def _(v):
    s, W = "carsale", {"car", "cars", "sale", "ale"}; d = [True] + [False] * 7; T = lambda: ["✓" if x else "·" for x in d]
    v("dp[i] says whether the first i letters can be cut into words. The empty beginning can.", arr(s, "s"), arr(T(), "dp", on=[0]), st("words", sorted(W)))
    for i in range(1, 8):
        j = next((j for j in range(i) if d[j] and s[j:i] in W), None)
        if j is not None: d[i] = True; v(f"The first {i} letters: up to {j} it works, and “{s[j:i]}” is a word. So dp[{i}] is true.", arr(s, "s", win=(j, i - 1)), arr(T(), "dp", on=[i], done=[j]), st("words", sorted(W), s[j:i]))
        elif i in (1, 5): v(f"The first {i} letters “{s[:i]}”: no cut leaves a word at the end.", arr(s, "s", win=(0, i - 1)), arr(T(), "dp", on=[i]), st("words", sorted(W)))
    v("dp[7] is true: the whole string can be cut, for example into car + sale.", arr(s, "s", done=range(7)), arr(T(), "dp", done=[0, 3, 7]))

problem(300, mins=40, pre=["704", "322"], badge="bisect_left on tails",
  tool="""`bisect_left(a, x)` finds the first position in a sorted list whose value is ≥ x. If the position equals `len(a)`, x is larger than everything and is appended.""",
  warm="""
  from bisect import bisect_left
  tails = [2, 5, 9]
  print(bisect_left(tails, 5), bisect_left(tails, 6), bisect_left(tails, 10))
  tails[bisect_left(tails, 6)] = 6
  print(tails)
  """,
  swift="Swift has no bisect. You would write the binary search yourself.",
  desc="""Return the length of the longest strictly increasing subsequence of `nums`. For a subsequence you may leave out numbers, but the order of the others stays the same.""",
  cons=["1 ≤ len(nums) ≤ 2,500", "Strictly increasing: equal numbers do not count"],
  quiz=["What is the result for `nums = [7, 7, 7]`?", "1", "3", "0", "Strictly increasing means that every number must be larger than the one before."],
  hints=["If two increasing subsequences have the same length, which one is easier to extend later?",
    "For each length remember the smallest possible last number. A new number either extends the longest one or improves one of the stored ends. The list of ends is always sorted, so binary search works.",
    """```
    tails = []
    for n in nums:
        i = first position in tails with a value >= n
        if i == len(tails): append n
        else: tails[i] = n
    return len(tails)
    ```
    `tails` is not itself the subsequence; only its length is right."""],
  brute="""
  class Solution:
      def lengthOfLIS(self, nums: list[int]) -> int:
          dp = [1] * len(nums)
          for i in range(len(nums)):
              for j in range(i):
                  if nums[j] < nums[i]:
                      dp[i] = max(dp[i], dp[j] + 1)
          return max(dp)
  """, slow="The classic DP: dp[i] is the best length ending at i. O(n²), and a good answer to start with.",
  best="""
  from bisect import bisect_left


  class Solution:
      def lengthOfLIS(self, nums: list[int]) -> int:
          tails = []  # tails[k]: smallest end of an increasing subsequence of length k + 1
          for n in nums:
              i = «bisect_left(tails, n)¦first end that is not smaller than n»
              if «i == len(tails)¦is n larger than all ends?»:
                  «tails.append(n)¦the longest one grows»
              else:
                  «tails[i] = n¦a better end for this length»
          return «len(tails)¦one entry per length»
  """,
  idiom="""`bisect_left` gives strictly increasing sequences. If equal numbers were allowed, `bisect_right` would be the right choice.""",
  time="O(n log n)", space="O(n)", big="One binary search in at most n ends for each number.",
  wrong=[("O(n)", "O(1)"), ("O(2ⁿ)", "O(n)"), ("O(n² log n)", "O(1)")],
  take="Longest increasing subsequence: keep the smallest end per length and place each number by binary search.",
  vis=[([[10, 9, 2, 5, 3, 7, 101, 18]], 4, "For example 2, 3, 7, 18."), ([[0, 1, 0, 3, 2, 3]], 4, "0, 1, 2, 3."), ([[7, 7, 7]], 1, "Equal numbers do not count.")],
  hid=[("one number", [[5]]), ("sorted", [[1, 2, 3, 4]]), ("falling", [[4, 3, 2, 1]]), ("negatives", [[-2, -1, -3, 0]]), ("late rise", [[10, 20, 1, 2, 3]]), ("tails is not a subsequence", [[3, 5, 6, 2, 5, 4, 19, 5, 6, 7, 12]]), ("large input", "[[random.randint(-10000, 10000) for _ in range(2500)]]")])

@viz(300, "Smaller ends are better")
def _(v):
    a = [10, 9, 2, 5, 3, 7, 18, 4]; t = []
    from bisect import bisect_left
    v("tails[k] will hold the smallest end of an increasing subsequence of length k + 1.", arr(a, "nums"), arr(t, "tails"))
    for i, n in enumerate(a):
        p = bisect_left(t, n)
        if p == len(t): t.append(n); m = f"{n} is larger than all ends, so there is now a subsequence of length {len(t)}."
        else: m = f"{n} replaces {t[p]}: length {p + 1} can now end with a smaller number. The length does not change."; t[p] = n
        v(m, arr(a, "nums", on=[i], done=range(i)), arr(t, "tails", on=[p]), var(length=len(t)))
    v(f"The longest increasing subsequence has length {len(t)}, for example 2, 3, 7, 18.", arr(a, "nums", done=[2, 4, 5, 6]), arr(t, "tails"))

problem(416, mins=35, pre=["322", "139"], badge="set of reachable sums",
  tool="""A set comprehension creates a new set from an old one: `{s + n for s in sums}`. `sums | {...}` joins both. The old set stays unchanged while the new one is created.""",
  warm="""
  sums = {0}
  for n in [1, 5]:
      sums = sums | {s + n for s in sums}
      print(sorted(sums))
  """,
  swift="`sums.union(sums.map { $0 + n })` in Swift.",
  desc="""Return whether `nums` can be divided into two groups with the same sum. Every number must belong to exactly one group.""",
  cons=["1 ≤ len(nums) ≤ 200", "1 ≤ nums[i] ≤ 100"],
  quiz=["`nums = [1, 2, 4]`. Why can you answer at once?", "The total 7 is odd", "There are three numbers", "4 is too large", "Two equal integer sums always give an even total."],
  hints=["If both groups have the same sum, how large is it? So what do you really have to find?",
    "Find numbers with the sum total / 2. Keep the set of all sums that are reachable with the numbers so far. Each new number doubles the options: with it or without it.",
    """```
    total = sum(nums); if it is odd: return False
    target = total // 2; sums = {0}
    for n in nums:
        sums = sums | {s + n for every s in sums, if s + n <= target}
        if target in sums: return True
    return False
    ```"""],
  brute="""
  class Solution:
      def canPartition(self, nums: list[int]) -> bool:
          def split(i, a, b):
              if i == len(nums):
                  return a == b
              return split(i + 1, a + nums[i], b) or split(i + 1, a, b + nums[i])

          return split(0, 0, 0)
  """, slow="Tries all 2ⁿ assignments.",
  best="""
  class Solution:
      def canPartition(self, nums: list[int]) -> bool:
          total = sum(nums)
          if «total % 2 == 1¦is the total odd?»:
              return False
          target = «total // 2¦the sum of each group»
          sums = «{0}¦reachable without any number»
          for n in nums:
              sums |= {«s + n¦the old sum plus this number» for s in sums if «s + n <= target¦larger sums are useless»}
              if target in sums:
                  return True
          return «False¦the target was never reached»
  """,
  idiom="""The set holds at most `target` + 1 different sums, even with 2ⁿ possible selections. This is why the solution is fast. The set comprehension is finished before `|=` changes the set.""",
  time="O(n · total)", space="O(total)", big="For each number at most total / 2 different sums are examined.",
  wrong=[("O(2ⁿ)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n²)", "O(n)")],
  take="Subset with a given sum (0/1 knapsack): keep the set of reachable sums, number by number.",
  vis=[([[1, 5, 11, 5]], True, "11 and 1 + 5 + 5."), ([[1, 2, 3, 5]], False, "Total 11 is odd."), ([[2, 2]], True, "One each.")],
  hid=[("one number", [[4]]), ("even total, impossible", [[1, 2, 5]]), ("one large number", [[100, 1, 1]]), ("equal numbers", [[3, 3, 3, 3]]), ("three equal", [[2, 2, 2]]), ("needs several", [[1, 2, 3, 4, 5, 6, 7]]), ("large input", "[[100] * 199 + [99, 1]]")])

@viz(416, "All reachable sums")
def _(v):
    a = [1, 5, 11, 5]; s = {0}
    v("The total is 22, so each group must sum to 11. At the start only the sum 0 is reachable.", arr(a, "nums"), st("sums", s), var(target=11))
    for i, n in enumerate(a):
        new = {x + n for x in s if x + n <= 11} - s; skipped = [x + n for x in s if x + n > 11]; s |= new
        v(f"With {n} these sums are added: {sorted(new) if new else 'none'}." + (f" {len(skipped)} sum(s) above 11 are dropped." if skipped else ""), arr(a, "nums", on=[i], done=range(i)), st("sums", sorted(s), 11 if 11 in s else None), var(target=11))
        if 11 in s: v("11 is reachable, so the other numbers also sum to 11. Return True.", arr(a, "nums", on=[2]), st("sums", sorted(s), 11), var(result=True)); return
