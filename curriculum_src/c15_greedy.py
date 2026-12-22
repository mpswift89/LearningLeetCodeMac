from dsl import *

problem(53, mins=25, pre=["152"], badge="max(n, current + n)",
  tool="""`max(n, current + n)` answers the question “start again or continue?” in one expression. A greedy algorithm makes such a decision at each step and never takes it back.""",
  warm="""
  current = -3
  for n in [4, -1, 2]:
      current = max(n, current + n)
      print(current, end=" ")
  print()
  """,
  swift="Same in Swift.",
  desc="""Return the largest sum that a contiguous, non-empty part of `nums` can have.""",
  cons=["1 ≤ len(nums) ≤ 100,000", "-10,000 ≤ nums[i] ≤ 10,000"],
  quiz=["What is the result for `nums = [-3, -1, -2]`?", "-1", "0", "-6", "The part must contain at least one number, so the best is the largest single number."],
  hints=["You are adding numbers and your running sum is negative. Does it help the numbers that follow?",
    "A negative sum only makes everything after it smaller. So at each number: continue the current part, or start a new one here, whichever is larger.",
    """```
    best = current = nums[0]
    for n in the rest:
        current = max(n, current + n)
        best = max(best, current)
    return best
    ```
    This is Kadane's algorithm."""],
  brute="""
  class Solution:
      def maxSubArray(self, nums: list[int]) -> int:
          best = nums[0]
          for i in range(len(nums)):
              total = 0
              for j in range(i, len(nums)):
                  total += nums[j]
                  best = max(best, total)
          return best
  """, slow="Adds from every start to every end: O(n²).",
  best="""
  class Solution:
      def maxSubArray(self, nums: list[int]) -> int:
          best = current = «nums[0]¦at least one number is required»
          for n in nums[1:]:
              current = max(«n¦start again here», «current + n¦extend the current part»)
              best = «max(best, current)¦the largest sum seen so far»
          return «best¦not the last sum, but the largest»
  """,
  idiom="""`best = current = nums[0]` gives both names the same value. For numbers this is safe; for lists both names would refer to the same object.""",
  time="O(n)", space="O(1)", big="One pass with two variables. The slice copies the list; an index loop would avoid this.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(log n)"), ("O(2ⁿ)", "O(n)")],
  take="Largest contiguous sum: drop the running sum as soon as starting again is better.",
  vis=[([[-2, 1, -3, 4, -1, 2, 1, -5, 4]], 6, "4 - 1 + 2 + 1."), ([[1]], 1, "One number."), ([[5, 4, -1, 7, 8]], 23, "Everything.")],
  hid=[("only negatives", [[-3, -1, -2]]), ("zeros", [[0, 0]]), ("negative between two parts", [[3, -2, 5]]), ("too negative between", [[3, -9, 5]]), ("at the end", [[-1, -2, 9]]), ("large input", "[[random.randint(-10000, 10000) for _ in range(20000)]]")])

@viz(53, "Continue or start again?")
def _(v):
    a = [-2, 1, -3, 4, -1, 2, 1, -5]; c = b = a[0]; s = 0; bw = (0, 0)
    v("current is the best sum of a part that ends exactly here.", arr(a, "nums", on=[0], win=(0, 0)), var(current=c, best=b))
    for i in range(1, 8):
        n = a[i]; o = c
        if n > c + n: s = i
        c = max(n, c + n)
        if c > b: b, bw = c, (s, i)
        v(f"{n}: " + (f"the sum {o} is negative and would only do harm. Start again here." if s == i else f"continue, {o} + {n} = {c}.") + (" This is the best so far." if bw == (s, i) else ""), arr(a, "nums", on=[i], win=(s, i)), var(current=c, best=b))
    v(f"The largest sum is {b}, from index {bw[0]} to {bw[1]}.", arr(a, "nums", win=bw, done=range(bw[0], bw[1] + 1)), var(best=b))

