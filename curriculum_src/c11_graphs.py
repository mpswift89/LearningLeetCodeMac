from dsl import *
from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))

problem(200, mins=30, pre=["79", "102"], badge="grid DFS",
  tool="""Characters are not numbers: `"1" == 1` is False in Python. When a grid contains strings, compare with `"1"`.
  Two loops can be written as one with `itertools.product`, but nested `for` loops are easier to read.""",
  warm="""
  grid = [["1", "0"], ["1", "1"]]
  print(grid[0][0] == 1, grid[0][0] == "1")
  print(sum(row.count("1") for row in grid))
  """,
  swift="Comparing a String with an Int does not compile in Swift. In Python it is simply False, which hides the mistake.",
  desc="""`grid` is a map of `"1"` (land) and `"0"` (water). Land cells that touch horizontally or vertically belong to the same island. Return the number of islands.""",
  cons=["1 ≤ rows, columns ≤ 300", "Everything outside the grid is water"],
  quiz=["Two land cells touch only at a corner. How many islands are they?", "2", "1", "0", "Only the four direct neighbours count, not the diagonals."],
  hints=["When you find a piece of land, how do you make sure you count its island only once?",
    "Go through all cells. At unvisited land, add 1 and sink the entire island with a depth-first search, so that its other cells are not counted later.",
    """```
    sink(r, c):
        if outside or not land: return
        grid[r][c] = "0"
        sink all four neighbours
    for every cell: if it is land: count += 1, sink it
    ```"""],
  brute="""
  class Solution:
      def numIslands(self, grid: list[list[str]]) -> int:
          rows, cols = len(grid), len(grid[0])
          label = [[r * cols + c for c in range(cols)] for r in range(rows)]
          changed = True
          while changed:
              changed = False
              for r in range(rows):
                  for c in range(cols):
                      for a, b in ((r + 1, c), (r, c + 1)):
                          if a < rows and b < cols and grid[r][c] == grid[a][b] == "1" and label[r][c] != label[a][b]:
                              label[r][c] = label[a][b] = min(label[r][c], label[a][b])
                              changed = True
          return len({label[r][c] for r in range(rows) for c in range(cols) if grid[r][c] == "1"})
  """, slow="Gives each cell a number and spreads the smaller one until nothing changes. Long islands need many rounds.",
  best="""
  class Solution:
      def numIslands(self, grid: list[list[str]]) -> int:
          rows, cols = len(grid), len(grid[0])

          def sink(r, c):  # turns a whole island into water
              if not (0 <= r < rows and 0 <= c < cols) or «grid[r][c] != "1"¦is this not land?»:
                  return
              grid[r][c] = «"0"¦mark as visited»
              sink(r + 1, c)
              sink(r - 1, c)
              «sink(r, c + 1)¦the neighbour on the right»
              sink(r, c - 1)

          islands = 0
          for r in range(rows):
              for c in range(cols):
                  if grid[r][c] == "1":
                      «islands += 1¦a new island was found»
                      «sink(r, c)¦remove it completely»
          return islands
  """,
  idiom="""Changing the input saves a `visited` set. If the grid must stay intact, use a set of `(r, c)` tuples instead. For very large islands a queue avoids deep recursion.""",
  time="O(m · n)", space="O(m · n)", big="Each cell is sunk at most once and looked at a fixed number of times. In the worst case, all land, the recursion holds every cell.",
  wrong=[("O((m · n)²)", "O(1)"), ("O(m + n)", "O(m · n)"), ("O(m · n)", "O(1)")],
  take="Counting connected areas: loop over all cells, and flood each new area so that it counts once.",
  vis=[([[list("11000"), list("11000"), list("00100"), list("00011")]], 3, "The 2 × 2 block, the single cell and the pair."), ([[["1"]]], 1, "One cell is an island."), ([[list("10"), list("01")]], 2, "Diagonal cells are not connected.")],
  hid=[("only water", [[list("00"), list("00")]]), ("only land", [[list("111"), list("111")]]), ("ring", [[list("111"), list("101"), list("111")]]), ("one row", [[list("10101")]]), ("one column", [[["1"], ["1"], ["0"], ["1"]]]), ("large, only land", "[[['1'] * 60 for _ in range(60)]]"), ("large checkerboard", "[[[str((r + c) % 2) for c in range(200)] for r in range(200)]]")])

@viz(200, "Find land, sink the island")
def _(v):
    g = [list("1100"), list("0100"), list("0001")]; n = 0; done = []
    v("Scan the cells from the top left.", grid(g, "grid"), var(islands=n))
    for r in range(3):
        for c in range(4):
            if g[r][c] != "1": continue
            n += 1; v(f"Land at ({r}, {c}) that was not visited yet: island number {n}.", grid(g, "grid", on=[(r, c)], done=done), var(islands=n))
            s = [(r, c)]
            while s:
                a, b = s.pop()
                if not (0 <= a < 3 and 0 <= b < 4) or g[a][b] != "1": continue
                g[a][b] = "0"; done.append((a, b)); nb = [(a + x, b + y) for x, y in DIRS]
                v(f"Sink ({a}, {b}) and look at its neighbours, so this island is not counted again.", grid(g, "grid", on=[(a, b)], dep=nb, done=done[:-1]), var(islands=n)); s += nb
    v(f"The scan is finished. There are {n} islands.", grid(g, "grid", done=done), var(islands=n))

problem(695, mins=25, pre=["200"], badge="recursive sums",
  tool="""A recursive function can return a count: `return 1 + area(...) + area(...)`. A long expression may span several lines if it is inside parentheses.""",
  warm="""
  def total(items):
      if not items:
          return 0
      return (items[0]
              + total(items[1:]))
  print(total([3, 4, 5]))
  """,
  swift="Python needs parentheses to continue a line; Swift does not.",
  desc="""`grid` contains 1 for land and 0 for water. The area of an island is the number of its cells connected horizontally or vertically. Return the area of the largest island, or 0 if there is no land.""",
  cons=["1 ≤ rows, columns ≤ 50"],
  quiz=["Are the values numbers or strings here?", "Numbers, so compare with 1", "Strings, as in Number of Islands", "Booleans", "This problem uses integers. Comparing with \"1\" would never be true."],
  hints=["Number of Islands visits every cell of an island. What would it have to return so that you know the size?",
    "Let the flood function return the number of cells it has sunk: 1 for itself plus what the four neighbours report.",
    """```
    area(r, c):
        if outside or grid[r][c] == 0: return 0
        grid[r][c] = 0
        return 1 + area of all four neighbours
    best = largest area(r, c) over all cells
    ```
    Calling it on water is harmless and gives 0."""],
  brute="""
  class Solution:
      def maxAreaOfIsland(self, grid: list[list[int]]) -> int:
          land = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == 1}
          best = 0
          for start in land:
              seen, open_nodes = {start}, [start]
              while open_nodes:
                  r, c = open_nodes.pop()
                  for cell in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      if cell in land and cell not in seen:
                          seen.add(cell)
                          open_nodes.append(cell)
              best = max(best, len(seen))
          return best
  """, slow="Measures the island again from each of its cells.",
  best="""
  class Solution:
      def maxAreaOfIsland(self, grid: list[list[int]]) -> int:
          rows, cols = len(grid), len(grid[0])

          def area(r, c):  # sinks the island at (r, c) and returns its size
              if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] == 0:
                  return «0¦water adds nothing»
              grid[r][c] = «0¦sink the cell, so it is counted once»
              return («1¦this cell» + area(r + 1, c) + area(r - 1, c)
                      + area(r, c + 1) + area(r, c - 1))

          return max(«area(r, c)¦size of the island found at this cell» for r in range(rows) for c in range(cols))
  """,
  idiom="""`max(... for ... for ...)` replaces two loops and a variable `best`. It works because `area` has a useful value for water as well.""",
  time="O(m · n)", space="O(m · n)", big="Each cell is sunk once. The recursion can be as large as the largest island.",
  wrong=[("O((m · n)²)", "O(m · n)"), ("O(m · n · log(m · n))", "O(1)"), ("O(m + n)", "O(1)")],
  take="Size of connected areas: a flood fill that returns 1 plus the results of its neighbours.",
  vis=[([[[1, 1, 0], [0, 1, 0], [0, 0, 1]]], 3, "The single cell bottom right is not connected."), ([[[0, 0]]], 0, "No land."), ([[[1]]], 1, "One cell.")],
  hid=[("only land", [[[1, 1], [1, 1]]]), ("only diagonal", [[[1, 0], [0, 1]]]), ("snake", [[[1, 1, 1], [0, 0, 1], [1, 1, 1]]]), ("equal islands", [[[1, 0, 1], [1, 0, 1]]]), ("one row", [[[1, 1, 0, 1, 1, 1]]]), ("50 by 50", "[[[1] * 50 for _ in range(50)]]")])

