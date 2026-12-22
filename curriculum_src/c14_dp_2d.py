from dsl import *

problem(62, mins=30, pre=["70"], badge="one row is enough",
  tool="""A 2D table can often be reduced to a single row that is overwritten from left to right. Before the update `row[c]` still contains the value from the row above, and `row[c - 1]` is already new.""",
  warm="""
  row = [1, 1, 1]
  for _ in range(2):
      for c in range(1, 3):
          row[c] += row[c - 1]
      print(row)
  """,
  swift="Same in Swift.",
  desc="""A robot stands at the top left of a grid with `m` rows and `n` columns. It can only move right or down. Return the number of different ways to the bottom right.""",
  cons=["1 ≤ m, n ≤ 100", "The answer is at most 2,000,000,000"],
  quiz=["How many ways are there if the grid has only one row?", "1", "n", "0", "The robot can only go right."],
  hints=["From which two cells can the robot have come to a given cell?",
    "ways(cell) = ways(above) + ways(left). In the first row and the first column there is exactly one way each. Fill the grid row by row.",
    """```
    row = [1] * n                    # the first row
    repeat m - 1 times:
        for c from 1 to n - 1:
            row[c] += row[c - 1]     # above (old value) + left (new value)
    return row[-1]
    ```"""],
  brute="""
  class Solution:
      def uniquePaths(self, m: int, n: int) -> int:
          if m == 1 or n == 1:
              return 1
          return self.uniquePaths(m - 1, n) + self.uniquePaths(m, n - 1)
  """, slow="Calculates each cell again for every way that leads through it.",
  best="""
  class Solution:
      def uniquePaths(self, m: int, n: int) -> int:
          row = «[1] * n¦one way to each cell of the first row»
          for _ in range(«m - 1¦the remaining rows»):
              for c in range(«1¦the first column always stays 1», n):
                  row[c] += «row[c - 1]¦ways from the left»  # row[c] still holds the ways from above
          return «row[-1]¦the bottom right cell»
  """,
  idiom="""`math.comb(m + n - 2, m - 1)` gives the same answer directly: choose which of the moves go down. The DP can still be adapted when there are obstacles.""",
  time="O(m · n)", space="O(n)", big="Each cell is one addition, and only one row is stored.",
  wrong=[("O(2^(m+n))", "O(1)"), ("O(m + n)", "O(1)"), ("O(m · n)", "O(1)")],
  take="Ways in a grid: above + left. One row suffices if you overwrite it from left to right.",
  vis=[([3, 7], 28, "Two moves down among eight moves."), ([3, 2], 3, "Down-down-right in three orders."), ([1, 1], 1, "Already there.")],
  hid=[("one row", [1, 10]), ("one column", [10, 1]), ("square", [5, 5]), ("swapped", [7, 3]), ("larger", [10, 10]), ("large, near the limit", [17, 18])])

@viz(62, "Above plus left")
def _(v):
    g = [["" for _ in range(4)] for _ in range(3)]
    for i in range(4): g[0][i] = 1
    for i in range(3): g[i][0] = 1
    v("In the first row and column there is only one way to each cell.", grid(g, "ways", done=[(0, i) for i in range(4)] + [(1, 0), (2, 0)]))
    for r in range(1, 3):
        for c in range(1, 4):
            g[r][c] = g[r - 1][c] + g[r][c - 1]; v(f"Cell ({r}, {c}): {g[r - 1][c]} ways from above plus {g[r][c - 1]} from the left = {g[r][c]}.", grid(g, "ways", on=[(r, c)], dep=[(r - 1, c), (r, c - 1)]))
    v(f"There are {g[2][3]} ways to the bottom right corner.", grid(g, "ways", done=[(2, 3)]))

problem(1143, mins=40, pre=["62"], badge="table with an extra row",
  tool="""A 2D table: `[[0] * cols for _ in range(rows)]`. With one additional row and column for “empty text”, the formula needs no special cases at the borders.""",
  warm="""
  dp = [[0] * 4 for _ in range(3)]
  dp[1][1] = 5
  print(dp)
  wrong = [[0] * 2] * 2
  wrong[0][0] = 9
  print(wrong)
  """,
  swift="`Array(repeating: Array(repeating: 0, count: 4), count: 3)` is safe in Swift. `[[0] * 4] * 3` in Python is not.",
  desc="""A common subsequence consists of characters that appear in both texts in the same order, not necessarily next to each other. Return the length of the longest one of `text1` and `text2`, or 0 if there is none.""",
  cons=["1 ≤ length ≤ 1,000", "Lowercase letters"],
  quiz=["What is the result for \"abc\" and \"cba\"?", "1", "3", "0", "Each single letter is common, but no two in the same order."],
  hints=["Look only at the last characters of both texts. What if they are equal? What if not?",
    "Equal: they belong together, so 1 + the result without both. Different: at least one of them is unused, so the better of the two results without one of them.",
    """```
    dp has len(text1) + 1 rows and len(text2) + 1 columns, all 0
    dp[i][j] = longest for the first i and the first j characters
    for i from 1, for j from 1:
        if text1[i-1] == text2[j-1]: dp[i][j] = dp[i-1][j-1] + 1
        else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    return the last cell
    ```"""],
  brute="""
  class Solution:
      def longestCommonSubsequence(self, text1: str, text2: str) -> int:
          def best(i, j):
              if i == len(text1) or j == len(text2):
                  return 0
              if text1[i] == text2[j]:
                  return 1 + best(i + 1, j + 1)
              return max(best(i + 1, j), best(i, j + 1))

          return best(0, 0)
  """, slow="The same pairs (i, j) are calculated exponentially often. `@cache` in front of `best` would be enough to fix that.",
  best="""
  class Solution:
      def longestCommonSubsequence(self, text1: str, text2: str) -> int:
          rows, cols = len(text1) + 1, len(text2) + 1
          dp = «[[0] * cols for _ in range(rows)]¦a table of zeros with independent rows»
          for i in range(1, rows):
              for j in range(1, cols):
                  if «text1[i - 1] == text2[j - 1]¦are the last characters equal?»:
                      dp[i][j] = «dp[i - 1][j - 1] + 1¦one more than without both»
                  else:
                      dp[i][j] = «max(dp[i - 1][j], dp[i][j - 1])¦leave out one of the two»
          return «dp[-1][-1]¦both complete texts»
  """,
  idiom="""dp[i][j] refers to the first i characters, so the last of them has index i - 1. This shift is the price for the convenient zero row.""",
  time="O(m · n)", space="O(m · n)", big="One cell per pair of prefixes. With two rows O(n) space would be possible.",
  wrong=[("O(2^(m+n))", "O(m + n)"), ("O(m + n)", "O(1)"), ("O(m² · n²)", "O(m · n)")],
  take="Comparing two texts: table over prefixes; equal characters use the diagonal, otherwise the better neighbour.",
  vis=[(["abcde", "ace"], 3, "“ace”."), (["abc", "def"], 0, "Nothing in common."), (["abc", "cba"], 1, "Only one letter in the same order.")],
  hid=[("equal", ["xyz", "xyz"]), ("one letter", ["a", "a"]), ("one letter, different", ["a", "b"]), ("repeats", ["aab", "azb"]), ("not greedy", ["bsbininm", "jmjkbkjkv"]), ("different lengths", ["ezupkr", "ubmrapg"]), ("large input", "[''.join(random.choice('abcd') for _ in range(300)), ''.join(random.choice('abcd') for _ in range(300))]")])

