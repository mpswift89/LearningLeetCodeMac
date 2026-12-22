from dsl import *

problem(217, mins=20, pre=["Primer 5: Sets"], badge="set()",
  tool="""A **set** holds unique values and answers "have I seen this?" in O(1) time on average.
  Create an empty one with `set()`, add with `.add(x)`, test with `x in seen`. Careful: `{}` makes an empty *dict*, not a set.""",
  warm="""
  seen = set()
  seen.add(3)
  seen.add(3)
  print(3 in seen, 5 in seen)
  print(len(seen))
  """,
  swift="`seen.add(x)` is Swift's `seen.insert(x)`; `x in seen` is `seen.contains(x)`. `len(seen)` replaces `.count`.",
  desc="""You are given a list of integers `nums`. Return `True` if at least one value appears more than once, and `False` if every value is different.""",
  cons=["1 ≤ len(nums) ≤ 100,000", "Values fit in a 32-bit integer and may be negative"],
  quiz=["What should the function return for a list with one element?", "False, because nothing can repeat", "True, because it equals itself", "It should raise an error", "A duplicate needs two positions. The loop runs once, finds nothing stored, and falls through to `return False`."],
  hints=["While reading the list left to right, the only question at each number is: have I met this one before?",
    "Keep a set of the numbers already read. Check the set before adding the current number. The first hit means you can stop.",
    """```
    make an empty set
    for each number:
        if it is in the set: return True
        add it to the set
    return False
    ```
    Use `for n in nums:`, the `in` operator and `seen.add(n)`."""],
  brute="""
  class Solution:
      def containsDuplicate(self, nums: list[int]) -> bool:
          for i in range(len(nums)):
              for j in range(i + 1, len(nums)):
                  if nums[i] == nums[j]:
                      return True
          return False
  """, slow="Compares every pair, so 100,000 numbers need about 5 billion comparisons.",
  best="""
  class Solution:
      def containsDuplicate(self, nums: list[int]) -> bool:
          seen = «set()¦an empty set, not {}»  # {} would be an empty dict
          for n in nums:  # loops over the values themselves, no index needed
              if «n in seen¦is n already in the set?»:  # O(1) average lookup
                  return True  # stop at the first repeat
              «seen.add(n)¦remember n for later»  # sets use add, lists use append
          return False  # the loop finished without a repeat
  """,
  idiom="""`in` on a set replaces the whole inner loop. The one-liner `len(set(nums)) < len(nums)` also works, but it always reads the entire list, while the loop stops at the first repeat.""",
  time="O(n)", space="O(n)", big="Each number is looked up and added once, both O(1) on average. In the worst case every number ends up in the set.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(1)"), ("O(n)", "O(1)")],
  take="“Have I seen this before?” means a hash set.",
  vis=[([[4, 9, 2, 9]], True, "9 appears at positions 1 and 3."), ([[8, 6, 7]], False, "All three values are different."), ([[-1, 0, -1]], True, "Negative numbers repeat like any others.")],
  hid=[("single element", [[5]]), ("two equal", [[0, 0]]), ("duplicate at the ends", [[7, 1, 2, 3, 7]]), ("sign matters", [[1, -1, 2, -2]]), ("large, all different", "[list(range(60000))]"), ("large, repeat at the end", "[list(range(60000)) + [0]]")])

@viz(217, "Checking a set while scanning")
def _(v):
    nums, seen = [4, 9, 2, 9], set()
    v("Start with an empty set. It will hold every number already read.", arr(nums), st("seen", []))
    for i, n in enumerate(nums):
        if n in seen:
            v(f"{n} is already in the set, so it appeared earlier. Return True without reading further.", arr(nums, on=[i], done=range(i), i=i), st("seen", sorted(seen), n))
            return
        v(f"Is {n} in the set? No, so this is its first appearance.", arr(nums, on=[i], done=range(i), i=i), st("seen", sorted(seen)))
        seen.add(n)
        v(f"Add {n} so that a later {n} will be recognised.", arr(nums, done=range(i + 1), i=i), st("seen", sorted(seen), n))