problem(55, mins=25, pre=["53"], badge="early return in loops",
  tool="""`enumerate(nums)` gives index and value. A `return` inside the loop ends the whole function at once, so everything after it applies only if no reason to stop was found.""",
  warm="""
  def first_gap(nums):
      for i, n in enumerate(nums):
          if i != n:
              return i
      return None
  print(first_gap([0, 1, 3]), first_gap([0, 1]))
  """,
  swift="`nums.enumerated()` in Swift.",
  desc="""You stand at index 0. `nums[i]` says how many places you may jump forward *at most* from i. Return whether you can reach the last index.""",
  cons=["1 ≤ len(nums) ≤ 10,000", "0 ≤ nums[i] ≤ 100,000"],
  quiz=["`nums = [0]`. What is the answer?", "True, you are already there", "False, you cannot jump", "False, 0 is not allowed", "The first index is also the last."],
  hints=["You do not need to know which jumps to take. What single number is enough to describe what is reachable?",
    "Go from left to right and remember the farthest reachable index. If you ever stand on an index beyond it, there is no way to get there.",
    """```
    farthest = 0
    for i, jump in enumerate(nums):
        if i > farthest: return False
        farthest = max(farthest, i + jump)
    return True
    ```"""],
  brute="""
  class Solution:
      def canJump(self, nums: list[int]) -> bool:
          reachable = [True] + [False] * (len(nums) - 1)
          for i in range(len(nums)):
              if reachable[i]:
                  for j in range(i + 1, min(i + nums[i], len(nums) - 1) + 1):
                      reachable[j] = True
          return reachable[-1]
  """, slow="Marks every reachable index separately: O(n²) for large jumps.",
  best="""
  class Solution:
      def canJump(self, nums: list[int]) -> bool:
          farthest = «0¦only the start is reachable at first»  # largest index that can be reached
          for i, jump in enumerate(nums):
              if «i > farthest¦is this index out of reach?»:
                  return «False¦there is no way to get here»
              farthest = max(farthest, «i + jump¦the farthest jump from here»)
          return «True¦every index was reachable»
  """,
  idiom="""Everything up to `farthest` is reachable without gaps, because a jump may be shorter than allowed. This is why one number is enough.""",
  time="O(n)", space="O(1)", big="One comparison and one maximum per index.",
  wrong=[("O(n²)", "O(n)"), ("O(2ⁿ)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Reachability with jumps: carry the farthest reachable index; standing beyond it means no.",
  vis=[([[2, 3, 1, 1, 4]], True, "Jump 1, then 3."), ([[3, 2, 1, 0, 4]], False, "Every way ends on the 0."), ([[0]], True, "Already at the end.")],
  hid=[("stuck at once", [[0, 1]]), ("exactly enough", [[1, 1, 0]]), ("one short", [[1, 0, 1]]), ("jump over zero", [[2, 0, 0]]), ("one huge jump", [[9, 0, 0, 0, 0]]), ("large input", "[[1] * 9999 + [0]]"), ("gap near the end", "[[1] * 5000 + [0] + [1] * 4999]")])

@viz(55, "How far can I get?")
def _(v):
    a = [2, 1, 1, 0, 4]; f = 0
    v("The shaded area is reachable. At first this is only index 0.", arr(a, "nums", win=(0, 0)), var(farthest=0))
    for i, n in enumerate(a):
        if i > f: v(f"Index {i} lies beyond the farthest reachable index {f}. Nobody can get here, so return False.", arr(a, "nums", on=[i], win=(0, f), i=i), var(farthest=f, result=False)); return
        f = max(f, i + n); v(f"Index {i} is reachable. From here you get as far as {i} + {n} = {i + n}, so farthest is {f}.", arr(a, "nums", on=[i], win=(0, min(f, 4)), i=i), var(farthest=f))

problem(45, mins=30, pre=["55", "102"], badge="implicit BFS",
  tool="""A BFS does not always need a queue. If each level is a contiguous range of indexes, two variables for its end and the next end are enough.""",
  warm="""
  nums = [2, 3, 1, 1, 4]
  level_end, farthest = 0, 0
  for i in range(len(nums) - 1):
      farthest = max(farthest, i + nums[i])
      if i == level_end:
          level_end = farthest
          print("new level up to", level_end)
  """,
  swift="Same in Swift.",
  desc="""You stand at index 0 and may jump at most `nums[i]` places forward from index i. The last index is certainly reachable. Return the smallest number of jumps needed to get there.""",
  cons=["1 ≤ len(nums) ≤ 10,000", "0 ≤ nums[i] ≤ 1,000"],
  quiz=["`nums = [5]`. How many jumps are needed?", "0", "1", "5", "The start is already the last index."],
  hints=["Which indexes can you reach with exactly one jump? Which with two?",
    "The indexes with the same number of jumps form ranges, like the levels of a BFS. While going through one range, find out how far the next one extends. At its end, count one jump.",
    """```
    jumps = level_end = farthest = 0
    for i from 0 to the second-last index:
        farthest = max(farthest, i + nums[i])
        if i == level_end:           # this range is finished
            jumps += 1
            level_end = farthest
    return jumps
    ```"""],
  brute="""
  class Solution:
      def jump(self, nums: list[int]) -> int:
          dp = [0] + [float("inf")] * (len(nums) - 1)
          for i in range(len(nums)):
              for j in range(i + 1, min(i + nums[i], len(nums) - 1) + 1):
                  dp[j] = min(dp[j], dp[i] + 1)
          return dp[-1]
  """, slow="DP over all jumps: O(n²).",
  best="""
  class Solution:
      def jump(self, nums: list[int]) -> int:
          jumps = level_end = farthest = 0
          for i in range(«len(nums) - 1¦no jump is needed from the last index»):
              farthest = «max(farthest, i + nums[i])¦how far does the next range extend?»
              if «i == level_end¦is the current range finished?»:
                  «jumps += 1¦another jump is unavoidable»
                  level_end = «farthest¦end of the next range»
          return jumps
  """,
  idiom="""The loop stops before the last index. Otherwise an extra jump would be counted if the last index happens to be the end of a range.""",
  time="O(n)", space="O(1)", big="Each index is looked at once.",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(1)"), ("O(2ⁿ)", "O(n)")],
  take="Fewest jumps: treat ranges as BFS levels, and count one jump at the end of each range.",
  vis=[([[2, 3, 1, 1, 4]], 2, "From 0 to 1, then to the end."), ([[2, 3, 0, 1, 4]], 2, "The same way."), ([[5]], 0, "Already there.")],
  hid=[("two places", [[1, 0]]), ("only small steps", [[1, 1, 1, 1]]), ("one large jump", [[9, 1, 1, 1]]), ("greedy trap", [[4, 1, 1, 3, 1, 1, 1]]), ("exact end", [[2, 1, 1]]), ("large input", "[[random.randint(1, 20) for _ in range(5000)]]")])

@viz(45, "Ranges of equal distance")
def _(v):
    a = [2, 3, 1, 1, 4, 1, 1]; j = e = f = 0; s = 0
    v("The range of indexes that need 0 jumps contains only the start.", arr(a, "nums", win=(0, 0)), var(jumps=0, level_end=0, farthest=0))
    for i in range(6):
        f = max(f, i + a[i])
        if i == e: j += 1; s, e = e + 1, f; v(f"Index {i} is the end of the range. Jump number {j} leads to anywhere from {s} to {min(e, 6)}.", arr(a, "nums", on=[i], win=(s, min(e, 6)), i=i), var(jumps=j, level_end=e, farthest=f))
        else: v(f"Index {i} belongs to the current range. The next jump could reach {i} + {a[i]} = {i + a[i]}; farthest is {f}.", arr(a, "nums", on=[i], win=(s, min(e, 6)), i=i), var(jumps=j, level_end=e, farthest=f))
    v(f"The last index lies in the range for {j} jumps.", arr(a, "nums", done=[0, 1, 4, 6]), var(jumps=j))

problem(134, mins=35, pre=["53"], badge="zip & running sums",
  tool="""`zip(gas, cost)` walks through two lists in parallel, and `enumerate(zip(gas, cost))` adds the index: `for i, (g, c) in enumerate(zip(gas, cost)):`. The inner parentheses are necessary.""",
  warm="""
  gas, cost = [3, 1], [1, 2]
  for i, (g, c) in enumerate(zip(gas, cost)):
      print(i, g - c)
  """,
  swift="`for (i, (g, c)) in zip(gas, cost).enumerated()` in Swift.",
  desc="""Petrol stations stand along a circular road. Station i offers `gas[i]` litres, and driving to the next one uses `cost[i]` litres. You start with an empty tank. Return the index of the station from which you can drive once around in order, or -1 if there is none. If there is a solution, it is unique.""",
  cons=["1 ≤ n ≤ 100,000", "0 ≤ gas[i], cost[i] ≤ 10,000"],
  quiz=["The total gas is less than the total cost. What follows?", "The answer is -1 at once", "Start at the station with the most gas", "It depends on the order", "A full round needs the complete cost, wherever you start."],
  hints=["You start at A and run out of fuel before B. Could a station between A and B be a better start?",
    "No: you arrived at each of them with a tank of at least 0, so starting there with an empty tank is not better. The next candidate is the station after the breakdown.",
    """```
    if sum(gas) < sum(cost): return -1
    start = tank = 0
    for i, (g, c) in enumerate(zip(gas, cost)):
        tank += g - c
        if tank < 0: start = i + 1; tank = 0
    return start
    ```"""],
  brute="""
  class Solution:
      def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
          n = len(gas)
          for start in range(n):
              tank = 0
              for k in range(n):
                  i = (start + k) % n
                  tank += gas[i] - cost[i]
                  if tank < 0:
                      break
              else:
                  return start
          return -1
  """, slow="Drives a full round from every station: O(n²). Note the for-else.",
  best="""
  class Solution:
      def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
          if «sum(gas) < sum(cost)¦is there too little fuel overall?»:
              return -1
          start = tank = 0
          for i, (g, c) in enumerate(zip(gas, cost)):
              tank += «g - c¦fill up, then drive on»
              if «tank < 0¦did we run out of fuel?»:
                  start = «i + 1¦the next possible start»
                  tank = «0¦begin there with an empty tank»
          return start
  """,
  idiom="""It is enough to reach the end of the list. The test at the beginning guarantees that the surplus there covers the part from 0 to `start`.""",
  time="O(n)", space="O(1)", big="Two sums and one pass.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n)", "O(n)")],
  take="Circular tour: if the total suffices, start after the last place where the tank becomes negative.",
  vis=[([[1, 2, 3, 4, 5], [3, 4, 5, 1, 2]], 3, "From station 3 the tank never becomes negative."), ([[2, 3, 4], [3, 4, 3]], -1, "9 litres for a cost of 10."), ([[5], [4]], 0, "One station.")],
  hid=[("too little", [[1], [2]]), ("last station", [[1, 1, 5], [2, 2, 3]]), ("several breakdowns", [[1, 5, 1, 8], [3, 1, 6, 2]]), ("first station", [[5, 1, 1], [1, 2, 3]]), ("no gas at the start", [[0, 4, 1], [1, 2, 2]]), ("large input", "[[1] * 9999 + [20000], [2] * 9999 + [1]]")])