@viz(695, "Each cell reports its size")
def _(v):
    g = [[1, 1, 0], [0, 1, 0], [1, 0, 0]]; best = 0; done = []; badge = {}
    v("Every call returns how many cells it has sunk.", grid(g), var(best=0))
    def area(a, b):
        if not (0 <= a < 3 and 0 <= b < 3) or g[a][b] == 0: return 0
        g[a][b] = 0; done.append((a, b)); v(f"({a}, {b}) is land: count 1 and ask the neighbours.", grid(g, on=[(a, b)], done=done[:-1]), calls([f"area{p}" for p in done[start:]]), var(best=best))
        n = 1 + sum(area(a + x, b + y) for x, y in DIRS); v(f"({a}, {b}) returns {n}: itself and {n - 1} from its neighbours.", grid(g, on=[(a, b)], done=done), var(returned=n, best=best)); return n
    for r in range(3):
        for c in range(3):
            if g[r][c]: start = len(done); s = area(r, c); best = max(best, s); v(f"This island has {s} cell(s). The best so far is {best}.", grid(g, done=done), var(best=best))

problem(994, mins=35, pre=["200", "102"], badge="multi-source BFS",
  tool="""A queue may start with *several* entries. All of them then spread at the same speed, one round per time unit. Counting rounds gives the time.""",
  warm="""
  from collections import deque
  q, minutes = deque([0, 9]), 0
  seen = set(q)
  while len(seen) < 10:
      for _ in range(len(q)):
          x = q.popleft()
          for y in (x - 1, x + 1):
              if 0 <= y <= 9 and y not in seen:
                  seen.add(y)
                  q.append(y)
      minutes += 1
  print(minutes)
  """,
  swift="Same structure in Swift, but use a real deque or an index instead of removeFirst().",
  desc="""In `grid` 0 is an empty cell, 1 a fresh orange and 2 a rotten one. Every minute each rotten orange infects its fresh direct neighbours. Return after how many minutes no fresh orange is left, or -1 if that never happens.""",
  cons=["1 ≤ rows, columns ≤ 10"],
  quiz=["There are no fresh oranges at the start. What is the answer?", "0", "-1", "1", "Nothing has to happen, so zero minutes pass."],
  hints=["All rotten oranges infect at the same time. Which kind of search spreads evenly in all directions?",
    "Start a breadth-first search with all rotten oranges in the queue. One round is one minute. Count the fresh oranges so that you know when you are done.",
    """```
    queue = all rotten cells; fresh = number of fresh ones
    minutes = 0
    while queue and fresh:
        for every cell currently in the queue:
            infect fresh neighbours: set to 2, fresh -= 1, add to queue
        minutes += 1
    return minutes if fresh == 0 else -1
    ```
    `and fresh` prevents an extra round at the end."""],
  brute="""
  class Solution:
      def orangesRotting(self, grid: list[list[int]]) -> int:
          rows, cols, minutes = len(grid), len(grid[0]), 0
          while any(1 in row for row in grid):
              hit = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 1 and any(
                  0 <= a < rows and 0 <= b < cols and grid[a][b] == 2
                  for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))]
              if not hit:
                  return -1
              for r, c in hit:
                  grid[r][c] = 2
              minutes += 1
          return minutes
  """, slow="Scans the whole grid again every minute.",
  best="""
  from collections import deque


  class Solution:
      def orangesRotting(self, grid: list[list[int]]) -> int:
          rows, cols = len(grid), len(grid[0])
          queue, fresh = deque(), 0
          for r in range(rows):
              for c in range(cols):
                  if grid[r][c] == 2:
                      «queue.append((r, c))¦every rotten orange is a start»
                  elif grid[r][c] == 1:
                      fresh += 1
          minutes = 0
          while «queue and fresh¦can something still rot?»:
              for _ in range(«len(queue)¦everything that was rotten before this minute»):
                  r, c = queue.popleft()
                  for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      if 0 <= a < rows and 0 <= b < cols and grid[a][b] == 1:
                          grid[a][b] = «2¦it rots now»
                          «fresh -= 1¦one fewer to go»
                          queue.append((a, b))
              minutes += 1
          return «-1 if fresh else minutes¦unreachable oranges, or the time»
  """,
  idiom="""Marking a cell when it is *added* to the queue, not when it is taken out, prevents duplicates in the queue. This is true for every BFS.""",
  time="O(m · n)", space="O(m · n)", big="Each cell enters the queue at most once.",
  wrong=[("O((m · n)²)", "O(1)"), ("O(m + n)", "O(m · n)"), ("O(m · n · minutes)", "O(1)")],
  take="Something spreads from several places at once: BFS with all sources in the queue; rounds are time.",
  vis=[([[[2, 1, 1], [1, 1, 0], [0, 1, 1]]], 4, "The orange bottom right is the last."), ([[[2, 1, 1], [0, 1, 1], [1, 0, 1]]], -1, "Bottom left cannot be reached."), ([[[0, 2]]], 0, "Nothing fresh.")],
  hid=[("only fresh", [[[1]]]), ("only empty", [[[0]]]), ("two sources", [[[2, 1, 1, 1, 2]]]), ("one minute", [[[2, 1]]]), ("separated by empty cells", [[[2, 0, 1]]]), ("no rotten, many fresh", [[[1, 1], [1, 1]]]), ("10 by 10", "[[[2 if (r, c) == (0, 0) else 1 for c in range(10)] for r in range(10)]]")])

@viz(994, "Rotting in rounds")
def _(v):
    g = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]; q = [(0, 0)]; fresh = 6; t = 0
    v("The queue starts with every rotten orange (2). Six oranges are fresh.", grid(g, on=q), queue("queue", q), var(minutes=t, fresh=fresh))
    while fresh:
        nq = []
        for r, c in q:
            for x, y in DIRS:
                a, b = r + x, c + y
                if 0 <= a < 3 and 0 <= b < 3 and g[a][b] == 1: g[a][b] = 2; fresh -= 1; nq.append((a, b))
        t += 1; v(f"Minute {t}: {len(nq)} orange(s) next to rotten ones go bad. They will spread it in the next minute.", grid(g, on=nq, dep=q), queue("queue", nq), var(minutes=t, fresh=fresh)); q = nq
    v(f"No fresh orange is left after {t} minutes.", grid(g, done=[(r, c) for r in range(3) for c in range(3) if g[r][c] == 2]), var(minutes=t, fresh=0))

