"""⌘K reference: templates and Python snippets. Outputs are computed at build time."""


def e(group, title, keywords, text, code):
    return {"group": group, "title": title, "keywords": keywords, "text": text, "code": code}


P, D, G = "Patterns", "Data structures", "Python"

ENTRIES = [
 e(P, "Two pointers", "sorted pair sum left right converge", "Sorted input, looking for a pair. Move the pointer that can improve the result.", """
 def pair_with_sum(a, target):
     left, right = 0, len(a) - 1
     while left < right:
         total = a[left] + a[right]
         if total == target:
             return left, right
         if total < target:
             left += 1
         else:
             right -= 1

 print(pair_with_sum([1, 3, 4, 8], 7))
 """),
 e(P, "Sliding window, variable", "substring longest at most shrink", "Longest contiguous part with a condition. Grow on the right, shrink on the left while the condition is broken.", """
 def longest_unique(s):
     seen, left, best = set(), 0, 0
     for right, ch in enumerate(s):
         while ch in seen:
             seen.remove(s[left])
             left += 1
         seen.add(ch)
         best = max(best, right - left + 1)
     return best

 print(longest_unique("abcab"))
 """),
 e(P, "Sliding window, fixed size", "window size k average sum", "Add the new item and subtract the one that leaves.", """
 def max_sum(a, k):
     total = best = sum(a[:k])
     for i in range(k, len(a)):
         total += a[i] - a[i - k]
         best = max(best, total)
     return best

 print(max_sum([1, 5, 2, 6, 3], 2))
 """),
 e(P, "Prefix sums", "range sum subarray cumulative", "The sum of a[i:j] is prefix[j] - prefix[i].", """
 from itertools import accumulate

 a = [3, 1, 4, 1]
 prefix = [0, *accumulate(a)]
 print(prefix, prefix[3] - prefix[1])
 """),
 e(P, "Monotonic stack", "next greater element temperature histogram", "Next larger element: keep the indexes that are still waiting on a stack.", """
 def next_greater(a):
     result, stack = [-1] * len(a), []
     for i, x in enumerate(a):
         while stack and a[stack[-1]] < x:
             result[stack.pop()] = x
         stack.append(i)
     return result

 print(next_greater([2, 1, 5, 3]))
 """),
 e(P, "Binary search", "sorted log n find index", "Classic version with both borders included.", """
 def search(a, target):
     low, high = 0, len(a) - 1
     while low <= high:
         mid = (low + high) // 2
         if a[mid] == target:
             return mid
         if a[mid] < target:
             low = mid + 1
         else:
             high = mid - 1
     return -1

 print(search([1, 3, 5, 8], 5))
 """),
 e(P, "Binary search on the answer", "minimum speed capacity feasible first true", "Smallest value for which a test succeeds. The test must be false first and then always true.", """
 def first_true(low, high, works):
     while low < high:
         mid = (low + high) // 2
         if works(mid):
             high = mid
         else:
             low = mid + 1
     return low

 print(first_true(1, 100, lambda x: x * x >= 50))
 """),
 e(P, "DFS on a grid", "island flood fill matrix neighbours", "Mark a cell before visiting its neighbours.", """
 def flood(grid, r, c):
     if not (0 <= r < len(grid) and 0 <= c < len(grid[0])) or grid[r][c] != 1:
         return 0
     grid[r][c] = 0
     return 1 + sum(flood(grid, r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))

 print(flood([[1, 1, 0], [0, 1, 0]], 0, 0))
 """),
 e(P, "BFS, shortest path", "queue deque unweighted levels distance", "Shortest path when every step costs the same. Mark nodes when adding them.", """
 from collections import deque

 def distance(graph, start, goal):
     queue, seen = deque([(start, 0)]), {start}
     while queue:
         node, steps = queue.popleft()
         if node == goal:
             return steps
         for nxt in graph[node]:
             if nxt not in seen:
                 seen.add(nxt)
                 queue.append((nxt, steps + 1))
     return -1

 print(distance({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}, "a", "d"))
 """),
 e(P, "Tree DFS", "binary tree recursion depth postorder", "Ask the children, then combine.", """
 class TreeNode:
     def __init__(self, val, left=None, right=None):
         self.val, self.left, self.right = val, left, right

 def depth(node):
     if not node:
         return 0
     return 1 + max(depth(node.left), depth(node.right))

 print(depth(TreeNode(1, TreeNode(2, TreeNode(3)))))
 """),
 e(P, "Tree level by level", "binary tree bfs level order", "`len(queue)` fixes the size of the current level.", """
 from collections import deque

 tree = {1: [2, 3], 2: [4], 3: [], 4: []}
 queue, levels = deque([1]), []
 while queue:
     level = []
     for _ in range(len(queue)):
         node = queue.popleft()
         level.append(node)
         queue.extend(tree[node])
     levels.append(level)
 print(levels)
 """),
 e(P, "Topological sort", "kahn dependencies course schedule indegree cycle", "Take what has no open prerequisites. If something is left over, there is a cycle.", """
 from collections import deque

 def order(n, edges):
     after, waiting = [[] for _ in range(n)], [0] * n
     for before, node in edges:
         after[before].append(node)
         waiting[node] += 1
     queue, result = deque(i for i in range(n) if waiting[i] == 0), []
     while queue:
         node = queue.popleft()
         result.append(node)
         for nxt in after[node]:
             waiting[nxt] -= 1
             if waiting[nxt] == 0:
                 queue.append(nxt)
     return result if len(result) == n else []

 print(order(3, [(0, 1), (1, 2)]))
 """),
 e(P, "Dijkstra", "shortest path weighted heap", "Shortest paths with non-negative weights.", """
 import heapq

 def dijkstra(graph, start):
     heap, dist = [(0, start)], {}
     while heap:
         d, node = heapq.heappop(heap)
         if node in dist:
             continue
         dist[node] = d
         for nxt, w in graph[node]:
             if nxt not in dist:
                 heapq.heappush(heap, (d + w, nxt))
     return dist

 print(dijkstra({"a": [("b", 4), ("c", 1)], "b": [], "c": [("b", 2)]}, "a"))
 """),
 e(P, "Backtracking", "subsets combinations permutations choose undo", "Choose, explore, undo. Save a copy of the path.", """
 def subsets(nums):
     result, path = [], []

     def explore(start):
         result.append(path[:])
         for i in range(start, len(nums)):
             path.append(nums[i])
             explore(i + 1)
             path.pop()

     explore(0)
     return result

 print(subsets([1, 2]))
 """),
 e(P, "DP with memory (top-down)", "dynamic programming memoization cache recursion", "Write the recursion and put `@cache` in front.", """
 from functools import cache

 def fewest_coins(coins, amount):
     @cache
     def best(rest):
         if rest == 0:
             return 0
         return min((1 + best(rest - c) for c in coins if c <= rest), default=float("inf"))
     return best(amount)

 print(fewest_coins((1, 3, 4), 6))
 """),
 e(P, "DP with a table (bottom-up)", "dynamic programming tabulation iterative", "Calculate small cases first. No recursion limit, and often less memory.", """
 def fewest_coins(coins, amount):
     dp = [0] + [float("inf")] * amount
     for a in range(1, amount + 1):
         for c in coins:
             if c <= a:
                 dp[a] = min(dp[a], dp[a - c] + 1)
     return dp[amount]

 print(fewest_coins([1, 3, 4], 6))
 """),
 e(P, "Merge intervals", "overlap sort start end", "Sort by start and extend the last one.", """
 def merge(intervals):
     merged = []
     for start, end in sorted(intervals):
         if merged and start <= merged[-1][1]:
             merged[-1][1] = max(merged[-1][1], end)
         else:
             merged.append([start, end])
     return merged

 print(merge([[4, 6], [1, 3], [2, 5]]))
 """),
 e(P, "Kadane", "maximum subarray sum greedy", "Largest contiguous sum: continue or start again.", """
 def max_subarray(a):
     best = current = a[0]
     for n in a[1:]:
         current = max(n, current + n)
         best = max(best, current)
     return best

 print(max_subarray([-2, 4, -1, 3, -5]))
 """),
 e(D, "Union-Find", "disjoint set connected components kruskal", "Merging groups and asking whether two belong together.", """
 parent = list(range(5))

 def find(x):
     while parent[x] != x:
         parent[x] = parent[parent[x]]
         x = parent[x]
     return x

 def union(a, b):
     root_a, root_b = find(a), find(b)
     if root_a == root_b:
         return False
     parent[root_a] = root_b
     return True

 print(union(0, 1), union(1, 2), union(0, 2), find(0) == find(3))
 """),
 e(D, "Trie", "prefix tree autocomplete words", "Prefix tree made of nested dicts.", """
 trie = {}
 for word in ["car", "cat"]:
     node = trie
     for ch in word:
         node = node.setdefault(ch, {})
     node["end"] = True
 print(trie)
 """),
 e(D, "Heap", "priority queue heapq smallest largest top k", "Smallest item first. For the largest use negative values.", """
 import heapq

 h = [4, 1, 7]
 heapq.heapify(h)
 heapq.heappush(h, 2)
 print(heapq.heappop(h), h[0], heapq.nlargest(2, h))
 """),
 e(D, "Linked list: reverse", "listnode pointer prev next", "Save next, turn the arrow around, move on.", """
 class ListNode:
     def __init__(self, val, next=None):
         self.val, self.next = val, next

 def reverse(head):
     prev = None
     while head:
         head.next, prev, head = prev, head, head.next
     return prev

 node = reverse(ListNode(1, ListNode(2, ListNode(3))))
 while node:
     print(node.val, end=" ")
     node = node.next
 """),
 e(D, "Linked list: slow and fast", "middle cycle floyd two pointers", "When fast reaches the end, slow is in the middle. If they meet, there is a cycle.", """
 next_of = {1: 2, 2: 3, 3: 4, 4: 5, 5: None, None: None}
 slow = fast = 1
 while fast and next_of[fast]:
     slow, fast = next_of[slow], next_of[next_of[fast]]
 print(slow)
 """),
 e(D, "deque", "queue popleft appendleft", "O(1) at both ends.", """
 from collections import deque

 q = deque([1, 2, 3], maxlen=3)
 q.append(4)
 print(list(q), q.popleft(), q[-1])
 """),
 e(D, "Counter", "frequency count most common multiset", "Counting, comparing and subtracting.", """
 from collections import Counter

 print(Counter("aab") == Counter("aba"), Counter("aab").most_common(1))
 print(Counter("aab") - Counter("ab"))
 """),
 e(G, "Slicing", "substring reverse step copy", "`a[start:stop:step]`, stop not included.", """
 a = [0, 1, 2, 3, 4]
 print(a[1:3], a[-2:], a[::2], a[::-1], a[:])
 """),
 e(G, "Sorting", "sort sorted key lambda reverse tuple", "By several criteria: return a tuple, with a minus for descending.", """
 people = [("Mia", 30), ("Tom", 25), ("Ada", 30)]
 print(sorted(people, key=lambda p: (-p[1], p[0])))
 """),
 e(G, "Comprehensions", "list dict set generator filter map", "Expression, `for`, optional `if`.", """
 print([n * n for n in range(5) if n % 2])
 print({c: ord(c) for c in "ab"})
 print(sum(1 for c in "banana" if c == "a"))
 """),
 e(G, "2D list", "matrix grid initialize rows cols alias", "Always with a comprehension, never `[[0] * n] * m`.", """
 rows, cols = 2, 3
 grid = [[0] * cols for _ in range(rows)]
 grid[0][1] = 5
 print(grid)
 print([list(col) for col in zip(*grid)])
 """),
 e(G, "Division and remainder", "floor negative divmod modulo", "`//` rounds down, `int(a / b)` towards zero.", """
 print(7 // 2, -7 // 2, int(-7 / 2))
 print(7 % 3, -7 % 3, divmod(17, 5))
 """),
 e(G, "Infinity", "math inf min max", "Starting value for minimum and maximum.", """
 best = float("inf")
 for n in [4, 2, 8]:
     best = min(best, n)
 print(best, float("-inf") < 0)
 """),
 e(G, "Strings", "join split strip replace ord chr isalnum", "The most common methods. Strings cannot be changed.", """
 print(" a b ".strip(), "a,b".split(","), "-".join("abc"))
 print(ord("c") - ord("a"), chr(ord("a") + 2), "a1".isalnum(), "Ab".lower())
 """),
 e(G, "f-strings", "format decimals binary padding", "Values in text.", """
 x = 3.14159
 print(f"{x:.2f}", f"{5:08b}", f"{42:>5}", f"{x=}")
 """),
 e(G, "bisect", "insert position sorted lower bound upper bound", "Binary search from the standard library.", """
 from bisect import bisect_left, bisect_right, insort

 a = [1, 3, 3, 5]
 print(bisect_left(a, 3), bisect_right(a, 3))
 insort(a, 4)
 print(a)
 """),
 e(G, "Bit operations", "and or xor shift mask count", "`&` and, `|` or, `^` xor, `<<` and `>>` shift.", """
 n = 12
 print(n & 1, n >> 2, n & (n - 1), n ^ n, bin(n), n.bit_count())
 """),
 e(G, "itertools", "combinations permutations product accumulate pairwise", "Ready-made combinations. Good for testing your own solutions.", """
 from itertools import combinations, permutations, product

 print(list(combinations([1, 2, 3], 2)))
 print(len(list(permutations([1, 2, 3]))), list(product("ab", [0, 1])))
 """),
 e(G, "Common traps", "alias copy mutable default nonlocal", "`b = a` does not copy. `a.sort()` returns None. Defaults are created once.", """
 a = [1]
 b = a
 b.append(2)
 print(a, a.sort(), a[:] is a)
 """),
]

