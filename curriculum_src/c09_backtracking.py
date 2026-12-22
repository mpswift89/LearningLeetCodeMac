from dsl import *


class Rec:
    """Grows a recursion tree while a visual runs."""

    def __init__(self, root="[]"):
        self.labels, self.edges, self.path = [root], [], [0]

    def down(self, label):
        self.labels.append(text(label)); self.edges.append((self.path[-1], len(self.labels) - 1)); self.path.append(len(self.labels) - 1)

    def up(self):
        self.path.pop()

    def show(self, title="choices"):
        return ntree(list(self.labels), list(self.edges), title, on=[self.path[-1]], done=self.path[:-1])


problem(78, mins=30, pre=["22", "104"], badge="list copy path[:]",
  tool="""A list is passed as a reference. If you save `path` in a result and change it later, the saved entry changes too. Save a *copy*: `path[:]`, `path.copy()` or `list(path)`.""",
  warm="""
  path, saved = [1], []
  saved.append(path)
  saved.append(path[:])
  path.append(2)
  print(saved)
  """,
  swift="Swift arrays are values and are copied automatically. In Python forgetting the copy is the most common backtracking bug.",
  desc="""`nums` contains different numbers. Return every possible selection of them, from the empty one to the complete one. The order of the selections and within them does not matter.""",
  cons=["1 ≤ len(nums) ≤ 10", "All numbers are different"],
  quiz=["How many subsets do 4 different numbers have?", "16", "8", "24", "Each number is either in or out: 2 × 2 × 2 × 2."],
  compare="unorderedDeep",
  hints=["Go through the numbers one at a time. For each there is a simple question with two answers.",
    "At position i: first take nums[i] and explore everything after it, then remove it and explore again without it. At the end of the list, save the current selection.",
    """```
    path = []
    explore(i):
        if i is past the end: save a copy of path, return
        path.append(nums[i]);  explore(i + 1)     # with
        path.pop();            explore(i + 1)     # without
    ```
    Choose, explore, undo: this is the frame for the whole chapter."""],
  brute="""
  class Solution:
      def subsets(self, nums: list[int]) -> list[list[int]]:
          result = [[]]
          for n in nums:
              result += [subset + [n] for subset in result]
          return result
  """, slow="Not slower: each number doubles the list of subsets. Short and iterative, but it does not carry over to the harder problems of this chapter.",
  best="""
  class Solution:
      def subsets(self, nums: list[int]) -> list[list[int]]:
          result, path = [], []

          def explore(i):
              if i == len(nums):
                  result.append(«path[:]¦a copy, because path keeps changing»)
                  return
              path.append(nums[i])  # choose
              «explore(i + 1)¦everything that contains nums[i]»
              «path.pop()¦undo the choice»
              explore(i + 1)  # everything without nums[i]

          explore(0)
          return result
  """,
  idiom="""One shared `path` with append and pop avoids creating a new list per call. Only complete selections are copied.""",
  time="O(n · 2ⁿ)", space="O(n)", big="There are 2ⁿ subsets and copying one costs up to n. Apart from the output, path and call stack need O(n).",
  wrong=[("O(n²)", "O(n)"), ("O(n!)", "O(n)"), ("O(2ⁿ)", "O(1)")],
  take="All selections: for each item explore with it, undo, then explore without it.",
  vis=[([[1, 2]], [[], [1], [2], [1, 2]], "Four selections."), ([[7]], [[], [7]], "Take it or leave it.")],
  hid=[("three numbers", [[1, 2, 3]]), ("negatives", [[-1, 0, 1]]), ("unsorted", [[5, 2, 9]]), ("four numbers", [[1, 2, 3, 4]]), ("ten numbers", [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])])

@viz(78, "With it, then without it")
def _(v):
    a = [1, 2]; r, p, res = Rec(), [], []
    v("At each number there are two branches: take it (left) or skip it (right).", r.show(), arr(a), stack("path", p))
    def go(i):
        if i == 2: res.append(p[:]); v(f"No numbers are left. Save a copy of path: {p}.", r.show(), stack("path", p), arr(res, "result", on=[len(res) - 1])); return
        p.append(a[i]); r.down(p); v(f"Take {a[i]} and explore every selection that contains it.", r.show(), stack("path", p, on=[len(p) - 1]), arr(res, "result")); go(i + 1); r.up()
        p.pop(); r.down(p); v(f"Undo: remove {a[i]} and explore the selections without it.", r.show(), stack("path", p), arr(res, "result")); go(i + 1); r.up()
    go(0)