problem(286, mins=30, pre=["994"], badge="named constants",
  tool="""Constants are written in capitals: `INF = 2147483647`. Python does not enforce this; it is only a promise to the reader. Underscores make long numbers readable: `2_147_483_647`.""",
  warm="""
  INF = 2_147_483_647
  print(INF == 2 ** 31 - 1)
  print(INF + 1)
  """,
  swift="Python has no `let`. Capital letters only signal “do not change this”.",
  desc="""`rooms` contains -1 for a wall, 0 for a gate and 2147483647 for an empty room. Replace the number in every empty room by the distance to its nearest gate. Rooms that no gate can reach stay unchanged. Change the grid in place.""",
  cons=["1 ≤ rows, columns ≤ 250", "Steps go up, down, left or right"],
  quiz=["Why start at the gates and not at each room?", "One search then covers all rooms", "Rooms cannot be starting points", "It gives different distances", "A search from every room would walk through the grid again each time. From the gates each room is reached once, first by the nearest gate."],
  params=["json"], returns="arg0",
  hints=["If water flowed from all gates at the same time, when would it reach a room?",
    "Breadth-first search with all gates in the queue. The first visit to a room is by the shortest way, so its distance is final.",
    """```
    queue = all gates
    while queue:
        r, c = popleft
        for every neighbour (a, b) that is an empty room (INF):
            rooms[a][b] = rooms[r][c] + 1
            add it to the queue
    ```
    INF doubles as “not visited yet”. No round counter is needed because the distance is in the grid."""],
  brute="""
  class Solution:
      def wallsAndGates(self, rooms: list[list[int]]) -> None:
          rows, cols = len(rooms), len(rooms[0])

          def spread(r, c, distance):
              if 0 <= r < rows and 0 <= c < cols and rooms[r][c] >= distance:
                  rooms[r][c] = distance
                  for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      spread(a, b, distance + 1)

          for r in range(rows):
              for c in range(cols):
                  if rooms[r][c] == 0:
                      spread(r, c, 0)
  """, slow="Depth-first from every gate: long detours are written first and corrected again and again.",
  best="""
  from collections import deque


  class Solution:
      def wallsAndGates(self, rooms: list[list[int]]) -> None:
          INF = 2_147_483_647
          rows, cols = len(rooms), len(rooms[0])
          queue = deque(«(r, c) for r in range(rows) for c in range(cols) if rooms[r][c] == 0¦the positions of all gates»)
          while queue:
              r, c = «queue.popleft()¦the cell that has waited longest»
              for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if 0 <= a < rows and 0 <= b < cols and «rooms[a][b] == INF¦an empty room not visited yet?»:
                      rooms[a][b] = «rooms[r][c] + 1¦one step further than here»
                      «queue.append((a, b))¦continue from there later»
  """,
  idiom="""A generator can be passed directly to `deque(...)`. Because the grid stores the distances, there is no need for a `visited` set or a round counter.""",
  time="O(m · n)", space="O(m · n)", big="Every room is entered once.",
  wrong=[("O(gates · m · n)", "O(1)"), ("O((m · n)²)", "O(m · n)"), ("O(m · n)", "O(1)")],
  take="Distance to the nearest of many targets: search from all targets at the same time.",
  vis=[([[[2147483647, -1, 0, 2147483647], [2147483647, 2147483647, 2147483647, -1], [2147483647, -1, 2147483647, -1], [0, -1, 2147483647, 2147483647]]], [[3, -1, 0, 1], [2, 2, 1, -1], [1, -1, 2, -1], [0, -1, 3, 4]], "The room top left is 3 steps from the gate at the bottom."), ([[[0]]], [[0]], "Only a gate."), ([[[2147483647]]], [[2147483647]], "No gate, no change.")],
  hid=[("only walls", [[[-1, -1]]]), ("gates on both sides", [[[0, 2147483647, 2147483647, 2147483647, 0]]]), ("enclosed room", [[[0, -1, 2147483647], [2147483647, -1, -1]]]), ("around a wall", [[[0, -1, 2147483647], [2147483647, 2147483647, 2147483647]]]), ("two rows", [[[2147483647, 2147483647], [0, 2147483647]]]), ("large input", "[[[0 if (r, c) == (0, 0) else 2147483647 for c in range(100)] for r in range(100)]]")])

@viz(286, "Water from all gates")
def _(v):
    I = "∞"; g = [[I, -1, 0], [I, I, I], [0, -1, I]]; q = [(0, 2), (2, 0)]
    v("Both gates (0) are in the queue at the start. -1 is a wall, ∞ an empty room.", grid(g, "rooms", on=q), queue("queue", q))
    d = 0
    while q:
        nq = []
        for r, c in q:
            for x, y in DIRS:
                a, b = r + x, c + y
                if 0 <= a < 3 and 0 <= b < 3 and g[a][b] == I: g[a][b] = g[r][c] + 1; nq.append((a, b))
        d += 1
        if nq: v(f"All empty rooms next to distance {d - 1} get distance {d}. Whoever arrives first took the shortest way.", grid(g, "rooms", on=nq, dep=q), queue("queue", nq))
        q = nq
    v("The queue is empty, so every reachable room has its final distance.", grid(g, "rooms", done=[(r, c) for r in range(3) for c in range(3) if g[r][c] != -1]))

problem(417, mins=40, pre=["200", "286"], badge="set intersection",
  tool="""Sets can be combined: `a & b` contains what is in both, `a | b` what is in at least one, `a - b` what is only in a.""",
  warm="""
  a, b = {1, 2, 3}, {2, 3, 4}
  print(a & b, a | b, a - b)
  print(sorted([list(t) for t in {(1, 0), (0, 1)}]))
  """,
  swift="`a.intersection(b)`, `a.union(b)` and `a.subtracting(b)` in Swift.",
  desc="""`heights` gives the height of each cell of an island. The Pacific touches the top and left edges, the Atlantic the bottom and right edges. Rain flows to neighbouring cells that are not higher. Return all cells `[r, c]` from which water can reach *both* oceans, in any order.""",
  cons=["1 ≤ rows, columns ≤ 200"],
  quiz=["Can the cell in the top right corner always reach both oceans?", "Yes, it touches both edges", "No, only if it is high", "Only on square islands", "The top edge belongs to the Pacific and the right edge to the Atlantic."],
  compare="unordered",
  hints=["Following the water down from each cell repeats a lot of work. What if you walk uphill from the coast instead?",
    "Start at all cells on the Pacific coast and move only to neighbours of equal or greater height: these are the cells that drain into it. Do the same for the Atlantic. The answer is what both have in common.",
    """```
    climb(r, c, reached):
        add (r, c) to reached
        for each neighbour inside, not in reached, and at least as high: climb it
    pacific, atlantic = two empty sets
    climb from the top row and left column into pacific
    climb from the bottom row and right column into atlantic
    return pacific & atlantic as lists
    ```"""],
  brute="""
  class Solution:
      def pacificAtlantic(self, heights: list[list[int]]) -> list[list[int]]:
          rows, cols = len(heights), len(heights[0])
          result = []
          for sr in range(rows):
              for sc in range(cols):
                  seen, open_nodes = {(sr, sc)}, [(sr, sc)]
                  while open_nodes:
                      r, c = open_nodes.pop()
                      for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                          if 0 <= a < rows and 0 <= b < cols and (a, b) not in seen and heights[a][b] <= heights[r][c]:
                              seen.add((a, b))
                              open_nodes.append((a, b))
                  if any(r == 0 or c == 0 for r, c in seen) and any(r == rows - 1 or c == cols - 1 for r, c in seen):
                      result.append([sr, sc])
          return result
  """, slow="Follows the water from every cell separately.",
  best="""
  class Solution:
      def pacificAtlantic(self, heights: list[list[int]]) -> list[list[int]]:
          rows, cols = len(heights), len(heights[0])

          def climb(r, c, reached):
              reached.add((r, c))
              for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if (0 <= a < rows and 0 <= b < cols and (a, b) not in reached
                          and «heights[a][b] >= heights[r][c]¦is the neighbour at least as high?»):  # uphill, so water flows back to us
                      climb(a, b, reached)

          pacific, atlantic = set(), set()
          for c in range(cols):
              climb(0, c, pacific)
              climb(«rows - 1¦the bottom row», c, atlantic)
          for r in range(rows):
              climb(r, «0¦the left column», pacific)
              climb(r, cols - 1, «atlantic¦the ocean on the right»)
          return [[r, c] for r, c in «pacific & atlantic¦cells that drain into both»]
  """,
  idiom="""`&` on sets says exactly what the task says: both oceans. The set `reached` is passed as an argument, so the same function serves both searches.""",
  time="O(m · n)", space="O(m · n)", big="Each cell is reached at most once per ocean.",
  wrong=[("O((m · n)²)", "O(m · n)"), ("O(m · n · log(m · n))", "O(1)"), ("O(m + n)", "O(m + n)")],
  take="“From where can X be reached?”: search backwards from X, then intersect the results.",
  vis=[([[[1, 2, 3], [8, 9, 4], [7, 6, 5]]], [[0, 2], [1, 0], [1, 1], [1, 2], [2, 0], [2, 1], [2, 2]], "Only the 1 and the 2 cannot reach the Atlantic."), ([[[5]]], [[0, 0]], "A single cell touches both."), ([[[1, 1], [1, 1]]], [[0, 0], [0, 1], [1, 0], [1, 1]], "On level ground water flows everywhere.")],
  hid=[("one row", [[[3, 1, 2]]]), ("valley", [[[9, 9, 9], [9, 1, 9], [9, 9, 9]]]), ("mountain", [[[1, 1, 1], [1, 9, 1], [1, 1, 1]]]), ("classic", [[[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]]), ("stairs", [[[1, 2, 3], [2, 3, 4], [3, 4, 5]]]), ("larger", "[[[random.randint(0, 9) for _ in range(40)] for _ in range(40)]]")])

@viz(417, "Climbing from the coasts")
def _(v):
    h = [[1, 2, 3], [8, 9, 4], [7, 6, 5]]
    def run(starts):
        seen, q = set(starts), list(starts); layers = [sorted(seen)]
        while q:
            n = []
            for r, c in q:
                for x, y in DIRS:
                    a, b = r + x, c + y
                    if 0 <= a < 3 and 0 <= b < 3 and (a, b) not in seen and h[a][b] >= h[r][c]: seen.add((a, b)); n.append((a, b))
            if n: layers.append(n)
            q = n
        return seen, layers
    ps, as_ = [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0)], [(2, 0), (2, 1), (2, 2), (0, 2), (1, 2)]
    v("The Pacific touches the top and left edges. These cells drain into it directly.", grid(h, "heights", on=ps))
    P, L = run(ps); acc = list(ps)
    for l in L[1:]: v("Climb to neighbours that are at least as high. Their water can flow down to where we came from.", grid(h, "heights", on=l, done=acc)); acc += l
    v("The Atlantic touches the bottom and right edges.", grid(h, "heights", on=as_))
    A, L = run(as_); acc = list(as_)
    for l in L[1:]: v("Climb from there in the same way.", grid(h, "heights", on=l, done=acc)); acc += l
    v("From 1 and 2 the Atlantic is out of reach, because every way there goes uphill first.", grid(h, "heights", on=[(0, 0), (0, 1)], done=sorted(A)))
    v(f"{len(P & A)} cells were reached from both coasts. They are the answer.", grid(h, "heights", done=sorted(P & A)))