@viz(134, "A breakdown rules out several starts")
def _(v):
    g, c = [1, 2, 3, 4, 5], [3, 4, 5, 1, 2]; s = t = 0; d = [x - y for x, y in zip(g, c)]
    v("Only the difference gas - cost matters. Its total is 0, so there is enough fuel for one round.", arr(g, "gas"), arr(c, "cost"), arr(d, "gas - cost"), var(start=0, tank=0))
    for i in range(5):
        t += d[i]
        if t < 0: s = i + 1; v(f"At station {i} the tank falls to {t}. No start up to here can work, so try station {s} with an empty tank.", arr(d, "gas - cost", on=[i], done=[]), var(start=s, tank=0)); t = 0
        else: v(f"Station {i}: the tank holds {t}. Keep driving.", arr(d, "gas - cost", on=[i], win=(s, i)), var(start=s, tank=t))
    v(f"The end is reached with {t} litres. They are enough for stations 0 to {s - 1}, so the answer is {s}.", arr(d, "gas - cost", done=[3, 4]), var(start=s, tank=t))

problem(846, mins=30, pre=["347", "1046"], badge="Counter & sorted keys",
  tool="""`sorted(counter)` returns the keys of a Counter in ascending order. A missing key counts as 0, so `count[card + 1] < need` never raises an error.""",
  warm="""
  from collections import Counter
  count = Counter([3, 1, 2, 3])
  print(sorted(count), count[3], count[99])
  count[3] -= 1
  print(count[3])
  """,
  swift="`count[key, default: 0]` in Swift.",
  desc="""Return whether all cards in `hand` can be arranged in groups of `groupSize` cards each, so that the values in every group are consecutive.""",
  cons=["1 ≤ len(hand) ≤ 10,000", "0 ≤ hand[i] ≤ 10⁹"],
  quiz=["`hand = [1, 2, 3, 4, 5]`, groupSize = 4. Is it possible?", "No, 5 cards cannot be divided into groups of 4", "Yes, one card remains", "Yes, with 1 to 4 and 5", "Every card must belong to a group."],
  hints=["Look at the smallest card. Which position must it have in its group?",
    "The smallest remaining card must begin a group. So it determines which other cards are needed. Repeat until nothing is left.",
    """```
    if the number of cards is not divisible: return False
    count = Counter(hand)
    for card in sorted(count):
        need = count[card]                    # this many groups begin here
        if need > 0:
            for each value from card to card + groupSize - 1:
                if count[value] < need: return False
                count[value] -= need
    return True
    ```"""],
  brute="""
  class Solution:
      def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
          cards = sorted(hand)
          while cards:
              first = cards[0]
              for value in range(first, first + groupSize):
                  if value not in cards:
                      return False
                  cards.remove(value)
          return True
  """, slow="`in` and `remove` search the list for every card: O(n²).",
  best="""
  from collections import Counter


  class Solution:
      def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
          if «len(hand) % groupSize != 0¦do the cards not divide evenly?»:
              return False
          count = Counter(hand)
          for card in «sorted(count)¦the values from small to large»:
              need = «count[card]¦this many groups must begin here»
              if need > 0:
                  for value in «range(card, card + groupSize)¦all values of such a group»:
                      if «count[value] < need¦are there too few of them?»:
                          return False
                      count[value] -= «need¦use them all at once»
          return True
  """,
  idiom="""Handling all `need` groups at once saves work when values are frequent. Changing values of a Counter while looping over `sorted(count)` is safe, because sorted returns a separate list.""",
  time="O(n log n)", space="O(n)", big="Sorting the different values dominates. In total each card is used once.",
  wrong=[("O(n)", "O(1)"), ("O(n · groupSize²)", "O(1)"), ("O(n²)", "O(1)")],
  take="Consecutive groups: the smallest remaining value must begin a group; subtract and repeat.",
  vis=[([[1, 2, 3, 6, 2, 3, 4, 7, 8], 3], True, "1-2-3, 2-3-4, 6-7-8."), ([[1, 2, 3, 4, 5], 4], False, "Not divisible."), ([[5], 1], True, "Groups of one card.")],
  hid=[("gap", [[1, 2, 4, 5], 2]), ("gap in a group", [[1, 2, 4], 3]), ("same groups", [[1, 1, 2, 2, 3, 3], 3]), ("only equal cards", [[8, 8, 8], 3]), ("one group", [[3, 2, 1], 3]), ("too many of one kind", [[1, 2, 2, 3], 2]), ("large input", "[[i // 2 for i in range(10000)], 5]")])