@viz(1143, "Diagonal or neighbour")
def _(v):
    a, b = "abcd", "acd"; d = [[0] * 4 for _ in range(5)]; rl, cl = ["∅", *a], ["∅", *b]
    v("Row i stands for the first i letters of “abcd”, column j for the first j letters of “acd”. With empty text the length is 0.", grid(d, "dp", rl=rl, cl=cl, dep=[(0, j) for j in range(4)] + [(i, 0) for i in range(5)]))
    for i in range(1, 5):
        for j in range(1, 4):
            e = a[i - 1] == b[j - 1]; d[i][j] = d[i - 1][j - 1] + 1 if e else max(d[i - 1][j], d[i][j - 1])
            v(f"{a[i - 1]} and {b[j - 1]} are equal: diagonal value + 1 = {d[i][j]}." if e else f"{a[i - 1]} and {b[j - 1]} differ: take the larger of above and left, {d[i][j]}.", grid(d, "dp", rl=rl, cl=cl, on=[(i, j)], dep=[(i - 1, j - 1)] if e else [(i - 1, j), (i, j - 1)]))
    v("The last cell holds the result for both complete texts: 3, the subsequence “acd”.", grid(d, "dp", rl=rl, cl=cl, done=[(4, 3)]))

problem(518, mins=35, pre=["322", "62"], badge="loop order matters",
  tool="""Which loop is outside decides what is counted. Coins outside: every combination once. Amounts outside: every *order* once. The code differs only in the order of two lines.""",
  warm="""
  def ways(amount, coins):
      dp = [1] + [0] * amount
      for coin in coins:
          for a in range(coin, amount + 1):
              dp[a] += dp[a - coin]
      return dp
  print(ways(4, [1, 2]))
  """,
  swift="`stride(from: coin, through: amount, by: 1)` corresponds to `range(coin, amount + 1)`.",
  desc="""`coins` contains different coin values, each available without limit. Return how many combinations of coins add up to `amount`. The order of the coins does not matter: 1 + 2 and 2 + 1 are the same combination.""",
  cons=["1 ≤ len(coins) ≤ 300", "0 ≤ amount ≤ 5,000"],
  quiz=["What is the result for amount = 0?", "1", "0", "len(coins)", "There is exactly one way to pay nothing: no coins."],
  hints=["How do you avoid counting 1 + 2 and 2 + 1 separately? Fix an order in which the kinds of coins are used.",
    "Introduce the coins one kind at a time. For each kind update all amounts: the ways without this coin (already there) plus the ways in which it is used at least once.",
    """```
    dp = [1] + [0] * amount
    for coin in coins:                       # coins outside!
        for a from coin to amount:
            dp[a] += dp[a - coin]
    return dp[amount]
    ```"""],
  brute="""
  class Solution:
      def change(self, amount: int, coins: list[int]) -> int:
          def ways(i, rest):
              if rest == 0:
                  return 1
              if rest < 0 or i == len(coins):
                  return 0
              return ways(i, rest - coins[i]) + ways(i + 1, rest)

          return ways(0, amount)
  """, slow="At each step: use this coin once more or go on to the next kind. Without a memory the same states occur very often.",
  best="""
  class Solution:
      def change(self, amount: int, coins: list[int]) -> int:
          dp = «[1] + [0] * amount¦one way for amount 0, none for the others»  # dp[a]: combinations with the coins so far
          for coin in «coins¦one kind after the other»:
              for a in range(«coin¦smaller amounts cannot contain this coin», amount + 1):
                  dp[a] += «dp[a - coin]¦ways that use this coin at least once»
          return «dp[amount]¦the ways for the full amount»
  """,
  idiom="""This is the 2D table “kinds × amounts” in a single row. Because the loop goes upwards, dp[a - coin] already includes the current coin, so it can be used repeatedly.""",
  time="O(amount · coins)", space="O(amount)", big="One addition for each coin and amount.",
  wrong=[("O(amount^coins)", "O(coins)"), ("O(amount + coins)", "O(1)"), ("O(amount²)", "O(amount)")],
  take="Count combinations: item loop outside, amount loop inside and upwards for unlimited use.",
  vis=[([5, [1, 2, 5]], 4, "5, 2+2+1, 2+1+1+1 and 1+1+1+1+1."), ([3, [2]], 0, "Odd amounts are impossible."), ([0, [7]], 1, "No coins at all.")],
  hid=[("exactly one", [10, [10]]), ("order must not count", [3, [1, 2]]), ("unsorted", [6, [3, 1, 2]]), ("too large", [2, [5, 7]]), ("several kinds", [12, [2, 3, 5]]), ("large input", [500, [3, 5, 7, 8, 9, 10, 11]])])

@viz(518, "One kind of coin at a time")
def _(v):
    d = [1] + [0] * 5
    v("Without coins only the amount 0 is possible, in one way.", arr(d, "dp (index = amount)", on=[0]), var(coin="none"))
    for c in (1, 2, 5):
        for a in range(c, 6):
            d[a] += d[a - c]
            if c != 1: v(f"Coin {c}, amount {a}: add the {d[a - c]} way(s) for {a - c}. Now there are {d[a]}.", arr(d, "dp (index = amount)", on=[a], done=[a - c]), var(coin=c))
        if c == 1: v("With coin 1 every amount is possible in exactly one way.", arr(d, "dp (index = amount)", done=range(6)), var(coin=1))
    v("There are 4 combinations for amount 5.", arr(d, "dp (index = amount)", done=[5]))