problem(130, mins=35, pre=["200", "417"], badge="three-state marking",
  tool="""A third marker makes two-step changes simple: mark temporarily first, then translate everything at the end. A dict can do the translation: `{"S": "O", "O": "X"}.get(cell, cell)`.""",
  warm="""
  change = {"S": "O", "O": "X"}
  row = ["X", "O", "S"]
  print([change.get(cell, cell) for cell in row])
  """,
  swift="`change[cell] ?? cell` in Swift.",
  desc="""`board` contains `"X"` and `"O"`. A connected group of O is captured if it is completely surrounded, meaning that none of its cells lies on the edge of the board. Turn all captured cells into X, in place.""",
  cons=["1 ≤ rows, columns ≤ 200", "Connected means horizontally or vertically"],
  quiz=["A group of O touches the edge with a single cell. What happens to it?", "Nothing, the entire group stays", "Only the edge cell stays", "The entire group is captured", "The whole connected group escapes through that one cell."],
  params=["json"], returns="arg0",
  hints=["It is hard to tell for an inner group whether it is surrounded. Which groups are certainly not surrounded?",
    "Start from the O cells on the edge and mark everything connected to them as safe. All O cells that remain are surrounded.",
    """```
    save(r, c): if inside and board[r][c] == "O":
                    board[r][c] = "S", then save the four neighbours
    call save for every cell on the edge
    for every cell: "O" -> "X", "S" -> "O"
    ```"""],
  brute="""
  class Solution:
      def solve(self, board: list[list[str]]) -> None:
          rows, cols = len(board), len(board[0])
          captured = []
          for sr in range(rows):
              for sc in range(cols):
                  if board[sr][sc] != "O":
                      continue
                  seen, open_nodes = {(sr, sc)}, [(sr, sc)]
                  while open_nodes:
                      r, c = open_nodes.pop()
                      for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                          if 0 <= a < rows and 0 <= b < cols and board[a][b] == "O" and (a, b) not in seen:
                              seen.add((a, b))
                              open_nodes.append((a, b))
                  if all(0 < r < rows - 1 and 0 < c < cols - 1 for r, c in seen):
                      captured.append((sr, sc))
          for r, c in captured:
              board[r][c] = "X"
  """, slow="Explores the whole group again for each of its cells.",
  best="""
  class Solution:
      def solve(self, board: list[list[str]]) -> None:
          rows, cols = len(board), len(board[0])

          def save(r, c):  # marks everything connected to an edge cell
              if 0 <= r < rows and 0 <= c < cols and «board[r][c] == "O"¦an O that is not marked yet?»:
                  board[r][c] = «"S"¦S for safe»
                  save(r + 1, c)
                  save(r - 1, c)
                  save(r, c + 1)
                  save(r, c - 1)

          for r in range(rows):
              save(r, 0)
              «save(r, cols - 1)¦the cell on the right edge»
          for c in range(cols):
              save(0, c)
              «save(rows - 1, c)¦the cell on the bottom edge»
          for r in range(rows):
              for c in range(cols):
                  if board[r][c] == "O":
                      board[r][c] = «"X"¦surrounded, so captured»
                  elif board[r][c] == "S":
                      board[r][c] = «"O"¦safe, so restored»
  """,
  idiom="""Solving the opposite question (who escapes?) is often easier than the one asked. `save` tests the borders itself, so callers do not have to.""",
  time="O(m · n)", space="O(m · n)", big="Each cell is marked and translated at most once.",
  wrong=[("O((m · n)²)", "O(m · n)"), ("O(m + n)", "O(1)"), ("O(m · n)", "O(1)")],
  take="What is enclosed? Mark everything reachable from the border; the rest is enclosed.",
  vis=[([[list("XXXX"), list("XOOX"), list("XXOX"), list("XOXX")]], [list("XXXX"), list("XXXX"), list("XXXX"), list("XOXX")], "The O at the bottom touches the edge."), ([[["O"]]], [["O"]], "An edge cell is never captured."), ([[list("OO"), list("OO")]], [list("OO"), list("OO")], "Everything lies on the edge.")],
  hid=[("single capture", [[list("XXX"), list("XOX"), list("XXX")]]), ("escapes through one cell", [[list("XOX"), list("XOX"), list("XXX")]]), ("long way to the edge", [[list("XXXXX"), list("XOOOX"), list("XXXOX"), list("XXXOX")]]), ("no O", [[list("XX"), list("XX")]]), ("diagonal does not help", [[list("OXX"), list("XOX"), list("XXX")]]), ("larger", "[[[random.choice('XOO') for _ in range(40)] for _ in range(40)]]")])

@viz(130, "Who escapes to the edge?")
def _(v):
    g = [list("XXXX"), list("XOOX"), list("XXOX"), list("XOXX"), list("XOOX")]
    edge = [(r, c) for r in range(5) for c in range(4) if r in (0, 4) or c in (0, 3)]
    v("Only cells on the edge can save a group. Check these first.", grid(g, "board", dep=edge))
    path = [(4, 1), (3, 1), (4, 2)]
    for k, (r, c) in enumerate(path):
        g[r][c] = "S"; v(("There is an O on the bottom edge. Mark it S for safe." if k == 0 else f"({r}, {c}) is connected to it, so it is safe as well."), grid(g, "board", on=[(r, c)], done=path[:k]))
    v("No other O is reachable from the edge. The three remaining ones are surrounded.", grid(g, "board", on=[(1, 1), (1, 2), (2, 2)], done=path))
    for r, c in ((1, 1), (1, 2), (2, 2)): g[r][c] = "X"
    for r, c in path: g[r][c] = "O"
    v("Finally translate: O becomes X, and S becomes O again.", grid(g, "board", on=[(1, 1), (1, 2), (2, 2)], done=path))