@viz(846, "The smallest card decides")
def _(v):
    from collections import Counter
    c = Counter([1, 2, 3, 6, 2, 3, 4, 7, 8]); P = lambda: {k: c[k] for k in sorted(c)}; G = []
    v("Count the cards. Groups of 3 consecutive values are needed.", mp("count", P()), var(groupSize=3))
    for k in sorted(c):
        if not c[k]: v(f"No card with the value {k} is left. Go on.", mp("count", P(), k), arr(G, "groups")); continue
        v(f"{k} is the smallest remaining card, so a group must begin with it: {k}, {k + 1}, {k + 2} are needed.", mp("count", P(), k), arr(G, "groups"))
        for x in range(k, k + 3): c[x] -= 1
        G.append([k, k + 1, k + 2]); v("All three are available. Subtract them.", mp("count", P()), arr(G, "groups", on=[len(G) - 1]))
        if not sum(c.values()): v("All cards are used: return True.", arr(G, "groups", done=range(len(G)))); return

problem(1899, mins=25, pre=["128"], badge="set.add & subset tests",
  tool="""A set can collect which goals have been reached. `len(found) == 3` or `found == {0, 1, 2}` tests whether it is complete. Adding the same thing twice has no effect.""",
  warm="""
  found = set()
  for i in [0, 2, 0]:
      found.add(i)
  print(found, len(found) == 3)
  print(all(x <= y for x, y in zip([1, 2], [1, 3])))
  """,
  swift="`found.insert(i)` in Swift.",
  desc="""`triplets` contains groups of three numbers. In one step you choose two of them, and one is replaced by the larger value at each position. Return whether the group `target` can be produced this way.""",
  cons=["1 ≤ len(triplets) ≤ 100,000", "1 ≤ values ≤ 1,000"],
  quiz=["target = [2, 7, 5]. Is the group [2, 8, 1] useful?", "No, 8 can never become 7 again", "Yes, because of the 2", "Yes, if used last", "The maximum only grows. A value above the target spoils it for good."],
  hints=["The maximum never decreases. Which groups may you therefore never touch?",
    "Ignore every group that has a value above the target at some position. The others can all be merged without risk. Check whether each target value occurs among them at the right position.",
    """```
    found = set()
    for t in triplets:
        if every value <= the target value at the same position:
            for i in range(3):
                if t[i] == target[i]: found.add(i)
    return found has 3 entries
    ```"""],
  brute="""
  class Solution:
      def mergeTriplets(self, triplets: list[list[int]], target: list[int]) -> bool:
          reached = {tuple(t) for t in triplets}
          while True:
              new = {tuple(map(max, a, b)) for a in reached for b in reached} - reached
              if not new:
                  return tuple(target) in reached
              reached |= new
  """, slow="Produces every group that can be reached at all.",
  best="""
  class Solution:
      def mergeTriplets(self, triplets: list[list[int]], target: list[int]) -> bool:
          found = «set()¦positions where the target value was found»
          for triplet in triplets:
              if any(«value > goal¦is this value too large?» for value, goal in zip(triplet, target)):
                  «continue¦this group must never be used»
              for i in range(3):
                  if «triplet[i] == target[i]¦does it supply the target value here?»:
                      found.add(i)
          return «len(found) == 3¦were all three positions found?»
  """,
  idiom="""`zip(triplet, target)` compares by position without indexes. The question “which ones may I not use?” is typical of greedy problems.""",
  time="O(n)", space="O(1)", big="Six comparisons per group; the set has at most three entries.",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(1)"), ("O(2ⁿ)", "O(n)")],
  take="Merging with max: leave out everything that exceeds the target, and check that each target value occurs.",
  vis=[([[[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5]], True, "First and third group."), ([[[3, 4, 5], [4, 5, 6]], [3, 2, 5]], False, "Both groups exceed the 2."), ([[[1, 1, 1]], [1, 1, 1]], True, "Already there.")],
  hid=[("three groups needed", [[[1, 1, 5], [1, 7, 1], [2, 1, 1]], [2, 7, 5]]), ("value only in a bad group", [[[2, 9, 1], [1, 7, 5]], [2, 7, 5]]), ("never large enough", [[[1, 1, 1], [2, 2, 2]], [3, 3, 3]]), ("order does not matter", [[[1, 7, 5], [2, 5, 3]], [2, 7, 5]]), ("wrong position", [[[7, 2, 5]], [2, 7, 5]]), ("large input", "[[[random.randint(1, 9) for _ in range(3)] for _ in range(20000)], [5, 5, 5]]")])

@viz(1899, "Leave out what is too large")
def _(v):
    T, g = [[2, 5, 3], [1, 8, 4], [2, 6, 1], [1, 7, 5]], [2, 7, 5]; f = set()
    v("The target is [2, 7, 5]. Merging takes the maximum at each position, so values can only grow.", grid(T, "triplets"), arr(g, "target"), st("found positions", f))
    for r, t in enumerate(T):
        bad = [i for i in range(3) if t[i] > g[i]]
        if bad: v(f"{t[bad[0]]} is larger than {g[bad[0]]}. This group would spoil the target, so leave it out.", grid(T, "triplets", on=[(r, i) for i in bad]), arr(g, "target", on=bad), st("found positions", f)); continue
        hit = [i for i in range(3) if t[i] == g[i]]; f |= set(hit)
        v("No value is too large, so this group is safe. " + (f"It supplies position {' and '.join(map(str, hit))}." if hit else "It supplies nothing."), grid(T, "triplets", dep=[(r, i) for i in range(3)], on=[(r, i) for i in hit]), arr(g, "target", on=hit), st("found positions", f))
    v("All three positions were found. Merging the safe groups gives exactly the target.", arr(g, "target", done=range(3)), st("found positions", f), var(result=True))

problem(763, mins=30, pre=["3", "45"], badge="dict comprehension: last index",
  tool="""`{ch: i for i, ch in enumerate(s)}` stores the *last* index of each character, because later entries overwrite earlier ones.""",
  warm="""
  last = {ch: i for i, ch in enumerate("abca")}
  print(last)
  """,
  swift="`Dictionary(zip(chars, chars.indices), uniquingKeysWith: { $1 })` in Swift.",
  desc="""Cut the string `s` into as many parts as possible so that each letter occurs in only one part. Return the lengths of the parts in order.""",
  cons=["1 ≤ len(s) ≤ 500", "Lowercase letters"],
  quiz=["`s = \"abac\"`. How is it cut?", "“aba” and “c”", "“ab” and “ac”", "“a”, “b”, “a”, “c”", "Both a's must be in the same part."],
  hints=["The first part contains the first letter. How far must it extend at least?",
    "It must extend to the last occurrence of every letter in it. While walking through the part, its end may move further. When you arrive at the end, cut.",
    """```
    last = {letter: last index}
    start = end = 0
    for i, ch in enumerate(s):
        end = max(end, last[ch])
        if i == end:
            append end - start + 1
            start = i + 1
    ```"""],
  brute="""
  class Solution:
      def partitionLabels(self, s: str) -> list[int]:
          result, start = [], 0
          for i in range(1, len(s) + 1):
              if not set(s[start:i]) & set(s[i:]):
                  result.append(i - start)
                  start = i
          return result
  """, slow="Compares the sets of letters on both sides at every position: O(n²).",
  best="""
  class Solution:
      def partitionLabels(self, s: str) -> list[int]:
          last = «{ch: i for i, ch in enumerate(s)}¦the last index of every letter»
          result = []
          start = end = 0
          for i, ch in enumerate(s):
              end = «max(end, last[ch])¦the part must include the last ch»
              if «i == end¦is everything in this part complete?»:
                  result.append(«end - start + 1¦length of the part»)
                  start = «i + 1¦the next part begins behind it»
          return result
  """,
  idiom="""This is the same idea as in Jump Game II: a boundary that is pushed ahead while walking, and an event when it is reached.""",
  time="O(n)", space="O(1)", big="Two passes. The dict has at most 26 entries.",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(n)"), ("O(26ⁿ)", "O(1)")],
  take="Cut so that nothing is split: extend the end to the last occurrence, cut when you reach it.",
  vis=[(["ababcbacadefegdehijhklij"], [9, 7, 8], "Three parts."), (["abac"], [3, 1], "aba and c."), (["a"], [1], "One letter.")],
  hid=[("all different", ["abcde"]), ("all equal", ["aaaa"]), ("first equals last", ["abcda"]), ("part inside a part", ["abba"]), ("two pairs", ["aabb"]), ("overlapping", ["eccbbbbdec"]), ("large input", "[''.join(random.choice(string.ascii_lowercase) for _ in range(500))]")])

@viz(763, "Pushing the end ahead")
def _(v):
    s = "abadcdee"; last = {c: i for i, c in enumerate(s)}; a = e = 0; res = []
    v("First note the last index of every letter.", arr(s, "s"), mp("last", last))
    for i, c in enumerate(s):
        ne = max(e, last[c]); m = f"{c} occurs for the last time at {last[c]}. " + (f"The part must extend to {ne}." if ne != e or i == a else f"The end stays at {ne}."); e = ne
        if i == e: res.append(e - a + 1); m += f" We have arrived at the end, so cut here: length {res[-1]}."
        v(m, arr(s, "s", on=[i], win=(a, e), i=i), mp("last", last, c), arr(res, "result"))
        if i == e: a = i + 1

problem(678, mins=40, pre=["20", "55"], badge="tracking a range",
  tool="""Sometimes you do not know a value exactly but only between which limits it lies. Two variables `low` and `high` then replace all possibilities. `max(low - 1, 0)` prevents the lower limit from becoming negative.""",
  warm="""
  low = high = 0
  for ch in "(*":
      low += 1 if ch == "(" else -1
      high += 1 if ch in "(*" else -1
      low = max(low, 0)
      print(ch, low, high)
  """,
  swift="Same in Swift.",
  desc="""`s` consists of `(`, `)` and `*`. Each star may stand for `(`, for `)` or for nothing. Return whether the string can be read as valid brackets.""",
  cons=["1 ≤ len(s) ≤ 100"],
  quiz=["Is `\"*(\"` valid?", "No, nothing closes the bracket", "Yes, the star closes it", "Yes, the star stands for nothing", "The star comes before the bracket and cannot close it."],
  hints=["Without stars you count the open brackets. What can this number be if a star occurs?",
    "Keep the smallest and the largest possible number of open brackets. A star makes the smallest one smaller and the largest one larger. If the largest becomes negative, it is over.",
    """```
    low = high = 0
    for ch in s:
        "(": both + 1
        ")": both - 1
        "*": low - 1, high + 1
        if high < 0: return False        # too many )
        low = max(low, 0)                # a star need not close
    return low == 0
    ```"""],
  brute="""
  class Solution:
      def checkValidString(self, s: str) -> bool:
          counts = {0}
          for ch in s:
              steps = {"(": [1], ")": [-1], "*": [1, -1, 0]}[ch]
              counts = {c + step for c in counts for step in steps if c + step >= 0}
          return 0 in counts
  """, slow="Keeps the set of all possible numbers of open brackets: O(n²), but very clear. The set is always a range, which leads to the better solution.",
  best="""
  class Solution:
      def checkValidString(self, s: str) -> bool:
          low = high = 0  # fewest and most brackets that may be open
          for ch in s:
              low += «1 if ch == "(" else -1¦a star is read as closing here»
              high += «-1 if ch == ")" else 1¦a star is read as opening here»
              if «high < 0¦are there too many closing brackets in any case?»:
                  return False
              low = «max(low, 0)¦a negative number is not allowed»
          return «low == 0¦can everything be closed?»
  """,
  idiom="""All numbers between `low` and `high` in steps of one are possible, since a star can also stand for nothing. This is why two limits describe the whole set.""",
  time="O(n)", space="O(1)", big="One pass and two counters.",
  wrong=[("O(3ⁿ)", "O(n)"), ("O(n²)", "O(n)"), ("O(n³)", "O(n²)")],
  take="Brackets with jokers: track the smallest and largest possible number of open brackets.",
  vis=[(["()"], True, "No star needed."), (["(*))"], True, "The star is an opening bracket."), (["*("], False, "The bracket stays open.")],
  hid=[("only a star", ["*"]), ("closing first", [")("]), ("star closes", ["(*"]), ("too many opening", ["((*"]), ("star as nothing", ["(*)"]), ("low must not go negative", ["**(("]), ("long mixed", ["(((((*(()((((*((**(((()()*)()()()*((((**)())*)*)))))))(())(()))())((*()()(((()((()*(())*(()**)()(())"]), ("large input", ["(" * 33 + "*" * 34 + ")" * 33])])

@viz(678, "Between fewest and most")
def _(v):
    s = "(*)*)"; lo = hi = 0
    v("Because of the stars we do not know exactly how many brackets are open. We keep the smallest and the largest possible number.", arr(s, "s"), var(low=0, high=0))
    for i, c in enumerate(s):
        lo += 1 if c == "(" else -1; hi += -1 if c == ")" else 1; neg = lo < 0; lo = max(lo, 0)
        v({"(": "An opening bracket raises both limits.", ")": "A closing bracket lowers both limits.", "*": "The star could close (low falls) or open (high rises)."}[c] + (" low must not be negative, so it stays 0." if neg else "") + f" Now {lo} to {hi} brackets may be open.", arr(s, "s", on=[i], done=range(i)), var(low=lo, high=hi))
    v("low is 0: there is a reading in which all brackets are closed. Return True.", arr(s, "s", done=range(5)), var(low=lo, high=hi, result=True))