problem(242, mins=20, pre=["217"], badge="Counter",
  tool="""`collections.Counter` counts how often each item occurs. `Counter("level")` behaves like a dict: `c["l"]` is 2.
  A missing key gives 0 instead of an error, and two Counters are equal when every count matches.""",
  warm="""
  from collections import Counter
  c = Counter("level")
  print(c["l"], c["z"])
  print(Counter("ab") == Counter("ba"))
  """,
  swift="Swift has no built-in Counter. You would write `counts[ch, default: 0] += 1` in a loop.",
  desc="""Two strings are anagrams when one can be rearranged into the other using every letter exactly once. Given `s` and `t`, return `True` if they are anagrams.""",
  cons=["1 ≤ len(s), len(t) ≤ 50,000", "Only lowercase English letters"],
  quiz=["`s = \"aab\"`, `t = \"abb\"`: same letters, same length. What is the answer?", "False, because the counts differ", "True, because both use only a and b", "True, because the lengths match", "Comparing sets of letters is not enough. How many times each letter occurs has to match too."],
  hints=["The order of letters does not matter. What stays the same when you shuffle a word?",
    "Count each letter in both strings and compare the counts. If the lengths differ you can answer immediately.",
    """```
    if the lengths differ: return False
    count letters of s, count letters of t
    return whether the two counts are equal
    ```
    Use `Counter(s)`. Two Counters can be compared with `==`."""],
  brute="""
  class Solution:
      def isAnagram(self, s: str, t: str) -> bool:
          letters = list(t)
          for ch in s:
              if ch not in letters:
                  return False
              letters.remove(ch)
          return not letters
  """, slow="`in` and `.remove` both scan the list, so this is O(n²).",
  best="""
  from collections import Counter


  class Solution:
      def isAnagram(self, s: str, t: str) -> bool:
          if «len(s) != len(t)¦different lengths can never match»:  # cheap early exit
              return False
          return «Counter(s) == Counter(t)¦compare the two letter counts»  # dict-style equality: same keys, same counts
  """,
  idiom="""Counter turns a counting loop into one word and `==` compares the whole table. `sorted(s) == sorted(t)` is even shorter, but it costs O(n log n).""",
  time="O(n)", space="O(1)", big="Both strings are read once. The counts hold at most 26 letters, so the extra memory does not grow with the input.",
  wrong=[("O(n log n)", "O(n)"), ("O(n²)", "O(1)"), ("O(1)", "O(1)")],
  take="Order does not matter but amounts do: compare counts.",
  vis=[(["stone", "notes"], True, "Both words use s, t, o, n and e once."), (["cat", "act"], True, "Same three letters in another order."), (["aab", "abb"], False, "The first has two a's, the second only one.")],
  hid=[("one letter, equal", ["a", "a"]), ("one letter, different", ["a", "b"]), ("different lengths", ["ab", "a"]), ("subset trap", ["aacc", "ccac"]), ("identical words", ["swift", "swift"]), ("large anagram", "['abcdefghij' * 4000, 'jihgfedcba' * 4000]"), ("large, one letter off", "['ab' * 20000, 'ab' * 19999 + 'aa']")])

@viz(242, "Counting up, then counting down")
def _(v):
    s, t, count = "tea", "eat", {}
    v("Count letters of s upwards, then use the letters of t to count back down.", arr(s, "s"), arr(t, "t"), mp("count", count))
    for i, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1
        v(f"Read '{ch}' from s and add 1 to its count.", arr(s, "s", on=[i], i=i), arr(t, "t"), mp("count", count, ch))
    for i, ch in enumerate(t):
        count[ch] -= 1
        v(f"Read '{ch}' from t and subtract 1. It cancels one '{ch}' from s.", arr(s, "s", done=range(3)), arr(t, "t", on=[i], i=i), mp("count", count, ch))
    v("Every count is back to 0, so the words use the same letters. Two Counters being equal says the same thing.", arr(s, "s", done=range(3)), arr(t, "t", done=range(3)), mp("count", count))

problem(1, mins=25, pre=["217"], badge="enumerate()",
  tool="""`enumerate(nums)` yields pairs of (index, value), so a loop gets both without `range(len(nums))`.
  A **dict** maps a key to a value: `d[key] = value` stores, `d[key]` reads, `key in d` tests in O(1).""",
  warm="""
  where = {}
  for i, n in enumerate([5, 8]):
      where[n] = i
  print(where)
  print(8 in where, where[8])
  """,
  swift="`for i, n in enumerate(nums)` is `for (i, n) in nums.enumerated()`. A dict literal `{5: 0}` is Swift's `[5: 0]`.",
  desc="""Given a list `nums` and a number `target`, find two different positions whose values add up to `target`. Exactly one such pair exists. Return the two indexes in any order.""",
  cons=["2 ≤ len(nums) ≤ 10,000", "Values may be negative", "Exactly one valid pair; one element cannot be used twice"],
  quiz=["`nums = [3, 2, 4]`, `target = 6`. Why is `[0, 0]` wrong even though 3 + 3 = 6?", "It uses the same element twice", "The indexes must be increasing", "3 is not in the list", "Look for the partner among earlier elements only. If you look before storing the current number, it can never pair with itself."],
  compare="unordered",
  hints=["For a number n, you know exactly which partner it needs: `target - n`. The question is whether you have already passed that partner.",
    "Keep a dict from number to index for everything already read. For each number, look up its partner first, then store the number.",
    """```
    seen = {}
    for each index i and number n:
        need = target - n
        if need is in seen: return both indexes
        seen[n] = i
    ```
    Use `for i, n in enumerate(nums):`."""],
  brute="""
  class Solution:
      def twoSum(self, nums: list[int], target: int) -> list[int]:
          for i in range(len(nums)):
              for j in range(i + 1, len(nums)):
                  if nums[i] + nums[j] == target:
                      return [i, j]
  """, slow="Tries every pair. The inner loop is really a search, which a dict does in O(1).",
  best="""
  class Solution:
      def twoSum(self, nums: list[int], target: int) -> list[int]:
          seen = {}  # value -> index where it was found
          for i, n in «enumerate(nums)¦index and value together»:  # unpacks each (index, value) pair
              need = «target - n¦the partner that completes the sum»
              if «need in seen¦has the partner gone by already?»:  # `in` on a dict checks the keys
                  return [seen[need], i]
              «seen[n] = i¦store n's index after checking»  # storing last stops n pairing with itself
  """,
  idiom="""`enumerate` removes index bookkeeping, and the dict replaces the inner loop. One pass is enough because the later element of the pair always finds the earlier one.""",
  time="O(n)", space="O(n)", big="One pass with O(1) dict work per number. The dict may store almost every number before the pair is found.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n)", "O(1)")],
  take="Need a partner value? Store what you have passed in a dict and look up `target - n`.",
  vis=[([[5, 1, 8, 3], 9], [1, 2], "1 + 8 = 9."), ([[3, 2, 4], 6], [1, 2], "2 + 4 = 6. Using 3 twice is not allowed."), ([[-4, 10, 7], 3], [0, 2], "-4 + 7 = 3.")],
  hid=[("minimum size", [[1, 2], 3]), ("equal values", [[6, 6], 12]), ("zero target", [[0, 4, 3, 0], 0]), ("all negative", [[-1, -2, -3, -4], -7]), ("pair at both ends", [[9, 1, 1, 1, 20], 29]), ("large input", "[list(range(0, 40000, 2)) + [100001, 100003], 200004]")])

