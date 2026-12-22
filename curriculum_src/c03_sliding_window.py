from dsl import *

problem(121, mins=20, pre=["11"], badge="float('inf')",
  tool="""`float("inf")` is larger than every number, so it is the usual starting value when searching for a minimum. Negative infinity is `float("-inf")`.
  A `for` loop can go straight over the values when the index is not needed.""",
  warm="""
  low = float("inf")
  for p in [6, 2, 9]:
      low = min(low, p)
  print(low, low < float("inf"))
  """,
  swift="Like starting from `Int.max`, except that infinity never overflows.",
  desc="""`prices[i]` is the price of a stock on day i. You may buy once and sell once on a *later* day. Return the largest profit you can make, or 0 if no trade would make money.""",
  cons=["1 ≤ len(prices) ≤ 100,000", "0 ≤ prices[i] ≤ 10,000"],
  quiz=["Prices fall every day: `[9, 6, 2]`. What is the answer?", "0, because you may choose not to trade", "-3, the smallest loss", "7, from 9 and 2", "You cannot sell before you buy, and you are never forced to trade."],
  hints=["If you sell today, the best day to have bought is the cheapest day so far. You do not need to know the future.",
    "Read the prices once, remembering the lowest price seen. On each day compare today's price minus that low with the best profit so far.",
    """```
    lowest = infinity, best = 0
    for price in prices:
        lowest = min(lowest, price)
        best = max(best, price - lowest)
    return best
    ```
    Starting `best` at 0 covers the no-trade case."""],
  brute="""
  class Solution:
      def maxProfit(self, prices: list[int]) -> int:
          best = 0
          for buy in range(len(prices)):
              for sell in range(buy + 1, len(prices)):
                  best = max(best, prices[sell] - prices[buy])
          return best
  """, slow="Tries every buy and sell pair.",
  best="""
  class Solution:
      def maxProfit(self, prices: list[int]) -> int:
          lowest = «float("inf")¦a start value larger than any price»
          best = 0  # doing nothing earns 0
          for price in prices:
              lowest = «min(lowest, price)¦cheapest day so far»
              best = «max(best, price - lowest)¦profit if we sell today»
          return best
  """,
  idiom="""`min` and `max` as running updates replace two `if` statements. Think of it as a window whose left edge jumps to each new low.""",
  time="O(n)", space="O(1)", big="One pass that remembers two numbers.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Best “later minus earlier”: carry the smallest value so far and test each new value against it.",
  vis=[([[8, 3, 5, 1, 6]], 5, "Buy at 1 and sell at 6."), ([[9, 6, 2]], 0, "Prices only fall."), ([[2, 9, 1, 4]], 7, "Buy at 2, sell at 9. The later low of 1 does not help.")],
  hid=[("one day", [[5]]), ("two days up", [[1, 2]]), ("two days down", [[2, 1]]), ("flat", [[4, 4, 4]]), ("best before the lowest", [[3, 10, 1, 2]]), ("low on the last day", [[5, 6, 0]]), ("large input", "[[random.randint(0, 10000) for _ in range(20000)]]")])

@viz(121, "Lowest price so far")
def _(v):
    p = [8, 3, 5, 1, 6]; low, best = float("inf"), 0; at = None
    v("Read each day once. Remember the lowest price so far and the best profit.", arr(p, "prices"), var(lowest=low, best=best))
    for i, x in enumerate(p):
        if x < low:
            low, at = x, i
            v(f"{x} is a new low. Any later sale should use this day as the buy day.", arr(p, "prices", on=[i], buy=at, i=i), var(lowest=low, best=best))
        else:
            old = best; best = max(best, x - low)
            v(f"Selling today earns {x} - {low} = {x - low}. " + ("That is a new best." if best > old else "The best stays the same."), arr(p, "prices", win=(at, i), on=[i], buy=at, sell=i), var(lowest=low, best=best))

