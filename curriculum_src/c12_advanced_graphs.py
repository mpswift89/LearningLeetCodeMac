from dsl import *
import heapq

problem(743, mins=40, pre=["994", "1046"], badge="Dijkstra",
  tool="""**Dijkstra's algorithm** is BFS with a heap instead of a queue: it always continues with the node that has the smallest total cost so far. Entries are tuples `(cost, node)`, so the heap sorts by cost.""",
  warm="""
  import heapq
  heap = [(0, "start")]
  heapq.heappush(heap, (7, "far"))
  heapq.heappush(heap, (2, "near"))
  while heap:
      cost, node = heapq.heappop(heap)
      print(cost, node)
  """,
  swift="Swift needs a self-written priority queue or the Heap from swift-collections.",
  desc="""A network has `n` nodes numbered from 1. `times[i] = [u, v, w]` means that a signal takes w units from u to v, in this direction only. A signal starts at node `k`. Return after how many units *all* nodes have received it, or -1 if some never do.""",
  cons=["1 ≤ n ≤ 100", "Up to 6,000 connections", "0 ≤ w ≤ 100"],
  quiz=["The signal reaches the nodes after 0, 3 and 7 units. What is the answer?", "7", "10", "3", "The slowest arrival counts. The signals travel at the same time, so the times are not added."],
  hints=["BFS is right when every step costs the same. Here steps cost different amounts. In which order should nodes be processed now?",
    "Dijkstra: keep a heap of (time, node). Take the smallest time. If the node is new, its time is final. Then add its neighbours with the time plus the weight.",
    """```
    neighbors[u] = list of (v, w)
    heap = [(0, k)]; arrival = {}
    while heap:
        time, node = heappop
        if node in arrival: continue            # found earlier and faster
        arrival[node] = time
        for v, w in neighbors[node]:
            if v not in arrival: heappush (time + w, v)
    return largest arrival if all n nodes are in it, else -1
    ```"""],
  brute="""
  class Solution:
      def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
          INF = float("inf")
          best = [INF] * (n + 1)
          best[k] = 0
          for _ in range(n - 1):
              for u, v, w in times:
                  best[v] = min(best[v], best[u] + w)
          slowest = max(best[1:])
          return -1 if slowest == INF else slowest
  """, slow="Bellman-Ford: goes through all connections n - 1 times. Simple, O(n · E), and it also handles negative weights.",
  best="""
  import heapq
  from collections import defaultdict


  class Solution:
      def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
          neighbors = defaultdict(list)
          for u, v, w in times:
              neighbors[u].append(«(v, w)¦target and travel time»)
          heap = «[(0, k)]¦the signal is at k at time 0»
          arrival = {}  # node -> earliest arrival, final once entered
          while heap:
              time, node = «heapq.heappop(heap)¦the earliest arrival that is still open»
              if «node in arrival¦was the node reached earlier?»:
                  continue
              arrival[node] = time
              for v, w in neighbors[node]:
                  if v not in arrival:
                      heapq.heappush(heap, («time + w¦arrival time at the neighbour», v))
          return «max(arrival.values()) if len(arrival) == n else -1¦the slowest one, or -1»
  """,
  idiom="""Old, slower entries simply stay in the heap and are skipped with `continue`. This is shorter than updating entries, and usual in Python.""",
  time="O(E log E)", space="O(V + E)", big="Each connection adds at most one heap entry, and each heap operation costs O(log E).",
  wrong=[("O(V + E)", "O(V)"), ("O(V · E)", "O(1)"), ("O(V!)", "O(V)")],
  take="Shortest paths with non-negative weights: Dijkstra, a heap of (cost, node), first pop is final.",
  vis=[([[[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2], 2, "Node 4 is reached last, through 3."), ([[[1, 2, 1]], 2, 2], -1, "The connection only goes from 1 to 2."), ([[], 1, 1], 0, "The only node has the signal at once.")],
  hid=[("detour is faster", [[[1, 2, 10], [1, 3, 1], [3, 2, 2]], 3, 1]), ("cycle", [[[1, 2, 1], [2, 1, 3]], 2, 1]), ("unreachable node", [[[1, 2, 5]], 3, 1]), ("zero weights", [[[1, 2, 0], [2, 3, 0]], 3, 1]), ("two equal ways", [[[1, 2, 2], [1, 3, 2], [2, 4, 1], [3, 4, 1]], 4, 1]), ("large input", "[[[random.randint(1, 100), random.randint(1, 100), random.randint(1, 100)] for _ in range(5000)], 100, 1]")])

@viz(743, "Always the earliest arrival")
def _(v):
    T = [(1, 2, 4), (1, 3, 1), (3, 2, 2), (2, 4, 1), (3, 4, 6)]; E = [(a - 1, b - 1) for a, b, _ in T]; P = [(0, .5), (.5, 0), (.5, 1), (1, .5)]
    h, d = [(0, 1)], {}
    G = lambda on=None, hot=None: graph([1, 2, 3, 4], E, "network", on=on, done=list(d), directed=True, w=[w for *_, w in T], pos=P, badge=d, hot=hot)
    v("The signal starts at node 1. The heap is ordered by arrival time.", G([1]), heap([f"{t}→{n}" for t, n in h]))
    while h:
        t, n = heapq.heappop(h)
        if n in d: v(f"Entry ({t}, node {n}) is outdated: node {n} was already reached at {d[n]}. Skip it.", G([n]), heap([f"{a}→{b}" for a, b in h])); continue
        d[n] = t; nb = [(b, w) for a, b, w in T if a == n and b not in d]
        for b, w in nb: heapq.heappush(h, (t + w, b))
        v(f"The earliest open arrival is node {n} at time {t}. No other way can be faster, so this is final." + (" Add " + ", ".join(f"node {b} at {t}+{w}" for b, w in nb) + "." if nb else ""), G([n], [(n - 1, b - 1) for b, _ in nb]), heap([f"{a}→{b}" for a, b in h]))
    v(f"All nodes are reached. The slowest arrival is {max(d.values())}.", G())

problem(1584, mins=40, pre=["743", "323"], badge="Prim's algorithm",
  tool="""A **minimum spanning tree** connects all nodes with the smallest total cost. Prim's algorithm grows it from one node: always add the cheapest connection to a new node.
  `abs(x1 - x2) + abs(y1 - y2)` is the Manhattan distance.""",
  warm="""
  p, q = [0, 0], [2, 5]
  print(abs(p[0] - q[0]) + abs(p[1] - q[1]))
  dist = [float("inf"), 4, 7]
  print(min(range(3), key=lambda i: dist[i]))
  """,
  swift="`(0..<3).min(by: { dist[$0] < dist[$1] })` in Swift.",
  desc="""`points` contains points `[x, y]`. Connecting two points costs their Manhattan distance |x1 - x2| + |y1 - y2|. Return the smallest total cost for which all points are connected with each other, directly or through others.""",
  cons=["1 ≤ len(points) ≤ 1,000", "All points are different"],
  quiz=["How many connections do 5 points need?", "4", "5", "10", "A tree with n nodes has n - 1 edges. Any additional edge would close a cycle and only cost more."],
  hints=["Start with one point as a small island. Which point should join it next?",
    "For every point outside, remember its cheapest connection to the island. Take the point with the smallest value, add its cost, and update the values of the others.",
    """```
    dist = infinity for all points, 0 for the first
    repeat n times:
        i = point outside with the smallest dist
        total += dist[i]; mark i as inside
        for every j outside: dist[j] = min(dist[j], distance from i to j)
    return total
    ```
    `min(outside, key=lambda i: dist[i])` finds the point."""],
  brute="""
  class Solution:
      def minCostConnectPoints(self, points: list[list[int]]) -> int:
          n = len(points)
          edges = sorted((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), i, j)
                         for i in range(n) for j in range(i + 1, n))
          group = list(range(n))
          total = 0
          for cost, i, j in edges:
              if group[i] != group[j]:
                  old, new = group[i], group[j]
                  group = [new if g == old else g for g in group]
                  total += cost
          return total
  """, slow="Kruskal's algorithm: sort all n² connections and take each one that joins two groups. With Union-Find it is O(n² log n).",
  best="""
  class Solution:
      def minCostConnectPoints(self, points: list[list[int]]) -> int:
          n = len(points)
          dist = [float("inf")] * n  # cheapest link from each point to the tree
          dist[0] = «0¦the first point costs nothing»
          outside = «set(range(n))¦no point is in the tree yet»
          total = 0
          while outside:
              i = «min(outside, key=lambda p: dist[p])¦the cheapest point to add»
              outside.remove(i)
              total += «dist[i]¦pay for its connection»
              for j in outside:
                  gap = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
                  dist[j] = «min(dist[j], gap)¦is the new point closer?»
          return total
  """,
  idiom="""Every point is connected to every other, so there are n² edges. In such dense graphs a simple search for the minimum beats a heap with n² entries.""",
  time="O(n²)", space="O(n)", big="n rounds, each with one search for the minimum and one update over at most n points.",
  wrong=[("O(n log n)", "O(1)"), ("O(n³)", "O(n²)"), ("O(2ⁿ)", "O(n)")],
  take="Connect everything as cheaply as possible: Prim, always add the outside node with the cheapest link.",
  vis=[([[[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]]], 20, "4 + 3 + 4 + 9."), ([[[1, 1]]], 0, "One point needs no connection."), ([[[0, 0], [3, 4]]], 7, "3 + 4.")],
  hid=[("on a line", [[[0, 0], [5, 0], [1, 0], [3, 0]]]), ("square", [[[0, 0], [0, 1], [1, 0], [1, 1]]]), ("negatives", [[[-1000, -1000], [1000, 1000]]]), ("two clusters", [[[0, 0], [1, 0], [100, 0], [101, 0]]]), ("three points", [[[3, 12], [-2, 5], [-4, 1]]]), ("large input", "[[[random.randint(-10000, 10000), random.randint(-10000, 10000)] for _ in range(1000)]]")])

@viz(1584, "Growing the cheapest tree")
def _(v):
    pts = [(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]; n = 5; P = [(x / 7, 1 - y / 10) for x, y in pts]; L = [f"({x},{y})" for x, y in pts]
    D = [float("inf")] * n; D[0] = 0; src = [None] * n; out = set(range(n)); tot = 0; E = []
    v("Begin with the first point. For every other point we remember its cheapest link to the tree.", graph(L, [], "points", on=[L[0]], pos=P), arr(D, "dist"), var(total=0))
    while out:
        i = min(sorted(out), key=lambda p: D[p]); out.remove(i); tot += D[i]
        if src[i] is not None: E.append((src[i], i))
        for j in out:
            g = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
            if g < D[j]: D[j] = g; src[j] = i
        v((f"The cheapest point outside is {L[i]} at cost {D[i]}. Connect it." if src[i] is not None else f"Add {L[i]} at no cost.") + (" Then update the links of the remaining points." if out else " All points are connected."), graph(L, list(E), "points", on=[L[i]], done=[L[k] for k in range(n) if k not in out and k != i], pos=P, hot=E[-1:]), arr(D, "dist", on=[i], done=[k for k in range(n) if k not in out and k != i]), var(total=tot))

problem(787, mins=40, pre=["743"], badge="Bellman-Ford",
  tool="""**Bellman-Ford** relaxes all edges again and again. After round r you know the cheapest costs with at most r edges.
  `new = old[:]` copies a list. Without the copy, changes from this round would influence each other.""",
  warm="""
  old = [0, 5]
  same = old
  copy = old[:]
  old[1] = 9
  print(same, copy)
  """,
  swift="Swift arrays are copied on assignment. In Python you have to ask for a copy.",
  desc="""There are `n` cities, numbered from 0. `flights[i] = [from, to, price]` is a one-way flight. Return the lowest price from `src` to `dst` with at most `k` stops in between, or -1 if that is impossible.""",
  cons=["1 ≤ n ≤ 100", "0 ≤ k < n", "1 ≤ price ≤ 10,000"],
  quiz=["How many flights may a trip with at most k stops have?", "k + 1", "k", "k - 1", "A direct flight has 0 stops and 1 flight."],
  hints=["Why does plain Dijkstra not work? The cheapest way to an intermediate city may use too many stops.",
    "Work in rounds. After round r, `cost[city]` is the lowest price with at most r flights. You need k + 1 rounds, and each may only use the results of the previous one.",
    """```
    cost = infinity for all cities, 0 for src
    repeat k + 1 times:
        new = copy of cost
        for a, b, price in flights:
            new[b] = min(new[b], cost[a] + price)
        cost = new
    return cost[dst], or -1 if it is infinity
    ```
    Read from `cost`, write to `new`."""],
  brute="""
  class Solution:
      def findCheapestPrice(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
          INF = float("inf")

          def cheapest(city, left):
              if city == dst:
                  return 0
              if left == 0:
                  return INF
              return min((price + cheapest(b, left - 1) for a, b, price in flights if a == city), default=INF)

          best = cheapest(src, k + 1)
          return -1 if best == INF else best
  """, slow="Tries all routes. Their number grows exponentially with k.",
  best="""
  class Solution:
      def findCheapestPrice(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
          INF = float("inf")
          cost = [INF] * n  # lowest price to each city so far
          cost[src] = 0
          for _ in range(«k + 1¦k stops allow this many flights»):
              new = «cost[:]¦a copy, so one round adds only one flight»
              for a, b, price in flights:
                  new[b] = min(new[b], «cost[a] + price¦read from the previous round»)
              cost = «new¦the next round builds on this one»
          return «-1 if cost[dst] == INF else cost[dst]¦impossible, or the price»
  """,
  idiom="""Infinity needs no special treatment here: `INF + price` stays infinity and never wins against a real price.""",
  time="O(k · E)", space="O(n)", big="k + 1 rounds over all E flights. Copying the list adds O(n) per round.",
  wrong=[("O(E log E)", "O(n)"), ("O(n!)", "O(k)"), ("O(n + E)", "O(1)")],
  take="Cheapest path with a limited number of edges: Bellman-Ford rounds on a copy of the costs.",
  vis=[([4, [[0, 1, 100], [1, 2, 100], [2, 3, 200], [1, 3, 600]], 0, 3, 1], 700, "With one stop only 0 → 1 → 3 is allowed."), ([3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0], 500, "Only the direct flight."), ([2, [], 0, 1, 1], -1, "No flights.")],
  hid=[("more stops are cheaper", [3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1]), ("one stop too few", [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1]], 0, 3, 1]), ("start equals goal", [2, [[0, 1, 5]], 0, 0, 0]), ("order of flights is a trap", [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 50]], 0, 3, 1]), ("cycle", [3, [[0, 1, 2], [1, 0, 2], [1, 2, 9]], 0, 2, 2]), ("large input", "[60, [[i, j, random.randint(1, 10000)] for i in range(60) for j in range(60) if i != j], 0, 59, 40]")])