problem(494, mins=35, pre=["416", "518"], badge="Counter as DP",
  tool="""`Counter` and `defaultdict(int)` are also good as DP tables: the key is the state (here the sum), the value the number of ways. States that do not occur take no space, and negative keys are no problem.""",
  warm="""
  from collections import defaultdict
  ways = {0: 1}
  for n in [1, 1]:
      new = defaultdict(int)
      for total, count in ways.items():
          new[total + n] += count
          new[total - n] += count
      ways = new
  print(dict(ways))
  """,
  swift="`new[total + n, default: 0] += count` in Swift.",
  desc="""Put a `+` or a `-` in front of every number in `nums` and calculate the result. Return how many of these assignments give exactly `target`.""",
  cons=["1 ≤ len(nums) ≤ 20", "0 ≤ nums[i] ≤ 1,000", "The sum of all numbers is at most 1,000"],
  quiz=["`nums = [0]`, target = 0. How many assignments are there?", "2", "1", "0", "+0 and -0 are different assignments with the same result."],
  hints=["There are 2ⁿ assignments but far fewer different sums. What do you need to know about each sum?",
    "Keep a dict from sum to number of ways. For every number build a new dict: each old sum leads to sum + n and to sum - n.",
    """```
    ways = {0: 1}
    for n in nums:
        new = defaultdict(int)
        for total, count in ways.items():
            new[total + n] += count
            new[total - n] += count
        ways = new
    return the number for target, or 0
    ```"""],
  brute="""
  class Solution:
      def findTargetSumWays(self, nums: list[int], target: int) -> int:
          def ways(i, total):
              if i == len(nums):
                  return 1 if total == target else 0
              return ways(i + 1, total + nums[i]) + ways(i + 1, total - nums[i])

          return ways(0, 0)
  """, slow="Tries all 2ⁿ assignments. With 20 numbers that is a million, which is just about possible.",
  best="""
  from collections import defaultdict


  class Solution:
      def findTargetSumWays(self, nums: list[int], target: int) -> int:
          ways = «{0: 1}¦one way to get 0 without numbers»  # sum -> number of assignments
          for n in nums:
              new = defaultdict(int)
              for total, count in «ways.items()¦all sums so far with their numbers»:
                  new[total + n] += «count¦every way continues with a plus»
                  new[«total - n¦the same with a minus»] += count
              «ways = new¦the next number builds on this»
          return «ways.get(target, 0)¦0 if the target is unreachable»
  """,
  idiom="""A new dict per number is important: changing a dict while looping over it raises an error in Python. `get(target, 0)` covers unreachable targets.""",
  time="O(n · S)", space="O(S)", big="S is the number of different sums, at most 2 · sum(nums) + 1.",
  wrong=[("O(2ⁿ)", "O(S)"), ("O(n)", "O(1)"), ("O(S²)", "O(n)")],
  take="Count assignments with a given sum: dict sum → ways, replaced for every number.",
  vis=[([[1, 1, 1, 1, 1], 3], 5, "One of the five gets the minus."), ([[1], 1], 1, "+1."), ([[1], 2], 0, "Unreachable.")],
  hid=[("zero doubles", [[0], 0]), ("several zeros", [[0, 0, 1], 1]), ("negative target", [[1, 2], -3]), ("wrong parity", [[2, 2], 3]), ("mixed", [[2, 3, 5, 7], 3]), ("20 numbers", [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 10])])

@viz(494, "Sums and their number of ways")
def _(v):
    a = [1, 1, 2]; w = {0: 1}
    v("Before the first number there is one way: the sum 0. The target is 2.", arr(a, "nums"), mp("ways: sum → count", w))
    for i, n in enumerate(a):
        new = {}
        for t, c in w.items():
            for x in (t + n, t - n): new[x] = new.get(x, 0) + c
        v(f"The number is {n}. Each sum s leads to s + {n} and s - {n}. Ways that meet at the same sum are added.", arr(a, "nums", on=[i], done=range(i)), mp("before", dict(sorted(w.items()))), mp("after", dict(sorted(new.items())))); w = new
    v(f"There are {w[2]} assignments with the sum 2: {'+1 -1 +2 and -1 +1 +2'}.", mp("ways: sum → count", dict(sorted(w.items())), 2), var(result=w[2]))