@viz(1, "Looking up the partner")
def _(v):
    nums, target, seen = [5, 1, 8, 3], 9, {}
    v("The dict will remember value → index for numbers already read.", arr(nums), mp("seen", seen), var(target=target))
    for i, n in enumerate(nums):
        need = target - n
        if need in seen:
            v(f"{n} needs {need}, and {need} is stored with index {seen[need]}. Return [{seen[need]}, {i}].", arr(nums, on=[i, seen[need]], i=i), mp("seen", seen, need), var(target=target, need=need))
            return
        v(f"{n} needs {target} - {n} = {need}. It is not in the dict yet.", arr(nums, on=[i], i=i), mp("seen", seen), var(target=target, need=need))
        seen[n] = i
        v(f"Store {n} with its index {i}. A later number may need it.", arr(nums, done=range(i + 1), i=i), mp("seen", seen, n), var(target=target))

problem(49, mins=30, pre=["242"], badge="defaultdict(list)",
  tool="""`defaultdict(list)` creates an empty list the first time you touch a new key, so you can append without checking whether the key exists.
  Dict keys must be immutable: a `tuple` or `str` works, a `list` does not.""",
  warm="""
  from collections import defaultdict
  groups = defaultdict(list)
  for w in ["hi", "yes", "no"]:
      groups[len(w)].append(w)
  print(dict(groups))
  """,
  swift="Same idea as Swift's `groups[key, default: []].append(w)`.",
  desc="""Given a list of words `strs`, collect the words that are anagrams of each other into groups. Return the groups in any order, with the words inside each group in any order.""",
  cons=["1 ≤ len(strs) ≤ 10,000", "0 ≤ len(word) ≤ 100, lowercase letters", "A word may be empty"],
  quiz=["What should `[\"\", \"\"]` return?", "[[\"\", \"\"]]: both empty words share a group", "[]: empty words are ignored", "[[\"\"], [\"\"]]: each stands alone", "An empty word has the same (empty) letters as another empty word, so they are anagrams."],
  compare="unorderedDeep",
  hints=["All words in a group have something identical about them once order is ignored. Find a label that is the same for the whole group.",
    "Use a dict from label to list of words. The word's letters in sorted order make a good label.",
    """```
    groups = dict whose missing keys start as []
    for each word:
        key = its letters sorted, as something hashable
        append the word to groups[key]
    return all the lists
    ```
    `sorted("tea")` gives a list; make it hashable with `"".join(...)`. Return `list(groups.values())`."""],
  brute="""
  class Solution:
      def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
          groups = []
          for word in strs:
              for group in groups:
                  if sorted(group[0]) == sorted(word):
                      group.append(word)
                      break
              else:
                  groups.append([word])
          return groups
  """, slow="Compares each word with every existing group, sorting again each time.",
  best="""
  from collections import defaultdict


  class Solution:
      def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
          groups = «defaultdict(list)¦a dict whose missing keys start as []»
          for word in strs:
              key = «"".join(sorted(word))¦the letters in order, joined into a str»  # sorted() returns a list, which cannot be a key
              «groups[key].append(word)¦add the word to its group»  # creates the list on first use
          return «list(groups.values())¦just the groups, as a list»  # .values() is a view, so wrap it
  """,
  idiom="""`defaultdict` removes the "is this key new?" branch. Counting 26 letters into a tuple gives an O(k) key instead of O(k log k), but for short words sorting is simpler and just as fast.""",
  time="O(n · k log k)", space="O(n · k)", big="Each of n words of length k is sorted once. Every word is stored in some group.",
  wrong=[("O(n² · k)", "O(n · k)"), ("O(n)", "O(n)"), ("O(n log n)", "O(1)")],
  take="To group things that are “the same”, compute a shared key and use it in a dict of lists.",
  vis=[([["tea", "pin", "eat", "nip", "sun"]], [["tea", "eat"], ["pin", "nip"], ["sun"]], "Two pairs share letters; “sun” is alone."), ([["a"]], [["a"]], "One word makes one group."), ([["", "b", ""]], [["", ""], ["b"]], "The two empty words belong together.")],
  hid=[("all the same", [["ab", "ab", "ab"]]), ("no anagrams", [["a", "b", "c"]]), ("counts matter", [["aab", "abb", "baa", "bba"]]), ("lengths differ", [["ab", "abc", "ba", "cab"]]), ("single empty word", [[""]]), ("many words", "[[''.join(random.choice('abcdefgh') for _ in range(6)) for _ in range(9000)]]")])