problem(133, mins=30, pre=["138", "200"], badge="memo dict in recursion",
  tool="""A dict can do two jobs in a recursion: remember results and mark what was visited. Enter the new object in the dict *before* going deeper, otherwise a cycle leads to infinite recursion.""",
  warm="""
  links = {1: [2], 2: [1]}
  seen = {}
  def walk(n):
      if n in seen:
          return
      seen[n] = True
      for m in links[n]:
          walk(m)
  walk(1)
  print(seen)
  """,
  swift="Same in Swift with a dictionary keyed by ObjectIdentifier or a Hashable class.",
  desc="""Each node of a connected, undirected graph has a value `val` and a list `neighbors`. You get one node. Build a complete copy of the graph from new nodes and return the copy of the given node.""",
  cons=["0 to 100 nodes, numbered from 1", "The test data is shown as a list of neighbour lists", "The given node may be None"],
  quiz=["Nodes 1 and 2 are neighbours of each other. What goes wrong without a dict?", "The recursion never ends", "The copy is upside down", "Nothing", "1 copies 2, 2 copies 1, and so on. The dict recognises that a node already has a copy."],
  params=["graph"], returns="graph",
  hints=["You have already copied a list with random pointers. What is new when the links can form cycles?",
    "Depth-first search with a dict old → new. If a node has a copy, return it. Otherwise create one, enter it, and then copy the neighbours.",
    """```
    copies = {}
    clone(old):
        if old in copies: return copies[old]
        new = copies[old] = Node(old.val)
        for each neighbour of old: append clone(neighbour) to new.neighbors
        return new
    return clone(node) if node else None
    ```"""],
  brute="""
  class Solution:
      def cloneGraph(self, node: Optional["Node"]) -> Optional["Node"]:
          if not node:
              return None
          old = [node]
          for n in old:
              for m in n.neighbors:
                  if not any(m is k for k in old):
                      old.append(m)
          new = [Node(n.val) for n in old]
          for i, n in enumerate(old):
              for m in n.neighbors:
                  new[i].neighbors.append(next(new[j] for j, k in enumerate(old) if k is m))
          return new[0]
  """, slow="Keeps nodes in a list and searches the list each time.",
  best="""
  class Solution:
      def cloneGraph(self, node: Optional["Node"]) -> Optional["Node"]:
          copies = {}  # old node -> new node

          def clone(old):
              if «old in copies¦does this node have a copy already?»:
                  return copies[old]
              new = Node(old.val)
              copies[old] = «new¦remember it before looking at the neighbours»  # this is what ends cycles
              for neighbor in old.neighbors:
                  new.neighbors.append(«clone(neighbor)¦the copy of the neighbour»)
              return new

          return «clone(node) if node else None¦an empty graph has no copy»
  """,
  idiom="""The dict is both the `visited` set and the map from old to new. Compare it with Copy List with Random Pointer: there two loops were enough because all nodes could be reached in order.""",
  time="O(V + E)", space="O(V)", big="Each node is copied once and each edge is followed once from each end.",
  wrong=[("O(V²)", "O(1)"), ("O(V · E)", "O(E)"), ("O(V log V)", "O(V)")],
  take="Copying a graph: DFS with a dict old → new, filled before visiting the neighbours.",
  vis=[([[[2, 4], [1, 3], [2, 4], [1, 3]]], [[2, 4], [1, 3], [2, 4], [1, 3]], "A square of four nodes."), ([[[]]], [[]], "One node without neighbours."), ([[]], [], "The empty graph.")],
  hid=[("two nodes", [[[2], [1]]]), ("triangle", [[[2, 3], [1, 3], [1, 2]]]), ("star", [[[2, 3, 4], [1], [1], [1]]]), ("chain", [[[2], [1, 3], [2, 4], [3]]]), ("two triangles joined", [[[2, 3], [1, 3], [1, 2, 4], [3, 5, 6], [4, 6], [4, 5]]]), ("complete graph", "[[[j + 1 for j in range(40) if j != i] for i in range(40)]]")])

@viz(133, "Copy first, then the neighbours")
def _(v):
    adj = {1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [1, 3]}; E = [(0, 1), (1, 2), (2, 3), (3, 0)]; L = [1, 2, 3, 4]; m = {}; ce = []
    v("The graph contains a cycle. The dict prevents running around it forever.", graph(L, E, "original"), mp("copies", m))
    def go(n, st_):
        m[n] = f"{n}′"; v(f"Create a copy of {n} and enter it at once, before looking at the neighbours.", graph(L, E, "original", on=[n], done=[x for x in m if x != n]), mp("copies", m, n), calls([f"clone({x})" for x in st_ + [n]]))
        for x in adj[n]:
            if x in m: v(f"{x}, a neighbour of {n}, already has a copy. Use it instead of starting again.", graph(L, E, "original", on=[n, x], done=list(m), hot=[(n - 1, x - 1), (x - 1, n - 1)]), mp("copies", m, x), calls([f"clone({y})" for y in st_ + [n]]))
            else: go(x, st_ + [n])
    go(1, [])
    v("All nodes and connections are copied.", graph([f"{x}′" for x in L], E, "copy", done=[f"{x}′" for x in L]), mp("copies", m))

problem(207, mins=40, pre=["133", "994"], badge="in-degree list",
  tool="""Build a graph from pairs with `defaultdict(list)` or `[[] for _ in range(n)]`. The **in-degree** of a node is the number of arrows that point to it. Nodes with in-degree 0 depend on nothing.""",
  warm="""
  n, pairs = 3, [[1, 0], [2, 1]]
  after = [[] for _ in range(n)]
  waiting = [0] * n
  for course, need in pairs:
      after[need].append(course)
      waiting[course] += 1
  print(after, waiting)
  """,
  swift="`Array(repeating: [], count: n)` is safe in Swift. In Python `[[]] * n` would share one list.",
  desc="""There are courses numbered from 0 to `numCourses - 1`. A pair `[a, b]` in `prerequisites` means that b must be finished before a. Return whether all courses can be finished.""",
  cons=["1 ≤ numCourses ≤ 2,000", "0 to 5,000 pairs, all different"],
  quiz=["`numCourses = 2` and the pairs are [1, 0] and [0, 1]. Is it possible?", "No, each waits for the other", "Yes, start with 0", "Yes, take both at once", "A cycle can never be resolved."],
  hints=["Which course can you take first? And once you have finished it, what changes for the others?",
    "Count for each course how many prerequisites are still open. Take courses with 0, lower the count of the courses behind them, and repeat. If you can take all of them, there is no cycle.",
    """```
    after[b] = courses that need b;  open[a] = number of prerequisites
    queue = all courses with open == 0
    while queue:
        take one; done += 1
        for each course behind it: open -= 1; if 0: add to queue
    return done == numCourses
    ```
    This method is called Kahn's algorithm."""],
  brute="""
  class Solution:
      def canFinish(self, numCourses: int, prerequisites: list[list[int]]) -> bool:
          finished = set()
          progress = True
          while progress:
              progress = False
              for course in range(numCourses):
                  if course not in finished and all(b in finished for a, b in prerequisites if a == course):
                      finished.add(course)
                      progress = True
          return len(finished) == numCourses
  """, slow="Goes through all pairs for every course in every round.",
  best="""
  from collections import deque


  class Solution:
      def canFinish(self, numCourses: int, prerequisites: list[list[int]]) -> bool:
          after = «[[] for _ in range(numCourses)]¦an own empty list for every course»  # after[b]: courses that need b
          waiting = [0] * numCourses  # number of open prerequisites
          for course, need in prerequisites:
              «after[need].append(course)¦course comes after need»
              waiting[course] += 1
          queue = deque(«c for c in range(numCourses) if waiting[c] == 0¦courses without prerequisites»)
          done = 0
          while queue:
              course = queue.popleft()
              done += 1
              for nxt in after[course]:
                  «waiting[nxt] -= 1¦one prerequisite is fulfilled»
                  if waiting[nxt] == 0:
                      queue.append(nxt)
          return «done == numCourses¦were all courses possible?»
  """,
  idiom="""Courses in a cycle never reach 0 and therefore never enter the queue. The count at the end reveals them without looking for the cycle itself.""",
  time="O(V + E)", space="O(V + E)", big="Each course is taken at most once and each pair is processed once.",
  wrong=[("O(V · E)", "O(V)"), ("O(V²)", "O(1)"), ("O(E log V)", "O(V)")],
  take="Dependencies: repeatedly take what has no open prerequisites; leftovers mean a cycle.",
  vis=[([2, [[1, 0]]], True, "First 0, then 1."), ([2, [[1, 0], [0, 1]]], False, "They wait for each other."), ([3, []], True, "No prerequisites.")],
  hid=[("one course", [1, []]), ("depends on itself", [1, [[0, 0]]]), ("diamond", [4, [[1, 0], [2, 0], [3, 1], [3, 2]]]), ("cycle in a separate part", [5, [[1, 0], [3, 2], [4, 3], [2, 4]]]), ("cycle of three", [3, [[0, 1], [1, 2], [2, 0]]]), ("long chain", "[2000, [[i + 1, i] for i in range(1999)]]"), ("long chain with a cycle", "[2000, [[i + 1, i] for i in range(1999)] + [[0, 1999]]]")])