problem(90, mins=30, pre=["78", "15"], badge="skip duplicates",
  tool="""After sorting, equal values are neighbours. `if i > start and nums[i] == nums[i - 1]: continue` skips a value that was already tried *at the same level* of the recursion.""",
  warm="""
  nums = sorted([2, 1, 2])
  start = 0
  for i in range(start, len(nums)):
      if i > start and nums[i] == nums[i - 1]:
          continue
      print(nums[i])
  """,
  swift="Same logic in Swift.",
  desc="""`nums` may contain equal numbers. Return every different selection exactly once. `[1, 2]` and `[2, 1]` count as the same selection.""",
  cons=["1 ≤ len(nums) ≤ 10", "Repeats are possible"],
  quiz=["How many different subsets does `[2, 2]` have?", "3", "4", "2", "[], [2] and [2, 2]. Taking the first or the second 2 gives the same selection."],
  compare="unorderedDeep",
  hints=["Repeated results come from starting the same way twice. When does that happen if equal numbers stand next to each other?",
    "Sort. At each level choose the next number from the remaining ones, but skip a number that equals the one just tried at this level.",
    """```
    sort nums
    explore(start):
        save a copy of path                      # every path is a subset
        for i from start to the end:
            if i > start and nums[i] equals the previous: continue
            append nums[i]; explore(i + 1); pop
    ```"""],
  brute="""
  class Solution:
      def subsetsWithDup(self, nums: list[int]) -> list[list[int]]:
          found = {()}
          for n in sorted(nums):
              found |= {subset + (n,) for subset in found}
          return [list(subset) for subset in found]
  """, slow="Creates all subsets, including the repeated ones, and lets a set of tuples remove them.",
  best="""
  class Solution:
      def subsetsWithDup(self, nums: list[int]) -> list[list[int]]:
          «nums.sort()¦put equal numbers next to each other»
          result, path = [], []

          def explore(start):
              result.append(path[:])  # every path is a valid selection
              for i in range(start, len(nums)):
                  if «i > start and nums[i] == nums[i - 1]¦same value already tried at this level?»:
                      continue
                  path.append(nums[i])
                  explore(«i + 1¦only numbers after this one»)
                  «path.pop()¦undo the choice»

          explore(0)
          return result
  """,
  idiom="""This second frame, a loop over the next choice, is the one you will use most. `i > start` (not `i > 0`) still allows [2, 2]: the second 2 is chosen one level deeper.""",
  time="O(n · 2ⁿ)", space="O(n)", big="If all numbers differ there are 2ⁿ subsets. Sorting is negligible in comparison.",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n · n!)", "O(n)")],
  take="Selections from data with repeats: sort, and skip a value equal to the one just tried at the same level.",
  vis=[([[1, 2, 2]], [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]], "Six different selections instead of eight."), ([[0]], [[], [0]], "No repeats here.")],
  hid=[("two equal", [[2, 2]]), ("all equal", [[4, 4, 4, 4]]), ("unsorted", [[4, 1, 4]]), ("two pairs", [[1, 1, 2, 2]]), ("negatives", [[-1, -1, 0]]), ("ten numbers", [[1, 1, 2, 2, 3, 3, 4, 4, 5, 5]])])

@viz(90, "Skipping a twin at the same level")
def _(v):
    a = [1, 2, 2]; r, p, res = Rec(), [], []
    def go(s):
        res.append(p[:]); v(f"Every path is a selection, so save {p}.", arr(a, win=(s, 2)), r.show(), arr(res, "result", on=[len(res) - 1]))
        for i in range(s, 3):
            if i > s and a[i] == a[i - 1]: v(f"At this level a {a[i]} was already tried. Starting with the other {a[i]} would repeat everything, so skip it.", arr(a, on=[i], i=i), r.show(), arr(res, "result")); continue
            p.append(a[i]); r.down(p); go(i + 1); p.pop(); r.up()
    go(0)