@viz(49, "Same letters, same key")
def _(v):
    words, groups = ["tea", "pin", "eat", "nip"], {}
    v("Every word gets a key: its letters in alphabetical order. Anagrams get the same key.", arr(words, "strs"), mp("groups", groups))
    for i, w in enumerate(words):
        key = "".join(sorted(w))
        new = key not in groups
        groups.setdefault(key, []).append(w)
        v(f"sorted(\"{w}\") gives \"{key}\". " + ("The key is new, so a new list starts." if new else "The key exists, so the word joins that group."), arr(words, "strs", on=[i], done=range(i), i=i), mp("groups", groups, key))
    v("The dict's values are the answer. The keys were only labels.", arr(words, "strs", done=range(4)), mp("groups", groups))

problem(347, mins=30, pre=["242"], badge="Counter.items()",
  tool="""Loop over a dict's keys and values together with `for key, value in d.items():`.
  To build a list of separate empty lists, write `[[] for _ in range(n)]`. The shortcut `[[]] * n` repeats *one* list n times.""",
  warm="""
  from collections import Counter
  buckets = [[] for _ in range(4)]
  for n, times in Counter([7, 7, 5]).items():
      buckets[times].append(n)
  print(buckets)
  """,
  swift="`d.items()` is like iterating a Swift dictionary as `(key, value)`. `_` is the same throwaway name.",
  desc="""Given a list `nums` and a number `k`, return the `k` values that occur most often, in any order. The answer is guaranteed to be unique.""",
  cons=["1 ≤ len(nums) ≤ 100,000", "k is between 1 and the number of different values", "Try to beat O(n log n)"],
  quiz=["What is the largest count any value can have in a list of n numbers?", "n, when every number is the same", "n - 1", "k", "So counts always lie between 1 and n, and a list with n + 1 slots can be indexed by count."],
  compare="unordered",
  hints=["Counting is easy. The slow part is sorting the counts, but a count can never be larger than the length of the list.",
    "Make one bucket per possible count and drop each number into the bucket for its count. Then read the buckets from the highest count down.",
    """```
    count the numbers
    buckets = n + 1 empty lists
    put each number into buckets[its count]
    walk buckets from the back, collecting numbers until you have k
    ```
    Use `Counter(nums).items()` and `reversed(buckets)`."""],
  brute="""
  class Solution:
      def topKFrequent(self, nums: list[int], k: int) -> list[int]:
          unique = []
          for n in nums:
              if n not in unique:
                  unique.append(n)
          unique.sort(key=lambda n: nums.count(n), reverse=True)
          return unique[:k]
  """, slow="`nums.count(n)` rescans the list for every different value.",
  best="""
  from collections import Counter


  class Solution:
      def topKFrequent(self, nums: list[int], k: int) -> list[int]:
          buckets = «[[] for _ in range(len(nums) + 1)]¦one separate empty list per count, 0 to n»  # index = how often
          for n, times in «Counter(nums).items()¦pairs of value and count»:
              buckets[«times¦which bucket does n belong to?»].append(n)
          result = []
          for bucket in «reversed(buckets)¦from the highest count down»:
              result.extend(bucket)  # extend adds each item; append would add the list itself
              if len(result) >= k:
                  return result[:k]
  """,
  idiom="""`Counter(nums).most_common(k)` solves this in one line and is what you would write at work. Bucketing shows how to avoid sorting when the key has a small known range.""",
  time="O(n)", space="O(n)", big="Counting, filling the buckets and reading them back are each linear, because there are n + 1 buckets and at most n values.",
  wrong=[("O(n log n)", "O(1)"), ("O(n · k)", "O(k)"), ("O(n²)", "O(n)")],
  take="Sorting by a count or a small integer? Use the number as a bucket index.",
  vis=[([[4, 4, 4, 6, 6, 9], 2], [4, 6], "4 occurs three times and 6 twice."), ([[1], 1], [1], "Only one value exists."), ([[-2, -2, 5], 1], [-2], "-2 occurs twice.")],
  hid=[("k equals all values", [[1, 2, 3], 3]), ("all the same", [[8, 8, 8, 8], 1]), ("late favourite", [[1, 2, 3, 3], 1]), ("zero and negatives", [[0, 0, 0, -1, -1, 2], 2]), ("k = 3", [[5, 5, 5, 5, 1, 1, 1, 2, 2, 3], 3]), ("many different values", "[list(range(20000)) + [7] * 5 + [9] * 4, 2]")])