problem(309, mins=35, pre=["121", "198"], badge="state machine",
  tool="""Some problems have a few *states* between which you change every day. Give each state a variable and update all of them in a single tuple assignment, so that everybody sees yesterday's values.""",
  warm="""
  import math
  hold, sold, rest = -math.inf, 0, 0
  for price in [1, 4]:
      hold, sold, rest = max(hold, rest - price), hold + price, max(rest, sold)
      print(hold, sold, rest)
  """,
  swift="`(a, b, c) = (…, …, …)` works in Swift as well.",
  desc="""`prices[i]` is the price of a share on day i. You may buy and sell as often as you like but hold at most one share. After a sale you must wait one day before buying again. Return the largest total profit.""",
  cons=["1 ≤ len(prices) ≤ 5,000", "0 ≤ price ≤ 1,000"],
  quiz=["`prices = [1, 2, 4]`. What is the best profit?", "3", "1", "4", "Buy at 1 and sell at 4. More trades bring nothing here."],
  hints=["At the end of each day you are in one of a few situations. Which are they, and how do you get from one to another?",
    "Three states: hold (you own a share), sold (sold today), rest (no share, free to buy). For each, calculate the best profit from yesterday's states.",
    """```
    hold, sold, rest = -infinity, 0, 0
    for price in prices:
        hold, sold, rest = (
            max(hold, rest - price),    # keep it, or buy after a rest
            hold + price,               # sell today
            max(rest, sold))            # wait; yesterday's sale cools down
    return max(sold, rest)
    ```"""],
  brute="""
  class Solution:
      def maxProfit(self, prices: list[int]) -> int:
          def best(day, holding):
              if day >= len(prices):
                  return 0
              wait = best(day + 1, holding)
              if holding:
                  return max(wait, prices[day] + best(day + 2, False))
              return max(wait, best(day + 1, True) - prices[day])

          return best(0, False)
  """, slow="Tries all sequences of actions: exponential without `@cache`.",
  best="""
  class Solution:
      def maxProfit(self, prices: list[int]) -> int:
          hold = «float("-inf")¦impossible before the first purchase»  # best profit while owning a share
          sold = rest = 0  # sold today / free to buy
          for price in prices:
              hold, sold, rest = (
                  max(hold, «rest - price¦buy, only after a rest»),
                  «hold + price¦sell the share today»,
                  max(rest, «sold¦the day after a sale»),
              )
          return «max(sold, rest)¦at the end no share should be left»
  """,
  idiom="""The tuple assignment uses only yesterday's values. With three separate lines the second would already see the new `hold`. The states can be drawn as a small graph with arrows.""",
  time="O(n)", space="O(1)", big="Three values per day.",
  wrong=[("O(n²)", "O(n)"), ("O(2ⁿ)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Actions with rules in between: one variable per state, all updated at once from yesterday's values.",
  vis=[([[1, 2, 3, 0, 2]], 3, "Buy 1, sell 2, wait, buy 0, sell 2."), ([[1]], 0, "No trade possible."), ([[5, 4, 3]], 0, "Prices only fall.")],
  hid=[("one rise", [[1, 2, 4]]), ("waiting costs something", [[1, 4, 2, 7]]), ("same prices", [[3, 3, 3]]), ("two trades", [[2, 1, 4, 5, 2, 9, 7]]), ("two days", [[1, 9]]), ("zigzag", [[6, 1, 6, 4, 3, 0, 2]]), ("large input", "[[random.randint(0, 1000) for _ in range(5000)]]")])

@viz(309, "Three states, day by day")
def _(v):
    p = [1, 2, 3, 0, 2]; h, s, r = float("-inf"), 0, 0; L = ["rest", "hold", "sold"]; E = [(0, 1), (1, 2), (2, 0)]; P = [(0, 1), (.5, 0), (1, 1)]
    v("From rest you may buy, from hold you may sell, and after a sale comes one day of rest.", arr(p, "prices"), graph(L, E, "states", directed=True, pos=P, badge={"rest": "0", "hold": "-∞", "sold": "0"}))
    for i, x in enumerate(p):
        nh, ns, nr = max(h, r - x), h + x, max(r, s)
        v(f"Day {i}, price {x}: hold = max({text(h)}, {r} - {x}) = {text(nh)}, sold = {text(h)} + {x} = {text(ns)}, rest = max({text(r)}, {text(s)}) = {text(nr)}.", arr(p, "prices", on=[i], done=range(i)), graph(L, E, "states", directed=True, pos=P, badge={"rest": text(nr), "hold": text(nh), "sold": text(ns)}), var(hold=nh, sold=ns, rest=nr)); h, s, r = nh, ns, nr
    v(f"At the end the better one of sold and rest counts: {max(s, r)}.", var(sold=s, rest=r, result=max(s, r)))

problem(97, mins=40, pre=["1143", "139"], badge="booleans in tables",
  tool="""`and` binds more tightly than `or`: `a and b or c and d` means `(a and b) or (c and d)`. Parentheses make it clearer. Both operators stop as soon as the result is known.""",
  warm="""
  up, left = True, False
  print((up and "a" == "a") or (left and "b" == "c"))
  dp = [True] + [False] * 3
  print(dp)
  """,
  swift="`&&` and `||` in Swift with the same precedence.",
  desc="""Return whether `s3` can be created by merging `s1` and `s2`. All characters of both are used, and within each of the two strings the order stays the same.""",
  cons=["0 ≤ len(s1), len(s2) ≤ 100", "0 ≤ len(s3) ≤ 200"],
  quiz=["s1 = \"ab\", s2 = \"cd\", s3 = \"acdb\". Is it possible?", "Yes, a, then cd, then b", "No, a and b must be next to each other", "No, s3 must start with ab", "The parts may be cut anywhere as long as each order stays the same."],
  hints=["If the next character fits both strings, you cannot know which one to use. What has to be remembered in order to follow both options?",
    "dp[i][j]: can the first i characters of s1 and the first j of s2 form the first i + j characters of s3? The last character comes either from s1 or from s2.",
    """```
    if the lengths do not match: return False
    dp[0][0] = True
    for all i, j:
        from above: dp[i-1][j] and s1[i-1] == s3[i+j-1]
        from the left: dp[i][j-1] and s2[j-1] == s3[i+j-1]
        dp[i][j] = one of them is true
    ```
    One row is enough, as in Unique Paths."""],
  brute="""
  class Solution:
      def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
          if not s3:
              return not s1 and not s2
          return bool((s1 and s1[0] == s3[0] and self.isInterleave(s1[1:], s2, s3[1:]))
                      or (s2 and s2[0] == s3[0] and self.isInterleave(s1, s2[1:], s3[1:])))
  """, slow="Follows both options whenever both fit. Exponential for many equal letters.",
  best="""
  class Solution:
      def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
          if «len(s1) + len(s2) != len(s3)¦can the lengths fit at all?»:
              return False
          dp = [False] * (len(s2) + 1)  # dp[j]: first i of s1 and first j of s2
          for i in range(len(s1) + 1):
              for j in range(len(s2) + 1):
                  if i == 0 and j == 0:
                      dp[j] = «True¦nothing and nothing make nothing»
                      continue
                  last = s3[«i + j - 1¦index of the last character used»]
                  from_s1 = i > 0 and dp[j] and «s1[i - 1] == last¦does the end of s1 fit?»
                  from_s2 = j > 0 and «dp[j - 1]¦the state on the left» and s2[j - 1] == last
                  dp[j] = «from_s1 or from_s2¦one way is enough»
          return dp[-1]
  """,
  idiom="""`i > 0 and ...` in front protects the index access s1[i - 1]. Two named conditions are easier to check than one long expression.""",
  time="O(m · n)", space="O(n)", big="One cell per pair of prefixes and one row of storage.",
  wrong=[("O(2^(m+n))", "O(m + n)"), ("O(m + n)", "O(1)"), ("O(m · n)", "O(1)")],
  take="Merging two strings: table over both prefixes; the last character came from above or from the left.",
  vis=[(["aabcc", "dbbca", "aadbbcbcac"], True, "aa + dbbc + bc + a + c."), (["aabcc", "dbbca", "aadbbbaccc"], False, "No division fits."), (["", "", ""], True, "Nothing at all.")],
  hid=[("one is empty", ["", "abc", "abc"]), ("wrong length", ["a", "b", "abc"]), ("wrong order", ["ab", "cd", "bacd"]), ("same letters", ["aa", "ab", "aaba"]), ("needs both options", ["abc", "abd", "ababdc"]), ("right letters, wrong order", ["ab", "ba", "bbaa"]), ("many equal letters", ["a" * 60, "a" * 59 + "b", "a" * 118 + "ba"])])

@viz(97, "A path through the table")
def _(v):
    a, b, c = "ab", "ac", "aacb"; d = [["" for _ in range(3)] for _ in range(3)]; ok = [[False] * 3 for _ in range(3)]; rl, cl = ["∅", *a], ["∅", *b]
    ok[0][0] = True; d[0][0] = "✓"
    v("A step down uses a letter of s1, a step to the right a letter of s2. We need a path to the bottom right.", grid(d, "dp", rl=rl, cl=cl, on=[(0, 0)]), arr(c, "s3"))
    for i in range(3):
        for j in range(3):
            if i == j == 0: continue
            x = c[i + j - 1]; u = i > 0 and ok[i - 1][j] and a[i - 1] == x; l = j > 0 and ok[i][j - 1] and b[j - 1] == x; ok[i][j] = u or l; d[i][j] = "✓" if ok[i][j] else "✗"
            why = "possible with a letter from " + ("s1 and also from s2" if u and l else "s1" if u else "s2") if u or l else "not possible"
            v(f"The next letter of s3 is {x}. Using {i} of s1 and {j} of s2 is {why}.", grid(d, "dp", rl=rl, cl=cl, on=[(i, j)], dep=[q for q in ((i - 1, j), (i, j - 1)) if min(q) >= 0]), arr(c, "s3", on=[i + j - 1], done=range(i + j - 1)))
    v("The last cell is reachable, so return True.", grid(d, "dp", rl=rl, cl=cl, done=[(2, 2)]))

problem(72, mins=45, pre=["1143"], badge="min of three",
  tool="""`list(range(n + 1))` is the typical first row of an edit table: to get from an empty text to n characters you need n insertions.
  `min(a, b, c)` accepts several values.""",
  warm="""
  cols = 4
  dp = [list(range(cols))] + [[i] + [0] * (cols - 1) for i in range(1, 3)]
  for row in dp:
      print(row)
  """,
  swift="Same structure in Swift.",
  desc="""Turn `word1` into `word2` with as few steps as possible. One step inserts, deletes or replaces one character. Return the smallest number of steps.""",
  cons=["0 ≤ length ≤ 500", "Lowercase letters"],
  quiz=["How many steps are needed from \"cat\" to \"cut\"?", "1", "2", "3", "Replace a with u."],
  hints=["Again look at the last characters. If they are equal, nothing has to be done for them. Otherwise there are three possible last steps.",
    "dp[i][j]: steps for the first i and the first j characters. Equal: diagonal. Otherwise 1 + the smallest of delete (above), insert (left) and replace (diagonal).",
    """```
    first column: dp[i][0] = i       (delete everything)
    first row:    dp[0][j] = j       (insert everything)
    for all i, j from 1:
        if word1[i-1] == word2[j-1]: dp[i][j] = dp[i-1][j-1]
        else: dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    ```"""],
  brute="""
  class Solution:
      def minDistance(self, word1: str, word2: str) -> int:
          if not word1 or not word2:
              return len(word1) + len(word2)
          if word1[-1] == word2[-1]:
              return self.minDistance(word1[:-1], word2[:-1])
          return 1 + min(self.minDistance(word1[:-1], word2), self.minDistance(word1, word2[:-1]),
                         self.minDistance(word1[:-1], word2[:-1]))
  """, slow="Three branches per character: exponential.",
  best="""
  class Solution:
      def minDistance(self, word1: str, word2: str) -> int:
          rows, cols = len(word1) + 1, len(word2) + 1
          dp = [[0] * cols for _ in range(rows)]
          for i in range(rows):
              dp[i][0] = «i¦delete all i characters»
          for j in range(cols):
              dp[0][j] = «j¦insert all j characters»
          for i in range(1, rows):
              for j in range(1, cols):
                  if word1[i - 1] == word2[j - 1]:
                      dp[i][j] = «dp[i - 1][j - 1]¦nothing to do for this character»
                  else:
                      delete, insert, replace = dp[i - 1][j], «dp[i][j - 1]¦the cell on the left», dp[i - 1][j - 1]
                      dp[i][j] = «1 + min(delete, insert, replace)¦one step plus the best preparation»
          return dp[-1][-1]
  """,
  idiom="""Naming the three neighbours documents the algorithm better than any comment. This is the Levenshtein distance used by spell checkers.""",
  time="O(m · n)", space="O(m · n)", big="One cell per pair of prefixes. With two rows O(n) space would be possible.",
  wrong=[("O(3^(m+n))", "O(m)"), ("O(m + n)", "O(1)"), ("O(m · n · min(m, n))", "O(n)")],
  take="Edit distance: equal → diagonal; otherwise 1 + min(above, left, diagonal).",
  vis=[(["horse", "ros"], 3, "Replace h with r, delete r, delete e."), (["", "abc"], 3, "Insert three times."), (["cat", "cut"], 1, "One replacement.")],
  hid=[("equal", ["same", "same"]), ("both empty", ["", ""]), ("second empty", ["abc", ""]), ("classic", ["intention", "execution"]), ("swap needs two steps", ["ab", "ba"]), ("prefix", ["car", "carpet"]), ("large input", "[''.join(random.choice('abc') for _ in range(250)), ''.join(random.choice('abc') for _ in range(250))]")])

@viz(72, "Delete, insert or replace")
def _(v):
    a, b = "cart", "cut"; d = [[0] * 4 for _ in range(5)]; rl, cl = ["∅", *a], ["∅", *b]
    for i in range(5): d[i][0] = i
    for j in range(4): d[0][j] = j
    v("The first column means deleting everything, the first row inserting everything.", grid(d, "dp", rl=rl, cl=cl, dep=[(i, 0) for i in range(5)] + [(0, j) for j in range(4)]))
    for i in range(1, 5):
        for j in range(1, 4):
            e = a[i - 1] == b[j - 1]; o = (d[i - 1][j], d[i][j - 1], d[i - 1][j - 1]); d[i][j] = o[2] if e else 1 + min(o)
            v(f"{a[i - 1]} = {b[j - 1]}: take over the diagonal value {d[i][j]}." if e else f"{a[i - 1]} ≠ {b[j - 1]}: delete {o[0]}, insert {o[1]}, replace {o[2]}. The smallest plus one is {d[i][j]}.", grid(d, "dp", rl=rl, cl=cl, on=[(i, j)], dep=[(i - 1, j - 1)] if e else [(i - 1, j), (i, j - 1), (i - 1, j - 1)]))
    v("“cart” becomes “cut” in 2 steps: replace a with u and delete r.", grid(d, "dp", rl=rl, cl=cl, done=[(4, 3)]))

problem(329, mins=40, pre=["417", "70"], badge="@cache",
  tool="""`from functools import cache` and `@cache` in front of a function: Python remembers every result. A call with the same arguments then returns at once. The arguments must be hashable, so pass numbers instead of lists.""",
  warm="""
  from functools import cache
  calls = 0
  @cache
  def fib(n):
      global calls
      calls += 1
      return n if n < 2 else fib(n - 1) + fib(n - 2)
  print(fib(30), calls)
  """,
  swift="Swift has no such thing built in; you would keep a dictionary yourself.",
  desc="""`matrix` contains numbers. Starting from any cell, you may go to a direct neighbour (up, down, left, right) if its number is *larger*. Return how many cells the longest such path has.""",
  cons=["1 ≤ rows, columns ≤ 200"],
  quiz=["Why is no `visited` set needed here?", "The numbers increase, so you can never come back", "Cells may be used twice", "The matrix is sorted", "A path that returns to a cell would need a number larger than itself."],
  hints=["Suppose every larger neighbour already knew its longest path. How long is yours then?",
    "longest(cell) = 1 + the largest longest(neighbour) among all larger neighbours. Remember each result, because many paths run through the same cells.",
    """```
    @cache
    longest(r, c):
        best = 1
        for each neighbour with a larger number:
            best = max(best, 1 + longest(neighbour))
        return best
    answer = largest longest(r, c) over all cells
    ```"""],
  brute="""
  class Solution:
      def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
          rows, cols = len(matrix), len(matrix[0])

          def longest(r, c):
              return 1 + max((longest(a, b) for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
                              if 0 <= a < rows and 0 <= b < cols and matrix[a][b] > matrix[r][c]), default=0)

          return max(longest(r, c) for r in range(rows) for c in range(cols))
  """, slow="The same function without `@cache`. The number of paths grows exponentially with the size.",
  best="""
  from functools import cache


  class Solution:
      def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
          rows, cols = len(matrix), len(matrix[0])

          «@cache¦remember the result of each cell»
          def longest(r, c):  # longest path that starts at (r, c)
              best = «1¦the cell itself»
              for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if 0 <= a < rows and 0 <= b < cols and «matrix[a][b] > matrix[r][c]¦is the neighbour larger?»:
                      best = max(best, «1 + longest(a, b)¦one more than the neighbour's path»)
              return best

          return max(«longest(r, c)¦try every cell as the start» for r in range(rows) for c in range(cols))
  """,
  idiom="""Recursion with memory is called top-down DP. It is ideal when the order of the cells is not obvious: the recursion finds it by itself.""",
  time="O(m · n)", space="O(m · n)", big="With the cache each cell is calculated once, with four neighbours.",
  wrong=[("O(4^(m·n))", "O(1)"), ("O(m · n · log(m · n))", "O(1)"), ("O(m + n)", "O(m · n)")],
  take="Longest path with increasing values: DFS with @cache; the increase rules out cycles.",
  vis=[([[[9, 9, 4], [6, 6, 8], [2, 1, 1]]], 4, "1 → 2 → 6 → 9."), ([[[3, 4, 5], [3, 2, 6], [2, 2, 1]]], 4, "3 → 4 → 5 → 6."), ([[[1]]], 1, "One cell.")],
  hid=[("all equal", [[[7, 7], [7, 7]]]), ("one row", [[[1, 2, 3, 2, 1]]]), ("snake", [[[1, 2, 3], [6, 5, 4], [7, 8, 9]]]), ("falling", [[[4, 3], [2, 1]]]), ("negatives", [[[-3, -2], [0, -1]]]), ("large staircase", "[[[r + c for c in range(100)] for r in range(100)]]")])

@viz(329, "Each cell is solved once")
def _(v):
    m = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]; memo = {}; B = lambda: [[memo.get((r, c), "·") for c in range(3)] for r in range(3)]
    v("Next to the matrix we store the longest path from each cell.", grid(m, "matrix"), grid(B(), "longest from here"))
    def go(r, c):
        if (r, c) in memo: return memo[r, c]
        nb = [(r + x, c + y) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + x < 3 and 0 <= c + y < 3 and m[r + x][c + y] > m[r][c]]
        k = 1 + max((go(*n) for n in nb), default=0); memo[r, c] = k
        v(f"From {m[r][c]} at ({r}, {c}): " + (f"the larger neighbours are {', '.join(str(m[a][b]) for a, b in nb)}, and the best continues with {k - 1} cell(s). So {k}." if nb else "no neighbour is larger. The path has length 1."), grid(m, "matrix", on=[(r, c)], dep=nb), grid(B(), "longest from here", on=[(r, c)])); return k
    for r in range(3):
        for c in range(3): go(r, c)
    v("The largest value is 4: the path 1 → 2 → 6 → 9.", grid(m, "matrix", done=[(2, 1), (2, 0), (1, 0), (0, 0)]), grid(B(), "longest from here", done=[(2, 1)]))

problem(115, mins=45, pre=["1143", "518"], badge="iterating backwards",
  tool="""`range(n, 0, -1)` counts down from n to 1. If a DP row is overwritten from right to left, all values further left still belong to the previous step.""",
  warm="""
  print(list(range(3, 0, -1)))
  dp = [1, 0, 0]
  for j in range(2, 0, -1):
      dp[j] += dp[j - 1]
  print(dp)
  """,
  swift="`stride(from: 3, to: 0, by: -1)` or `(1...3).reversed()` in Swift.",
  desc="""Return in how many different ways the string `t` can be obtained from `s` by deleting characters without changing the order of the rest. Ways are different if they keep different positions.""",
  cons=["1 ≤ len(s), len(t) ≤ 1,000"],
  quiz=["`s = \"aaa\"`, `t = \"a\"`. How many ways are there?", "3", "1", "0", "Each of the three a's can be the one that remains."],
  hints=["Look at a character of s. If it matches the last character of t, you have a choice. If not, what remains?",
    "dp[j] is the number of ways to form the first j characters of t from what has been read of s. A character equal to t[j - 1] adds the ways for the first j - 1 characters.",
    """```
    dp = [1] + [0] * len(t)          # empty t: one way
    for ch in s:
        for j from len(t) down to 1:
            if ch == t[j - 1]: dp[j] += dp[j - 1]
    return dp[len(t)]
    ```
    Backwards, so that a character of s is used only once."""],
  brute="""
  class Solution:
      def numDistinct(self, s: str, t: str) -> int:
          def ways(i, j):
              if j == len(t):
                  return 1
              if i == len(s):
                  return 0
              result = ways(i + 1, j)
              if s[i] == t[j]:
                  result += ways(i + 1, j + 1)
              return result

          return ways(0, 0)
  """, slow="Uses or skips every matching character: exponential.",
  best="""
  class Solution:
      def numDistinct(self, s: str, t: str) -> int:
          dp = «[1] + [0] * len(t)¦one way to form nothing»  # dp[j]: ways to form t[:j]
          for ch in «s¦every character in order»:
              for j in range(«len(t), 0, -1¦from right to left»):
                  if «ch == t[j - 1]¦can ch be the j-th character?»:
                      dp[j] += «dp[j - 1]¦ways to form everything before it»
          return «dp[-1]¦ways for the complete t»
  """,
  idiom="""Compare with Coin Change II: there the loop goes upwards because a coin may be used again. Here each character may be used once, so it goes downwards.""",
  time="O(m · n)", space="O(n)", big="For each of the m characters of s, all n positions of t are checked.",
  wrong=[("O(2^m)", "O(m)"), ("O(m + n)", "O(1)"), ("O(m · n)", "O(1)")],
  take="Count subsequences equal to t: one row over t, updated from right to left for each character of s.",
  vis=[(["rabbbit", "rabbit"], 3, "One of the three b's is left out."), (["babgbag", "bag"], 5, "Five different selections."), (["abc", "abd"], 0, "There is no d.")],
  hid=[("equal", ["abc", "abc"]), ("t longer", ["a", "aa"]), ("one letter", ["aaa", "a"]), ("many ways", ["aaaaa", "aa"]), ("order matters", ["cab", "ab"]), ("interleaved", ["ababab", "ab"]), ("large input", ["ab" * 60, "aabb"])])

@viz(115, "Every match adds ways")
def _(v):
    s, t = "babgag", "bag"; d = [1, 0, 0, 0]
    v("dp[j] counts the ways to form the first j letters of “bag”. The empty text can be formed in one way.", arr(s, "s"), arr(["∅", *t], "t"), arr(d, "dp", on=[0]))
    for i, ch in enumerate(s):
        hit = []
        for j in range(3, 0, -1):
            if ch == t[j - 1]: d[j] += d[j - 1]; hit.append((j, d[j - 1]))
        j, k = hit[0]; v(f"{ch} is letter {j} of “bag”. All {k} way(s) for the {j - 1} letter(s) before it can be extended: dp[{j}] = {d[j]}.", arr(s, "s", on=[i], done=range(i)), arr(["∅", *t], "t", on=[j]), arr(d, "dp", on=[j], done=[j - 1]))
    v(f"There are {d[3]} ways to get “bag”.", arr(d, "dp", done=[3]), var(result=d[3]))

problem(312, mins=55, pre=["329", "1143"], badge="interval DP",
  tool="""**Interval DP** solves all short sections first, then longer ones: outer loop over the length, inner loop over the start. With `@cache` on `best(left, right)` this order comes for free.
  `[1, *nums, 1]` puts a 1 on each side.""",
  warm="""
  nums = [3, 1]
  print([1, *nums, 1])
  n = 4
  for length in range(2, n):
      print([(left, left + length) for left in range(n - length)])
  """,
  swift="`[1] + nums + [1]` works in Swift and in Python.",
  desc="""Balloons with the numbers `nums` stand in a row. If you burst balloon i, you get left · nums[i] · right coins, where left and right are the numbers of its *current* neighbours, or 1 at the edge. Afterwards the neighbours move together. Return the largest number of coins for bursting all balloons.""",
  cons=["1 ≤ len(nums) ≤ 100 here", "0 ≤ nums[i] ≤ 100"],
  quiz=["`nums = [2, 5]`. Which one should be burst first?", "The 2: 1·2·5 + 1·5·1 = 15", "The 5: 2·5·1 + 1·2·1 = 12", "It does not matter", "The large number should still be there as a neighbour when others burst."],
  hints=["If you decide which balloon bursts *first*, left and right become dependent on each other. What if you decide which bursts *last*?",
    "In the section between two borders the last balloon k has exactly these borders as neighbours. The parts left and right of k are then independent.",
    """```
    a = [1, *nums, 1]
    best(left, right) = most coins for all balloons strictly between them
        no balloon in between: 0
        otherwise the maximum over k between them:
            best(left, k) + a[left] * a[k] * a[right] + best(k, right)
    return best(0, len(a) - 1)
    ```
    Remember the results, or calculate the short sections first."""],
  brute="""
  class Solution:
      def maxCoins(self, nums: list[int]) -> int:
          if not nums:
              return 0
          best = 0
          for i, n in enumerate(nums):
              left = nums[i - 1] if i > 0 else 1
              right = nums[i + 1] if i + 1 < len(nums) else 1
              best = max(best, left * n * right + self.maxCoins(nums[:i] + nums[i + 1 :]))
          return best
  """, slow="Tries all n! orders.",
  best="""
  class Solution:
      def maxCoins(self, nums: list[int]) -> int:
          a = «[1, *nums, 1]¦a border with the value 1 on each side»
          n = len(a)
          dp = [[0] * n for _ in range(n)]  # dp[left][right]: coins for everything strictly between
          for length in range(2, n):  # distance between the borders
              for left in range(«n - length¦the right border must stay inside»):
                  right = «left + length¦the other border»
                  dp[left][right] = max(
                      «dp[left][k]¦the part left of k» + «a[left] * a[k] * a[right]¦k bursts last, next to the borders» + dp[k][right]
                      for k in range(«left + 1, right¦every balloon in between»)
                  )
          return dp[0][n - 1]
  """,
  idiom="""Thinking backwards is the key: the last balloon is chosen, not the first. The same approach solves matrix chain multiplication and optimal triangulation.""",
  time="O(n³)", space="O(n²)", big="n² sections with up to n choices for the last balloon.",
  wrong=[("O(n!)", "O(n)"), ("O(n²)", "O(n)"), ("O(2ⁿ)", "O(n²)")],
  take="Removing elements from a row: choose which one goes last in each section, short sections first.",
  vis=[([[3, 1, 5, 8]], 167, "Burst 1, 5, 3, 8: 15 + 120 + 24 + 8."), ([[1, 5]], 10, "1·1·5 + 1·5·1."), ([[7]], 7, "1·7·1.")],
  hid=[("zero", [[0]]), ("zeros in between", [[3, 0, 4]]), ("all equal", [[2, 2, 2]]), ("rising", [[1, 2, 3, 4, 5]]), ("ones", [[1, 1, 1, 1]]), ("seven", [[9, 76, 64, 21, 97, 60, 5]]), ("large input", "[[random.randint(0, 100) for _ in range(60)]]")])

@viz(312, "Which one bursts last?")
def _(v):
    a = [1, 3, 1, 5, 1]; n = 5; d = [[0] * n for _ in range(n)]; S = lambda: [[d[r][c] if c - r >= 2 else "·" for c in range(n)] for r in range(n)]
    v("Add a 1 on each side. dp[left][right] holds the most coins for the balloons strictly between the borders.", arr(a, "with borders", on=[0, 4]), grid(S(), "dp", rl=range(n), cl=range(n)))
    for L in range(2, n):
        for l in range(n - L):
            r = l + L; o = [(d[l][k] + a[l] * a[k] * a[r] + d[k][r], k) for k in range(l + 1, r)]; d[l][r], k = max(o)
            v(f"Between {l} and {r}: " + (f"only balloon {k}, so {a[l]}·{a[k]}·{a[r]} = {d[l][r]}." if L == 2 else f"best if balloon {k} (value {a[k]}) bursts last: {d[l][k]} + {a[l]}·{a[k]}·{a[r]} + {d[k][r]} = {d[l][r]}."), arr(a, "with borders", win=(l, r), on=[k], left=l, right=r), grid(S(), "dp", rl=range(n), cl=range(n), on=[(l, r)], dep=[] if L == 2 else [(l, k), (k, r)]))
    v(f"The whole row gives {d[0][4]} coins.", grid(S(), "dp", rl=range(n), cl=range(n), done=[(0, 4)]))

problem(10, mins=55, pre=["72", "139"], badge="pattern matching DP",
  tool="""In a pattern, look ahead: `j + 1 < len(p) and p[j + 1] == "*"`. The first condition protects the second from an IndexError, because `and` stops early.
  `ch in (a, ".")` tests two possibilities at once.""",
  warm="""
  p = "ab*"
  for j in range(len(p)):
      star = j + 1 < len(p) and p[j + 1] == "*"
      print(p[j], star)
  print("x" in ("a", "."))
  """,
  swift="Same logic in Swift on an Array of Characters.",
  desc="""Test whether the pattern `p` matches the *whole* string `s`. A dot `.` stands for any single character. A star `*` means that the character directly before it occurs any number of times, including zero.""",
  cons=["1 ≤ len(s), len(p) ≤ 20", "The star never comes first"],
  quiz=["Does `\"c*a*b\"` match the string \"aab\"?", "Yes, c occurs zero times", "No, there is no c", "No, the star needs at least one character", "A star may also stand for zero occurrences."],
  hints=["Without a star you compare character by character. What two possibilities does `x*` give you?",
    "Either `x*` stands for nothing: skip both pattern characters. Or it uses one matching character of s and stays available. Remember results for each pair (i, j).",
    """```
    @cache
    match(i, j):                                  # s[i:] against p[j:]
        if j is at the end of p: return i is at the end of s
        first = i is inside and p[j] is s[i] or "."
        if a star follows p[j]:
            return match(i, j + 2) or (first and match(i + 1, j))
        return first and match(i + 1, j + 1)
    ```"""],
  brute="""
  class Solution:
      def isMatch(self, s: str, p: str) -> bool:
          if not p:
              return not s
          first = bool(s) and p[0] in (s[0], ".")
          if p[1:2] == "*":
              return self.isMatch(s, p[2:]) or (first and self.isMatch(s[1:], p))
          return first and self.isMatch(s[1:], p[1:])
  """, slow="The same logic with slices and without a memory. Several stars in a row make it exponential.",
  best="""
  from functools import cache


  class Solution:
      def isMatch(self, s: str, p: str) -> bool:
          @cache
          def match(i, j):  # does p[j:] match all of s[i:]?
              if j == len(p):
                  return «i == len(s)¦is the string used up as well?»
              first = i < len(s) and «p[j] in (s[i], ".")¦same character, or a dot»
              if «j + 1 < len(p) and p[j + 1] == "*"¦does a star follow?»:
                  skip = «match(i, j + 2)¦the star stands for nothing»
                  return skip or (first and «match(i + 1, j)¦use one character and keep the star»)
              return first and «match(i + 1, j + 1)¦both move on by one»

          return match(0, 0)
  """,
  idiom="""Indices instead of slices make the arguments small and suitable for `@cache`. In real programs `re.fullmatch(p, s)` does this job.""",
  time="O(m · n)", space="O(m · n)", big="There are (m + 1) · (n + 1) pairs of positions, each calculated once in O(1).",
  wrong=[("O(2^(m+n))", "O(1)"), ("O(m + n)", "O(1)"), ("O(m · n²)", "O(n)")],
  take="Pattern with a star: skip it, or use one character and stay; remember results per pair of positions.",
  vis=[(["aa", "a"], False, "The whole string must match."), (["aa", "a*"], True, "Two a's."), (["ab", ".*"], True, "Any characters, any number.")],
  hid=[("star as zero", ["aab", "c*a*b"]), ("almost", ["mississippi", "mis*is*p*."]), ("matches", ["mississippi", "mis*is*ip*."]), ("dot needs a character", ["a", "ab*."]), ("star in the middle", ["aaa", "a*a"]), ("rest of the pattern", ["a", "ab*c*"]), ("dot star then letter", ["abcd", ".*c"]), ("many stars", ["aaaaaaaaaaaaaaaaaaab", "a*a*a*a*a*a*a*a*a*c"])])

@viz(10, "Skip the star or use it")
def _(v):
    s, p = "aab", "c*a*b"
    def show(m, i, j, k): v(m, arr(s, "s", i=i, done=range(i), on=[i] if i < 3 else None), arr(p, "p", j=j, done=range(j), on=[x for x in (j, j + 1) if x < 5 and (x == j or p[x] == "*")]), calls(k))
    k = ["match(0, 0)"]; show("c* follows. c is not a, so the only possibility is that c* stands for nothing.", 0, 0, k)
    k.append("match(0, 2)"); show("a* and the letter a fit. First try to skip a*.", 0, 2, k)
    show("Skipped: now b would have to match a. This does not work, so go back.", 0, 4, k + ["match(0, 4)"])
    k.append("match(1, 2)"); show("Use one a and keep a*. The next letter is a again.", 1, 2, k)
    show("Skipping here fails again, because b does not match a.", 1, 4, k + ["match(1, 4)"])
    k.append("match(2, 2)"); show("Use the second a. Now b is next, which a* cannot use, so a* must be skipped.", 2, 2, k)
    k.append("match(2, 4)"); show("b matches b, and no star follows. Both move on.", 2, 4, k)
    k.append("match(3, 5)"); show("String and pattern are both used up: True. Every call passes it back.", 3, 5, k)