problem(39, mins=35, pre=["90"], badge="passing remain",
  tool="""Instead of computing `sum(path)` again and again, pass on what is still missing: `explore(i, remain - c)`. Numbers are passed by value, so nothing needs to be undone.""",
  warm="""
  def countdown(remain):
      if remain <= 0:
          return [remain]
      return [remain] + countdown(remain - 3)
  print(countdown(7))
  """,
  swift="Same in Swift.",
  desc="""Find all combinations of numbers from `candidates` whose sum is `target`. Each candidate may be used as often as you like. Combinations that differ only in order count once.""",
  cons=["1 ≤ len(candidates) ≤ 30, all different", "2 ≤ candidate ≤ 40", "1 ≤ target ≤ 40"],
  quiz=["`candidates = [2, 3]`, target = 6. Which combinations exist?", "[2, 2, 2] and [3, 3]", "Only [3, 3]", "[2, 2, 2], [3, 3] and [2, 4]", "4 is not a candidate, and mixing 2 and 3 cannot reach 6."],
  compare="unorderedDeep",
  hints=["How can you make sure that [2, 3] is found but [3, 2] is not found again?",
    "Never go back to earlier candidates. In each call, try the candidates from the current position on. Using the same one again is allowed, so pass on the same position.",
    """```
    sort candidates
    explore(start, remain):
        if remain == 0: save a copy of path, return
        for i from start:
            c = candidates[i]
            if c > remain: break          # all later ones are larger
            append c; explore(i, remain - c); pop
    ```
    Note `i`, not `i + 1`."""],
  brute="""
  class Solution:
      def combinationSum(self, candidates: list[int], target: int) -> list[list[int]]:
          found = set()

          def explore(path, total):
              if total == target:
                  found.add(tuple(sorted(path)))
              elif total < target:
                  for c in candidates:
                      explore(path + [c], total + c)

          explore([], 0)
          return [list(t) for t in found]
  """, slow="Tries every order and removes repeats afterwards.",
  best="""
  class Solution:
      def combinationSum(self, candidates: list[int], target: int) -> list[list[int]]:
          candidates.sort()  # makes the early break possible
          result, path = [], []

          def explore(start, remain):
              if «remain == 0¦is the target reached exactly?»:
                  result.append(path[:])
                  return
              for i in range(start, len(candidates)):
                  c = candidates[i]
                  if «c > remain¦is it already too large?»:
                      break  # the following ones are even larger
                  path.append(c)
                  explore(«i, remain - c¦the same candidate may be used again»)
                  path.pop()

          explore(«0, target¦start with everything still missing»)
          return result
  """,
  idiom="""Sorting plus `break` cuts off whole branches. Abandoning hopeless branches early is called pruning.""",
  time="O(n^(t/m))", space="O(t/m)", big="t is the target and m the smallest candidate, so a path has at most t / m numbers with up to n choices each.",
  wrong=[("O(n · t)", "O(t)"), ("O(2ⁿ)", "O(1)"), ("O(n²)", "O(n)")],
  take="Combinations with reuse: only look forward, and pass on the same index to allow repeats.",
  vis=[([[2, 3, 6, 7], 7], [[2, 2, 3], [7]], "2 + 2 + 3 and 7."), ([[2, 3], 6], [[2, 2, 2], [3, 3]], "Repeating is allowed."), ([[5], 3], [], "5 is already too large.")],
  hid=[("exactly one candidate", [[7], 7]), ("only by repeating", [[2], 8]), ("impossible", [[4, 6], 9]), ("unsorted", [[8, 2, 5], 10]), ("several ways", [[2, 3, 5], 12]), ("larger target", [[3, 4, 5, 7], 24])])

@viz(39, "What is still missing?")
def _(v):
    a = [2, 3, 5]; r, p, res = Rec("6"), [], []
    v("Each node shows how much is still missing. We may reuse a candidate but never go back to an earlier one.", arr(a, "candidates"), r.show("remaining"))
    def go(s, m):
        if m == 0: res.append(p[:]); v(f"Nothing is missing: {' + '.join(map(str, p))} = 6. Save the path.", r.show("remaining"), stack("path", p), arr(res, "result", on=[len(res) - 1])); return
        for i in range(s, 3):
            if a[i] > m: v(f"{a[i]} is larger than the remaining {m}. All later candidates are too, so stop here and go back.", arr(a, "candidates", on=[i], start=s), r.show("remaining"), stack("path", p)); break
            p.append(a[i]); r.down(m - a[i]); v(f"Take {a[i]}. {m} - {a[i]} = {m - a[i]} is still missing.", arr(a, "candidates", on=[i], start=s), r.show("remaining"), stack("path", p, on=[len(p) - 1])); go(i, m - a[i]); p.pop(); r.up()
    go(0, 6)

problem(40, mins=35, pre=["39", "90"], badge="combine two rules",
  tool="""`continue` skips one candidate, `break` ends the loop. In a sorted list, use `break` when everything after it fails too, and `continue` when only this one should be left out.""",
  warm="""
  for c in [1, 1, 2, 5, 6]:
      if c == 2:
          continue
      if c > 5:
          break
      print(c)
  """,
  swift="Same keywords as in Swift.",
  desc="""Find all different combinations of numbers from `candidates` whose sum is `target`. Every element may be used at most *once*. The list may contain equal numbers.""",
  cons=["1 ≤ len(candidates) ≤ 100", "1 ≤ candidate ≤ 50", "1 ≤ target ≤ 30"],
  quiz=["`candidates = [1, 1, 2]`, target = 3. How often does [1, 2] appear in the result?", "Once", "Twice", "Never", "Both 1s lead to the same values, so the combination is listed once."],
  compare="unorderedDeep",
  hints=["Compare with the last two problems: which rule of Combination Sum has to change, and which rule of Subsets II can you reuse?",
    "Sort. Move on to i + 1 because each element is used once. Skip a value that equals the previous one at the same level.",
    """```
    sort candidates
    explore(start, remain):
        if remain == 0: save a copy, return
        for i from start:
            if i > start and candidates[i] equals the previous: continue
            if candidates[i] > remain: break
            append; explore(i + 1, remain - candidates[i]); pop
    ```"""],
  brute="""
  class Solution:
      def combinationSum2(self, candidates: list[int], target: int) -> list[list[int]]:
          partial = {(): 0}
          for c in sorted(candidates):
              for combo, total in list(partial.items()):
                  if total + c <= target:
                      partial[combo + (c,)] = total + c
          return [list(combo) for combo, total in partial.items() if total == target]
  """, slow="Keeps every partial combination up to the target in a dict.",
  best="""
  class Solution:
      def combinationSum2(self, candidates: list[int], target: int) -> list[list[int]]:
          candidates.sort()
          result, path = [], []

          def explore(start, remain):
              if remain == 0:
                  result.append(«path[:]¦save a copy»)
                  return
              for i in range(start, len(candidates)):
                  if «i > start and candidates[i] == candidates[i - 1]¦a twin at the same level?»:
                      continue
                  if candidates[i] > remain:
                      «break¦all later ones are too large as well»
                  path.append(candidates[i])
                  explore(«i + 1, remain - candidates[i]¦each element only once»)
                  path.pop()

          explore(0, target)
          return result
  """,
  idiom="""The code consists of two lines you already know. Recognising which rule belongs to which requirement is the real skill in this chapter.""",
  time="O(n · 2ⁿ)", space="O(n)", big="In the worst case every subset is examined. The small target prunes most of them.",
  wrong=[("O(n²)", "O(n)"), ("O(n · target)", "O(target)"), ("O(n!)", "O(n)")],
  take="Each element once, with repeats in the data: recurse with i + 1 and skip twins at the same level.",
  vis=[([[1, 1, 2, 5, 6, 7, 10], 8], [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]], "[1, 7] appears once although there are two 1s."), ([[1, 1, 2], 3], [[1, 2]], "Only once."), ([[3], 5], [], "Not possible.")],
  hid=[("single match", [[5], 5]), ("all equal", [[2, 2, 2], 4]), ("all needed", [[1, 2, 3], 6]), ("impossible", [[4, 4], 6]), ("many ones", [[1, 1, 1, 1, 1, 1], 3]), ("mixed", [[2, 5, 2, 1, 2], 5]), ("larger", [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1, 2, 3], 20])])