@viz(347, "Buckets indexed by count")
def _(v):
    nums, k = [4, 6, 4, 9, 6, 4], 2
    count = {}
    for n in nums: count[n] = count.get(n, 0) + 1
    v("First count every value.", arr(nums), mp("count", count))
    buckets = [[] for _ in range(len(nums) + 1)]
    for n, t in count.items():
        buckets[t].append(n)
        v(f"{n} occurs {t}×, so it goes into bucket {t}. No sorting is needed.", mp("count", count, n), arr([b or "·" for b in buckets], "buckets", on=[t]))
    result = []
    for i in range(len(nums), 0, -1):
        if not buckets[i]:
            if i > 4: v(f"Bucket {i} is empty: nothing occurs {i} times. Move left.", arr([b or "·" for b in buckets], "buckets", on=[i], i=i), arr(result, "result"))
            continue
        result += buckets[i]
        v(f"Bucket {i} holds {buckets[i]}. These are the most frequent values left." + (" We have k values, so stop." if len(result) >= k else ""), arr([b or "·" for b in buckets], "buckets", on=[i], i=i), arr(result, "result", done=range(len(result))))
        if len(result) >= k: return

problem(238, mins=30, pre=["Primer 3: Lists"], badge="range() backwards",
  tool="""`range(start, stop, step)` stops *before* `stop`. To walk backwards over n indexes, use `range(n - 1, -1, -1)`.
  `[1] * n` builds a list of n ones, which is safe because numbers are immutable.""",
  warm="""
  n = 4
  print([1] * n)
  for i in range(n - 1, -1, -1):
      print(i, end=" ")
  print()
  """,
  swift="Equivalent to `stride(from: n - 1, to: -1, by: -1)` and `Array(repeating: 1, count: n)`.",
  desc="""Given a list `nums`, return a list `answer` of the same length in which `answer[i]` is the product of every number *except* `nums[i]`. Do not use division.""",
  cons=["2 ≤ len(nums) ≤ 100,000", "Each value is between -30 and 30", "Zeros are allowed"],
  quiz=["`nums = [0, 4, 0]`. What is the answer?", "[0, 0, 0]", "[0, 0, 4]", "[4, 0, 4]", "Each position still has at least one other zero. This is also why dividing a total product fails: you would divide by zero."],
  hints=["For position i, the answer is everything to its left multiplied by everything to its right.",
    "Sweep left to right, storing the product of what came before each index. Then sweep right to left, multiplying in the product of what comes after.",
    """```
    answer = n ones
    left = 1
    for i going forward: answer[i] = left; left *= nums[i]
    right = 1
    for i going backward: answer[i] *= right; right *= nums[i]
    ```
    The backward loop is `range(n - 1, -1, -1)`."""],
  brute="""
  class Solution:
      def productExceptSelf(self, nums: list[int]) -> list[int]:
          answer = []
          for i in range(len(nums)):
              product = 1
              for j in range(len(nums)):
                  if i != j:
                      product *= nums[j]
              answer.append(product)
          return answer
  """, slow="Recomputes almost the same product for every index.",
  best="""
  class Solution:
      def productExceptSelf(self, nums: list[int]) -> list[int]:
          n = len(nums)
          answer = [1] * n
          left = 1  # product of everything before i
          for i in range(n):
              answer[i] = «left¦everything before i»  # store before including nums[i]
              «left *= nums[i]¦now include nums[i] for the next index»
          right = 1  # product of everything after i
          for i in «range(n - 1, -1, -1)¦from the last index down to 0»:
              answer[i] «*=¦combine with the left product already stored» right
              right *= nums[i]
          return answer
  """,
  idiom="""Two running products replace the inner loop. Reusing `answer` for the left products means the only extra memory is two numbers.""",
  time="O(n)", space="O(1)", big="Two passes over the list. Apart from the list that must be returned, only `left` and `right` are stored.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n)", "O(n²)")],
  take="“Everything except me” = running value from the left combined with running value from the right.",
  vis=[([[2, 3, 4, 5]], [60, 40, 30, 24], "For index 0: 3 · 4 · 5 = 60."), ([[7, 0, 2]], [0, 14, 0], "Only the position of the zero avoids the zero."), ([[-1, 1]], [1, -1], "Each one becomes the other.")],
  hid=[("two zeros", [[0, 4, 0]]), ("minimum size", [[9, 3]]), ("all ones", [[1, 1, 1, 1]]), ("negatives", [[-2, -3, 4]]), ("zero first", [[0, 5, 6]]), ("large input", "[[random.choice([1, -1]) for _ in range(20000)]]")])

@viz(238, "Left products, then right products")
def _(v):
    nums = [2, 3, 4, 5]; n = 4; ans = [1] * n
    v("answer[i] = (product of everything left of i) × (product of everything right of i).", arr(nums), arr(ans, "answer"))
    left = 1
    for i in range(n):
        ans[i] = left
        v(f"Store left = {left} at index {i}, then multiply left by {nums[i]} for the next index.", arr(nums, on=[i], done=range(i), i=i), arr(ans, "answer", on=[i]), var(left=left))
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):
        ans[i] *= right
        v(f"Coming back: multiply index {i} by right = {right}. It now has both sides.", arr(nums, on=[i], done=range(i + 1, n), i=i), arr(ans, "answer", on=[i], done=range(i + 1, n)), var(right=right))
        right *= nums[i]