def topo_visual(v, order_panel):
    n = 5; pairs = [(1, 0), (2, 0), (3, 1), (3, 2), (4, 3)]; E = [(b, a) for a, b in pairs]; P = [(0, .5), (.3, 0), (.3, 1), (.6, .5), (1, .5)]
    w = [0] * n
    for a, _ in pairs: w[a] += 1
    q, done = [0], []
    g = lambda on=None, hot=None: graph(list(range(n)), E, "an arrow b → a means b comes before a", on=on, done=done, directed=True, pos=P, badge={i: w[i] for i in range(n)}, hot=hot)
    v("The small numbers show how many prerequisites are still open. Only course 0 can start.", g([0]), queue("queue", q), *order_panel(done))
    while q:
        c = q.pop(0); done.append(c); nx = [a for a, b in pairs if b == c]
        for a in nx:
            w[a] -= 1
            if not w[a]: q.append(a)
        v(f"Take course {c}. " + (f"Course{'s' if len(nx) > 1 else ''} {' and '.join(map(str, nx))} now ha{'ve' if len(nx) > 1 else 's'} one open prerequisite fewer." if nx else "Nothing depends on it."), g([c], [(c, a) for a in nx]), queue("queue", q), *order_panel(done))

@viz(207, "Taking what is ready")
def _(v):
    topo_visual(v, lambda d: [var(done=len(d), numCourses=5)])
    v("All 5 courses were taken, so return True. In a cycle no course would ever reach 0, and the count would stay below 5.", var(done=5, numCourses=5))

problem(210, mins=25, pre=["207"], badge="topological order",
  tool="""A **topological order** lists all nodes so that every arrow points forward. In Python there is `graphlib.TopologicalSorter` for it (since 3.9), but the loop is short enough to write yourself.""",
  warm="""
  from graphlib import TopologicalSorter
  order = TopologicalSorter({"shoes": {"socks"}, "socks": set()})
  print(list(order.static_order()))
  """,
  swift="There is no counterpart in Swift's standard library.",
  desc="""Same courses and pairs as in Course Schedule: `[a, b]` means b before a. Return an order in which all courses can be taken. Any valid order is accepted. If there is none, return an empty list.""",
  cons=["1 ≤ numCourses ≤ 2,000"],
  quiz=["The courses contain a cycle. What do you return?", "[]", "The courses outside the cycle", "None", "The task asks for all courses or nothing. A partial order does not count."],
  compare="topological",
  hints=["What did you count last time? Perhaps you should write it down instead.",
    "The order in which courses leave the queue in Kahn's algorithm is already a valid order.",
    """```
    as in Course Schedule, but
        order.append(course) instead of done += 1
    return order if its length is numCourses, else []
    ```"""],
  brute="""
  class Solution:
      def findOrder(self, numCourses: int, prerequisites: list[list[int]]) -> list[int]:
          order = []
          while len(order) < numCourses:
              ready = [c for c in range(numCourses) if c not in order
                       and all(b in order for a, b in prerequisites if a == c)]
              if not ready:
                  return []
              order.append(ready[0])
          return order
  """, slow="Searches all courses and pairs again for each step.",
  best="""
  from collections import deque


  class Solution:
      def findOrder(self, numCourses: int, prerequisites: list[list[int]]) -> list[int]:
          after = [[] for _ in range(numCourses)]
          waiting = «[0] * numCourses¦number of open prerequisites per course»
          for course, need in prerequisites:
              after[need].append(course)
              waiting[course] += 1
          queue = deque(c for c in range(numCourses) if waiting[c] == 0)
          order = []
          while queue:
              course = «queue.popleft()¦a course that is ready»
              «order.append(course)¦write it down»
              for nxt in «after[course]¦courses that were waiting for it»:
                  waiting[nxt] -= 1
                  if «waiting[nxt] == 0¦is everything fulfilled now?»:
                      queue.append(nxt)
          return «order if len(order) == numCourses else []¦the order, or nothing if a cycle remains»
  """,
  idiom="""The alternative is a DFS that adds each course after all its successors and reverses the list at the end. Kahn's version finds cycles without extra states.""",
  time="O(V + E)", space="O(V + E)", big="As in Course Schedule: each course and each pair once.",
  wrong=[("O(V² · E)", "O(V)"), ("O(V log V)", "O(1)"), ("O(V!)", "O(V)")],
  take="A valid order for dependencies: note the nodes as they leave Kahn's queue.",
  vis=[([4, [[1, 0], [2, 0], [3, 1], [3, 2]]], [0, 1, 2, 3], "[0, 2, 1, 3] would be right as well."), ([2, [[0, 1], [1, 0]]], [], "A cycle."), ([1, []], [0], "One course.")],
  hid=[("reversed chain", [3, [[0, 1], [1, 2]]]), ("no pairs", [3, []]), ("separate groups", [4, [[1, 0], [3, 2]]]), ("cycle behind a start", [4, [[1, 0], [2, 1], [3, 2], [1, 3]]]), ("many into one", [5, [[4, 0], [4, 1], [4, 2], [4, 3]]]), ("long chain", "[2000, [[i, i + 1] for i in range(1999)]]")])

@viz(210, "The queue writes the order")
def _(v):
    topo_visual(v, lambda d: [arr(d, "order", on=[len(d) - 1] if d else None)])
    v("Every arrow points forward in this order. Its length equals the number of courses, so return it.", arr([0, 1, 2, 3, 4], "order", done=range(5)))

problem(323, mins=35, pre=["200", "133"], badge="Union-Find",
  tool="""**Union-Find** answers “do these two belong together?”. Every node points to a parent, and the root is the name of the group. `find` follows the parents, `union` links two roots.
  `parent = list(range(n))` makes each node its own root.""",
  warm="""
  parent = list(range(4))
  parent[1] = 0
  parent[2] = 1
  def find(x):
      while parent[x] != x:
          x = parent[x]
      return x
  print(find(2), find(3), parent)
  """,
  swift="`Array(0..<n)` corresponds to `list(range(n))`.",
  desc="""An undirected graph has `n` nodes, numbered from 0, and a list of connections `edges`. Return how many connected groups it consists of. A node without connections is a group of its own.""",
  cons=["1 ≤ n ≤ 2,000", "0 to 5,000 edges", "No edge appears twice"],
  quiz=["n = 4 and there are no edges. How many groups are there?", "4", "0", "1", "Each node stands alone."],
  hints=["Imagine all nodes standing alone at first. What does each edge do to the number of groups?",
    "Start with n groups. Each edge that connects two different groups reduces the number by one. Union-Find tells you whether they are different.",
    """```
    parent = list(range(n))
    find(x): follow parent until a node is its own parent
    groups = n
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb; groups -= 1
    return groups
    ```
    While following, `parent[x] = parent[parent[x]]` shortens the path."""],
  brute="""
  class Solution:
      def countComponents(self, n: int, edges: list[list[int]]) -> int:
          neighbors = [[] for _ in range(n)]
          for a, b in edges:
              neighbors[a].append(b)
              neighbors[b].append(a)
          seen, groups = set(), 0
          for start in range(n):
              if start not in seen:
                  groups += 1
                  open_nodes = [start]
                  while open_nodes:
                      node = open_nodes.pop()
                      if node not in seen:
                          seen.add(node)
                          open_nodes += neighbors[node]
          return groups
  """, slow="Not slower: the depth-first search from Number of Islands on a graph. Union-Find has the advantage that edges can keep arriving.",
  best="""
  class Solution:
      def countComponents(self, n: int, edges: list[list[int]]) -> int:
          parent = «list(range(n))¦every node is its own root»

          def find(x):  # the root of x's group
              while «parent[x] != x¦is x not a root yet?»:
                  parent[x] = parent[parent[x]]  # skip one level: keeps the paths short
                  x = «parent[x]¦go up one level»
              return x

          groups = n
          for a, b in edges:
              root_a, root_b = find(a), find(b)
              if «root_a != root_b¦are they in different groups?»:
                  parent[root_a] = «root_b¦link one root to the other»
                  «groups -= 1¦two groups became one»
          return groups
  """,
  idiom="""Always link the *roots*, not a and b themselves. With path shortening every find is practically O(1).""",
  time="O(n + E · α(n))", space="O(n)", big="α is the inverse Ackermann function, below 5 for every realistic n. So it is practically linear.",
  wrong=[("O(n · E)", "O(1)"), ("O(n²)", "O(n²)"), ("O(E log E)", "O(E)")],
  take="Merging groups step by step: Union-Find; each edge between two different roots removes one group.",
  vis=[([5, [[0, 1], [1, 2], [3, 4]]], 2, "0-1-2 and 3-4."), ([4, []], 4, "No connections."), ([3, [[0, 1], [1, 2], [0, 2]]], 1, "The third edge changes nothing.")],
  hid=[("one node", [1, []]), ("one edge", [2, [[1, 0]]]), ("star", [5, [[0, 1], [0, 2], [0, 3], [0, 4]]]), ("cycle plus a loner", [5, [[0, 1], [1, 2], [2, 3], [3, 0]]]), ("late join", [6, [[0, 1], [2, 3], [4, 5], [1, 2], [3, 4]]]), ("long chain", "[2000, [[i, i + 1] for i in range(1999)]]")])