problem(3, mins=30, pre=["121", "217"], badge="set.remove()",
  tool="""A set can shrink as well as grow: `.remove(x)` deletes x and raises KeyError if it is missing, while `.discard(x)` stays silent.
  `right - left + 1` is the size of a window that includes both ends.""",
  warm="""
  window = set("abc")
  window.remove("a")
  window.discard("z")
  print(sorted(window))
  print(5 - 2 + 1)
  """,
  swift="Swift's `remove` returns an optional and never fails, so it behaves like Python's `discard`.",
  desc="""Return the length of the longest stretch of neighbouring characters in `s` that contains no character twice.""",
  cons=["0 ≤ len(s) ≤ 50,000", "Letters, digits, symbols and spaces"],
  quiz=["For `\"pwwkew\"`, why is `\"pwke\"` not an answer?", "Its letters are not next to each other in the string", "It contains a repeat", "It is too short", "The stretch must be contiguous. The best is 3, for example \"wke\"."],
  hints=["When a character repeats, you do not need to start over. Only the part up to the earlier copy has to go.",
    "Keep a window with no repeats, and a set of the characters inside it. Extend it on the right. While the new character is already inside, drop characters from the left.",
    """```
    window = empty set, left = 0, best = 0
    for right, ch in enumerate(s):
        while ch is in window:
            remove s[left]; left += 1
        add ch
        best = max(best, right - left + 1)
    ```"""],
  brute="""
  class Solution:
      def lengthOfLongestSubstring(self, s: str) -> int:
          best = 0
          for i in range(len(s)):
              for j in range(i + 1, len(s) + 1):
                  if len(set(s[i:j])) == j - i:
                      best = max(best, j - i)
          return best
  """, slow="Builds a set for every possible substring: O(n³).",
  best="""
  class Solution:
      def lengthOfLongestSubstring(self, s: str) -> int:
          window = set()  # characters between left and right
          left = best = 0
          for right, ch in enumerate(s):
              while «ch in window¦would ch be a repeat?»:
                  window.remove(«s[left]¦the character leaving on the left»)
                  left += 1
              «window.add(ch)¦now it is safe to include ch»
              best = max(best, «right - left + 1¦size of the window»)
          return best
  """,
  idiom="""`enumerate` moves the right edge and the `while` moves the left edge. This shape (grow, shrink while invalid, measure) fits most window problems.""",
  time="O(n)", space="O(min(n, k))", big="Each character enters the window once and leaves at most once. The set holds at most k characters, where k is the size of the alphabet.",
  wrong=[("O(n²)", "O(1)"), ("O(n³)", "O(n)"), ("O(n log n)", "O(n)")],
  take="Longest stretch without repeats: grow right, and while the new item is a duplicate, shrink from the left.",
  vis=[(["abcab"], 3, "abc, bca and cab all have length 3."), (["zzz"], 1, "Only one z fits."), (["pwwkew"], 3, "wke, for example.")],
  hid=[("empty", [""]), ("one space", [" "]), ("all different", ["abcdef"]), ("left must not move back", ["abba"]), ("best at the end", ["aabcde"]), ("symbols", ["a!b!c?"]), ("large input", "[''.join(random.choice(string.ascii_letters) for _ in range(30000))]")])

@viz(3, "Grow right, shrink left")
def _(v):
    s = "abcbd"; w, l, best = [], 0, 0
    v("The shaded window never contains a repeat. The set mirrors its contents.", arr(s, "s"), st("window", w), var(best=best))
    for r, ch in enumerate(s):
        while ch in w:
            v(f"'{ch}' is already inside. Remove '{s[l]}' from the left and check again.", arr(s, "s", win=(l, r - 1), on=[l, r], left=l, right=r), st("window", w, ch), var(best=best))
            w.remove(s[l]); l += 1
        w.append(ch); best = max(best, r - l + 1)
        v(f"'{ch}' fits. The window now has {r - l + 1} different characters.", arr(s, "s", win=(l, r), on=[r], left=l, right=r), st("window", w, ch), var(best=best))

