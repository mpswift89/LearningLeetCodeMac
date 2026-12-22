from dsl import *

T1 = [3, 9, 20, None, None, 15, 7]


def kids(level):
    """value -> (left, right) for a level-order list with unique values."""
    out, q, i = {}, [level[0]], 1
    while q:
        n = q.pop(0); pair = []
        for _ in range(2):
            c = level[i] if i < len(level) else None; i += 1; pair.append(c)
            if c is not None: q.append(c)
        out[n] = tuple(pair)
    return out


problem(104, mins=20, pre=["Primer 9: Recursion"], badge="recursion",
  tool="""A recursive function calls itself on a smaller input and stops at a **base case**. For trees the base case is nearly always an empty subtree: `if root is None: return 0`.
  Inside a class the recursive call needs `self.`.""",
  warm="""
  def count(node):
      if node is None:
          return 0
      return 1 + count(node.left) + count(node.right)
  print(count(TreeNode(1, TreeNode(2), TreeNode(3))))
  print(count(None))
  """,
  swift="Same idea as in Swift. Python stops at about 1,000 nested calls by default, while Swift crashes when the stack is full.",
  desc="""`root` is the top node of a binary tree. Return its depth: how many nodes lie on the longest path from the root down to a leaf.""",
  cons=["0 to 10,000 nodes", "An empty tree has depth 0"],
  quiz=["What is the depth of a tree that consists only of the root?", "1", "0", "2", "Depth counts nodes, not edges. The root alone makes a path of one node."],
  params=["tree"],
  hints=["If your left subtree told you its depth and the right subtree told you its depth, what would you answer?",
    "The depth of a node is 1 plus the larger depth of its two children. An empty subtree has depth 0.",
    """```
    depth(node):
        if node is None: return 0
        return 1 + max(depth(left), depth(right))
    ```
    In the class: `self.maxDepth(root.left)`."""],
  brute="""
  class Solution:
      def maxDepth(self, root: Optional[TreeNode]) -> int:
          depth, level = 0, [root] if root else []
          while level:
              depth += 1
              level = [c for node in level for c in (node.left, node.right) if c]
          return depth
  """, slow="Not slower: it counts levels one by one. It is longer, but it cannot hit the recursion limit.",
  best="""
  class Solution:
      def maxDepth(self, root: Optional[TreeNode]) -> int:
          if «root is None¦is this an empty subtree?»:
              return «0¦depth of nothing»
          left = «self.maxDepth(root.left)¦ask the left child for its depth»  # the method calls itself
          right = self.maxDepth(root.right)
          return «1 + max(left, right)¦this node plus the deeper side»
  """,
  idiom="""Trust the recursive call: assume it returns the right answer for the smaller tree, and only write how to combine the two answers.""",
  time="O(n)", space="O(h)", big="Every node is visited once. The call stack is as deep as the height h: log n for a balanced tree, n for a chain.",
  wrong=[("O(log n)", "O(1)"), ("O(n)", "O(1)"), ("O(n²)", "O(n)")],
  take="Tree question whose answer comes from both children: base case None, then combine left and right.",
  vis=[([T1], 3, "3 → 20 → 15 is one longest path."), ([[1, None, 2]], 2, "Only a right child."), ([[]], 0, "Empty tree.")],
  hid=[("single node", [[5]]), ("left chain", [[1, 2, None, 3, None, 4]]), ("complete tree", [[1, 2, 3, 4, 5, 6, 7]]), ("deeper on the left", [[1, 2, 3, 4, None, None, None, 5]]), ("equal values", [[1, 1, 1]]), ("deep chain", "[[0] + [x for i in range(1, 900) for x in (i, None)]]")])

@viz(104, "Answers travel upwards")
def _(v):
    k = kids(T1); d, st_ = {}, []
    def go(n):
        st_.append(f"maxDepth({n})")
        v(f"Call maxDepth({n}). Ask both children first." if any(c is not None for c in k[n]) else f"{n} is a leaf. Both children are None and return 0.", tree(T1, on=[n], done=d, badge=d), calls(st_))
        for c in k[n]:
            if c is not None: go(c)
        l, r = (d.get(c, 0) for c in k[n]); d[n] = 1 + max(l, r)
        v(f"{n} returns 1 + max({l}, {r}) = {d[n]}.", tree(T1, on=[n], done=d, badge=d), calls(st_)); st_.pop()
    go(3)

problem(226, mins=20, pre=["104"], badge="swap without temp",
  tool="""Attributes can be swapped like variables: `node.left, node.right = node.right, node.left`.
  Objects are passed as references, so changing `node.left` in a function changes the real tree.""",
  warm="""
  root = TreeNode(1, TreeNode(2), TreeNode(3))
  root.left, root.right = root.right, root.left
  print(root.left.val, root.right.val)
  """,
  swift="Like `swap(&a, &b)`. TreeNode is a class in both languages, so it is shared, not copied.",
  desc="""Mirror a binary tree: at every node, the left and right subtree change places. Return the root.""",
  cons=["0 to 100 nodes"],
  quiz=["Is it enough to swap the two children of the root?", "No, every node below must be swapped too", "Yes, the rest follows", "Only if the tree is balanced", "Swapping at the root moves whole subtrees, but their insides still have the old orientation."],
  params=["tree"], returns="tree",
  hints=["What does a mirror do to the root? And then to each half?",
    "Swap the two children of a node, then do the same for each child. Stop at None.",
    """```
    if root is None: return None
    swap root.left and root.right
    invert the left subtree
    invert the right subtree
    return root
    ```
    The order (swap first or recurse first) does not matter."""],
  brute="""
  class Solution:
      def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
          if not root:
              return None
          return TreeNode(root.val, self.invertTree(root.right), self.invertTree(root.left))
  """, slow="Same time, but builds a second tree of n new nodes.",
  best="""
  class Solution:
      def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
          if not root:  # None is falsy
              return «None¦an empty tree stays empty»
          «root.left, root.right = root.right, root.left¦swap the two children»
          self.invertTree(root.left)  # changes the subtree in place
          «self.invertTree(root.right)¦mirror the other subtree as well»
          return root
  """,
  idiom="""The return values of the recursive calls are ignored because the tree is changed in place. Only the first caller needs the returned root.""",
  time="O(n)", space="O(h)", big="One swap per node. The call stack is as deep as the tree.",
  wrong=[("O(n log n)", "O(1)"), ("O(log n)", "O(h)"), ("O(n²)", "O(h)")],
  take="Change every node of a tree: do the work at one node, then recurse into both children.",
  vis=[([[4, 2, 7, 1, 3, 6, 9]], [4, 7, 2, 9, 6, 3, 1], "Every level is reversed."), ([[2, 1]], [2, None, 1], "A left child becomes a right child."), ([[]], [], "Empty tree.")],
  hid=[("single", [[1]]), ("chain changes side", [[1, 2, None, 3]]), ("symmetric", [[1, 2, 2]]), ("uneven", [[5, 3, 8, None, 4, 7]]), ("negatives", [[0, -1, 1, -2]]), ("100 nodes", "[list(range(100))]")])

@viz(226, "Swap, then go down")
def _(v):
    t = {4: [2, 7], 2: [1, 3], 7: [6, 9], 1: [None] * 2, 3: [None] * 2, 6: [None] * 2, 9: [None] * 2}; done = []
    def lv():
        out, q = [], [4]
        while q:
            n = q.pop(0); out.append(n)
            if n is not None: q += t[n]
        while out[-1] is None: out.pop()
        return out
    v("Start at the root.", tree(lv(), on=[4]))
    def go(n):
        if t[n] == [None, None]: done.append(n); return
        a, b = t[n]; t[n] = [b, a]
        v(f"Swap the children of {n}: {a} and {b} change places together with everything below them.", tree(lv(), on=[n, a, b], done=done)); done.append(n)
        for c in t[n]: go(c)
    go(4)
    v("Leaves have nothing to swap. The whole tree is mirrored.", tree(lv(), done=t))