@viz(40, "Once each, no twins")
def _(v):
    a = [1, 1, 2, 3]; r, p, res = Rec("3"), [], []
    v("Sorted candidates, target 3. Each element may be used once.", arr(a, "candidates"), r.show("remaining"))
    def go(s, m):
        if m == 0: res.append(p[:]); v(f"{' + '.join(map(str, p))} = 3, the target. Save this combination.", r.show("remaining"), stack("path", p), arr(res, "result", on=[len(res) - 1])); return
        for i in range(s, 4):
            if i > s and a[i] == a[i - 1]: v("This 1 is a twin of the one just tried at this level. It would give the same combinations, so skip it.", arr(a, "candidates", on=[i], start=s), r.show("remaining"), stack("path", p)); continue
            if a[i] > m: v(f"{a[i]} is larger than the remaining {m}, so stop this level.", arr(a, "candidates", on=[i], start=s), r.show("remaining"), stack("path", p)); break
            p.append(a[i]); r.down(m - a[i]); v(f"Take {a[i]} at index {i}. Continue only with later elements.", arr(a, "candidates", on=[i], start=s), r.show("remaining"), stack("path", p, on=[len(p) - 1])); go(i + 1, m - a[i]); p.pop(); r.up()
    go(0, 3)

problem(46, mins=30, pre=["78"], badge="x in path",
  tool="""`x in some_list` checks every item, O(n). For very short lists that is fine. For larger ones keep a set or a list of booleans next to it.""",
  warm="""
  path = [3, 1]
  print([n for n in [1, 2, 3] if n not in path])
  used = [False] * 3
  used[1] = True
  print(used)
  """,
  swift="`x not in path` is `!path.contains(x)`.",
  desc="""`nums` contains different numbers. Return all possible orders in which they can be arranged.""",
  cons=["1 ≤ len(nums) ≤ 6", "All numbers are different"],
  quiz=["How many arrangements do 4 numbers have?", "24", "16", "12", "4 choices for the first place, then 3, 2 and 1."],
  compare="unordered",
  hints=["Fill places from left to right. Which numbers can go to the next free place?",
    "At each level try every number that is not in the path yet. When the path is complete, save it.",
    """```
    explore():
        if path is complete: save a copy, return
        for n in nums:
            if n is already in path: continue
            append n; explore(); pop
    ```
    There is no `start`: earlier numbers may come later."""],
  brute="""
  class Solution:
      def permute(self, nums: list[int]) -> list[list[int]]:
          if len(nums) <= 1:
              return [nums]
          result = []
          for i, n in enumerate(nums):
              for rest in self.permute(nums[:i] + nums[i + 1 :]):
                  result.append([n] + rest)
          return result
  """, slow="Also correct, but it creates new lists at each step.",
  best="""
  class Solution:
      def permute(self, nums: list[int]) -> list[list[int]]:
          result, path = [], []

          def explore():
              if «len(path) == len(nums)¦are all places filled?»:
                  result.append(path[:])
                  return
              for n in «nums¦every number is a candidate at each place»:
                  if «n in path¦is it already used?»:
                      continue
                  path.append(n)
                  «explore()¦fill the next place»
                  «path.pop()¦free the place again»

          explore()
          return result
  """,
  idiom="""In practice: `itertools.permutations(nums)`. Compare the three frames so far: subsets move forward with `i + 1`, reuse stays at `i`, orders start from the beginning.""",
  time="O(n · n!)", space="O(n)", big="There are n! arrangements and each is copied in O(n).",
  wrong=[("O(2ⁿ)", "O(n)"), ("O(n²)", "O(n)"), ("O(nⁿ)", "O(1)")],
  take="All orders: at each place try every item that has not been used yet.",
  vis=[([[1, 2, 3]], [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]], "3! = 6 orders."), ([[0]], [[0]], "One number, one order.")],
  hid=[("two numbers", [[4, 9]]), ("negatives", [[-1, 0, 1]]), ("four numbers", [[1, 2, 3, 4]]), ("five numbers", [[5, 4, 3, 2, 1]]), ("six numbers", [[1, 2, 3, 4, 5, 6]])])