problem(424, mins=35, pre=["3", "242"], badge="d.get(key, 0)",
  tool="""`counts.get(key, default)` reads a dict without failing on a missing key. The counting idiom is `counts[ch] = counts.get(ch, 0) + 1`.
  `max(counts.values())` finds the largest count.""",
  warm="""
  counts = {}
  for ch in "ABA":
      counts[ch] = counts.get(ch, 0) + 1
  print(counts, max(counts.values()))
  print(counts.get("Z", 0))
  """,
  swift="`counts.get(ch, 0)` is `counts[ch, default: 0]`.",
  desc="""`s` contains uppercase letters. You may change at most `k` of its characters to any other letter. Return the length of the longest stretch of one repeated letter you can create.""",
  cons=["1 ≤ len(s) ≤ 100,000", "0 ≤ k ≤ len(s)"],
  quiz=["A window holds `AABA` and k = 1. Can it become a single letter?", "Yes, by changing the B", "No, two letters are different", "Only if k = 3", "The cheapest plan keeps the most common letter and changes the rest: 4 - 3 = 1 change."],
  hints=["Inside any window, which letter would you keep? The number of changes is everything else.",
    "Slide a window and count its letters. It is valid while (window size - highest count) ≤ k. If it becomes invalid, move the left edge by one.",
    """```
    for right, ch in enumerate(s):
        count ch; most = max(most, its count)
        if window size - most > k:
            uncount s[left]; left += 1
        best = max(best, window size)
    ```
    `most` may be left out of date when shrinking. Only a higher value can produce a longer answer."""],
  brute="""
  class Solution:
      def characterReplacement(self, s: str, k: int) -> int:
          best = 0
          for i in range(len(s)):
              counts = {}
              for j in range(i, len(s)):
                  counts[s[j]] = counts.get(s[j], 0) + 1
                  size = j - i + 1
                  if size - max(counts.values()) <= k:
                      best = max(best, size)
          return best
  """, slow="Starts a new count from every position.",
  best="""
  class Solution:
      def characterReplacement(self, s: str, k: int) -> int:
          counts = {}
          left = most = best = 0  # most = highest count of one letter in any window so far
          for right, ch in enumerate(s):
              counts[ch] = «counts.get(ch, 0) + 1¦add one, starting from 0»
              most = max(most, «counts[ch]¦only this count grew»)
              if «right - left + 1 - most > k¦too many letters to change?»:
                  counts[s[left]] -= 1
                  «left += 1¦slide the window by one»
              best = max(best, right - left + 1)
          return best
  """,
  idiom="""An `if` is enough where Problem 3 needed a `while`: the window never has to get smaller than the best one found, so it slides instead of shrinking.""",
  time="O(n)", space="O(1)", big="One pass with constant work per letter. The dict has at most 26 keys.",
  wrong=[("O(n²)", "O(1)"), ("O(n · k)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Longest window with at most k changes: valid while size - highest count ≤ k.",
  vis=[(["ABAB", 2], 4, "Change both B's or both A's."), (["AABABBA", 1], 4, "Change the middle A or B to get four in a row."), (["ABCDE", 1], 2, "One change makes a pair.")],
  hid=[("single letter", ["A", 0]), ("k = 0", ["AAABBC", 0]), ("k covers everything", ["ABCD", 4]), ("all the same", ["BBBB", 2]), ("best at the end", ["ABCCCCD", 1]), ("alternating", ["ABABABAB", 3]), ("large input", "[''.join(random.choice('ABC') for _ in range(20000)), 50]")])

@viz(424, "Window size minus the most common letter")
def _(v):
    s, k = "AABCB", 1; c, l, most, best = {}, 0, 0, 0
    v(f"A window works if everything except its most common letter can be changed with k = {k}.", arr(s, "s"), mp("counts", c), var(k=k, best=best))
    for r, ch in enumerate(s):
        c[ch] = c.get(ch, 0) + 1; most = max(most, c[ch]); size = r - l + 1
        if size - most > k:
            v(f"Size {size} - most {most} = {size - most} changes, but only {k} is allowed.", arr(s, "s", win=(l, r), on=[r], left=l, right=r), mp("counts", c, ch), var(most=most, best=best))
            c[s[l]] -= 1; l += 1
            v("Slide the left edge by one. The window keeps its size, because a smaller one could not beat the best.", arr(s, "s", win=(l, r), left=l, right=r), mp("counts", c), var(most=most, best=best))
        else:
            best = max(best, size)
            v(f"Size {size} - most {most} = {size - most} change(s), which is allowed. Best is {best}.", arr(s, "s", win=(l, r), on=[r], left=l, right=r), mp("counts", c, ch), var(most=most, best=best))

problem(567, mins=30, pre=["242", "3"], badge="Counter arithmetic",
  tool="""A Counter can be updated one key at a time: `c[x] += 1` works even for a new key. In Python 3.10+ two Counters are equal even if one stores zeros.
  Slicing past the end is safe: `"abc"[:9]` is just `"abc"`.""",
  warm="""
  from collections import Counter
  c = Counter("ab")
  c["a"] -= 1
  print(c == Counter("b"))
  print("abc"[:9])
  """,
  swift="Slicing past the end crashes in Swift. In Python slices are clipped, but a single index past the end still raises IndexError.",
  desc="""Return `True` if `s2` contains a contiguous stretch that is a rearrangement of `s1`.""",
  cons=["1 ≤ len(s1), len(s2) ≤ 10,000", "Lowercase letters"],
  quiz=["`s1 = \"abc\"`, `s2 = \"ab\"`. What is the answer?", "False, because s2 is too short", "True, because a and b both match", "True, because letters may be missing", "A rearrangement has exactly the same length, so a shorter s2 can never contain it."],
  hints=["A rearrangement has the same letter counts and the same length. So you know the exact size of the window.",
    "Slide a window of length len(s1) over s2. Add the letter that enters, subtract the letter that leaves, and compare the counts.",
    """```
    need = counts of s1
    window = counts of the first len(s1) letters of s2
    if equal: True
    for each following position:
        add the new letter, subtract the one that left
        if equal: True
    return False
    ```
    With n = len(s1), the letter leaving at step i is `s2[i - n]`."""],
  brute="""
  class Solution:
      def checkInclusion(self, s1: str, s2: str) -> bool:
          target = sorted(s1)
          n = len(s1)
          for i in range(len(s2) - n + 1):
              if sorted(s2[i : i + n]) == target:
                  return True
          return False
  """, slow="Sorts every window from scratch.",
  best="""
  from collections import Counter


  class Solution:
      def checkInclusion(self, s1: str, s2: str) -> bool:
          n = len(s1)
          need = Counter(s1)
          window = Counter(«s2[:n]¦the first n letters of s2»)  # safe even if s2 is shorter
          if window == need:
              return True
          for i in «range(n, len(s2))¦each index that enters the window»:
              window[«s2[i]¦the letter entering»] += 1
              window[«s2[i - n]¦the letter leaving»] -= 1  # may leave a 0, which == ignores
              if window == need:
                  return True
          return False
  """,
  idiom="""Comparing two Counters costs at most 26 steps. Because the window has a fixed size, there is no inner `while`: one letter in, one letter out.""",
  time="O(n)", space="O(1)", big="Each position does two updates and one comparison of at most 26 letters.",
  wrong=[("O(n · m log m)", "O(m)"), ("O(n²)", "O(1)"), ("O(n!)", "O(n)")],
  take="Looking for a rearrangement inside a string: fixed-size window plus letter counts.",
  vis=[(["ab", "xbay"], True, "“ba” is a rearrangement of ab."), (["abc", "ab"], False, "s2 is shorter than s1."), (["aab", "abba"], False, "Windows “abb” and “bba” each have only one a.")],
  hid=[("one letter found", ["a", "cba"]), ("one letter missing", ["z", "abc"]), ("equal strings", ["hello", "hello"]), ("match at the end", ["adc", "xxxdca"]), ("letters present, not together", ["ab", "acb"]), ("repeat counts matter", ["aab", "abcabc"]), ("large, no match", "['ab' * 1000 + 'c', 'ab' * 5000]")])

@viz(567, "A window of fixed size")
def _(v):
    from collections import Counter
    s1, s2 = "ab", "xbcba"; n = 2; need = Counter(s1); w = Counter(s2[:n])
    v(f"The window always has {n} letters, the length of s1. Compare its counts with what is needed.", arr(s2, "s2", win=(0, n - 1)), mp("need", need), mp("window", w))
    for i in range(n, len(s2)):
        w[s2[i]] += 1; w[s2[i - n]] -= 1
        same = w == need
        v(f"'{s2[i]}' enters and '{s2[i - n]}' leaves. " + ("The counts match, so return True." if same else "The counts still differ."), arr(s2, "s2", win=(i - n + 1, i), on=[i], in_=i, out=i - n), mp("need", need), mp("window", {k: x for k, x in w.items() if x}, s2[i]))
        if same: return

problem(76, mins=45, pre=["3", "567"], badge="Counter as a debt list",
  tool="""A Counter can go below zero. If it starts with what you *need*, `need[ch] -= 1` pays off one letter: positive means still missing, zero or negative means enough.
  A number is truthy unless it is 0, so `if not missing:` reads as "nothing is missing".""",
  warm="""
  from collections import Counter
  need = Counter("aab")
  for ch in "abbb":
      need[ch] -= 1
  print(need["a"], need["b"])
  print(not 0, not 2)
  """,
  swift="Swift does not treat numbers as booleans. You would write `missing == 0`.",
  desc="""Return the shortest contiguous piece of `s` that contains every character of `t`, including repeats. If there is none, return the empty string. The shortest piece is guaranteed to be unique.""",
  cons=["1 ≤ len(s), len(t) ≤ 100,000", "Uppercase and lowercase letters are different"],
  quiz=["`s = \"a\"`, `t = \"aa\"`. What do you return?", "\"\", because one a is not enough", "\"a\"", "\"aa\"", "Repeats in t count. The window has to contain two a's."],
  hints=["Expand until the window has everything, then tighten it from the left as far as possible. Repeat.",
    "Keep a Counter of what is still needed and one number `missing` for how many characters are outstanding. When missing is 0 the window is valid: record it and shrink from the left until it breaks.",
    """```
    need = counts of t; missing = len(t)
    for right, ch in enumerate(s):
        if need[ch] > 0: missing -= 1
        need[ch] -= 1
        while missing == 0:
            record the window if it is shorter
            need[s[left]] += 1
            if need[s[left]] > 0: missing += 1
            left += 1
    ```
    Store only the start and length of the best window. Slice once at the end."""],
  brute="""
  from collections import Counter


  class Solution:
      def minWindow(self, s: str, t: str) -> str:
          need = Counter(t)
          for size in range(len(t), len(s) + 1):
              for i in range(len(s) - size + 1):
                  have = Counter(s[i : i + size])
                  if all(have[ch] >= amount for ch, amount in need.items()):
                      return s[i : i + size]
          return ""
  """, slow="Counts every substring separately, shortest first.",
  best="""
  from collections import Counter


  class Solution:
      def minWindow(self, s: str, t: str) -> str:
          need = Counter(t)  # > 0: still missing, <= 0: enough or spare
          missing = «len(t)¦how many characters are outstanding»
          left, start, size = 0, 0, float("inf")
          for right, ch in enumerate(s):
              if «need[ch] > 0¦is ch one we still need?»:
                  missing -= 1
              need[ch] -= 1
              while «missing == 0¦is the window complete?»:
                  if right - left + 1 < size:
                      start, size = left, right - left + 1
                  need[s[left]] += 1  # give back the leftmost character
                  if «need[s[left]] > 0¦did we just lose a needed one?»:
                      missing += 1
                  left += 1
          return «"" if size == float("inf") else s[start:start + size]¦empty, or one slice»
  """,
  idiom="""One integer, `missing`, replaces comparing two Counters at each step. `A if condition else B` is Python's version of `condition ? A : B`.""",
  time="O(n + m)", space="O(k)", big="Each character of s enters once and leaves at most once. The Counter holds one entry per different character (k).",
  wrong=[("O(n²)", "O(k)"), ("O(n · m)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Shortest window that contains everything: expand until complete, then shrink while it stays complete.",
  vis=[(["xaybzab", "ab"], "ab", "“ayb” works too, but the last two characters are shorter."), (["a", "aa"], "", "Only one a is available."), (["cabwefgewcwaefgcf", "cae"], "cwae", "The four characters c, w, a, e.")],
  hid=[("exact match", ["abc", "cba"]), ("one letter", ["b", "b"]), ("repeats needed", ["aabbaa", "aaa"]), ("case matters", ["aA", "AA"]), ("answer at the start", ["abxxxxab_", "ab_"]), ("letter not present", ["hello", "z"]), ("large input", "['a' * 50000 + 'b' + 'a' * 50000, 'ab']")])

@viz(76, "Expand, then tighten")
def _(v):
    from collections import Counter
    s, t = "xaybab", "ab"; need = Counter(t); missing, l, best = 2, 0, None
    v("need shows how many of each letter are still outstanding.", arr(s, "s"), mp("need", need), var(missing=missing, best="none"))
    for r, ch in enumerate(s):
        useful = need[ch] > 0
        missing -= useful; need[ch] -= 1
        v(f"Take in '{ch}'. " + ("It was needed, so one fewer is missing." if useful else "It was not needed, so its count drops below what is required."), arr(s, "s", win=(l, r), on=[r], left=l, right=r), mp("need", {k: need[k] for k in "ab"}, ch), var(missing=missing, best=best or "none"))
        while missing == 0:
            w = s[l:r + 1]
            if best is None or len(w) < len(best): best = w
            out = s[l]; need[out] += 1; lost = need[out] > 0; missing += lost
            v(f"“{w}” has everything (best: “{best}”). Drop '{out}' on the left: " + ("it was needed, so expand again." if lost else "still complete, so keep shrinking."), arr(s, "s", win=(l, r), on=[l], left=l, right=r), mp("need", {k: need[k] for k in "ab"}, out), var(missing=missing, best=best))
            l += 1

problem(239, mins=45, pre=["3", "121"], badge="collections.deque",
  tool="""A `deque` (say "deck") adds and removes at *both* ends in O(1): `append`, `appendleft`, `pop`, `popleft`.
  A list is only fast at the right end, because `list.pop(0)` shifts every other item. `d[0]` and `d[-1]` peek at the ends.""",
  warm="""
  from collections import deque
  d = deque([1, 2, 3])
  d.popleft()
  d.append(9)
  print(d[0], d[-1], len(d))
  """,
  swift="Swift's standard library has no deque; `Deque` is in the swift-collections package.",
  desc="""A window of `k` numbers slides over `nums` one step at a time from left to right. Return a list with the largest number in each window position.""",
  cons=["1 ≤ k ≤ len(nums) ≤ 100,000", "Aim for O(n)"],
  quiz=["`nums` has 8 numbers and k = 3. How many values are in the answer?", "6", "8", "3", "The window fits at len(nums) - k + 1 positions: 8 - 3 + 1 = 6."],
  hints=["If a newer number is larger than an older one, the older one can never be a maximum again. It will leave the window first.",
    "Keep a deque of indexes whose values are decreasing. The front is always the maximum. Remove smaller values from the back before adding, and remove the front when it slides out.",
    """```
    window = deque of indexes
    for i, n in enumerate(nums):
        while the back value is smaller than n: pop the back
        append i
        if the front index is i - k: pop the front
        if i >= k - 1: record nums[front]
    ```
    Store indexes, not values, so you can tell when one expires."""],
  brute="""
  class Solution:
      def maxSlidingWindow(self, nums: list[int], k: int) -> list[int]:
          return [max(nums[i : i + k]) for i in range(len(nums) - k + 1)]
  """, slow="One line, but it rescans k numbers per window: O(n · k).",
  best="""
  from collections import deque


  class Solution:
      def maxSlidingWindow(self, nums: list[int], k: int) -> list[int]:
          window = deque()  # indexes; their values decrease from front to back
          result = []
          for i, n in enumerate(nums):
              while window and «nums[window[-1]] < n¦is the newest candidate smaller than n?»:
                  «window.pop()¦it can never be the maximum again»
              window.append(i)
              if window[0] == «i - k¦the index that just left the window»:
                  window.popleft()
              if «i >= k - 1¦is the first full window reached?»:
                  result.append(«nums[window[0]]¦the largest value is at the front»)
          return result
  """,
  idiom="""`while window and …` relies on two Python habits: an empty container is falsy, and `and` stops early, so `window[-1]` is never read when the deque is empty.""",
  time="O(n)", space="O(k)", big="Every index is added once and removed at most once. The deque never holds more than k indexes.",
  wrong=[("O(n · k)", "O(1)"), ("O(n log k)", "O(1)"), ("O(n)", "O(1)")],
  take="Maximum of every window: a deque of indexes with decreasing values; the front is the answer.",
  vis=[([[4, 2, 7, 1, 3, 5], 3], [7, 7, 7, 5], "Windows [4,2,7], [2,7,1], [7,1,3] and [1,3,5]."), ([[9], 1], [9], "One window with one number."), ([[1, -1], 1], [1, -1], "With k = 1 every number is its own maximum.")],
  hid=[("k is the whole list", [[3, 8, 5], 3]), ("decreasing", [[9, 7, 5, 3], 2]), ("increasing", [[1, 2, 3, 4], 2]), ("equal values", [[4, 4, 4, 4], 2]), ("negatives", [[-7, -8, -3, -9, -1], 3]), ("maximum expires", [[9, 1, 2, 3, 1], 3]), ("large, decreasing", "[list(range(100000, 0, -1)), 40000]")])

@viz(239, "Only promising candidates stay")
def _(v):
    a, k = [4, 2, 7, 1, 3], 3; d, res = [], []
    for i, n in enumerate(a):
        while d and a[d[-1]] < n:
            v(f"{n} is newer and larger than {a[d[-1]]}, so {a[d[-1]]} can never be a maximum again. Remove it from the back.", arr(a, win=(max(0, i - k + 1), i), on=[i, d[-1]], i=i), queue("deque (value@index)", [f"{a[j]}@{j}" for j in d], on=[len(d) - 1]), arr(res, "result")); d.pop()
        d.append(i)
        expired = d[0] == i - k
        if expired: d.pop(0)
        if i >= k - 1: res.append(a[d[0]])
        v(f"Add {n} at the back. " + ("The front index slid out of the window. " if expired else "") + (f"The front holds the maximum: {a[d[0]]}." if i >= k - 1 else "The first window is not full yet."), arr(a, win=(max(0, i - k + 1), i), on=[i], i=i), queue("deque (value@index)", [f"{a[j]}@{j}" for j in d], on=[0] if i >= k - 1 else None), arr(res, "result", on=[len(res) - 1] if i >= k - 1 else None))