problem(100, mins=20, pre=["104"], badge="and / or results",
  tool="""`a and b` stops at the first falsy value, so `p and q and p.val == q.val` never reads `.val` of None.
  Careful: `and` returns one of its operands, not always True or False. `None and x` is None.""",
  warm="""
  p, q = TreeNode(1), None
  print(p and q)
  print(p is not None and q is not None)
  print(1 and 2, 0 and 2)
  """,
  swift="In Swift `&&` always produces a Bool. In Python the result is the last operand that was looked at.",
  desc="""You get the roots of two binary trees. Return `True` if both have the same shape and the same value at every position.""",
  cons=["0 to 100 nodes each"],
  quiz=["Tree A has 1 with left child 2. Tree B has 1 with *right* child 2. Are they the same?", "No, the shape differs", "Yes, they contain the same values", "Yes, both have depth 2", "Position matters. A list of the values alone would not show the difference."],
  params=["tree", "tree"],
  hints=["Compare the two roots. If they agree, what is left to compare?",
    "Walk both trees at the same time. Both empty: equal. Only one empty, or different values: not equal. Otherwise compare left with left and right with right.",
    """```
    if both are None: return True
    if one is None or the values differ: return False
    return same(p.left, q.left) and same(p.right, q.right)
    ```
    The second test must come after the first one."""],
  brute="""
  class Solution:
      def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
          def text(node):
              return f"({node.val}{text(node.left)}{text(node.right)})" if node else "-"

          return text(p) == text(q)
  """, slow="Turns both trees into complete strings before comparing, even if the roots already differ.",
  best="""
  class Solution:
      def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
          if «not p and not q¦are both empty?»:
              return True
          if «not p or not q or p.val != q.val¦only one empty, or different values?»:  # stops before reading None.val
              return False
          return «self.isSameTree(p.left, q.left)¦compare the left subtrees» and self.isSameTree(p.right, q.right)
  """,
  idiom="""Because `and` stops early, the right subtrees are not visited at all when the left ones differ.""",
  time="O(n)", space="O(h)", big="At most every node of the smaller tree is compared once.",
  wrong=[("O(n²)", "O(h)"), ("O(n log n)", "O(n)"), ("O(log n)", "O(1)")],
  take="Comparing two trees: walk both in step; both None is equal, one None is not.",
  vis=[([[1, 2, 3], [1, 2, 3]], True, "Same shape and values."), ([[1, 2], [1, None, 2]], False, "The child is on different sides."), ([[], []], True, "Two empty trees are equal.")],
  hid=[("one empty", [[1], []]), ("different root", [[1], [2]]), ("deep difference", [[1, 2, 3, 4], [1, 2, 3, 5]]), ("children exchanged", [[1, 2, 1], [1, 1, 2]]), ("extra node", [[1, 2, 3], [1, 2, 3, None, 4]]), ("larger equal", "[list(range(100)), list(range(100))]"), ("negatives", [[0, -5], [0, -5]])])

@viz(100, "Walking two trees in step")
def _(v):
    a, b = [1, 2, 3, 4, None, None, 6], [1, 2, 3, 4, None, None, 7]; done = []
    for x, y, m in ((1, 1, "Both roots are 1. Continue with the left children."), (2, 2, "2 and 2 match. Go further left."), (4, 4, "4 and 4 match. Below them all four children are empty, which is also equal."), (3, 3, "The left sides are equal, so now the right children: 3 and 3 match."), (6, 7, "6 and 7 differ. Return False, and `and` passes it all the way up.")):
        v(m, tree(a, "p", on=[x], done=done), tree(b, "q", on=[y], done=done)); done.append(x)

problem(110, mins=30, pre=["104"], badge="sentinel return value",
  tool="""A function can report "something is wrong" with a special value that can never be a real result, for example -1 where heights are always ≥ 0. Such a value is called a sentinel.
  `abs(x)` gives the distance from zero.""",
  warm="""
  def height_or_fail(h):
      return -1 if h > 3 else h
  for h in (2, 5):
      r = height_or_fail(h)
      print("bad" if r == -1 else r)
  print(abs(2 - 5))
  """,
  swift="In Swift you would return an optional or throw. Python code often uses None or -1.",
  desc="""A tree is balanced when, at *every* node, the depths of the left and right subtree differ by at most 1. Return whether the given tree is balanced.""",
  cons=["0 to 5,000 nodes"],
  quiz=["The root's subtrees are both 3 deep. Is the tree certainly balanced?", "No, a node further down may be unbalanced", "Yes, the root decides", "Yes, if there are more than 7 nodes", "The rule applies at every node. Two long chains of equal length are not balanced."],
  params=["tree"],
  hints=["Computing the depth for every node again and again repeats work. While computing depths once, could you notice an imbalance on the way?",
    "Write a helper that returns the height of a subtree, or -1 if something inside it is unbalanced. The -1 then travels up to the root.",
    """```
    height(node):
        None -> 0
        left = height(node.left);  if -1: return -1
        right = height(node.right); if -1: return -1
        if they differ by more than 1: return -1
        return 1 + max(left, right)
    answer: height(root) is not -1
    ```"""],
  brute="""
  class Solution:
      def isBalanced(self, root: Optional[TreeNode]) -> bool:
          def depth(node):
              return 1 + max(depth(node.left), depth(node.right)) if node else 0

          if not root:
              return True
          if abs(depth(root.left) - depth(root.right)) > 1:
              return False
          return self.isBalanced(root.left) and self.isBalanced(root.right)
  """, slow="Measures the same subtrees again at every level: up to O(n²).",
  best="""
  class Solution:
      def isBalanced(self, root: Optional[TreeNode]) -> bool:
          def height(node):  # real height, or -1 for "unbalanced somewhere below"
              if not node:
                  return 0
              left = height(node.left)
              right = height(node.right)
              if «left == -1 or right == -1¦did a child report a problem?»:
                  return -1  # pass the bad news upwards
              if «abs(left - right) > 1¦is this node itself unbalanced?»:
                  return «-1¦the signal for unbalanced»
              return «1 + max(left, right)¦the real height»

          return «height(root) != -1¦balanced means no problem was reported»
  """,
  idiom="""One function answers two questions (how tall, and is it fine) through one return value. This replaces a second traversal.""",
  time="O(n)", space="O(h)", big="Each node's height is computed once, from the bottom up.",
  wrong=[("O(n²)", "O(h)"), ("O(n log n)", "O(1)"), ("O(log n)", "O(h)")],
  take="Check a property at every node while computing heights: return -1 to signal failure upwards.",
  vis=[([T1], True, "Depths 1 and 2 at the root differ by 1."), ([[1, 2, 2, 3, 3, None, None, 4, 4]], False, "On the left 3 levels, on the right 1."), ([[]], True, "An empty tree is balanced.")],
  hid=[("single", [[1]]), ("two-node chain", [[1, 2]]), ("three-node chain", [[1, 2, None, 3]]), ("two equal chains", [[1, 2, 2, 3, None, None, 3, 4, None, None, 4]]), ("complete", [[1, 2, 3, 4, 5, 6, 7]]), ("problem deep down", [[1, 2, 3, 4, 5, 6, None, 8, None, None, None, None, None, 9]]), ("large balanced", "[list(range(4095))]")])