@viz(46, "Filling places from the left")
def _(v):
    a = [1, 2, 3]; r, p, res = Rec(), [], []
    v("Three places have to be filled. Any number may come first.", arr(a), r.show())
    def go():
        if len(p) == 3: res.append(p[:]); v(f"All places are filled: save {p}. Then go back to the last place that has another choice.", r.show(), stack("path", p), arr(res, "result", on=[len(res) - 1])); return
        for n in a:
            if n in p: continue
            p.append(n); r.down(p)
            if len(p) < 3 or len(res) < 2: v(f"{n} is still free, so put it in place {len(p)}.", arr(a, on=[a.index(n)], done=[a.index(x) for x in p[:-1]]), r.show(), stack("path", p, on=[len(p) - 1]))
            go(); p.pop(); r.up()
            if len(res) >= 4: return
    go()
    v("The branch that starts with 3 works the same way and gives the last two orders.", arr(a, on=[2]), arr(res + [[3, 1, 2], [3, 2, 1]], "result", done=range(6)))

problem(17, mins=25, pre=["46", "20"], badge="dict of strings",
  tool="""A string can be looped over directly: `for ch in "abc":`. A dict from digit to letters is therefore all the data structure you need.
  Concatenating creates a new string, so there is nothing to undo.""",
  warm="""
  keys = {"2": "abc", "3": "def"}
  for ch in keys["2"]:
      print(ch + keys["3"][0], end=" ")
  print()
  """,
  swift="Iterating a string yields one-character strings in Python; there is no separate Character type.",
  desc="""On a phone keypad 2 stands for abc, 3 for def, 4 ghi, 5 jkl, 6 mno, 7 pqrs, 8 tuv and 9 wxyz. Return all letter sequences that the string `digits` can represent, in any order.""",
  cons=["0 ≤ len(digits) ≤ 4", "Digits from 2 to 9"],
  quiz=["What is returned for an empty string?", "[]", "[\"\"]", "None", "No digits means no sequences. The recursion alone would produce one empty string, so check for this case first."],
  compare="unordered",
  hints=["Each digit offers three or four letters. How would you list all possibilities on paper?",
    "Go through the digits by position. For each letter of the current digit, continue with the next position.",
    """```
    if digits is empty: return []
    explore(i, text):
        if i is past the end: save text, return
        for ch in keys[digits[i]]:
            explore(i + 1, text + ch)
    ```"""],
  brute="""
  from itertools import product


  class Solution:
      def letterCombinations(self, digits: str) -> list[str]:
          keys = ["", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"]
          return ["".join(p) for p in product(*(keys[int(d)] for d in digits))] if digits else []
  """, slow="Not slower: `itertools.product` is made for exactly this. Interviewers usually want to see the recursion.",
  best="""
  class Solution:
      def letterCombinations(self, digits: str) -> list[str]:
          if «not digits¦is there nothing to do?»:
              return []
          keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                  "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
          result = []

          def explore(i, text):
              if i == len(digits):
                  «result.append(text)¦a complete sequence»
                  return
              for ch in «keys[digits[i]]¦the letters of the current digit»:
                  explore(«i + 1, text + ch¦next digit, longer text»)

          explore(0, "")
          return result
  """,
  idiom="""`product(*lists)` unpacks a list of strings into separate arguments with `*`. It is the shortest solution once you understand what it does.""",
  time="O(n · 4ⁿ)", space="O(n)", big="Up to 4 letters for each of n digits, and each result has length n.",
  wrong=[("O(4n)", "O(1)"), ("O(n!)", "O(n)"), ("O(n²)", "O(n)")],
  take="One choice per position: recurse over positions and loop over the options there.",
  vis=[(["23"], ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"], "3 × 3 combinations."), ([""], [], "No digits."), (["2"], ["a", "b", "c"], "One digit.")],
  hid=[("four letters", ["9"]), ("same digit twice", ["22"]), ("with 7", ["47"]), ("three digits", ["234"]), ("largest result", ["7979"])])

@viz(17, "One level per digit")
def _(v):
    keys = {"2": "abc", "3": "def"}; d = "23"; r, res = Rec("“”"), []
    v("The first digit decides the first letter, the second digit the second letter.", arr(d, "digits"), mp("keys", keys), r.show())
    def go(i, t):
        if i == 2: res.append(t); return
        for ch in keys[d[i]]:
            r.down(t + ch)
            if i == 0: v(f"Digit 2: try '{ch}' as the first letter.", arr(d, "digits", on=[0], i=0), mp("keys", keys, "2"), r.show(), arr(res, "result"))
            go(i + 1, t + ch)
            if i == 1: v(f"Digit 3: add '{ch}'. “{t + ch}” is complete.", arr(d, "digits", on=[1], done=[0], i=1), r.show(), arr(res, "result", on=[len(res) - 1]))
            r.up()
    go(0, "")

problem(79, mins=40, pre=["46", "36"], badge="grid neighbours",
  tool="""The four neighbours of a cell: `for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):`. Check the borders with `0 <= r < rows and 0 <= c < cols`, because index -1 would silently read the last row.""",
  warm="""
  rows, cols = 2, 3
  r, c = 0, 0
  for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
      if 0 <= r + dr < rows and 0 <= c + dc < cols:
          print(r + dr, c + dc)
  """,
  swift="In Swift index -1 crashes at once. In Python `grid[-1]` is the last row, which makes this check essential.",
  desc="""`board` is a grid of letters. Return `True` if `word` can be read along a path of neighbouring cells (up, down, left, right). No cell may be used twice for one word.""",
  cons=["1 ≤ rows, columns ≤ 6", "1 ≤ len(word) ≤ 15"],
  quiz=["`board = [[\"A\", \"B\"]]`, `word = \"ABA\"`. Is it there?", "No, the A cannot be used twice", "Yes, by going back", "Yes, the letters exist", "The path would have to return to the first cell, which is already used."],
  hints=["Try every cell as a start. From there, only neighbours with the next letter are interesting. What has to be remembered during the search?",
    "Depth-first search with the position in the word. Mark a cell as used before going on, and restore it afterwards so that other paths can use it.",
    """```
    search(r, c, i):
        if i == len(word): return True
        if outside or board[r][c] != word[i]: return False
        board[r][c] = "#"                       # mark
        found = any neighbour: search(..., i + 1)
        board[r][c] = word[i]                   # restore
        return found
    try search(r, c, 0) for every cell
    ```"""],
  brute="""
  class Solution:
      def exist(self, board: list[list[str]], word: str) -> bool:
          paths = [[(r, c)] for r in range(len(board)) for c in range(len(board[0])) if board[r][c] == word[0]]
          for ch in word[1:]:
              longer = []
              for path in paths:
                  r, c = path[-1]
                  for cell in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      inside = 0 <= cell[0] < len(board) and 0 <= cell[1] < len(board[0])
                      if inside and board[cell[0]][cell[1]] == ch and cell not in path:
                          longer.append(path + [cell])
              paths = longer
          return bool(paths)
  """, slow="Extends all paths at the same time and copies each of them. With many equal letters it runs out of time and memory.",
  best="""
  class Solution:
      def exist(self, board: list[list[str]], word: str) -> bool:
          rows, cols = len(board), len(board[0])

          def search(r, c, i):  # can word[i:] be read starting at (r, c)?
              if «i == len(word)¦were all letters found?»:
                  return True
              if not (0 <= r < rows and 0 <= c < cols) or «board[r][c] != word[i]¦wrong letter, or a used cell?»:
                  return False
              board[r][c] = «"#"¦mark the cell as used»
              found = (search(r + 1, c, i + 1) or search(r - 1, c, i + 1)
                       or search(r, c + 1, i + 1) or search(r, c - 1, i + 1))
              board[r][c] = «word[i]¦restore the letter»
              return found

          return any(«search(r, c, 0)¦try this cell as the start» for r in range(rows) for c in range(cols))
  """,
  idiom="""Marking in the board itself replaces a `visited` set. `or` and `any` stop at the first success. The generator with two `for` clauses reads like two nested loops.""",
  time="O(m · n · 3^L)", space="O(L)", big="L is the length of the word. From each cell there are up to 3 ways on, since you do not go back. The recursion is L deep.",
  wrong=[("O(m · n)", "O(1)"), ("O(m · n · L)", "O(m · n)"), ("O(2^(m·n))", "O(1)")],
  take="Path in a grid: DFS that marks a cell on the way in and restores it on the way out.",
  vis=[([[["C", "A", "T"], ["X", "R", "S"], ["Q", "E", "D"]], "CARE"], True, "C → A → R → E, down the middle column."), ([[["A", "B"]], "ABA"], False, "No cell twice."), ([[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCCED"], True, "Right, right, down, down, left.")],
  hid=[("single cell", [[["A"]], "A"]), ("single cell, wrong", [[["A"]], "B"]), ("needs a restored cell", [[["A", "B", "C", "E"], ["S", "F", "E", "S"], ["A", "D", "E", "E"]], "ABCESEEEFS"]), ("longer than the board", [[["A", "A"]], "AAA"]), ("last cell is the start", [[["X", "Y"], ["B", "A"]], "AB"]), ("case matters", [[["a", "B"]], "AB"]), ("many equal letters", "[[['A'] * 5 for _ in range(4)], 'AAAAAAAAB']")])

@viz(79, "Mark, go on, restore")
def _(v):
    g = [list("CAT"), list("ARS"), list("XED")]; w = "CARE"; path = []
    def show(m, on=None, dep=None): v(m, grid(g, "board", on=on, dep=dep, done=path), arr(w, "word", done=range(len(path)), on=[len(path)] if len(path) < 4 else None))
    show("Look for C. It is in the top left corner.", [(0, 0)])
    path.append((0, 0)); g[0][0] = "#"; show("Mark C as used. An A is needed next, and there is one below and one to the right.", dep=[(1, 0), (0, 1)])
    path.append((1, 0)); g[1][0] = "#"; show("Try the A below. An R is needed: to the right there is one.", dep=[(1, 1), (2, 0)])
    path.append((1, 1)); g[1][1] = "#"; show("R is found. Its neighbours are A, S and E.", dep=[(0, 1), (1, 2), (2, 1)])
    path.append((2, 1)); show("E is below. All letters are found, so True travels up through every call.", [(2, 1)])
    del path[2:]; g[1][1] = "R"; show("If E had been missing, R would now be restored, so that a different path could use it. That is backtracking.", [(1, 1)])

problem(131, mins=35, pre=["90", "125"], badge="s == s[::-1]",
  tool="""`s[::-1]` is the reversed string, so `piece == piece[::-1]` tests for a palindrome. `s[start:end]` excludes `end`. That is why the loop runs up to `len(s) + 1`.""",
  warm="""
  s = "aab"
  for end in range(1, len(s) + 1):
      piece = s[:end]
      print(piece, piece == piece[::-1])
  """,
  swift="`String(s.reversed())` in Swift.",
  desc="""Cut the string `s` into pieces so that every piece reads the same forwards and backwards. Return all possible ways to cut it.""",
  cons=["1 ≤ len(s) ≤ 16", "Lowercase letters"],
  quiz=["Is there always at least one way?", "Yes, cutting into single letters", "No, only if s is a palindrome", "No, only for even lengths", "A single character is always a palindrome."],
  compare="unordered",
  hints=["Where can the first cut be? Only behind a piece that is a palindrome. And then?",
    "From the start position try every end. If the piece is a palindrome, add it to the path and do the same with the rest of the string.",
    """```
    explore(start):
        if start == len(s): save a copy of path, return
        for end from start + 1 to len(s):
            piece = s[start:end]
            if piece is a palindrome:
                append piece; explore(end); pop
    ```"""],
  brute="""
  class Solution:
      def partition(self, s: str) -> list[list[str]]:
          result = []
          for mask in range(2 ** (len(s) - 1)):
              pieces, start = [], 0
              for i in range(len(s)):
                  if i == len(s) - 1 or mask >> i & 1:
                      pieces.append(s[start : i + 1])
                      start = i + 1
              if all(p == p[::-1] for p in pieces):
                  result.append(pieces)
          return result
  """, slow="Tries all 2^(n-1) ways to cut, even if the first piece is already wrong.",
  best="""
  class Solution:
      def partition(self, s: str) -> list[list[str]]:
          result, path = [], []

          def explore(start):
              if «start == len(s)¦is the whole string used up?»:
                  result.append(path[:])
                  return
              for end in «range(start + 1, len(s) + 1)¦every possible end of the next piece»:
                  piece = «s[start:end]¦the piece between the two positions»
                  if «piece == piece[::-1]¦is it a palindrome?»:
                      path.append(piece)
                      explore(«end¦continue behind this piece»)
                      path.pop()

          explore(0)
          return result
  """,
  idiom="""The frame is the same as in Subsets II, but the choice is "where does the next piece end?". The palindrome test prunes bad branches at once.""",
  time="O(n · 2ⁿ)", space="O(n)", big="For a string of equal letters every one of the 2^(n-1) ways is valid, and each costs O(n).",
  wrong=[("O(n²)", "O(n)"), ("O(n!)", "O(n)"), ("O(n³)", "O(n²)")],
  take="Cutting a string in every valid way: choose the next piece, recurse on the rest.",
  vis=[(["aab"], [["a", "a", "b"], ["aa", "b"]], "“aab” itself is not a palindrome."), (["z"], [["z"]], "One letter."), (["aba"], [["a", "b", "a"], ["aba"]], "Single letters, or everything.")],
  hid=[("two equal", ["bb"]), ("no long palindromes", ["abcd"]), ("all equal", ["aaaa"]), ("long palindrome", ["racecar"]), ("nested", ["abbab"]), ("larger", ["aabbaabbaa"])])

@viz(131, "Where does the next piece end?")
def _(v):
    s = "aab"; r, p, res = Rec("start"), [], []
    v("Find the first piece. It must be a palindrome.", arr(s, "s", start=0), r.show())
    def go(a):
        if a == 3: res.append(p[:]); v(f"The string is used up: {p} is a valid way.", arr(s, "s", done=range(3)), r.show(), arr(res, "result", on=[len(res) - 1])); return
        for e in range(a + 1, 4):
            x = s[a:e]; ok = x == x[::-1]
            if ok: p.append(x); r.down(x)
            v(f"“{x}” is a palindrome. Continue with the rest of the string." if ok else f"“{x}” is not a palindrome, so nothing below it needs to be explored.", arr(s, "s", win=(a, e - 1), done=range(a), start=a), r.show(), stack("path", p))
            if ok: go(e); p.pop(); r.up()
    go(0)

problem(51, mins=50, pre=["46", "36"], badge="sets for diagonals",
  tool="""All cells on a falling diagonal have the same `row - col`, all on a rising diagonal the same `row + col`. Three sets are therefore enough to check a queen in O(1).
  `"." * 3 + "Q"` repeats and joins strings.""",
  warm="""
  print([(r, c) for r in range(3) for c in range(3) if r - c == 0])
  print([(r, c) for r in range(3) for c in range(3) if r + c == 2])
  print("." * 2 + "Q" + "." * 1)
  """,
  swift="`String(repeating: \".\", count: 3) + \"Q\"` in Swift.",
  desc="""Place `n` queens on an n × n chessboard so that no two attack each other: no two in the same row, column or diagonal. Return all solutions. Each is a list of strings with `Q` for a queen and `.` for an empty square.""",
  cons=["1 ≤ n ≤ 9"],
  quiz=["How many solutions are there for n = 3?", "None", "1", "2", "On a 3 × 3 board the third queen is always attacked. The smallest n > 1 with a solution is 4."],
  compare="unordered",
  hints=["Every row has exactly one queen. So place them row by row. What must be known about the queens already placed?",
    "For each row try every column. Remember the occupied columns and both kinds of diagonals in sets. Add when placing, remove when going back.",
    """```
    place(r):
        if r == n: save the board, return
        for c in range(n):
            if c in cols or r - c in falling or r + c in rising: continue
            add to all three sets, remember c for row r
            place(r + 1)
            remove from all three sets, forget c
    ```
    Build a row with `"." * c + "Q" + "." * (n - c - 1)`."""],
  brute="""
  from itertools import permutations


  class Solution:
      def solveNQueens(self, n: int) -> list[list[str]]:
          result = []
          for order in permutations(range(n)):
              if len({r - c for r, c in enumerate(order)}) == n == len({r + c for r, c in enumerate(order)}):
                  result.append(["." * c + "Q" + "." * (n - c - 1) for c in order])
          return result
  """, slow="Tests all n! arrangements of columns completely before rejecting them.",
  best="""
  class Solution:
      def solveNQueens(self, n: int) -> list[list[str]]:
          result, queens = [], []  # queens[r] = column of the queen in row r
          cols, falling, rising = set(), set(), set()

          def place(r):
              if «r == n¦do all rows have a queen?»:
                  result.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])
                  return
              for c in range(n):
                  if c in cols or «r - c in falling or r + c in rising¦is a diagonal occupied?»:
                      continue
                  cols.add(c); falling.add(«r - c¦number of the falling diagonal»); rising.add(r + c)
                  queens.append(c)
                  «place(r + 1)¦continue with the next row»
                  queens.pop()
                  cols.remove(c); falling.remove(r - c); «rising.remove(r + c)¦free the rising diagonal»

          place(0)
          return result
  """,
  idiom="""Placing row by row makes the row check unnecessary. `;` puts several short statements on one line; use it only when they belong together as closely as here.""",
  time="O(n!)", space="O(n)", big="The first queen has n places, the next at most n - 1, and so on. The sets and the recursion need O(n), not counting the output.",
  wrong=[("O(n²)", "O(n)"), ("O(2ⁿ)", "O(n²)"), ("O(n³)", "O(n)")],
  take="One queen per row; sets of columns, r - c and r + c tell in O(1) whether a square is attacked.",
  vis=[([4], [[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]], "The two solutions are mirror images."), ([1], [["Q"]], "One queen on one square.")],
  hid=[("impossible, n = 2", [2]), ("impossible, n = 3", [3]), ("n = 5", [5]), ("n = 6", [6]), ("n = 8", [8])])

@viz(51, "Row by row, with retreat")
def _(v):
    n = 4; q = []; g = lambda: [["Q" if r < len(q) and q[r] == c else "." for c in range(n)] for r in range(n)]
    steps = 0; done = False
    v("Place one queen per row. Shaded squares are attacked by queens above.", grid(g(), "board"))
    def attacked(r, c): return any(c == x or abs(r - i) == abs(c - x) for i, x in enumerate(q))
    def go(r):
        nonlocal done
        if r == n: done = True; v("All four queens are placed. Save the board, then go back and look for more.", grid(g(), "board", done=[(i, c) for i, c in enumerate(q)])); return
        bad = [(r, c) for c in range(n) if attacked(r, c)]
        if len(bad) == n: v(f"Every square in row {r} is attacked. Go back and move the previous queen.", grid(g(), "board", dep=bad, done=[(i, c) for i, c in enumerate(q)])); return
        for c in range(n):
            if attacked(r, c) or done: continue
            q.append(c); v(f"Row {r}: column {c} is free, and so are its diagonals {r - c} (falling) and {r + c} (rising).", grid(g(), "board", on=[(r, c)], dep=bad, done=[(i, x) for i, x in enumerate(q[:-1])]), st("cols", sorted(q)), st("r - c", sorted(i - x for i, x in enumerate(q))), st("r + c", sorted(i + x for i, x in enumerate(q)))); go(r + 1); q.pop()
    go(0)