@viz(787, "One more flight per round")
def _(v):
    F = [(0, 1, 100), (1, 2, 100), (2, 3, 200), (1, 3, 600)]; inf = float("inf"); c = [0, inf, inf, inf]; P = [(0, .5), (.35, 0), (.65, 1), (1, .5)]
    G = lambda on, hot: graph([0, 1, 2, 3], [(a, b) for a, b, _ in F], "flights", on=on, directed=True, w=[p for *_, p in F], pos=P, hot=hot)
    v("From 0 to 3 with at most k = 1 stop, so at most 2 flights and 2 rounds.", G([0], []), arr(c, "cost"), var(k=1))
    for r in (1, 2):
        n = c[:]; used = []
        for a, b, p in F:
            if c[a] + p < n[b]: n[b] = c[a] + p; used.append((a, b))
        ch = [i for i in range(4) if n[i] != c[i]]
        v(f"Round {r}: read from the old list, write to the new one. " + ", ".join(f"city {i} now costs {n[i]}" for i in ch) + ".", G(ch, used), arr(c, "cost (old)"), arr(n, "new", on=ch), var(k=1)); c = n
    v("After 2 rounds city 3 costs 700. The way 0 → 1 → 2 → 3 costs only 400 but has 2 stops. A third round would find it.", G([3], [(0, 1), (1, 3)]), arr(c, "cost", on=[3]), var(result=700))