problem(36, mins=30, pre=["217", "49"], badge="tuple keys",
  tool="""A **tuple** such as `(row, value)` is immutable, so it can be stored in a set or used as a dict key. A list cannot.
  `//` is integer division: `7 // 3` is 2, so `row // 3` tells which band of three a row is in.""",
  warm="""
  seen = set()
  seen.add((2, "7"))
  print((2, "7") in seen, (2, "8") in seen)
  print([r // 3 for r in range(9)])
  """,
  swift="Swift tuples are not Hashable, so there you would need a struct. Python's `//` matches Swift's `/` on non-negative Ints; Python's `/` always gives a float.",
  desc="""A 9×9 `board` holds digits `"1"`–`"9"` and `"."` for empty cells. Return `True` if no digit repeats within any row, any column or any of the nine 3×3 boxes. The puzzle does not need to be solvable.""",
  cons=["The board is always 9×9", "Cells are one-character strings"],
  quiz=["Is a completely empty board valid?", "Yes, since nothing repeats", "No, since it is not solved", "No, since every row repeats \".\"", "Only filled cells count. Skip \".\" before doing anything else, or the dots will look like duplicates."],
  hints=["This is “have I seen this before?” asked three times per cell: in its row, its column and its box.",
    "Keep one set per row, column and box. The box of a cell is identified by (row // 3, column // 3).",
    """```
    for each cell (r, c):
        skip it if empty
        if the digit is in rows[r], cols[c] or boxes[(r//3, c//3)]: return False
        add it to all three
    return True
    ```
    Use `defaultdict(set)` for the three collections."""],
  brute="""
  class Solution:
      def isValidSudoku(self, board: list[list[str]]) -> bool:
          for r in range(9):
              for c in range(9):
                  if board[r][c] == ".":
                      continue
                  for i in range(9):
                      for j in range(9):
                          same_unit = i == r or j == c or (i // 3 == r // 3 and j // 3 == c // 3)
                          if (i, j) != (r, c) and same_unit and board[i][j] == board[r][c]:
                              return False
          return True
  """, slow="Compares each cell with the whole board. It passes on 9×9, but repeats a lot of work.",
  best="""
  from collections import defaultdict


  class Solution:
      def isValidSudoku(self, board: list[list[str]]) -> bool:
          rows = defaultdict(set)  # row number -> digits seen there
          cols = defaultdict(set)
          boxes = «defaultdict(set)¦same kind of container, keyed by box»  # key is a tuple (0-2, 0-2)
          for r in range(9):
              for c in range(9):
                  digit = board[r][c]
                  if digit == ".":
                      «continue¦skip to the next cell»
                  box = «(r // 3, c // 3)¦which 3×3 box, as a tuple»
                  if «digit in rows[r] or digit in cols[c] or digit in boxes[box]¦seen in the row, column or box?»:
                      return False
                  rows[r].add(digit)
                  cols[c].add(digit)
                  boxes[box].add(digit)
          return True
  """,
  idiom="""A tuple key names each box without any index formula, and `defaultdict(set)` avoids building 27 sets by hand.""",
  time="O(1)", space="O(1)", big="The board always has 81 cells. For an n×n board it would be O(n²) time and space.",
  wrong=[("O(9!)", "O(1)"), ("O(n)", "O(n)"), ("O(log n)", "O(1)")],
  take="Check several “no repeats” rules in one pass with one set per rule, keyed by a tuple.",
  vis=[([[list("53..7...."), list("6..195..."), list(".98....6."), list("8...6...3"), list("4..8.3..1"), list("7...2...6"), list(".6....28."), list("...419..5"), list("....8..79")]], True, "No row, column or box repeats a digit."),
       ([[list("83..7...."), list("6..195..."), list(".98....6."), list("8...6...3"), list("4..8.3..1"), list("7...2...6"), list(".6....28."), list("...419..5"), list("....8..79")]], False, "The top-left box and the first column both contain 8 twice.")],
  hid=[("empty board", "[[['.'] * 9 for _ in range(9)]]"), ("repeat in a row only", "[[list('5...5....')] + [['.'] * 9 for _ in range(8)]]"), ("repeat in a column only", "[[list('4........') if r in (0, 8) else ['.'] * 9 for r in range(9)]]"), ("repeat in a box only", "[[list('2........'), list('.........'), list('..2......')] + [['.'] * 9 for _ in range(6)]]"), ("full valid grid", "[[[str((r * 3 + r // 3 + c) % 9 + 1) for c in range(9)] for r in range(9)]]"), ("last cell breaks it", "[[list('........1')] + [['.'] * 9 for _ in range(7)] + [list('........1')]]")])