@viz(110, "Heights with an alarm value")
def _(v):
    t = [1, 2, 3, 4, None, None, None, 5]; k = kids(t); h = {}
    def go(n):
        for c in k[n]:
            if c is not None: go(c)
        l, r = (h.get(c, 0) for c in k[n])
        if -1 in (l, r): h[n] = -1; m = f"A child of {n} reported -1, so {n} passes -1 on without further checks."
        elif abs(l - r) > 1: h[n] = -1; m = f"At {n} the heights are {l} and {r}. They differ by {abs(l - r)}, so return -1 for “unbalanced”."
        else: h[n] = 1 + max(l, r); m = f"At {n} the heights are {l} and {r}. That is fine, so return {h[n]}."
        v(m, tree(t, on=[n], done=h, badge=h))
    go(1)

problem(543, mins=30, pre=["104", "110"], badge="nonlocal",
  tool="""A nested function may *read* outer variables freely. To *assign* to one, declare it with `nonlocal name` first. Otherwise Python creates a new local variable.""",
  warm="""
  def outer():
      best = 0
      def update(x):
          nonlocal best
          best = max(best, x)
      update(4)
      update(2)
      return best
  print(outer())
  """,
  swift="Swift closures may assign to captured variables directly. Python needs `nonlocal`.",
  desc="""The diameter of a binary tree is the length of the longest path between any two nodes, counted in *edges*. The path does not have to go through the root. Return the diameter.""",
  cons=["1 to 10,000 nodes"],
  quiz=["What is the diameter of a chain of 3 nodes?", "2, counting edges", "3, counting nodes", "1", "Three nodes in a row are connected by two edges."],
  params=["tree"],
  hints=["Every path has a highest node. How long is the longest path that bends at a particular node?",
    "The longest path through a node is depth(left) + depth(right). While computing depths, update the best sum seen. The function returns the depth, not the diameter.",
    """```
    best = 0
    depth(node):
        None -> 0
        left = depth(node.left); right = depth(node.right)
        best = max(best, left + right)
        return 1 + max(left, right)
    ```
    `best` lives in the outer method, so the helper needs `nonlocal best`."""],
  brute="""
  class Solution:
      def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
          def depth(node):
              return 1 + max(depth(node.left), depth(node.right)) if node else 0

          if not root:
              return 0
          through_root = depth(root.left) + depth(root.right)
          return max(through_root, self.diameterOfBinaryTree(root.left), self.diameterOfBinaryTree(root.right))
  """, slow="Recomputes depths for every node.",
  best="""
  class Solution:
      def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
          best = 0

          def depth(node):
              «nonlocal best¦allow assigning to the outer variable»
              if not node:
                  return 0
              left = depth(node.left)
              right = depth(node.right)
              best = max(best, «left + right¦edges of the path that bends here»)
              return «1 + max(left, right)¦the parent can only use one side»

          «depth(root)¦run it; the return value is not needed»
          return best
  """,
  idiom="""The helper *returns* one thing (depth) and *records* another (diameter). You will meet this pattern again in Maximum Path Sum.""",
  time="O(n)", space="O(h)", big="One visit per node with constant work.",
  wrong=[("O(n²)", "O(h)"), ("O(n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Longest path in a tree: return the depth to the parent, record left + right on the side.",
  vis=[([[1, 2, 3, 4, 5]], 3, "4 → 2 → 1 → 3."), ([[1, 2]], 1, "A single edge."), ([[1, 2, None, 3, 4, 5, None, None, 6]], 4, "5 → 3 → 2 → 4 → 6 does not touch the root.")],
  hid=[("single node", [[1]]), ("chain", [[1, 2, None, 3, None, 4]]), ("complete", [[1, 2, 3, 4, 5, 6, 7]]), ("equal values", [[1, 1, 1, 1]]), ("one-sided", [[1, None, 2, None, 3]]), ("larger", "[list(range(1000))]"), ("deep chain", "[[0] + [x for i in range(1, 800) for x in (i, None)]]")])

@viz(543, "Bend at every node")
def _(v):
    t = [1, 2, 3, 4, 5, None, None, None, None, 6]; k = kids(t); d = {}; best = 0
    def go(n):
        nonlocal best
        for c in k[n]:
            if c is not None: go(c)
        l, r = (d.get(c, 0) for c in k[n]); old = best; best = max(best, l + r); d[n] = 1 + max(l, r)
        v(f"At {n}: a path bending here has {l} + {r} = {l + r} edges" + (", a new best." if best > old else ".") + f" Return depth {d[n]} to the parent.", tree(t, on=[n], done=d, badge=d), var(best=best))
    go(1)

problem(572, mins=30, pre=["100"], badge="any() with calls",
  tool="""`or` chains several attempts: `found_here or found_left or found_right` stops at the first success. `any(...)` does the same for a whole sequence.""",
  warm="""
  def test(n):
      print("test", n)
      return n > 1
  print(test(1) or test(2) or test(3))
  print(any(n > 1 for n in [0, 1]))
  """,
  swift="`any(cond for x in items)` is `items.contains { cond }`.",
  desc="""You get two trees, `root` and `subRoot`. Return `True` if some node of `root`, together with *all* of its descendants, looks exactly like `subRoot`.""",
  cons=["1 to 2,000 nodes in root, 1 to 1,000 in subRoot"],
  quiz=["`root` contains the pattern, but one matching leaf has an extra child below it. Does it count?", "No, all descendants must match", "Yes, the pattern is still contained", "Only if the extra node is a leaf", "A subtree always includes everything below its top node."],
  params=["tree", "tree"],
  hints=["You already have a function that compares two trees. Where would you have to start it?",
    "For every node of the big tree, check whether the tree starting there equals subRoot.",
    """```
    isSubtree(root, sub):
        if root is None: return False
        if same(root, sub): return True
        return isSubtree(root.left, sub) or isSubtree(root.right, sub)
    ```
    Write `same` as a second method (Problem 100)."""],
  brute="""
  class Solution:
      def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
          def text(node):
              return f"({node.val},{text(node.left)},{text(node.right)})" if node else "-"

          return text(subRoot) in text(root)
  """, slow="An alternative: write both trees as text and search for one in the other. Elegant, but it depends on unambiguous separators and needs O(n) memory.",
  best="""
  class Solution:
      def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
          if not root:
              return «False¦nothing left to compare with»
          if «self._same(root, subRoot)¦do the trees match from here?»:
              return True
          return «self.isSubtree(root.left, subRoot)¦try all nodes on the left» or self.isSubtree(root.right, subRoot)

      def _same(self, a, b):  # Problem 100
          if not a and not b:
              return True
          if «not a or not b or a.val != b.val¦different shape or value?»:
              return False
          return self._same(a.left, b.left) and self._same(a.right, b.right)
  """,
  idiom="""Two small recursive functions with clear names are easier to get right than one that does both jobs.""",
  time="O(m · n)", space="O(h)", big="In the worst case each of the m nodes starts a comparison with up to n nodes. Usually most comparisons stop at the first value.",
  wrong=[("O(m + n)", "O(1)"), ("O(m log n)", "O(h)"), ("O(m²)", "O(m)")],
  take="Is this tree inside that one? Run “same tree” from every node.",
  vis=[([[3, 4, 5, 1, 2], [4, 1, 2]], True, "The left subtree is identical."), ([[3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]], False, "The 2 has an extra child."), ([[1], [1]], True, "A tree is a subtree of itself.")],
  hid=[("single, different", [[1], [2]]), ("equal values trick", [[1, 1], [1]]), ("matches a leaf", [[1, 2, 3], [3]]), ("wrong side", [[1, 2, 3], [1, 3, 2]]), ("sub is larger", [[1], [1, 2]]), ("12 is not 2", [[12], [2]]), ("many equal nodes", "[[1] * 1000, [1] * 200 + [2]]")])

@viz(572, "Try every starting node")
def _(v):
    a, b = [3, 4, 5, 1, 2], [4, 1, 2]
    v("Compare the pattern with the big tree starting at its root: 3 is not 4, so this fails at once.", tree(a, "root", on=[3]), tree(b, "subRoot", on=[4]))
    v("Move to the left child. 4 equals 4, so compare further.", tree(a, "root", on=[4], done=[3]), tree(b, "subRoot", on=[4]))
    v("Left children: 1 equals 1, and both have no children.", tree(a, "root", on=[1], done=[4]), tree(b, "subRoot", on=[1], done=[4]))
    v("Right children: 2 equals 2, and both have no children. Everything matches, so return True. The node 5 is never looked at.", tree(a, "root", on=[2], done=[4, 1]), tree(b, "subRoot", on=[2], done=[4, 1]))

problem(235, mins=25, pre=["104", "704"], badge="min/max of nodes",
  tool="""A **binary search tree** (BST) keeps smaller values on the left and larger ones on the right, at every node. `if a < x < b` tests whether x lies between two values.
  `while root:` walks down a tree without recursion.""",
  warm="""
  root = TreeNode(6, TreeNode(2), TreeNode(8))
  p, q = 9, 7
  while root:
      print(root.val)
      root = root.right if min(p, q) > root.val else None
  """,
  swift="Nothing new here for Swift.",
  desc="""In a binary search tree with different values you get two nodes, `p` and `q`. Return the lowest node that has both below it. A node counts as being below itself.""",
  cons=["2 to 100,000 nodes, all values different", "p and q both exist in the tree"],
  quiz=["q lies somewhere below p. What is the answer?", "p itself", "The parent of p", "The root", "A node counts as its own descendant, so p contains both."],
  params=["tree", "treeNode", "treeNode"], returns="nodeVal",
  hints=["Stand at the root. When do you know that both nodes are on the same side?",
    "If both values are smaller, go left. If both are larger, go right. Otherwise the paths separate here, and this node is the answer.",
    """```
    while True:
        if p.val and q.val are both larger than root.val: root = root.right
        elif both are smaller: root = root.left
        else: return root
    ```
    The `else` also covers the case where root is p or q."""],
  brute="""
  class Solution:
      def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
          def contains(node, target):
              return bool(node) and (node is target or contains(node.left, target) or contains(node.right, target))

          for child in (root.left, root.right):
              if contains(child, p) and contains(child, q):
                  return self.lowestCommonAncestor(child, p, q)
          return root
  """, slow="Works in any binary tree, but it searches whole subtrees again at every level.",
  best="""
  class Solution:
      def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
          while root:
              if «p.val > root.val and q.val > root.val¦are both on the right?»:
                  root = root.right
              elif «p.val < root.val and q.val < root.val¦are both on the left?»:
                  root = «root.left¦go down on that side»
              else:
                  return «root¦the paths separate here»
  """,
  idiom="""When a recursion only ever continues in *one* child, a loop does the same with constant memory.""",
  time="O(h)", space="O(1)", big="One step per level of the tree. For a balanced tree that is O(log n).",
  wrong=[("O(n)", "O(n)"), ("O(n log n)", "O(1)"), ("O(1)", "O(1)")],
  take="Common ancestor in a BST: the first node whose value lies between p and q.",
  vis=[([[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8], 6, "2 is on the left of 6 and 8 on the right."), ([[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 3, 5], 4, "Both are below 4."), ([[2, 1], 2, 1], 2, "2 contains itself and 1.")],
  hid=[("ancestor is one of them", [[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4]), ("order exchanged", [[6, 2, 8, 0, 4, 7, 9], 9, 7]), ("negatives", [[0, -3, 5], -3, 5]), ("right chain", [[1, None, 2, None, 3], 3, 2]), ("deep on the left", [[8, 4, 12, 2, 6], 2, 6]), ("long chain", "[[0] + [x for i in range(1, 600) for x in (None, i)], 598, 599]")])

@viz(235, "Where do the paths separate?")
def _(v):
    t = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5]
    v("Look for the lowest node above both 3 and 5.", tree(t, on=[6], badge={3: "p", 5: "q"}))
    v("3 and 5 are both smaller than 6, so both are on the left.", tree(t, on=[2], done=[6], badge={3: "p", 5: "q"}))
    v("3 and 5 are both larger than 2, so go right.", tree(t, on=[4], done=[6, 2], badge={3: "p", 5: "q"}))
    v("3 is smaller than 4 and 5 is larger. The paths separate here, so 4 is the answer.", tree(t, on=[4], done=[6, 2, 3, 5], badge={3: "p", 5: "q"}))

problem(102, mins=30, pre=["104", "239"], badge="BFS with deque",
  tool="""A **queue** hands items out in the order they arrived: add with `append`, take with `popleft` of a `deque`.
  `for _ in range(len(q)):` evaluates `len(q)` only once at the start, so items added inside the loop are not counted.""",
  warm="""
  from collections import deque
  q = deque([1])
  for _ in range(2):
      for _ in range(len(q)):
          n = q.popleft()
          q.append(n * 2)
          q.append(n * 2 + 1)
      print(list(q))
  """,
  swift="Using `removeFirst()` on a Swift array is O(n). `deque.popleft()` is O(1).",
  desc="""Return the values of a binary tree level by level, from top to bottom. Each level is its own list, from left to right.""",
  cons=["0 to 2,000 nodes"],
  quiz=["What should be returned for an empty tree?", "[]", "[[]]", "None", "No levels exist, so the outer list is empty. That is why None must not be put into the queue."],
  params=["tree"],
  hints=["Recursion dives deep first. You need to finish one level completely before starting the next. Which structure keeps nodes in the order of their arrival?",
    "Put the root in a queue. In each round, take out exactly the nodes that are in it now (one level) and add their children for the next round.",
    """```
    queue with root (if there is one)
    while queue:
        level = []
        repeat len(queue) times:
            node = popleft; add its value to level
            append its children, if they exist
        add level to result
    ```"""],
  brute="""
  class Solution:
      def levelOrder(self, root: Optional[TreeNode]) -> list[list[int]]:
          def depth(node):
              return 1 + max(depth(node.left), depth(node.right)) if node else 0

          def at(node, level):
              if not node:
                  return []
              if level == 0:
                  return [node.val]
              return at(node.left, level - 1) + at(node.right, level - 1)

          return [at(root, i) for i in range(depth(root))]
  """, slow="Starts again at the root for each level.",
  best="""
  from collections import deque


  class Solution:
      def levelOrder(self, root: Optional[TreeNode]) -> list[list[int]]:
          result = []
          queue = «deque([root]) if root else deque()¦start with the root, if there is one»
          while queue:
              level = []
              for _ in «range(len(queue))¦exactly the nodes of this level»:  # fixed before children are added
                  node = «queue.popleft()¦the node waiting longest»
                  level.append(node.val)
                  for child in (node.left, node.right):
                      if child:
                          «queue.append(child)¦belongs to the next level»
              result.append(level)
          return result
  """,
  idiom="""`for child in (node.left, node.right)` treats both sides with the same code. This level loop is the template for every breadth-first search.""",
  time="O(n)", space="O(n)", big="Each node enters and leaves the queue once. The widest level can contain about n / 2 nodes.",
  wrong=[("O(n²)", "O(h)"), ("O(n log n)", "O(n)"), ("O(n)", "O(1)")],
  take="Level by level: a deque, and process exactly len(queue) nodes per round.",
  vis=[([T1], [[3], [9, 20], [15, 7]], "Three levels."), ([[1]], [[1]], "One level."), ([[]], [], "No levels.")],
  hid=[("chain", [[1, 2, None, 3]]), ("gap in the middle", [[1, 2, 3, 4, None, None, 5]]), ("complete", [[1, 2, 3, 4, 5, 6, 7]]), ("equal values", [[2, 2, 2]]), ("negatives", [[-1, -2, -3]]), ("large input", "[list(range(2000))]")])

@viz(102, "One round per level")
def _(v):
    t = [3, 9, 20, 4, None, 15, 7]; k = kids(t); q, res, done = [3], [], []
    v("The queue starts with the root.", tree(t, on=[3]), queue("queue", q), arr(res, "result"))
    while q:
        n = len(q); lv = []; v(f"{n} node(s) wait in the queue. They are exactly one level.", tree(t, on=q, done=done), queue("queue", q, on=range(n)), arr(res, "result"))
        for _ in range(n):
            x = q.pop(0); lv.append(x); done.append(x); q += [c for c in k[x] if c is not None]
        res.append(lv); v(f"Take them out: {lv}. Their children line up for the next round.", tree(t, on=q, done=done), queue("queue", q), arr(res, "result", on=[len(res) - 1]))

problem(199, mins=20, pre=["102"], badge="last loop value",
  tool="""A `for` loop variable keeps its last value after the loop ends. In `for node in level: ...`, `node` is the last node afterwards.
  If the sequence was empty, the variable is never created.""",
  warm="""
  for n in [4, 8, 15]:
      pass
  print(n)
  """,
  swift="In Swift the loop variable does not exist after the loop.",
  desc="""You look at a binary tree from its right side. On each level you only see the node furthest to the right. Return these values from top to bottom.""",
  cons=["0 to 100 nodes"],
  quiz=["Is following only `.right` from the root enough?", "No, a deeper left branch can be visible", "Yes, that is the right side", "Yes, if the root has a right child", "If the left side is deeper, its lower levels have no node further right that covers them."],
  params=["tree"],
  hints=["On each level exactly one node is visible. You already know how to go through a tree level by level.",
    "Run the level-by-level search and keep only the last node of each level.",
    """```
    queue with root (if there is one)
    while queue:
        repeat len(queue) times:
            node = popleft; append its children
        add node.val to the result      # the last node of the level
    ```"""],
  brute="""
  class Solution:
      def rightSideView(self, root: Optional[TreeNode]) -> list[int]:
          seen = {}

          def visit(node, depth):
              if node:
                  seen[depth] = node.val
                  visit(node.left, depth + 1)
                  visit(node.right, depth + 1)

          visit(root, 0)
          return [seen[d] for d in range(len(seen))]
  """, slow="Same complexity: a depth-first walk in which later (right) nodes overwrite earlier ones of the same depth.",
  best="""
  from collections import deque


  class Solution:
      def rightSideView(self, root: Optional[TreeNode]) -> list[int]:
          result = []
          queue = deque([root]) if root else deque()
          while queue:
              for _ in range(«len(queue)¦number of nodes on this level»):
                  node = queue.popleft()
                  if node.left:
                      «queue.append(node.left)¦left child first»
                  if node.right:
                      queue.append(node.right)
              result.append(«node.val¦the last node taken from this level»)  # node survives the loop
          return result
  """,
  idiom="""Only one line differs from Level Order: what you keep per level. Learn the template once and change what happens inside.""",
  time="O(n)", space="O(n)", big="All nodes pass through the queue, whose size is the width of the tree.",
  wrong=[("O(h)", "O(1)"), ("O(n log n)", "O(h)"), ("O(n²)", "O(n)")],
  take="View from one side: breadth-first by level, keep the last node of each.",
  vis=[([[1, 2, 3, None, 5, None, 4]], [1, 3, 4], "The rightmost of each level."), ([[1, 2, 3, 4]], [1, 3, 4], "4 is on the left side but nothing covers it."), ([[]], [], "Nothing to see.")],
  hid=[("single", [[7]]), ("left chain", [[1, 2, None, 3]]), ("right chain", [[1, None, 2, None, 3]]), ("left is deeper", [[1, 2, 3, 4, None, None, None, 5]]), ("complete", [[1, 2, 3, 4, 5, 6, 7]]), ("larger", "[list(range(100))]")])

@viz(199, "The last node of each level")
def _(v):
    t = [1, 2, 3, None, 5, None, None, 6]; k = kids(t); q, res = [1], []
    v("Look from the right. Each level shows only its last node.", tree(t), arr(res, "result"))
    while q:
        last = q[-1]; res.append(last); nxt = [c for n in q for c in k[n] if c is not None]
        v(f"Level {len(res)} contains {q}. The last node, {last}, hides the others." if len(q) > 1 else f"Level {len(res)} contains only {last}, so it is visible" + (", although it lies on the left side." if last in (5, 6) else "."), tree(t, on=[last], done=res[:-1]), queue("level", q, on=[len(q) - 1]), arr(res, "result", on=[len(res) - 1])); q = nxt

problem(1448, mins=25, pre=["104"], badge="passing state down",
  tool="""Recursion can carry information *down* through parameters and bring results *up* through return values.
  True counts as 1 and False as 0 in arithmetic, so `total += x > 3` counts matches.""",
  warm="""
  print(True + True, False + 5)
  print(sum(x > 3 for x in [1, 4, 9]))
  """,
  swift="Swift does not convert Bool to Int. You would write `cond ? 1 : 0`.",
  desc="""A node is *good* if no node on the way from the root to it has a larger value. Return how many good nodes the tree has.""",
  cons=["1 to 100,000 nodes", "Values may be negative"],
  quiz=["Is the root always good?", "Yes, nothing is above it", "Only if it is positive", "Only if it is the maximum", "The path to the root contains only the root itself."],
  params=["tree"],
  hints=["Standing at a node, which single number about the path above do you need to decide whether it is good?",
    "Pass the largest value seen so far down the tree. A node is good if its value is at least that large.",
    """```
    count(node, highest):
        if node is None: return 0
        good = 1 if node.val >= highest else 0
        highest = max(highest, node.val)
        return good + count(left, highest) + count(right, highest)
    ```
    Start with `count(root, root.val)`."""],
  brute="""
  class Solution:
      def goodNodes(self, root: TreeNode) -> int:
          def visit(node, path):
              if not node:
                  return 0
              path = path + [node.val]
              return (max(path) == node.val) + visit(node.left, path) + visit(node.right, path)

          return visit(root, [])
  """, slow="Copies and rescans the whole path at every node.",
  best="""
  class Solution:
      def goodNodes(self, root: TreeNode) -> int:
          def count(node, highest):  # highest = largest value above this node
              if not node:
                  return 0
              good = «1 if node.val >= highest else 0¦is nothing above it larger?»
              highest = «max(highest, node.val)¦what the children must reach»
              return good + «count(node.left, highest) + count(node.right, highest)¦good nodes in both subtrees»

          return count(root, «root.val¦a start value that makes the root good»)
  """,
  idiom="""Each call has its own `highest`, so nothing has to be reset when returning to the parent. That is the advantage of parameters over shared variables.""",
  time="O(n)", space="O(h)", big="Constant work per node.",
  wrong=[("O(n · h)", "O(h)"), ("O(n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="A node's answer depends on its ancestors: pass the needed value down as a parameter.",
  vis=[([[3, 1, 4, 3, None, 1, 5]], 4, "3, 3, 4 and 5 are good."), ([[3, 3, None, 4, 2]], 3, "2 has the larger 3 above it."), ([[1]], 1, "Only the root.")],
  hid=[("decreasing", [[5, 4, 3, 2, 1]]), ("increasing", [[1, 2, 3, 4, 5]]), ("all equal", [[2, 2, 2, 2]]), ("negatives", [[-5, -6, -4]]), ("good below bad", [[5, 1, 9, 6]]), ("larger", "[[random.randint(-50, 50) for _ in range(4000)]]")])

@viz(1448, "Carrying the highest value down")
def _(v):
    t = [3, 1, 4, 6, None, 2, 5]; k = kids(t); good, seen = [], []
    v("Each node receives the highest value above it.", tree(t, on=[3]), var(good=0))
    def go(n, hi):
        ok = n >= hi; seen.append(n)
        if ok: good.append(n)
        v(f"{n} against highest {hi}: " + ("nothing above is larger, so it is good." if ok else "a larger value is above it, so it is not good."), tree(t, on=[n], done=good, badge={x: "✓" if x in good else "✗" for x in seen}), var(highest=hi, good=len(good)))
        for c in k[n]:
            if c is not None: go(c, max(hi, n))
    go(3, 3)

problem(98, mins=30, pre=["1448", "235"], badge="float('-inf') bounds",
  tool="""Default parameters give an argument a value when the caller leaves it out: `def f(node, low=float("-inf"))`. The first call is then simply `f(root)`.
  Never use a *list or dict* as a default, because it would be shared between calls.""",
  warm="""
  def inside(x, low=float("-inf"), high=float("inf")):
      return low < x < high
  print(inside(5), inside(5, high=5), inside(5, 1, 9))
  """,
  swift="Default parameters exist in Swift too. Python arguments may be given by position or by name.",
  desc="""Return whether a binary tree is a valid binary search tree: for every node, *all* values in its left subtree are smaller and *all* values in its right subtree are larger.""",
  cons=["1 to 10,000 nodes", "Equal values are not allowed"],
  quiz=["Is it enough to compare every node with its two children?", "No, a grandchild can violate the rule for a higher node", "Yes, that covers everything", "Yes, if all values differ", "In 5 with right child 7 and a 3 below the 7, each parent is fine, but 3 is on the right side of 5."],
  params=["tree"],
  hints=["Going left puts a ceiling on all values below. Going right puts a floor under them. What does each node have to respect?",
    "Pass an allowed range (low, high) down. Going left lowers the ceiling to the node's value, going right raises the floor.",
    """```
    valid(node, low, high):
        if node is None: return True
        if not low < node.val < high: return False
        return valid(left, low, node.val) and valid(right, node.val, high)
    ```
    Start with minus infinity and infinity."""],
  brute="""
  class Solution:
      def isValidBST(self, root: Optional[TreeNode]) -> bool:
          def values(node):
              return values(node.left) + [node.val] + values(node.right) if node else []

          if not root:
              return True
          left_ok = all(v < root.val for v in values(root.left))
          right_ok = all(v > root.val for v in values(root.right))
          return left_ok and right_ok and self.isValidBST(root.left) and self.isValidBST(root.right)
  """, slow="Follows the definition word for word and collects every subtree again at each node.",
  best="""
  class Solution:
      def isValidBST(self, root: Optional[TreeNode]) -> bool:
          def valid(node, low, high):
              if not node:
                  return True
              if not «low < node.val < high¦strictly inside the allowed range?»:
                  return False
              return (valid(node.left, «low, node.val¦new range on the left»)
                      and valid(node.right, «node.val, high¦new range on the right»))

          return valid(root, «float("-inf"), float("inf")¦no limits at the root»)
  """,
  idiom="""Parentheses around the last expression let it continue on the next line. The other common solution is an in-order walk that checks whether the values keep increasing.""",
  time="O(n)", space="O(h)", big="One range check per node.",
  wrong=[("O(n²)", "O(h)"), ("O(log n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Valid BST: pass a (low, high) range down instead of comparing only with the parent.",
  vis=[([[2, 1, 3]], True, "1 < 2 < 3."), ([[5, 1, 7, None, None, 3, 8]], False, "3 is on the right side of 5."), ([[2, 2]], False, "Equal values are not allowed.")],
  hid=[("single", [[0]]), ("wrong on the left, deep", [[10, 5, 15, 2, 12]]), ("valid, deep", [[8, 4, 12, 2, 6, 10, 14]]), ("extreme value", [[2147483647]]), ("right child smaller", [[1, None, 0]]), ("equal on the right", [[1, None, 1]]), ("negatives", [[0, -1]]), ("long valid chain", "[[0] + [x for i in range(1, 700) for x in (None, i)]]")])

@viz(98, "Shrinking the allowed range")
def _(v):
    t = [5, 1, 7, None, None, 3, 8]; r = {5: "-∞…∞"}
    v("The root may be anything.", tree(t, on=[5], badge=r))
    r[1] = "-∞…5"; v("Left of 5 everything must be below 5. 1 fits.", tree(t, on=[1], done=[5], badge=r))
    r[7] = "5…∞"; v("Right of 5 everything must be above 5. 7 fits.", tree(t, on=[7], done=[5, 1], badge=r))
    r[3] = "5…7"; v("Left of 7 means below 7, but the floor 5 from above still applies. 3 is outside 5…7, so return False. Comparing only with its parent 7 would have missed this.", tree(t, on=[3], done=[5, 1, 7], badge=r))

problem(230, mins=25, pre=["98", "155"], badge="iterative in-order",
  tool="""Visiting a BST in the order left, node, right produces its values *sorted*. A stack can replace the recursion, and then you can stop at any moment with `return`.""",
  warm="""
  root = TreeNode(2, TreeNode(1), TreeNode(3))
  def inorder(n):
      return inorder(n.left) + [n.val] + inorder(n.right) if n else []
  print(inorder(root))
  """,
  swift="`[a] + [b]` joins lists as in Swift.",
  desc="""Return the k-th smallest value of a binary search tree, counting from 1.""",
  cons=["1 ≤ k ≤ number of nodes ≤ 10,000"],
  quiz=["Where is the smallest value of a BST?", "At the end of the path that always goes left", "At the root", "At the deepest leaf", "Every step left leads to smaller values. The node without a left child is the minimum. It need not be a leaf."],
  params=["tree", "json"],
  hints=["A BST is a sorted list in disguise. In which order would you visit nodes to read it from small to large?",
    "Walk in-order (left, node, right) with a stack and count the nodes as you visit them. Stop at number k.",
    """```
    stack = [], node = root
    loop:
        while node: push it, go left
        node = pop            # next smallest
        k -= 1; if k is 0: return node.val
        node = node.right
    ```
    The outer loop can be `while stack or node:`."""],
  brute="""
  class Solution:
      def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
          values = []

          def collect(node):
              if node:
                  values.append(node.val)
                  collect(node.left)
                  collect(node.right)

          collect(root)
          return sorted(values)[k - 1]
  """, slow="Collects everything and sorts it, although the tree is already ordered.",
  best="""
  class Solution:
      def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
          stack = []  # nodes whose left side is being visited
          node = root
          while stack or node:
              while node:
                  «stack.append(node)¦come back to it later»
                  node = «node.left¦smaller values first»
              node = «stack.pop()¦the next smallest node»
              k -= 1
              if «k == 0¦is this the k-th one?»:
                  return node.val
              node = «node.right¦then everything between it and its parent»
  """,
  idiom="""A recursive in-order walk is shorter, but it is hard to stop in the middle. With your own stack a simple `return` ends everything.""",
  time="O(h + k)", space="O(h)", big="Going down to the minimum takes h steps, and then k nodes are visited.",
  wrong=[("O(n log n)", "O(n)"), ("O(log k)", "O(1)"), ("O(n²)", "O(h)")],
  take="K-th smallest in a BST: in-order traversal visits values in sorted order.",
  vis=[([[3, 1, 4, None, 2], 1], 1, "The smallest value."), ([[5, 3, 6, 2, 4, None, None, 1], 3], 3, "Sorted: 1, 2, 3, 4, 5, 6."), ([[1], 1], 1, "Only one node.")],
  hid=[("largest", [[2, 1, 3], 3]), ("k is the root", [[2, 1, 3], 2]), ("right chain", [[1, None, 2, None, 3], 2]), ("left chain", [[3, 2, None, 1], 2]), ("between", [[8, 4, 12, 2, 6, 10, 14], 5]), ("long chain", "[[0] + [x for i in range(1, 900) for x in (None, i)], 700]")])

@viz(230, "Reading the tree in sorted order")
def _(v):
    t = [5, 3, 6, 2, 4]; k = kids(t); s, n, c, seen = [], 5, 4, []
    v("k = 4. Go left as far as possible and put every node on the stack.", tree(t, on=[5]), stack("stack", s), var(k=c))
    while s or n is not None:
        while n is not None: s.append(n); n = k[n][0]
        v("The top of the stack is the smallest node not visited yet.", tree(t, on=[s[-1]], done=seen), stack("stack", s, on=[len(s) - 1]), var(k=c))
        n = s.pop(); seen.append(n); c -= 1
        v(f"Visit {n}. {c} more to go." if c else f"Visit {n}. It is number 4, so return it.", tree(t, on=[n], done=seen, badge={x: i + 1 for i, x in enumerate(seen)}), stack("stack", s), var(k=c))
        if not c: return
        n = k[n][1]

problem(105, mins=45, pre=["104", "1"], badge="dict comprehension",
  tool="""A dict can be built in one line: `{value: i for i, value in enumerate(items)}` maps each value to its position. List and set comprehensions look the same with `[...]` and `{...}`.""",
  warm="""
  order = ["b", "a", "c"]
  where = {ch: i for i, ch in enumerate(order)}
  print(where)
  print([n * n for n in range(4)], {n % 2 for n in range(4)})
  """,
  swift="`Dictionary(uniqueKeysWithValues: zip(items, items.indices))` in Swift.",
  desc="""You get two lists with the values of the same binary tree: `preorder` (node, left, right) and `inorder` (left, node, right). All values are different. Rebuild the tree and return its root.""",
  cons=["1 to 3,000 nodes", "Both lists contain the same values"],
  quiz=["Which value is always the root of the whole tree?", "The first value of preorder", "The first value of inorder", "The middle value of inorder", "Preorder writes the node before its subtrees, so the root comes first."],
  params=["json", "json"], returns="tree",
  hints=["Preorder tells you who the root is. If you find that value in inorder, what do you know about the values to its left and right?",
    "Take the next value of preorder as root. In inorder, everything left of it belongs to the left subtree, everything right of it to the right subtree. Build the left one first.",
    """```
    where = value -> index in inorder
    values = iterator over preorder
    build(lo, hi):                    # range of inorder
        if lo > hi: return None
        root = node with the next value
        mid = where[root.val]
        root.left = build(lo, mid - 1)
        root.right = build(mid + 1, hi)
        return root
    ```
    `iter(preorder)` and `next(values)` hand out one value at a time."""],
  brute="""
  class Solution:
      def buildTree(self, preorder: list[int], inorder: list[int]) -> Optional[TreeNode]:
          if not preorder:
              return None
          mid = inorder.index(preorder[0])
          return TreeNode(
              preorder[0],
              self.buildTree(preorder[1 : mid + 1], inorder[:mid]),
              self.buildTree(preorder[mid + 1 :], inorder[mid + 1 :]),
          )
  """, slow="Very readable, but `.index` and the slices cost O(n) per node: O(n²) for a chain.",
  best="""
  class Solution:
      def buildTree(self, preorder: list[int], inorder: list[int]) -> Optional[TreeNode]:
          where = «{value: i for i, value in enumerate(inorder)}¦value -> index in inorder»
          values = iter(preorder)  # next(values) returns one value after another

          def build(lo, hi):  # builds the subtree for inorder[lo..hi]
              if «lo > hi¦is the range empty?»:
                  return None
              root = TreeNode(«next(values)¦preorder names the root first»)
              mid = where[root.val]
              root.left = «build(lo, mid - 1)¦the part left of the root»  # must come first, as in preorder
              root.right = «build(mid + 1, hi)¦the part right of the root»
              return root

          return build(0, len(inorder) - 1)
  """,
  idiom="""An iterator remembers its position by itself, so there is no index variable that would need `nonlocal`. The dict replaces repeated searching.""",
  time="O(n)", space="O(n)", big="Each node is created once with an O(1) lookup. The dict stores n entries.",
  wrong=[("O(n²)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n)", "O(1)")],
  take="Rebuilding a tree: preorder gives the root, its position in inorder splits left from right.",
  vis=[([[3, 9, 20, 15, 7], [9, 3, 15, 20, 7]], [3, 9, 20, None, None, 15, 7], "3 is the root and only 9 is to its left."), ([[1], [1]], [1], "One node."), ([[1, 2], [2, 1]], [1, 2], "2 is left of 1 in inorder.")],
  hid=[("right child", [[1, 2], [1, 2]]), ("left chain", [[3, 2, 1], [1, 2, 3]]), ("right chain", [[1, 2, 3], [1, 2, 3]]), ("complete", [[4, 2, 1, 3, 6, 5, 7], [1, 2, 3, 4, 5, 6, 7]]), ("negatives", [[-1, -2, -3], [-2, -1, -3]]), ("long chain", "[list(range(900)), list(range(900))[::-1]]")])

@viz(105, "Root from preorder, split from inorder")
def _(v):
    p, o = [3, 9, 20, 15, 7], [9, 3, 15, 20, 7]
    v("The first preorder value, 3, is the root. In inorder it separates 9 (left) from 15, 20, 7 (right).", arr(p, "preorder", on=[0]), arr(o, "inorder", on=[1]), tree([3], "tree", on=[3]))
    v("Left part of inorder: only 9. The next preorder value is 9, a node without children.", arr(p, "preorder", on=[1], done=[0]), arr(o, "inorder", win=(0, 0), on=[0]), tree([3, 9], "tree", on=[9]))
    v("Right part: 15, 20, 7. The next preorder value is 20, so 20 is the root of this part.", arr(p, "preorder", on=[2], done=[0, 1]), arr(o, "inorder", win=(2, 4), on=[3]), tree([3, 9, 20], "tree", on=[20]))
    v("Left of 20 is 15, and 15 is also next in preorder.", arr(p, "preorder", on=[3], done=[0, 1, 2]), arr(o, "inorder", win=(2, 2), on=[2]), tree([3, 9, 20, None, None, 15], "tree", on=[15]))
    v("Right of 20 is 7. All values are used and the tree is complete.", arr(p, "preorder", on=[4], done=range(4)), arr(o, "inorder", win=(4, 4), on=[4]), tree(T1, "tree", on=[7]))

problem(124, mins=45, pre=["543"], badge="max(x, 0)",
  tool="""`max(gain, 0)` cuts off negative numbers: if a contribution would make things worse, use 0, which means "leave it out".""",
  warm="""
  for gain in (5, -3):
      print(max(gain, 0))
  print(max([-4, -2]))
  """,
  swift="Same in Swift: `max(gain, 0)`.",
  desc="""A path connects nodes along edges and uses each node at most once. It may start and end anywhere, but it must contain at least one node. Return the largest possible sum of the values on a path.""",
  cons=["1 to 30,000 nodes", "Values from -1,000 to 1,000"],
  quiz=["All values are negative, for example only -3. What is the answer?", "-3, because a path needs at least one node", "0, the empty path", "3", "Starting `best` at 0 would be a bug here. Use minus infinity or the root's value."],
  params=["tree"],
  hints=["This is the diameter problem with values instead of edges. What is different when a side has a negative sum?",
    "For each node compute the best downward path (gain). A path that bends here is value + left gain + right gain, with negative gains replaced by 0. Only one side may be passed to the parent.",
    """```
    best = -infinity
    gain(node):
        None -> 0
        left = max(gain(left child), 0);  right the same
        best = max(best, node.val + left + right)
        return node.val + max(left, right)
    ```
    Use `nonlocal best`."""],
  brute="""
  class Solution:
      def maxPathSum(self, root: Optional[TreeNode]) -> int:
          def down(node):  # best sum going straight down from node
              return node.val + max(0, down(node.left), down(node.right)) if node else 0

          def visit(node):
              if not node:
                  return float("-inf")
              here = node.val + max(0, down(node.left)) + max(0, down(node.right))
              return max(here, visit(node.left), visit(node.right))

          return visit(root)
  """, slow="Computes the downward sums again for every node.",
  best="""
  class Solution:
      def maxPathSum(self, root: Optional[TreeNode]) -> int:
          best = «float("-inf")¦lower than any real path»

          def gain(node):  # best sum of a path going down from node
              nonlocal best
              if not node:
                  return 0
              left = «max(gain(node.left), 0)¦drop the side if it only costs»
              right = max(gain(node.right), 0)
              best = max(best, «node.val + left + right¦the path that bends here»)
              return «node.val + max(left, right)¦the parent can only extend one side»

          gain(root)
          return best
  """,
  idiom="""The same frame as Diameter: *return* what the parent can use, *record* what is complete. Only the formulas differ.""",
  time="O(n)", space="O(h)", big="One visit per node.",
  wrong=[("O(n²)", "O(h)"), ("O(n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Best path sum: ignore negative branches, record value + both sides, return value + one side.",
  vis=[([[1, 2, 3]], 6, "2 → 1 → 3."), ([[-10, 9, 20, None, None, 15, 7]], 42, "15 → 20 → 7 without the root."), ([[-3]], -3, "At least one node is needed.")],
  hid=[("all negative", [[-2, -1, -5]]), ("skip a negative child", [[5, -4, 3]]), ("through a negative root", [[-1, 5, 6]]), ("negative in the middle", [[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]]), ("zeros", [[0, 0, 0]]), ("larger", "[[random.randint(-30, 30) or 1 for _ in range(3000)]]")])

@viz(124, "Gains go up, paths are recorded")
def _(v):
    t = [-10, 9, 20, -4, None, 15, 7]; k = kids(t); g = {}; best = float("-inf")
    def go(n):
        nonlocal best
        for c in k[n]:
            if c is not None: go(c)
        l, r = (max(g.get(c, 0), 0) for c in k[n]); old = best; best = max(best, n + l + r); g[n] = n + max(l, r)
        cut = " Its child's negative gain is replaced by 0." if any(g.get(c, 0) < 0 for c in k[n]) else ""
        v(f"At {n}: a path bending here gives {n} + {l} + {r} = {n + l + r}" + (", a new best." if best > old else ".") + cut + f" Report gain {g[n]} upwards.", tree(t, on=[n], done=g, badge=g), var(best=best))
    go(-10)

problem(297, mins=45, pre=["105", "271"], badge="iter() & next()",
  tool="""`it = iter(items)` creates an iterator and `next(it)` takes one item after another. The iterator remembers its position, even across recursive calls.
  `text.split(",")` cuts a string into parts, and `",".join(parts)` is the opposite.""",
  warm="""
  parts = "7,#,9".split(",")
  it = iter(parts)
  print(next(it), next(it))
  print(int(next(it)) + 1)
  print(",".join(parts))
  """,
  swift="Like `makeIterator()` and `next()`, except that Python raises StopIteration at the end instead of returning nil.",
  desc="""Write a class `Codec`: `serialize(root)` turns a binary tree into a string and `deserialize(data)` turns the string back into an identical tree. You choose the format.""",
  cons=["0 to 10,000 nodes", "Values from -1,000 to 1,000, repeats allowed", "deserialize runs on a new object"],
  quiz=["Why must empty children be written down as well?", "Otherwise different shapes give the same text", "To make the string longer", "Because None is a value of the tree", "1 with left child 2 and 1 with right child 2 both read “1,2” without markers."],
  kind="roundtrip", cls="Codec", encode="serialize", decode="deserialize", names=["root"], params=["tree"], returns="tree",
  hints=["If you write the nodes in preorder and mark every empty place, the text contains the whole shape. How would you read it back?",
    "serialize: write the value, then the left subtree, then the right one, and # for None. deserialize: read the parts in the same order with the same recursion.",
    """```
    serialize: parts = []
        visit(node): None -> append "#"
                     else append str(value), visit left, visit right
        join with ","
    deserialize: parts = iterator over the split text
        build(): part = next(parts)
                 "#" -> None
                 else node = TreeNode(int(part)); node.left = build(); node.right = build()
    ```"""],
  brute="""
  class Codec:
      def serialize(self, root: Optional[TreeNode]) -> str:
          level, out = [root], []
          while level:
              node = level.pop(0)
              out.append(str(node.val) if node else "x")
              if node:
                  level += [node.left, node.right]
          return " ".join(out)

      def deserialize(self, data: str) -> Optional[TreeNode]:
          values = data.split()
          nodes = [None if v == "x" else TreeNode(int(v)) for v in values]
          i = 1
          for node in nodes:
              if node:
                  node.left, node.right = nodes[i], nodes[i + 1]
                  i += 2
          return nodes[0]
  """, slow="The level-by-level variant. `pop(0)` on a list makes it O(n²); a deque would fix that.",
  best="""
  class Codec:
      def serialize(self, root: Optional[TreeNode]) -> str:
          parts = []

          def visit(node):
              if not node:
                  parts.append(«"#"¦marker for an empty place»)
                  return
              parts.append(«str(node.val)¦join needs strings»)
              visit(node.left)
              «visit(node.right)¦then the right subtree»

          visit(root)
          return ",".join(parts)

      def deserialize(self, data: str) -> Optional[TreeNode]:
          parts = «iter(data.split(","))¦hand out the parts one by one»

          def build():
              part = «next(parts)¦take the next part»
              if part == "#":
                  return None
              node = TreeNode(int(part))
              node.left = build()  # reads exactly the left subtree
              node.right = build()
              return node

          return build()
  """,
  idiom="""Writing and reading have the same three steps in the same order. Because of the # markers, no second list such as inorder is needed.""",
  time="O(n)", space="O(n)", big="Every node and every empty place is written and read once.",
  wrong=[("O(n²)", "O(1)"), ("O(n log n)", "O(n)"), ("O(n)", "O(1)")],
  take="Tree to text: preorder with a marker for None; read it back with the same recursion.",
  vis=[([[1, 2, 3, None, None, 4, 5]], [1, 2, 3, None, None, 4, 5], "Written as 1,2,#,#,3,4,#,#,5,#,#."), ([[]], [], "Just #."), ([[-7]], [-7], "Negative values work.")],
  hid=[("left child only", [[1, 2]]), ("right child only", [[1, None, 2]]), ("equal values", [[1, 1, 1, None, 1]]), ("multi-digit", [[100, -200, 300]]), ("chain", [[1, None, 2, None, 3, None, 4]]), ("larger", "[list(range(3000))]")])

@viz(297, "Writing in preorder, reading in preorder")
def _(v):
    t = [1, 2, 3, None, None, 4]; k = kids(t); out, seen = [], []
    v("Visit node, left, right, and write # for every empty place.", tree(t), arr(out, "text"))
    def go(n):
        if n is None: out.append("#"); return
        out.append(n); seen.append(n)
        v(f"Write {n}." + (" Both of its children are empty, so two # follow." if k[n] == (None, None) else " Continue with its left subtree."), tree(t, on=[n], done=seen[:-1]), arr(out, "text", on=[len(out) - 1]))
        for c in k[n]: go(c)
    go(1)
    v("The text is complete. It contains one # per empty place.", tree(t, done=seen), arr(out, "text", done=range(len(out))))
    v("Reading: the first part, 1, is the root. The following parts describe its left subtree.", arr(out, "text", on=[0]), tree([1], "rebuilt", on=[1]))
    v("Read 2, then # and #. The left subtree is finished.", arr(out, "text", on=[1, 2, 3], done=[0]), tree([1, 2], "rebuilt", on=[2]))
    v("Read 3, then 4 with its two #, and finally the empty right side of 3. The tree is identical.", arr(out, "text", on=range(4, len(out)), done=range(4)), tree(t, "rebuilt", on=[3, 4]))