def union_visual(v, n, edges, name, on_same):
    p = list(range(n)); groups = n
    def find(x):
        while p[x] != x: x = p[x]
        return x
    shown = []
    v("At the start every node is its own root and forms its own group.", graph(list(range(n)), [], "graph"), arr(p, "parent"), var(**{name: groups}))
    for a, b in edges:
        ra, rb = find(a), find(b); shown.append((a, b))
        if ra != rb:
            p[ra] = rb; groups -= 1
            v(f"Edge {a}–{b}: the roots are {ra} and {rb}, so these are two groups. Link {ra} to {rb}.", graph(list(range(n)), list(shown), "graph", on=[a, b], hot=[(a, b)]), arr(p, "parent", on=[ra]), var(**{name: groups}))
        elif on_same(v, a, b, ra, graph(list(range(n)), list(shown), "graph", on=[a, b], hot=[(a, b)]), arr(p, "parent"), groups): return
    return groups

@viz(323, "Groups that merge")
def _(v):
    def same(v, a, b, r, g, p, n): v(f"Edge {a}–{b}: both have root {r}, so they already belong together. The number of groups stays the same.", g, p, var(groups=n))
    n = union_visual(v, 5, [(0, 1), (1, 2), (0, 2), (3, 4)], "groups", same)
    v(f"All edges are processed. {n} groups remain.", graph(list(range(5)), [(0, 1), (1, 2), (0, 2), (3, 4)], "graph", done=range(5)), var(groups=n))

problem(261, mins=30, pre=["323"], badge="tree conditions",
  tool="""A graph with n nodes is a tree exactly when it has n - 1 edges *and* is connected. Two simple facts can replace a complicated search.
  An early `return` for the easy test keeps the rest of the code simple.""",
  warm="""
  def could_be_tree(n, edges):
      return len(edges) == n - 1
  print(could_be_tree(3, [[0, 1], [1, 2]]))
  print(could_be_tree(3, [[0, 1], [1, 2], [2, 0]]))
  """,
  swift="Nothing new here for Swift.",
  desc="""You get `n` nodes, numbered from 0, and a list of undirected `edges`. Return whether together they form a tree: everything is connected and there is no cycle.""",
  cons=["1 ≤ n ≤ 2,000", "No edge twice, no edge from a node to itself"],
  quiz=["n = 4 with the edges 0-1, 1-2, 2-0. There are n - 1 edges. Is it a tree?", "No, there is a cycle and node 3 is alone", "Yes, the number of edges is right", "Yes, 0, 1 and 2 are connected", "The number alone is not enough. Either connectedness or the absence of cycles must be checked as well."],
  hints=["How many edges does a tree with n nodes have? What does one edge more or less mean?",
    "If there are not exactly n - 1 edges, the answer is False. Otherwise it is enough to check that no edge closes a cycle, which Union-Find can do.",
    """```
    if len(edges) != n - 1: return False
    for a, b in edges:
        if find(a) == find(b): return False      # cycle
        link the roots
    return True
    ```
    n - 1 edges without a cycle always connect everything."""],
  brute="""
  class Solution:
      def validTree(self, n: int, edges: list[list[int]]) -> bool:
          neighbors = {i: set() for i in range(n)}
          for a, b in edges:
              neighbors[a].add(b)
              neighbors[b].add(a)
          seen = set()

          def visit(node, parent):
              seen.add(node)
              return all(m == parent or (m not in seen and visit(m, node)) for m in neighbors[node])

          return visit(0, -1) and len(seen) == n
  """, slow="Not slower: a DFS that reports every visited neighbour except the parent as a cycle. The parent is easily forgotten.",
  best="""
  class Solution:
      def validTree(self, n: int, edges: list[list[int]]) -> bool:
          if «len(edges) != n - 1¦too few or too many edges for a tree?»:
              return False
          parent = list(range(n))

          def find(x):
              while parent[x] != x:
                  parent[x] = «parent[parent[x]]¦shorten the path»
                  x = parent[x]
              return x

          for a, b in edges:
              root_a, root_b = «find(a), find(b)¦the roots of both ends»
              if «root_a == root_b¦are they already connected?»:
                  return False  # this edge closes a cycle
              «parent[root_a] = root_b¦join the two groups»
          return True  # n - 1 edges without a cycle connect all nodes
  """,
  idiom="""After the first line, connected and cycle-free mean the same thing, so only one of them has to be tested.""",
  time="O(n · α(n))", space="O(n)", big="At most n - 1 edges are examined, each practically in O(1).",
  wrong=[("O(n²)", "O(1)"), ("O(n · E)", "O(E)"), ("O(2ⁿ)", "O(n)")],
  take="Is it a tree? Exactly n - 1 edges, and no edge joins two nodes that are already connected.",
  vis=[([5, [[0, 1], [0, 2], [0, 3], [1, 4]]], True, "Four edges, all connected."), ([4, [[0, 1], [1, 2], [2, 0]]], False, "A cycle, and 3 is alone."), ([1, []], True, "A single node is a tree.")],
  hid=[("two loners", [2, []]), ("one edge", [2, [[0, 1]]]), ("one edge too many", [3, [[0, 1], [1, 2], [2, 0]]]), ("two parts", [4, [[0, 1], [2, 3]]]), ("cycle and a separate pair", [5, [[0, 1], [1, 2], [2, 0], [3, 4]]]), ("long chain", "[2000, [[i, i + 1] for i in range(1999)]]"), ("large star", "[2000, [[0, i] for i in range(1, 2000)]]")])

@viz(261, "No edge may close a cycle")
def _(v):
    v("5 nodes and 4 edges: the number is right. Now check that no edge closes a cycle.", graph(list(range(5)), [(0, 1), (0, 2), (1, 2), (3, 4)], "graph"), var(edges=4, needed=4))
    def same(v, a, b, r, g, p, n): v(f"Edge {a}–{b}: both already have root {r}. This edge closes a cycle, so return False. It also means that some other part stays unconnected.", g, p, var(groups=n)); return True
    union_visual(v, 5, [(0, 1), (0, 2), (1, 2), (3, 4)], "groups", same)

problem(684, mins=25, pre=["323", "261"], badge="reusing a pattern",
  tool="""When nodes are numbered from 1, make the list one longer: `parent = list(range(n + 1))`. Index 0 then stays unused, and you save every `- 1`.""",
  warm="""
  n = 3
  parent = list(range(n + 1))
  print(parent, len(parent))
  """,
  swift="Same in Swift: `Array(0...n)`.",
  desc="""A tree with nodes numbered from 1 to n got one extra edge, so it now contains a cycle. `edges` lists all n edges. Return the edge that can be removed so that a tree remains. If several are possible, return the one that comes last in the list.""",
  cons=["3 ≤ n ≤ 1,000", "Exactly one edge is too many"],
  quiz=["Why does the first edge that closes a cycle also come last in the list among all candidates?", "All other edges of the cycle came before it", "The list is sorted", "It is always the last edge of the list", "A cycle is closed by whichever of its edges is read last."],
  hints=["Add the edges one after another. At which moment does the cycle appear?",
    "Use Union-Find. The first edge whose two ends already have the same root is the superfluous one.",
    """```
    parent = list(range(n + 1))
    for a, b in edges:
        if find(a) == find(b): return [a, b]
        link the roots
    ```"""],
  brute="""
  class Solution:
      def findRedundantConnection(self, edges: list[list[int]]) -> list[int]:
          n = len(edges)
          for skip in range(n - 1, -1, -1):
              neighbors = {i: [] for i in range(1, n + 1)}
              for i, (a, b) in enumerate(edges):
                  if i != skip:
                      neighbors[a].append(b)
                      neighbors[b].append(a)
              seen, open_nodes = {1}, [1]
              while open_nodes:
                  for m in neighbors[open_nodes.pop()]:
                      if m not in seen:
                          seen.add(m)
                          open_nodes.append(m)
              if len(seen) == n:
                  return edges[skip]
  """, slow="Removes each edge in turn, starting from the back, and checks whether everything is still connected.",
  best="""
  class Solution:
      def findRedundantConnection(self, edges: list[list[int]]) -> list[int]:
          parent = «list(range(len(edges) + 1))¦one place per node, index 0 unused»

          def find(x):
              while «parent[x] != x¦is this not a root?»:
                  parent[x] = parent[parent[x]]
                  x = parent[x]
              return x

          for a, b in edges:
              root_a, root_b = find(a), find(b)
              if «root_a == root_b¦were they already connected?»:
                  return «[a, b]¦this edge closes the cycle»
              parent[root_a] = «root_b¦join the groups»
  """,
  idiom="""The function has no `return` at the end because the task guarantees a result. Otherwise Python would return None.""",
  time="O(n · α(n))", space="O(n)", big="Each edge needs two finds, which are practically O(1).",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n³)", "O(n)")],
  take="Which edge closes a cycle? The first whose ends already share a root in Union-Find.",
  vis=[([[[1, 2], [1, 3], [2, 3]]], [2, 3], "Before it, 2 and 3 were already connected through 1."), ([[[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]], [1, 4], "The edge to 5 is not part of the cycle.")],
  hid=[("cycle closes last", [[[1, 2], [2, 3], [3, 1]]]), ("cycle in the middle", [[[2, 3], [3, 4], [4, 2], [1, 2]]]), ("two parts meet first", [[[1, 2], [3, 4], [2, 3], [4, 1]]]), ("large numbers first", [[[5, 4], [4, 3], [3, 5], [1, 2], [2, 3]]]), ("star with a cross edge", [[[1, 2], [1, 3], [1, 4], [3, 4]]]), ("large cycle", "[[[i, i + 1] for i in range(1, 1000)] + [[1000, 1]]]")])