@viz(36, "Three memberships per cell")
def _(v):
    g = [list("8.3"), list("6.."), list(".98")]
    rows, cols, box = {}, {}, []
    v("Look at the top-left 3×3 box of a board. Each digit is checked against its row, its column and its box.", grid(g, "board (top-left box)"), st("box (0, 0)", box))
    for r in range(3):
        for c in range(3):
            d = g[r][c]
            if d == ".": continue
            if d in box:
                v(f"8 at row {r}, column {c}: the row and column are fine, but this box already holds an 8. Return False.", grid(g, "board (top-left box)", on=[(r, c)], dep=[(0, 0)]), mp("rows", rows), mp("cols", cols), st("box (0, 0)", box, d))
                return
            rows.setdefault(r, []).append(d); cols.setdefault(c, []).append(d); box.append(d)
            v(f"{d} at row {r}, column {c} is new in its row, column and box, so record it in all three.", grid(g, "board (top-left box)", on=[(r, c)]), mp("rows", rows, r), mp("cols", cols, c), st("box (0, 0)", box, d))

problem(271, mins=30, pre=["Primer 2: Strings"], badge="str.join & slicing",
  tool="""Slicing `s[a:b]` copies characters from a up to but not including b. `s.index("#", i)` finds the next `#` at or after i.
  Build long strings by collecting parts in a list and calling `"".join(parts)`, because `+=` in a loop may copy the string each time.""",
  warm="""
  s = "3#cat"
  j = s.index("#")
  size = int(s[:j])
  print(s[j + 1 : j + 1 + size])
  print("".join(["a", "b"]))
  """,
  swift="`s[a:b]` replaces Swift's `String.Index` arithmetic. `int(\"3\")` is `Int(\"3\")!`: it raises an error on bad input rather than returning nil.",
  desc="""Write a class `Codec` with two methods. `encode(strs)` packs a list of strings into one string. `decode(s)` turns that string back into the original list. The strings may contain *any* characters, including whatever separator you pick.""",
  cons=["0 ≤ len(strs) ≤ 200", "0 ≤ len(string) ≤ 200", "Any characters are possible", "decode runs on a new object, so nothing can be remembered between calls"],
  quiz=["Why is `\",\".join(strs)` not good enough?", "A string may itself contain a comma", "join is too slow", "join only works on numbers", "`[\"a,b\"]` and `[\"a\", \"b\"]` would look identical. Writing each length first avoids guessing."],
  kind="roundtrip", cls="Codec", encode="encode", decode="decode", names=["strs"],
  hints=["No separator is safe by itself. What could you write in front of each string so the reader knows exactly how far to go?",
    "Prefix every string with its length and a marker, such as `5#hello`. The decoder reads the number, jumps past the marker and takes that many characters.",
    """```
    encode: join  length + "#" + text  for every string
    decode: i = 0; while i is inside s:
        j = position of "#" from i
        size = number between i and j
        take size characters after j
        move i past them
    ```
    Use an f-string `f"{len(s)}#{s}"` and `s.index("#", i)`."""],
  brute="""
  class Codec:
      def encode(self, strs: list[str]) -> str:
          return ",".join(" ".join(str(ord(ch)) for ch in s) + "!" for s in strs)

      def decode(self, s: str) -> list[str]:
          if not s:
              return []
          return ["".join(chr(int(code)) for code in part[:-1].split()) for part in s.split(",")]
  """, slow="Turns every character into its number. It is correct, but the result is several times longer than the input.",
  best="""
  class Codec:
      def encode(self, strs: list[str]) -> str:
          return "".join(«f"{len(s)}#{s}"¦length, then #, then the text» for s in strs)  # e.g. "2#hi0#"

      def decode(self, s: str) -> list[str]:
          result, i = [], 0
          while i < len(s):
              j = «s.index("#", i)¦the next # at or after i»  # the first # always ends the number
              size = «int(s[i:j])¦the digits before #, as a number»
              start = j + 1
              result.append(«s[start:start + size]¦exactly size characters»)
              i = «start + size¦jump to the next length»
          return result
  """,
  idiom="""A generator inside `"".join(...)` builds the output in one expression. A `#` inside the text is harmless because the decoder jumps over the text by length and never searches inside it.""",
  time="O(n)", space="O(n)", big="n is the total number of characters. Each is written once and read once.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(1)", "O(n)")],
  take="Packing arbitrary data? Write the length first, so no separator can be confused with content.",
  vis=[([["red", "blue"]], ["red", "blue"], "Packed as 3#red4#blue."), ([["a#b", "12#"]], ["a#b", "12#"], "The marker may appear inside the text."), ([[""]], [""], "One empty string is different from no strings.")],
  hid=[("empty list", [[]]), ("several empties", [["", "", ""]]), ("looks like the format", [["4#abcd", "0#"]]), ("spaces and newlines", [[" ", "\n", "a b"]]), ("accents and emoji", [["niño", "日本", "🙂"]]), ("digits", [["1", "22", "333"]]), ("large input", "[['x' * 200 for _ in range(200)]]")])