problem(778, mins=40, pre=["743", "200"], badge="max along a path",
  tool="""Dijkstra works for other costs than sums. If a path is as expensive as its *highest* point, use `max(cost, height)` instead of `cost + weight`.""",
  warm="""
  path = [0, 3, 1, 4, 2]
  worst = 0
  for h in path:
      worst = max(worst, h)
  print(worst, sum(path))
  """,
  swift="Nothing new here for Swift.",
  desc="""`grid[r][c]` is the height of a cell in an n × n area. The water level is t at time t. You can swim between neighbouring cells if both heights are at most t, and swimming itself takes no time. Return the earliest time at which you can get from the top left to the bottom right.""",
  cons=["1 ≤ n ≤ 50", "Every height from 0 to n² - 1 occurs exactly once"],
  quiz=["The start cell has height 3. Can the answer be smaller than 3?", "No, the start itself must be under water", "Yes, if the way is flat", "Yes, you start at time 0", "The heights of the start and the goal count as well."],
  hints=["The length of the way does not matter. What decides when a path becomes usable?",
    "A path is usable from the time of its highest cell. Look for the path whose highest cell is as low as possible: Dijkstra with max instead of plus.",
    """```
    heap = [(grid[0][0], 0, 0)]; seen = {(0, 0)}
    while heap:
        time, r, c = heappop
        if this is the goal: return time
        for each neighbour not in seen:
            add it to seen
            heappush (max(time, its height), its position)
    ```"""],
  brute="""
  class Solution:
      def swimInWater(self, grid: list[list[int]]) -> int:
          n = len(grid)
          for time in range(max(grid[0][0], grid[-1][-1]), n * n):
              seen, open_nodes = {(0, 0)}, [(0, 0)]
              while open_nodes:
                  r, c = open_nodes.pop()
                  for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      if 0 <= a < n and 0 <= b < n and (a, b) not in seen and grid[a][b] <= time:
                          seen.add((a, b))
                          open_nodes.append((a, b))
              if (n - 1, n - 1) in seen:
                  return time
  """, slow="Tries every time and searches the area from the beginning. A binary search over time would already make this fast.",
  best="""
  import heapq


  class Solution:
      def swimInWater(self, grid: list[list[int]]) -> int:
          n = len(grid)
          heap = [(«grid[0][0]¦the start must be under water», 0, 0)]  # (time needed so far, row, column)
          seen = {(0, 0)}
          while heap:
              time, r, c = «heapq.heappop(heap)¦the cell reachable earliest»
              if «r == c == n - 1¦is this the bottom right corner?»:
                  return time
              for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if 0 <= a < n and 0 <= b < n and (a, b) not in seen:
                      «seen.add((a, b))¦never add it twice»
                      heapq.heappush(heap, («max(time, grid[a][b])¦the highest point so far», a, b))
  """,
  idiom="""Here a cell may be marked when it is *added*: with max, the first way to a cell is already the best one, because we always expand the lowest cell first.""",
  time="O(n² log n)", space="O(n²)", big="n² cells enter the heap once, and each operation costs O(log n²) = O(log n).",
  wrong=[("O(n²)", "O(1)"), ("O(n⁴)", "O(n²)"), ("O(n log n)", "O(n)")],
  take="Path whose worst step should be as small as possible: Dijkstra with max instead of sum.",
  vis=[([[[0, 2], [1, 3]]], 3, "The goal has height 3."), ([[[0, 1, 2], [8, 7, 3], [6, 5, 4]]], 4, "Around the high cells."), ([[[0]]], 0, "Already there.")],
  hid=[("high start", [[[3, 2], [1, 0]]]), ("high goal", [[[0, 1, 2], [3, 4, 5], [6, 7, 8]]]), ("long detour", [[[0, 1, 2, 3], [15, 14, 13, 4], [8, 7, 6, 5], [9, 10, 11, 12]]]), ("spiral", [[[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]]), ("wall in the middle", [[[0, 8, 1], [2, 7, 3], [4, 6, 5]]]), ("large input", "(lambda x: [[x[i * 50:i * 50 + 50] for i in range(50)]])(random.sample(range(2500), 2500))")])

@viz(778, "The lowest highest point")
def _(v):
    g = [[0, 1, 2], [8, 7, 3], [6, 5, 4]]; h = [(0, 0, 0)]; seen = {(0, 0)}; done = []
    v("A path is usable from the time of its highest cell. The heap always offers the cell that is reachable earliest.", grid(g, on=[(0, 0)]), heap(["0"]))
    while h:
        t, r, c = heapq.heappop(h)
        if r == c == 2: v(f"The goal is taken from the heap with time {t}. That is the answer.", grid(g, on=[(2, 2)], done=done), heap([x[0] for x in h])); return
        done.append((r, c)); nb = []
        for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = r + x, c + y
            if 0 <= a < 3 and 0 <= b < 3 and (a, b) not in seen: seen.add((a, b)); nb.append((a, b)); heapq.heappush(h, (max(t, g[a][b]), a, b))
        v(f"Time {t}: swim to the cell with height {g[r][c]}. " + ("Its new neighbours are added with max(" + str(t) + ", height)." if nb else "It has no new neighbours."), grid(g, on=[(r, c)], dep=nb, done=done[:-1]), heap([x[0] for x in h], "heap (time)"))

problem(332, mins=45, pre=["207", "150"], badge="post-order & reverse",
  tool="""`sorted(items, reverse=True)` together with `list.pop()` hands out the *smallest* item in O(1), because pop takes from the end. This is cheaper than `pop(0)`.""",
  warm="""
  goals = sorted(["MUC", "ATL", "JFK"], reverse=True)
  print(goals)
  print(goals.pop(), goals.pop())
  print([3, 2, 1][::-1])
  """,
  swift="`popLast()` in Swift.",
  desc="""`tickets` lists flights `[from, to]`. Put them in an order in which *every* ticket is used exactly once, starting at `"JFK"`. If several orders are possible, choose the one that comes first alphabetically when compared airport by airport. A valid order always exists.""",
  cons=["1 ≤ len(tickets) ≤ 300", "Airports have three capital letters", "The same ticket may occur several times"],
  quiz=["Is it enough to always fly to the alphabetically smallest airport?", "No, you can get stuck with unused tickets", "Yes, that gives the smallest order", "Yes, if no ticket occurs twice", "The smallest goal can be a dead end that belongs at the very end of the trip."],
  hints=["If you get stuck somewhere, what does that say about this airport's place in the route?",
    "Always take the smallest available ticket and go on. When an airport has no tickets left, write it down. The places where you get stuck are written first, so the list is reversed at the end.",
    """```
    goals[from] = destinations, sorted backwards
    visit(airport):
        while goals[airport]:
            visit(goals[airport].pop())      # smallest first
        route.append(airport)                # nothing left: write it down
    visit("JFK")
    return route reversed
    ```
    This is Hierholzer's algorithm for Eulerian paths."""],
  brute="""
  class Solution:
      def findItinerary(self, tickets: list[list[str]]) -> list[str]:
          tickets = sorted(tickets)
          used = [False] * len(tickets)
          route = ["JFK"]

          def explore():
              if len(route) == len(tickets) + 1:
                  return True
              for i, (a, b) in enumerate(tickets):
                  if not used[i] and a == route[-1]:
                      used[i] = True
                      route.append(b)
                      if explore():
                          return True
                      route.pop()
                      used[i] = False
              return False

          explore()
          return route
  """, slow="Backtracking: in the worst case tries exponentially many orders.",
  best="""
  from collections import defaultdict


  class Solution:
      def findItinerary(self, tickets: list[list[str]]) -> list[str]:
          goals = defaultdict(list)
          for a, b in «sorted(tickets, reverse=True)¦alphabetically last first»:
              goals[a].append(b)  # each list ends with its smallest goal
          route = []

          def visit(airport):
              while «goals[airport]¦are there tickets left from here?»:
                  visit(«goals[airport].pop()¦use the smallest goal»)
              «route.append(airport)¦no way on, so it goes to the back of the route»

          visit("JFK")
          return «route[::-1]¦it was written from the end to the start»
  """,
  idiom="""The line `route.append` stands *after* the loop. This post-order is the whole trick: a dead end is finished first and therefore ends up last.""",
  time="O(E log E)", space="O(E)", big="Sorting the tickets dominates. Afterwards every ticket is used once.",
  wrong=[("O(2^E)", "O(E)"), ("O(E²)", "O(1)"), ("O(V + E)", "O(1)")],
  take="Use every edge exactly once: DFS that removes edges, writes nodes when stuck, then reverses.",
  vis=[([[["MUC", "LHR"], ["JFK", "MUC"], ["SFO", "SJC"], ["LHR", "SFO"]]], ["JFK", "MUC", "LHR", "SFO", "SJC"], "Only one order is possible."), ([[["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]]], ["JFK", "NRT", "JFK", "KUL"], "KUL is smaller but a dead end.")],
  hid=[("one ticket", [[["JFK", "ATL"]]]), ("same ticket twice", [[["JFK", "ATL"], ["ATL", "JFK"], ["JFK", "ATL"]]]), ("smallest of several", [[["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]]]), ("round trip", [[["JFK", "ABC"], ["ABC", "DEF"], ["DEF", "JFK"]]]), ("two loops", [[["JFK", "AAA"], ["AAA", "JFK"], ["JFK", "BBB"], ["BBB", "JFK"]]]), ("long round trips", "[[t for i in range(150) for t in (['JFK', 'A%02d' % (i % 100)], ['A%02d' % (i % 100), 'JFK'])]]")])

@viz(332, "Dead ends are written first")
def _(v):
    L = ["JFK", "KUL", "NRT"]; E = [(0, 1), (0, 2), (2, 0)]; P = [(0, .5), (1, 0), (1, 1)]; g = {"JFK": ["NRT", "KUL"], "NRT": ["JFK"]}; r = []
    def show(m, on, st_, left): v(m, graph(L, left, "unused tickets", on=[on], directed=True, pos=P), calls(st_), arr(r, "route (from the end)", on=[len(r) - 1] if r else None))
    show("Start at JFK. The smallest goal is KUL.", "JFK", ["visit(JFK)"], E)
    show("Use the ticket to KUL.", "KUL", ["visit(JFK)", "visit(KUL)"], [(0, 2), (2, 0)])
    r.append("KUL"); show("No ticket leaves KUL. A dead end can only be the last stop, so write it down first.", "KUL", ["visit(JFK)", "visit(KUL)"], [(0, 2), (2, 0)])
    show("Back at JFK there is still a ticket to NRT.", "NRT", ["visit(JFK)", "visit(NRT)"], [(2, 0)])
    show("From NRT the way leads to JFK. All tickets are used.", "JFK", ["visit(JFK)", "visit(NRT)", "visit(JFK)"], [])
    r += ["JFK", "NRT", "JFK"]; show("Each airport is written down when its call ends: JFK, NRT, JFK.", "JFK", [], [])
    v("Reversed, this gives the route.", arr(r[::-1], "route", done=range(4)))

problem(269, mins=50, pre=["210", "208"], badge="zip & for-else",
  tool="""A `for` loop can have an `else` that runs only if the loop was *not* left with `break`. This suits searches: `break` when found, `else` when nothing was found.
  `zip(a, b)` stops at the end of the shorter sequence.""",
  warm="""
  for a, b in zip("wrt", "wrf"):
      if a != b:
          print(a, "before", b)
          break
  else:
      print("no difference")
  """,
  swift="Swift has no for-else. You would use a flag or `first(where:)`.",
  desc="""`words` is a list of words in the alphabetical order of an unknown language that uses our lowercase letters. Return a string with all letters that occur, in an order that fits the list. Any fitting order is accepted. If the list contradicts itself, return `""`.""",
  cons=["1 ≤ len(words) ≤ 100", "1 ≤ word length ≤ 100"],
  quiz=["`words = [\"abc\", \"ab\"]`. What is the answer?", "\"\", because a word cannot come before its own beginning", "\"abc\"", "\"cab\"", "In every alphabetical order the shorter word comes first if it is the beginning of the longer one."],
  compare="alien",
  hints=["What do two words that stand next to each other in a dictionary tell you about single letters?",
    "Compare neighbouring words: the first position where they differ gives one rule “x before y”. The rules form a directed graph, and you need a topological order of all letters.",
    """```
    after = {letter: set() for every letter that occurs}
    for each pair of neighbouring words:
        find the first differing letters x, y: after[x].add(y)
        no difference, but the first word is longer: return ""
    count for each letter how many come before it, then Kahn's algorithm
    return the order if all letters are in it, else ""
    ```
    Use sets so that a rule that appears twice counts once."""],
  brute="""
  class Solution:
      def alienOrder(self, words: list[str]) -> str:
          rules = set()
          for a, b in zip(words, words[1:]):
              pairs = [(x, y) for x, y in zip(a, b) if x != y]
              if pairs:
                  rules.add(pairs[0])
              elif len(a) > len(b):
                  return ""
          left, order = set("".join(words)), ""
          while left:
              free = [ch for ch in left if not any(y == ch and x in left for x, y in rules)]
              if not free:
                  return ""
              order += free[0]
              left.remove(free[0])
          return order
  """, slow="Searches all rules again for each letter. With only 26 letters this is hardly noticeable.",
  best="""
  from collections import deque


  class Solution:
      def alienOrder(self, words: list[str]) -> str:
          after = «{ch: set() for word in words for ch in word}¦every letter gets an empty set»
          for first, second in «zip(words, words[1:])¦neighbouring words»:
              for x, y in zip(first, second):
                  if x != y:
                      «after[x].add(y)¦x comes before y»
                      «break¦only the first difference counts»
              else:  # no difference within the shorter length
                  if «len(first) > len(second)¦is the longer word in front?»:
                      return ""
          waiting = {ch: 0 for ch in after}
          for letters in after.values():
              for ch in letters:
                  waiting[ch] += 1
          queue = deque(ch for ch in waiting if waiting[ch] == 0)
          order = []
          while queue:
              ch = queue.popleft()
              order.append(ch)
              for nxt in after[ch]:
                  waiting[nxt] -= 1
                  if «waiting[nxt] == 0¦are all letters before it placed?»:
                      queue.append(nxt)
          return "".join(order) if «len(order) == len(after)¦do all letters have a place?» else ""
  """,
  idiom="""The dict comprehension with two `for` clauses creates an entry for each letter, including letters without any rule. This is the case most often forgotten.""",
  time="O(C)", space="O(1)", big="C is the total number of letters in all words. The graph has at most 26 nodes and 26² edges.",
  wrong=[("O(26!)", "O(26)"), ("O(n² · L)", "O(n)"), ("O(C²)", "O(C)")],
  take="Order from a sorted list: the first difference of neighbouring words is an edge; then sort topologically.",
  vis=[([["wrt", "wrf", "er", "ett", "rftt"]], "wertf", "t<f, w<e, r<t, e<r."), ([["z", "x", "z"]], "", "z before x and x before z."), ([["abc", "ab"]], "", "The longer word cannot come first.")],
  hid=[("one word", [["zyx"]]), ("two letters", [["z", "x"]]), ("same word twice", [["ab", "ab"]]), ("letters without rules", [["ab", "adc"]]), ("cycle of three", [["a", "b", "c", "a"]]), ("prefix in the right order", [["ab", "abc", "b"]]), ("complete alphabet", [["z", "y", "x", "w", "v", "u", "t", "s", "r", "q", "p", "o", "n", "m", "l", "k", "j", "i", "h", "g", "f", "e", "d", "c", "b", "a"]])])

@viz(269, "Rules from neighbours")
def _(v):
    W = ["wrt", "wrf", "er", "ett", "rftt"]; L = list("wertf"); ix = {c: i for i, c in enumerate(L)}; E = []
    for k in range(4):
        x, y = next((a, b) for a, b in zip(W[k], W[k + 1]) if a != b); E.append((ix[x], ix[y]))
        v(f"“{W[k]}” and “{W[k + 1]}” first differ at {x} and {y}. So {x} comes before {y}. Later letters tell us nothing.", arr(W, "words", on=[k, k + 1]), graph(L, list(E), "x → y: x before y", on=[x, y], directed=True, hot=[E[-1]]))
    done = []; w = {c: sum(b == ix[c] for _, b in E) for c in L}
    for c in "wertf":
        done.append(c)
        for a, b in E:
            if a == ix[c]: w[L[b]] -= 1
        v(f"No open rule stands before {c}, so it is next.", graph(L, E, "x → y: x before y", on=[c], done=done[:-1], directed=True, badge=w), arr(done, "order", on=[len(done) - 1]))