@viz(684, "The edge that closes the circle")
def _(v):
    E = [(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]; L = [1, 2, 3, 4, 5]; p = list(range(6)); s = []
    def find(x):
        while p[x] != x: x = p[x]
        return x
    v("Add the edges in the given order and watch for the first one that connects nothing new.", graph(L, [], "graph"), arr(p, "parent (index 0 unused)"))
    for a, b in E:
        ra, rb = find(a), find(b); s.append((a - 1, b - 1))
        if ra == rb: v(f"Edge {a}–{b}: both ends already have root {ra}. Without this edge everything stays connected, so return [{a}, {b}].", graph(L, list(s), "graph", on=[a, b], hot=[(a - 1, b - 1)]), arr(p, "parent (index 0 unused)")); return
        p[ra] = rb; v(f"Edge {a}–{b}: different roots {ra} and {rb}, so it is needed. Join them.", graph(L, list(s), "graph", on=[a, b], hot=[(a - 1, b - 1)]), arr(p, "parent (index 0 unused)", on=[ra]))

problem(127, mins=50, pre=["994", "211"], badge="string.ascii_lowercase",
  tool="""`string.ascii_lowercase` is `"abc…xyz"`. Replace the letter at position i with `word[:i] + ch + word[i + 1:]`, because strings cannot be changed in place.""",
  warm="""
  from string import ascii_lowercase
  word, i = "hot", 1
  print(word[:i] + "a" + word[i + 1:])
  print(ascii_lowercase[:5], len(ascii_lowercase))
  """,
  swift="In Swift you would convert to an Array of Characters first. In Python slicing is the usual way.",
  desc="""Turn `beginWord` into `endWord` by changing exactly one letter per step. Every word after the first must be in `wordList`. Return how many words the *shortest* such sequence has, including both ends, or 0 if there is none.""",
  cons=["1 ≤ word length ≤ 10", "Up to 5,000 words, all of equal length", "beginWord does not have to be in the list"],
  quiz=["endWord is not in wordList. What is the answer?", "0", "1", "The length of the list", "The last word must be in the list too, so the target can never be reached."],
  hints=["Think of words as nodes. Two are connected if they differ in one letter. What is asked for then?",
    "Shortest path without weights: breadth-first search. Generate the neighbours of a word by trying all 26 letters at each position and checking whether the result is in the set of words.",
    """```
    words = set(wordList); if endWord is missing: return 0
    queue = [(beginWord, 1)]
    while queue:
        word, steps = popleft
        if word == endWord: return steps
        for each position i, for each letter ch:
            candidate = word with ch at position i
            if candidate in words: remove it from words, add (candidate, steps + 1)
    return 0
    ```
    Removing a word from the set marks it as visited."""],
  brute="""
  class Solution:
      def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
          level, left, steps = [beginWord], list(wordList), 1
          while level:
              if endWord in level:
                  return steps
              nxt = [w for w in left if any(sum(a != b for a, b in zip(w, x)) == 1 for x in level)]
              left = [w for w in left if w not in nxt]
              level, steps = nxt, steps + 1
          return 0
  """, slow="Compares every remaining word with every word of the current level.",
  best="""
  from collections import deque
  from string import ascii_lowercase


  class Solution:
      def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
          words = «set(wordList)¦fast lookup for words»  # also serves as "not visited yet"
          if «endWord not in words¦can the goal be reached at all?»:
              return 0
          queue = deque([(beginWord, 1)])
          while queue:
              word, steps = queue.popleft()
              if word == endWord:
                  return «steps¦the first arrival is the shortest»
              for i in range(len(word)):
                  for ch in ascii_lowercase:
                      candidate = «word[:i] + ch + word[i + 1:]¦the word with ch at position i»
                      if candidate in words:
                          «words.remove(candidate)¦mark it as visited»
                          queue.append((candidate, «steps + 1¦one word longer»))
          return 0
  """,
  idiom="""Generating 26 · L candidates looks wasteful but is far cheaper than comparing 5,000 words. The number of steps travels in the queue as part of a tuple.""",
  time="O(n · L² · 26)", space="O(n · L)", big="Each of n words is processed once. For each of L positions 26 candidates are built, each in O(L).",
  wrong=[("O(n² · L)", "O(1)"), ("O(26^L)", "O(L)"), ("O(n log n)", "O(n)")],
  take="Fewest changes from A to B: states are nodes, one change is an edge, use BFS.",
  vis=[(["hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]], 5, "hit → hot → dot → dog → cog."), (["hit", "cog", ["hot", "dot", "dog"]], 0, "cog is not in the list."), (["a", "c", ["a", "b", "c"]], 2, "Direct change.")],
  hid=[("dead end", ["aaa", "bbb", ["aab", "bbb"]]), ("shorter of two ways", ["red", "tax", ["ted", "tex", "red", "tax", "tad", "den", "rex", "pee"]]), ("start is in the list", ["ab", "cb", ["ab", "cb"]]), ("empty of neighbours", ["abc", "xyz", ["xyz"]]), ("detour needed", ["cat", "dog", ["cot", "cog", "dog", "dot", "bat"]]), ("larger", "['aaaa', 'zzzz', [''.join(c) for c in __import__('itertools').product('amz', repeat=4)]]")])

@viz(127, "Words as a graph")
def _(v):
    W = ["hit", "hot", "dot", "lot", "dog", "log", "cog"]; P = [(0, .5), (.25, .5), (.5, 0), (.5, 1), (.75, 0), (.75, 1), (1, .5)]
    E = [(a, b) for a in range(7) for b in range(a + 1, 7) if sum(x != y for x, y in zip(W[a], W[b])) == 1]
    q, seen, step, dist = [0], {0}, 1, {"hit": 1}
    v("Two words are connected if they differ in exactly one letter. We look for the shortest way from hit to cog.", graph(W, E, "words", on=["hit"], pos=P, badge=dist), queue("queue", ["hit"]))
    while 6 not in q:
        n = []
        for x in q:
            for a, b in E:
                y = b if a == x else a if b == x else None
                if y is not None and y not in seen: seen.add(y); n.append(y)
        step += 1
        for y in n: dist[W[y]] = step
        v(f"From {', '.join(W[x] for x in q)} one change leads to {', '.join(W[y] for y in n)}. These words are number {step} in the sequence.", graph(W, E, "words", on=[W[y] for y in n], done=[W[x] for x in seen if x not in n], pos=P, badge=dist), queue("queue", [W[y] for y in n])); q = n
    v(f"cog is reached. The shortest sequence has {step} words, for example hit → hot → dot → dog → cog.", graph(W, E, "words", done=["hit", "hot", "dot", "dog", "cog"], pos=P, badge=dist, hot=[(0, 1), (1, 2), (2, 4), (4, 6)]))