@viz(271, "Reading by length")
def _(v):
    strs = ["red", "a#b"]; s = "".join(f"{len(x)}#{x}" for x in strs)
    v("encode writes each length, a #, then the text itself.", arr(strs, "strs"), arr(s, "encoded"))
    i, out = 0, []
    while i < len(s):
        j = s.index("#", i); size = int(s[i:j])
        v(f"Read the digits before the #: the next string has {size} characters.", arr(s, "encoded", on=range(i, j + 1), done=range(i), i=i, j=j), arr(out, "result"))
        out.append(s[j + 1:j + 1 + size])
        v(f"Take exactly {size} characters: \"{out[-1]}\"." + (" The # inside it is never treated as a marker." if "#" in out[-1] else ""), arr(s, "encoded", win=(j + 1, j + size), done=range(i)), arr(out, "result", on=[len(out) - 1]))
        i = j + 1 + size
    v("i reached the end, so decoding is finished.", arr(s, "encoded", done=range(len(s))), arr(out, "result", done=range(len(out))))

problem(128, mins=30, pre=["217"], badge="set(iterable)",
  tool="""`set(nums)` builds a set from any iterable and drops duplicates in one step. `max(a, b)` returns the larger value.
  You can loop over a set, but the order is not guaranteed.""",
  warm="""
  numbers = set([4, 4, 5])
  print(len(numbers))
  best = 0
  best = max(best, len(numbers))
  print(best, 6 not in numbers)
  """,
  swift="`Set(nums)` in Swift. `x not in s` reads like English and replaces `!s.contains(x)`.",
  desc="""Given an unsorted list `nums`, return the length of the longest run of consecutive integers (such as 4, 5, 6) that can be formed from its values. Their positions in the list do not matter. Aim for O(n).""",
  cons=["0 ≤ len(nums) ≤ 100,000", "Values may be negative and may repeat"],
  quiz=["What is the answer for `[1, 2, 2, 3]`?", "3, because duplicates do not extend a run", "4, because there are four numbers", "2, because the duplicate breaks the run", "A run is made of different values. Putting the numbers in a set removes the duplicate automatically."],
  hints=["Sorting would work but costs O(n log n). With a set you can ask “is x + 1 here?” instantly. The trick is to not count the same run many times.",
    "Only start counting at the beginning of a run: a number n where n - 1 is missing. From there, step upwards while the next number exists.",
    """```
    numbers = set of nums
    for n in numbers:
        if n - 1 is missing:          # n starts a run
            length = 1
            while n + length exists: length += 1
            best = max(best, length)
    ```
    Loop over the set, not the list, so duplicates are not repeated."""],
  brute="""
  class Solution:
      def longestConsecutive(self, nums: list[int]) -> int:
          best = 0
          for n in nums:
              length = 1
              while n + length in nums:
                  length += 1
              best = max(best, length)
          return best
  """, slow="`in` on a list is a scan, and every member of a run recounts it.",
  best="""
  class Solution:
      def longestConsecutive(self, nums: list[int]) -> int:
          numbers = «set(nums)¦unique values with O(1) lookup»
          best = 0
          for n in numbers:  # the set, so duplicates are visited once
              if «n - 1 not in numbers¦does a run start at n?»:
                  length = 1
                  while «n + length in numbers¦is the next number present?»:
                      length += 1
                  best = «max(best, length)¦keep the longer run»
          return best  # stays 0 for an empty list
  """,
  idiom="""The nested `while` looks quadratic but is not: it only runs from the start of a run, so each number is stepped over once in total.""",
  time="O(n)", space="O(n)", big="Every number is visited once by the for loop and at most once by the while loop. The set stores up to n values.",
  wrong=[("O(n log n)", "O(1)"), ("O(n²)", "O(n)"), ("O(n)", "O(1)")],
  take="Consecutive values without sorting: put them in a set and count only from run starts.",
  vis=[([[10, 4, 20, 1, 3, 2]], 4, "1, 2, 3, 4."), ([[]], 0, "No numbers, no run."), ([[1, 2, 2, 3]], 3, "The duplicate does not count twice.")],
  hid=[("single", [[7]]), ("no neighbours", [[10, 20, 30]]), ("crossing zero", [[0, -1, 1, -2]]), ("two runs", [[1, 2, 3, 10, 11, 12, 13]]), ("all equal", [[5, 5, 5]]), ("one long run", "[list(range(50000, 0, -1))]")])

@viz(128, "Counting only from run starts")
def _(v):
    nums = [10, 4, 1, 3, 2]; s = sorted(set(nums)); best = 0
    v("Put the numbers in a set (shown sorted here only so it is easier to read).", arr(nums), st("numbers", s), var(best=best))
    for n in nums:
        i = nums.index(n)
        if n - 1 in s:
            v(f"{n - 1} exists, so {n} is in the middle of a run. Skip it, because the run is counted from its start.", arr(nums, on=[i], n=i), st("numbers", s, n - 1), var(best=best))
            continue
        v(f"{n - 1} is missing, so a run starts at {n}.", arr(nums, on=[i], n=i), st("numbers", s, n), var(best=best, length=1))
        L = 1
        while n + L in s:
            v(f"{n + L} is in the set, so the run grows to {L + 1}.", arr(nums, on=[i], n=i), st("numbers", s, n + L), var(best=best, length=L + 1))
            L += 1
        best = max(best, L)
        v(f"{n + L} is missing, so this run has length {L}. Best is {best}.", arr(nums, n=i), st("numbers", s), var(best=best, length=L))