BIG_O = [
 {"operation": "a[i], a[i] = x", "time": "O(1)", "note": "List access by index"},
 {"operation": "a.append(x), a.pop()", "time": "O(1)", "note": "At the end, on average"},
 {"operation": "a.insert(0, x), a.pop(0)", "time": "O(n)", "note": "Everything moves; use a deque"},
 {"operation": "x in list", "time": "O(n)", "note": "Checks item by item"},
 {"operation": "x in set, x in dict", "time": "O(1)", "note": "On average"},
 {"operation": "d[key], d[key] = x", "time": "O(1)", "note": "On average"},
 {"operation": "a[i:j]", "time": "O(j - i)", "note": "Copies the part"},
 {"operation": "a.sort(), sorted(a)", "time": "O(n log n)", "note": "Stable; sorted needs O(n) space"},
 {"operation": "min(a), max(a), sum(a)", "time": "O(n)", "note": "One pass"},
 {"operation": "deque.append, popleft", "time": "O(1)", "note": "At both ends"},
 {"operation": "heappush, heappop", "time": "O(log n)", "note": "h[0] is O(1)"},
 {"operation": "heapify(a)", "time": "O(n)", "note": "Faster than n pushes"},
 {"operation": "bisect_left(a, x)", "time": "O(log n)", "note": "insort is O(n) because of moving"},
 {"operation": "s + t, ''.join(parts)", "time": "O(total length)", "note": "s += c in a loop can be O(n²)"},
 {"operation": "Binary search", "time": "O(log n)", "note": "Sorted data"},
 {"operation": "DFS, BFS", "time": "O(V + E)", "note": "On a grid O(rows · cols)"},
 {"operation": "Dijkstra with a heap", "time": "O(E log E)", "note": "No negative weights"},
 {"operation": "Union-Find", "time": "≈ O(1)", "note": "Per operation, with path compression"},
 {"operation": "All subsets", "time": "O(n · 2ⁿ)", "note": "Feasible up to about n = 20"},
 {"operation": "All permutations", "time": "O(n · n!)", "note": "Feasible up to about n = 10"},
]
