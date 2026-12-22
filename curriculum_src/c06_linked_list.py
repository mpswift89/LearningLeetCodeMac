from dsl import *

problem(206, mins=25, pre=["Primer 9: ListNode"], badge="None & is",
  tool="""`None` means "no value". Compare with `is None` or `is not None`. A node object is truthy, so `while node:` runs until the end of the list.
  A variable holding a node is a *reference*: `curr = head` does not copy anything.""",
  warm="""
  a = ListNode(1, ListNode(2))
  node = a
  while node:
      print(node.val)
      node = node.next
  print(node is None, a.val)
  """,
  swift="`None` is `nil`. There are no optionals: using `.next` on None fails at run time with AttributeError, not at compile time.",
  desc="""`head` is the first node of a singly linked list. Reverse the direction of the list and return the new first node.""",
  cons=["0 to 5,000 nodes", "The list may be empty"],
  quiz=["What do you return for an empty list?", "None", "An empty Python list []", "It raises AttributeError", "`head` is None, the loop never runs, and the starting value of `prev`, None, is returned."],
  params=["list"], returns="list",
  hints=["Every node has one arrow. Turn each arrow around, one at a time. What do you lose the moment you do that?",
    "Walk through the list with two references: `prev` for the part already reversed and `curr` for the node being handled. Save the next node before changing the arrow.",
    """```
    prev = None, curr = head
    while curr:
        nxt = curr.next      # save the rest
        curr.next = prev     # turn the arrow
        prev = curr          # both step forward
        curr = nxt
    return prev
    ```
    At the end `curr` is None and `prev` is the new head."""],
  brute="""
  class Solution:
      def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
          values = []
          while head:
              values.append(head.val)
              head = head.next
          new_head = None
          for value in values:
              new_head = ListNode(value, new_head)
          return new_head
  """, slow="Builds a second list: O(n) extra memory.",
  best="""
  class Solution:
      def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
          prev = None  # head of the reversed part
          curr = head
          while «curr¦is there a node left to handle?»:  # a node is truthy, None is falsy
              nxt = «curr.next¦save the rest of the list»  # not "next": that is a built-in function
              curr.next = «prev¦point back to the reversed part»
              prev = «curr¦this node now heads the reversed part»
              curr = «nxt¦move on to the saved node»
          return prev  # curr is None, prev is the old last node
  """,
  idiom="""The loop body can be one line: `curr.next, prev, curr = prev, curr, curr.next`. The right side is evaluated completely before anything is assigned. The four-line version is easier to debug.""",
  time="O(n)", space="O(1)", big="Every node is visited once and only three references are kept.",
  wrong=[("O(n)", "O(n)"), ("O(n²)", "O(1)"), ("O(log n)", "O(1)")],
  take="Reversing a linked list: save next, turn the arrow, step forward.",
  vis=[([[1, 2, 3, 4]], [4, 3, 2, 1], "All arrows are turned around."), ([[7]], [7], "One node stays the same."), ([[]], [], "An empty list stays empty.")],
  hid=[("two nodes", [[1, 2]]), ("equal values", [[5, 5, 5]]), ("negatives", [[-1, 0, 1]]), ("palindrome", [[1, 2, 1]]), ("large input", "[list(range(5000))]")])

@viz(206, "Turning one arrow at a time")
def _(v):
    a = [1, 2, 3]; e = [(0, 1), (1, 2)]; p, c = None, 0
    v("curr starts at the head. prev is None because nothing is reversed yet.", ll(a, "list", e, curr=c, prev=p), var(prev="None", curr=1))
    while c is not None:
        n = c + 1 if c < 2 else None
        v(f"Save the node after {a[c]} in nxt ({a[n] if n is not None else 'None'}). Without this the rest of the list would be lost.", ll(a, "list", e, on=[c], done=range(c), prev=p, curr=c, nxt=n))
        e = [x for x in e if x[0] != c] + ([(c, p, "active")] if p is not None else [])
        v(f"Point {a[c]} back to {a[p] if p is not None else 'None'}.", ll(a, "list", e, on=[c], done=range(c), prev=p, curr=c, nxt=n))
        e = [x[:2] for x in e]; p, c = c, n
    v("curr is None, so every arrow is turned. prev is the new head.", ll(a, "list", e, done=range(3), prev=p))

problem(21, mins=25, pre=["206"], badge="dummy node",
  tool="""When the first node of a result is not known yet, start with a throwaway node: `dummy = ListNode()`. Attach everything behind it and return `dummy.next`.
  `x or y` returns x if it is truthy, otherwise y. That is a short way of saying "whichever list is left".""",
  warm="""
  dummy = tail = ListNode()
  for n in [4, 6]:
      tail.next = ListNode(n)
      tail = tail.next
  print(dummy.next.val, dummy.next.next.val)
  print(None or 5, 3 or 5)
  """,
  swift="`a or b` is like `a ?? b`, except that Python also skips 0, \"\" and empty containers.",
  desc="""You get the heads of two linked lists that are each sorted in increasing order. Join their nodes into one sorted list and return its head.""",
  cons=["0 to 50 nodes per list", "Values may repeat"],
  quiz=["One list is empty and the other is 1 → 2. What happens?", "The loop is skipped and the second list is attached whole", "The result is empty", "It needs a special case at the start", "`tail.next = a or b` attaches whichever list still has nodes, including the case where one was empty from the start."],
  params=["list", "list"], returns="list",
  hints=["Only the two front nodes can be the smallest. Take the smaller one and repeat.",
    "Build the result behind a dummy node. Keep a reference `tail` to its last node. When one list runs out, attach the rest of the other one.",
    """```
    dummy = tail = new node
    while both lists have nodes:
        attach the node with the smaller value to tail
        advance that list
        advance tail
    attach whatever is left
    return dummy.next
    ```
    `tail.next = list1 or list2` handles the rest."""],
  brute="""
  class Solution:
      def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
          values = []
          for node in (list1, list2):
              while node:
                  values.append(node.val)
                  node = node.next
          head = None
          for value in sorted(values, reverse=True):
              head = ListNode(value, head)
          return head
  """, slow="Collects and sorts all values, ignoring that both lists are already in order.",
  best="""
  class Solution:
      def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
          dummy = tail = «ListNode()¦a throwaway first node»  # both names refer to the same node
          while «list1 and list2¦do both lists still have nodes?»:
              if list1.val <= list2.val:
                  tail.next = list1
                  list1 = «list1.next¦advance the list we took from»
              else:
                  tail.next = list2
                  list2 = list2.next
              tail = «tail.next¦step onto the node just attached»
          tail.next = «list1 or list2¦attach the list that is not empty»
          return «dummy.next¦skip the throwaway node»
  """,
  idiom="""The dummy node removes the question "is this the first node?". No node is copied: only arrows change.""",
  time="O(n + m)", space="O(1)", big="Each step attaches one node. Existing nodes are reused.",
  wrong=[("O(n · m)", "O(1)"), ("O((n + m) log(n + m))", "O(n + m)"), ("O(n + m)", "O(n + m)")],
  take="Building a list whose head is unknown: start from a dummy node and return dummy.next.",
  vis=[([[1, 4, 6], [2, 3]], [1, 2, 3, 4, 6], "The rest, 4 → 6, is attached in one step."), ([[], [5]], [5], "Only one list has nodes."), ([[], []], [], "Nothing to merge.")],
  hid=[("equal values", [[1, 1], [1, 1]]), ("no overlap", [[5, 6], [1, 2]]), ("one node each", [[2], [1]]), ("negatives", [[-5, 0], [-3, 7]]), ("very different lengths", [[10], [1, 2, 3, 11, 12]]), ("second empty", [[1, 2], []]), ("longer lists", "[list(range(0, 100, 2)), list(range(1, 100, 2))]")])

@viz(21, "Always take the smaller front node")
def _(v):
    a, b, r = [1, 4, 6], [2, 3], ["dummy"]; i = j = 0
    v("The result grows behind a dummy node, so the first real node needs no special treatment.", ll(a, "list1", list1=0), ll(b, "list2", list2=0), ll(r, "result", tail=0))
    while i < 3 and j < 2:
        x = a[i] <= b[j]; val = a[i] if x else b[j]; why = f"{a[i]} ≤ {b[j]}" if x else f"{b[j]} < {a[i]}"
        i, j = i + x, j + (not x); r.append(val)
        v(f"{why}, so attach {val} and advance list{'1' if x else '2'}.", ll(a, "list1", done=range(i), list1=i), ll(b, "list2", done=range(j), list2=j), ll(r, "result", on=[len(r) - 1], tail=len(r) - 1))
    r += a[i:] + b[j:]
    v("list2 is empty. The rest of list1 is already sorted, so attach it with a single arrow.", ll(a, "list1", done=range(3)), ll(b, "list2", done=range(2)), ll(r, "result", done=range(1, len(r))))

problem(141, mins=20, pre=["206", "217"], badge="is vs ==",
  tool="""`a is b` asks whether two names refer to the *same object*. `a == b` asks whether the values are equal. For nodes you want `is`, because two different nodes may hold the same value.""",
  warm="""
  x = ListNode(5)
  y = ListNode(5)
  z = x
  print(x is y, x is z)
  print([1] == [1], [1] is [1])
  """,
  swift="`is` in Python corresponds to `===` in Swift. Swift's `is` checks types; Python uses `isinstance(x, T)` for that.",
  desc="""Following `next` from `head` may lead back to a node you already visited. Return `True` if the list contains such a loop. Try to use constant memory.""",
  cons=["0 to 10,000 nodes", "In the examples, `pos` tells where the last node points (-1 for no loop). Your function only receives `head`"],
  quiz=["Why is it wrong to report a loop when a *value* appears twice?", "Different nodes can hold equal values", "Values are never repeated", "Reading values is too slow", "1 → 1 → None has no loop. Only meeting the same node object again proves one."],
  params=["cycleList"],
  hints=["Two runners start together on a track, one twice as fast. What happens if the track is a circle? What if it ends?",
    "Move `slow` by one node and `fast` by two. If fast reaches the end there is no loop. If they meet on the same node there is one.",
    """```
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast: return True
    return False
    ```
    Both checks in the loop condition are needed because fast jumps two nodes."""],
  brute="""
  class Solution:
      def hasCycle(self, head: Optional[ListNode]) -> bool:
          seen = set()
          while head:
              if head in seen:
                  return True
              seen.add(head)
              head = head.next
          return False
  """, slow="A set of visited nodes is also O(n) time, but it needs O(n) memory.",
  best="""
  class Solution:
      def hasCycle(self, head: Optional[ListNode]) -> bool:
          slow = fast = head
          while «fast and fast.next¦can fast still jump two nodes?»:
              slow = «slow.next¦one step»
              fast = «fast.next.next¦two steps»
              if «slow is fast¦are they on the same node?»:  # identity, not equal values
                  return True
          return False  # fast fell off the end
  """,
  idiom="""Inside a loop the gap between the runners shrinks by one per step, so they cannot jump past each other. This is Floyd's algorithm.""",
  time="O(n)", space="O(1)", big="Without a loop, fast ends after n / 2 steps. With one, the runners meet within one round.",
  wrong=[("O(n)", "O(n)"), ("O(n²)", "O(1)"), ("O(log n)", "O(1)")],
  take="Loop detection with constant memory: a slow and a fast pointer meet exactly when there is a cycle.",
  vis=[([[[3, 8, 5, 1], 1]], True, "The last node points back to index 1."), ([[[1, 2], -1]], False, "The list ends."), ([[[1], 0]], True, "A node pointing to itself.")],
  hid=[("empty", [[[], -1]]), ("single, no loop", [[[1], -1]]), ("equal values, no loop", [[[4, 4, 4, 4], -1]]), ("two-node loop", [[[1, 2], 0]]), ("loop at the last node", [[[1, 2, 3], 2]]), ("long, no loop", "[[list(range(10000)), -1]]"), ("long loop", "[[list(range(10000)), 0]]")])

@viz(141, "A slow and a fast runner")
def _(v):
    a = [3, 8, 5, 1]; e = [(0, 1), (1, 2), (2, 3), (3, 1)]; nx = {0: 1, 1: 2, 2: 3, 3: 1}; s = f = 0
    v("Both start at the head. The last node points back to 8, but we do not know that yet.", ll(a, "list", e, slow=s, fast=f))
    while True:
        s, f = nx[s], nx[nx[f]]
        if s == f: v(f"slow and fast are on the same node ({a[s]}). That is only possible in a loop, so return True.", ll(a, "list", e, on=[s], slow=s, fast=f)); return
        v(f"slow moves one step to {a[s]}, fast moves two steps to {a[f]}. They are on different nodes, so continue.", ll(a, "list", e, on=[s, f], slow=s, fast=f))

problem(19, mins=30, pre=["21", "141"], badge="for _ in range(n)",
  tool="""To simply repeat something n times, write `for _ in range(n):`. The underscore is an ordinary variable name that tells the reader "this value is not used".""",
  warm="""
  node = ListNode(1, ListNode(2, ListNode(3)))
  for _ in range(2):
      node = node.next
  print(node.val)
  """,
  swift="Same as `for _ in 0..<n`.",
  desc="""Remove the n-th node counted from the *end* of a linked list, and return the head. Try to do it in a single pass.""",
  cons=["1 to 30 nodes", "1 ≤ n ≤ length of the list"],
  quiz=["The list has 3 nodes and n = 3. Which node disappears?", "The first one, so the head changes", "The last one", "None", "The third node from the end is the head. A dummy node in front makes this an ordinary case."],
  params=["list", "json"], returns="list",
  hints=["You cannot count from the end, but you can carry a ruler: two pointers with a fixed distance.",
    "Send `fast` n nodes ahead. Then move both until fast is at the last node. `slow` is now just before the node to remove. Start both at a dummy node before the head.",
    """```
    dummy = node before head
    slow = fast = dummy
    repeat n times: fast = fast.next
    while fast.next: move both one step
    slow.next = slow.next.next
    return dummy.next
    ```
    `ListNode(0, head)` creates the dummy."""],
  brute="""
  class Solution:
      def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
          values = []
          while head:
              values.append(head.val)
              head = head.next
          del values[len(values) - n]
          for value in reversed(values):
              head = ListNode(value, head)
          return head
  """, slow="Copies the list into Python's list and builds it again.",
  best="""
  class Solution:
      def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
          dummy = «ListNode(0, head)¦a node placed before the head»  # makes removing the head ordinary
          slow = fast = dummy
          for _ in range(n):
              fast = «fast.next¦build a gap of n nodes»
          while «fast.next¦is fast not yet at the last node?»:
              slow = slow.next
              fast = fast.next
          slow.next = «slow.next.next¦skip over the unwanted node»
          return dummy.next
  """,
  idiom="""The two-pass version (count, then walk length - n steps) has the same complexity. The gap technique also works when you can read the data only once.""",
  time="O(n)", space="O(1)", big="fast walks through the list once, slow through part of it.",
  wrong=[("O(n)", "O(n)"), ("O(n²)", "O(1)"), ("O(log n)", "O(1)")],
  take="Position counted from the end: two pointers with a fixed gap, starting at a dummy.",
  vis=[([[1, 2, 3, 4, 5], 2], [1, 2, 3, 5], "The second node from the end is 4."), ([[9], 1], [], "Removing the only node."), ([[1, 2, 3], 3], [2, 3], "The head is removed.")],
  hid=[("last of two", [[1, 2], 1]), ("first of two", [[1, 2], 2]), ("last of many", [[1, 2, 3, 4], 1]), ("equal values", [[7, 7, 7], 2]), ("longest list, head", "[list(range(30)), 30]"), ("longest list, middle", "[list(range(30)), 15]")])

@viz(19, "Two pointers with a fixed gap")
def _(v):
    a = ["dummy", 1, 2, 3, 4, 5]; n = 2; s = f = 0
    v(f"Start both pointers at a dummy node. We want to remove node number {n} from the end.", ll(a, "list", slow=s, fast=f), var(n=n))
    for k in range(n):
        f += 1; v(f"Send fast ahead: gap {k + 1} of {n}.", ll(a, "list", slow=s, fast=f), var(n=n))
    while f < 5:
        s += 1; f += 1; v("Move both. The gap stays the same" + (", and fast is now on the last node." if f == 5 else "."), ll(a, "list", slow=s, fast=f), var(n=n))
    e = [(0, 1), (1, 2), (2, 3), (3, 5, "active"), (4, 5)]
    v(f"slow stands just before {a[s + 1]}. Point it past that node, which drops out of the list.", ll(a, "list", e, on=[s], slow=s, fast=f))

problem(143, mins=40, pre=["206", "21", "141"], badge="tuple assignment",
  tool="""`a, b = b, a` swaps without a temporary variable, because the right side is evaluated before anything is assigned.
  With nodes the order of the *targets* matters: they are assigned from left to right.""",
  warm="""
  a, b = 1, 2
  a, b = b, a
  print(a, b)
  first = ListNode(1, ListNode(2))
  rest, first.next = first.next, None
  print(rest.val, first.next)
  """,
  swift="Swift tuples allow `(a, b) = (b, a)` too.",
  desc="""Rearrange a linked list so that nodes are taken alternately from the front and from the back: 1st, last, 2nd, second to last, and so on. Change the list in place and return nothing.""",
  cons=["1 to 50,000 nodes", "Move nodes, do not just change their values"],
  quiz=["What does 1 → 2 → 3 become?", "1 → 3 → 2", "3 → 1 → 2", "3 → 2 → 1", "First, last, then what is left in the middle."],
  params=["list"], returns="arg0",
  hints=["You cannot walk backwards in a singly linked list. But you know how to make its second half run backwards.",
    "Three steps you have already practised: find the middle with slow and fast, reverse the second half, then weave both halves together.",
    """```
    1. slow/fast: slow ends at the end of the first half
    2. second = slow.next; slow.next = None; reverse second
    3. while second has nodes:
           save both next references
           first.next = second; second.next = saved first
           advance both
    ```
    Start `fast` at `head.next` so that slow stops at the end of the first half."""],
  brute="""
  class Solution:
      def reorderList(self, head: Optional[ListNode]) -> None:
          nodes = []
          node = head
          while node:
              nodes.append(node)
              node = node.next
          i, j = 0, len(nodes) - 1
          while i < j:
              nodes[i].next = nodes[j]
              i += 1
              nodes[j].next = nodes[i]
              j -= 1
          nodes[i].next = None
  """, slow="Storing all nodes in a Python list is easy to write and O(n) in time, but needs O(n) memory.",
  best="""
  class Solution:
      def reorderList(self, head: Optional[ListNode]) -> None:
          # 1. find the end of the first half
          slow, fast = head, head.next
          while fast and fast.next:
              slow, fast = «slow.next, fast.next.next¦one step and two steps»
          # 2. cut the list and reverse the second half
          curr, slow.next = «slow.next, None¦take the second half and end the first»
          prev = None
          while curr:
              nxt = curr.next
              curr.next = «prev¦turn the arrow around»
              prev, curr = curr, nxt
          # 3. weave the halves together
          first, second = head, «prev¦head of the reversed half»
          while second:  # the second half is never longer
              next_first, next_second = first.next, second.next
              first.next = «second¦front node points to the back node»
              second.next = «next_first¦back node points to the next front node»
              first, second = next_first, next_second
  """,
  idiom="""Large linked list problems are usually small ones in a row. The comments name the three parts; at work you would make them separate functions.""",
  time="O(n)", space="O(1)", big="Three linear passes over at most n nodes, using a few references.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(n)"), ("O(n log n)", "O(1)")],
  take="Need the back of a singly linked list? Find the middle, reverse the second half, then merge.",
  vis=[([[1, 2, 3, 4]], [1, 4, 2, 3], "First, last, second, third."), ([[1, 2, 3, 4, 5]], [1, 5, 2, 4, 3], "The middle node ends up last."), ([[1]], [1], "Nothing to do.")],
  hid=[("two nodes", [[1, 2]]), ("three nodes", [[1, 2, 3]]), ("equal values", [[2, 2, 2, 2]]), ("six nodes", [[1, 2, 3, 4, 5, 6]]), ("large even", "[list(range(20000))]"), ("large odd", "[list(range(19999))]")])

@viz(143, "Split, reverse, weave")
def _(v):
    a = [1, 2, 3, 4, 5]; s, f = 0, 1
    v("Step 1: find the middle. slow moves one node, fast moves two.", ll(a, "list", slow=s, fast=f))
    while f < 5 and f + 1 < 5:
        s, f = s + 1, f + 2; v("Move slow by one and fast by two.", ll(a, "list", slow=s, fast=f))
    v("fast cannot go on, so slow marks the end of the first half. Cut here.", ll(a, "list", [(0, 1), (1, 2), (3, 4)], on=[2], slow=2))
    v("Step 2: reverse the second half. 4 → 5 becomes 5 → 4.", ll(a, "list", [(0, 1), (1, 2), (4, 3, "active")], on=[3, 4], first=0, second=4))
    v("Step 3: weave. 1 points to 5, and 5 points to 2.", ll(a, "list", [(0, 4, "active"), (4, 1, "active"), (1, 2)], on=[0, 4], done=[0, 4], first=1, second=3))
    v("2 points to 4, and 4 points to 3. The second half is used up.", ll(a, "list", [(0, 4), (4, 1), (1, 3, "active"), (3, 2, "active")], on=[1, 3], done=[0, 4, 1, 3]))
    v("Following the arrows gives 1, 5, 2, 4, 3.", ll([1, 5, 2, 4, 3], "result", done=range(5)))

problem(2, mins=30, pre=["21"], badge="carry with divmod",
  tool="""`divmod(total, 10)` splits a number into tens and ones in one step: `carry, digit = divmod(17, 10)` gives 1 and 7.
  `while a or b or carry:` keeps going as long as *any* of the three is truthy.""",
  warm="""
  carry, digit = divmod(17, 10)
  print(carry, digit)
  print(bool(None or 0), bool(None or 1))
  """,
  swift="Swift conditions need real Bools, so this would be `a != nil || b != nil || carry > 0`.",
  desc="""Two non-negative numbers are stored as linked lists, one digit per node, with the *ones digit first*. So 342 is 2 → 4 → 3. Return their sum in the same format.""",
  cons=["1 to 100 nodes per list", "No leading zeros, except for the number 0"],
  quiz=["What is 5 plus 5 in this format?", "0 → 1", "1 → 0", "10", "5 + 5 = 10: the ones digit 0 comes first, then a new node for the carry."],
  params=["list", "list"], returns="list",
  hints=["Add as you learned at school, starting with the ones. The lists are already in the right order for that.",
    "Go through both lists together and carry the tens over. Treat a missing node as 0. Do not forget a carry that is left at the end.",
    """```
    dummy = tail = new node; carry = 0
    while l1 or l2 or carry:
        total = carry
        if l1: add its value, advance
        if l2: add its value, advance
        carry, digit = divmod(total, 10)
        attach a node with digit
    return dummy.next
    ```"""],
  brute="""
  class Solution:
      def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
          def to_int(node):
              digits = []
              while node:
                  digits.append(str(node.val))
                  node = node.next
              return int("".join(reversed(digits)))

          head = None
          for ch in str(to_int(l1) + to_int(l2)):
              head = ListNode(int(ch), head)
          return head
  """, slow="Works because Python integers have no size limit. In most languages 100 digits would overflow.",
  best="""
  class Solution:
      def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
          dummy = tail = ListNode()
          carry = 0
          while «l1 or l2 or carry¦is there a digit or a carry left?»:
              total = «carry¦start with what was carried over»
              if l1:
                  total += l1.val
                  l1 = l1.next
              if l2:
                  total += l2.val
                  l2 = «l2.next¦advance the second list»
              carry, digit = «divmod(total, 10)¦split into tens and ones»
              tail.next = «ListNode(digit)¦a new node for this digit»
              tail = tail.next
          return dummy.next
  """,
  idiom="""Putting `carry` into the loop condition removes the usual extra `if carry:` after the loop.""",
  time="O(max(n, m))", space="O(max(n, m))", big="One step per digit of the longer number. The result has at most one digit more.",
  wrong=[("O(n · m)", "O(1)"), ("O(max(n, m))", "O(1)"), ("O(n²)", "O(n)")],
  take="Digit-by-digit addition: loop while there are digits or a carry, and split with divmod.",
  vis=[([[2, 4, 3], [5, 6, 4]], [7, 0, 8], "342 + 465 = 807."), ([[5], [5]], [0, 1], "The carry creates a new node."), ([[0], [0]], [0], "0 + 0 = 0.")],
  hid=[("different lengths", [[9, 9, 9, 9], [1]]), ("zero plus number", [[0], [7, 3]]), ("no carry", [[1, 2], [3, 4]]), ("carry in the middle", [[5, 5], [5, 4]]), ("carry chain", [[9, 9], [9, 9, 9]]), ("100 digits", "[[9] * 100, [1]]")])

@viz(2, "Adding from the ones digit")
def _(v):
    a, b = [2, 4, 9], [5, 6]; c = 0; r = []
    v("The ones digits come first, so we can add from left to right.", ll(a, "l1 (942)", l1=0), ll(b, "l2 (65)", l2=0), var(carry=c))
    for i in range(4):
        x = a[i] if i < 3 else 0; y = b[i] if i < 2 else 0
        if i == 3 and not c: break
        t = x + y + c; old = c; c, d = divmod(t, 10); r.append(d)
        v(f"{x} + {y} + carry {old} = {t}. Write {d} and carry {c}." if i < 2 else (f"l2 has ended and counts as 0: {x} + carry {old} = {t}. Write {d}, carry {c}." if i == 2 else f"Both lists have ended, but the carry {old} still needs a node."), ll(a, "l1 (942)", on=[i], l1=i), ll(b, "l2 (65)", on=[i], l2=i), ll(r, "result", on=[i]), var(carry=c))
    v("The result reads 7 → 0 → 0 → 1, which is 1007 = 942 + 65.", ll(r, "result", done=range(len(r))))

problem(138, mins=35, pre=["206", "1"], badge="objects as dict keys",
  tool="""Objects of your own classes can be dict keys. By default they are compared by identity, so two nodes with equal values are different keys.
  `d.get(key)` returns None if the key is missing. That is helpful when the key itself may be None.""",
  warm="""
  a, b = ListNode(1), ListNode(1)
  names = {a: "first", b: "second"}
  print(names[a], names[b])
  print(names.get(None))
  """,
  swift="In Swift a class must adopt Hashable first. In Python every object has a default identity-based hash.",
  desc="""Each node of a linked list has a `next` reference and a `random` reference, which may point to any node of the list or to None. Build a complete copy made only of new nodes, with the same structure, and return its head.""",
  cons=["0 to 1,000 nodes", "Shown as pairs [value, index of the random node or None]", "No reference in the copy may lead to an original node"],
  quiz=["While copying the first node, its random target may be a node you have not copied yet. What helps?", "Creating all copies first and connecting them afterwards", "Ignoring random until the end and guessing", "Pointing to the original for now", "Once every original has a copy, each connection is a simple lookup."],
  params=["randomList"], returns="randomList",
  hints=["The hard part is translating “points to that old node” into “points to the matching new node”. What structure translates one thing into another?",
    "First pass: create a new node for each old one and store old → new in a dict. Second pass: set next and random of each copy by looking them up.",
    """```
    copies = {}
    first pass over the list: copies[node] = Node(node.val)
    second pass:
        copies[node].next   = copy of node.next
        copies[node].random = copy of node.random
    return the copy of head
    ```
    `copies.get(None)` conveniently gives None."""],
  brute="""
  class Solution:
      def copyRandomList(self, head: "Optional[Node]") -> "Optional[Node]":
          old, node = [], head
          while node:
              old.append(node)
              node = node.next
          new = [Node(n.val) for n in old]
          for i, n in enumerate(old):
              if i + 1 < len(new):
                  new[i].next = new[i + 1]
              for j, other in enumerate(old):
                  if n.random is other:
                      new[i].random = new[j]
          return new[0] if new else None
  """, slow="Searches the whole list for the position of every random target.",
  best="""
  class Solution:
      def copyRandomList(self, head: "Optional[Node]") -> "Optional[Node]":
          copies = {}  # old node -> new node
          node = head
          while node:
              copies[node] = «Node(node.val)¦a new node with the same value»
              node = node.next
          node = «head¦start again for the second pass»
          while node:
              copy = copies[node]
              copy.next = «copies.get(node.next)¦the copy of the next node, or None»  # .get(None) is None
              copy.random = «copies.get(node.random)¦the copy of the random node, or None»
              node = node.next
          return «copies.get(head)¦the copy of the first node»
  """,
  idiom="""`.get` removes four `if … is None` checks. An O(1)-memory version interleaves copies with originals, but the dict is what you should reach for first.""",
  time="O(n)", space="O(n)", big="Two passes with O(1) lookups. The dict holds one entry per node.",
  wrong=[("O(n²)", "O(1)"), ("O(n)", "O(1)"), ("O(n log n)", "O(n)")],
  take="Copying a structure with arbitrary links: map old → new in a dict, then connect by lookup.",
  vis=[([[[7, None], [3, 0], [9, 1]]], [[7, None], [3, 0], [9, 1]], "3 points at random to 7, and 9 to 3."), ([[[1, 0]]], [[1, 0]], "A node pointing to itself."), ([[]], [], "Empty list.")],
  hid=[("no random links", [[[1, None], [2, None]]]), ("equal values", [[[3, 1], [3, 0], [3, None]]]), ("forward links", [[[1, 2], [2, 2], [3, 0]]]), ("all to the last", [[[1, 3], [2, 3], [3, 3], [4, 3]]]), ("single without random", [[[5, None]]]), ("large input", "[[[i, (i * 7) % 1000] for i in range(1000)]]")])

@viz(138, "A dictionary from old to new")
def _(v):
    a = [7, 3, 9]; nxt = [(0, 1), (1, 2)]; rnd = [(1, 0, "random"), (2, 1, "random")]; m = {}
    v("Dashed arrows are the random references. The copy may not use any of these nodes.", ll(a, "original", nxt + rnd), mp("copies", m))
    for i, x in enumerate(a):
        m[f"old {x}"] = f"new {x}"; v(f"First pass: create a new node for {x} and remember which old node it belongs to.", ll(a, "original", nxt + rnd, on=[i], node=i), ll([f"{y}′" for y in a[:i + 1]], "copy", []), mp("copies", m, f"old {x}"))
    e = []
    for i, x in enumerate(a):
        if i < 2: e.append((i, i + 1))
        if i: e.append((i, i - 1, "random"))
        v(f"Second pass: connect {x}′. next is the copy of {a[i + 1] if i < 2 else None}, random is the copy of {a[i - 1] if i else None}.", ll(a, "original", nxt + rnd, on=[i], node=i), ll([f"{y}′" for y in a], "copy", list(e), on=[i]), mp("copies", m, f"old {x}"))

problem(287, mins=40, pre=["141"], badge="values as pointers",
  tool="""If a list of length n + 1 only contains values from 1 to n, every value is also a valid index. You can then *follow* it like a linked list: `i = nums[i]`.""",
  warm="""
  nums = [2, 3, 1, 3]
  i = 0
  for _ in range(5):
      i = nums[i]
      print(i, end=" ")
  print()
  """,
  swift="Nothing new here for Swift. It is the same indexing, used as a jump.",
  desc="""`nums` has n + 1 numbers, each between 1 and n. Exactly one number appears more than once (possibly several times). Find it without changing the list and with constant extra memory.""",
  cons=["1 ≤ n ≤ 100,000", "Do not modify nums", "O(1) extra memory"],
  quiz=["Why can index 0 never be part of a loop when you follow i → nums[i]?", "No value is 0, so nothing points to it", "nums[0] is always 1", "Index 0 is always the duplicate", "Values start at 1. Index 0 is therefore a safe starting point outside the loop."],
  hints=["Sorting changes the list and a set needs memory. But read each value as “go to this index”, and the list becomes a path. What does a repeated value mean for that path?",
    "Two positions with the same value lead to the same index, so the path contains a cycle and the duplicate is its entrance. First let slow and fast meet, then find the entrance.",
    """```
    slow = fast = 0
    repeat: slow = nums[slow]; fast = nums[nums[fast]]
        until they are equal
    slow2 = 0
    while slow and slow2 differ: move both one step
    return slow
    ```
    Python has no do-while. Use `while True:` with `break`."""],
  brute="""
  class Solution:
      def findDuplicate(self, nums: list[int]) -> int:
          for i in range(len(nums)):
              for j in range(i + 1, len(nums)):
                  if nums[i] == nums[j]:
                      return nums[i]
  """, slow="Meets the memory rule but needs O(n²) comparisons.",
  best="""
  class Solution:
      def findDuplicate(self, nums: list[int]) -> int:
          slow = fast = 0
          while True:  # Python's replacement for do-while
              slow = «nums[slow]¦one jump»
              fast = «nums[nums[fast]]¦two jumps»
              if slow == fast:
                  «break¦they met inside the cycle»
          finder = «0¦a second walker from the start»
          while finder != slow:
              finder = nums[finder]
              slow = «nums[slow]¦both now move at the same speed»
          return slow  # they meet at the entrance of the cycle
  """,
  idiom="""Why the entrance? When they meet, fast has walked exactly one or more full cycles further than slow. So the distance from the start to the entrance equals the distance from the meeting point to the entrance, apart from full rounds.""",
  time="O(n)", space="O(1)", big="Both phases take at most a small multiple of n jumps.",
  wrong=[("O(n log n)", "O(1)"), ("O(n)", "O(n)"), ("O(n²)", "O(1)")],
  take="Values that are valid indexes form a linked list; a duplicate is the entrance of its cycle.",
  vis=[([[1, 3, 4, 2, 2]], 2, "2 appears twice."), ([[3, 1, 3, 4, 2]], 3, "3 appears twice."), ([[2, 2, 2, 2]], 2, "It may appear more than twice.")],
  hid=[("smallest case", [[1, 1]]), ("duplicate at the ends", [[4, 1, 2, 3, 4]]), ("three copies", [[1, 4, 4, 2, 4]]), ("neighbours", [[1, 2, 3, 3]]), ("n itself repeats", [[5, 1, 2, 3, 4, 5]]), ("large input", "[list(range(1, 30001)) + [29999]]")])

@viz(287, "Following values as jumps")
def _(v):
    a = [1, 3, 4, 2, 2]; lab = list(range(5)); e = [(i, x) for i, x in enumerate(a)]
    P = [(0.05, 0.5), (0.3, 0.5), (0.6, 0.5), (0.45, 0.1), (0.9, 0.5)]
    def g(on, **b): return graph(lab, e, "index → nums[index]", on=on, directed=True, pos=P, badge={k: n for n, k in b.items()} if len(set(b.values())) == len(b) else {list(b.values())[0]: " = ".join(b)})
    v("Draw an arrow from each index to the index its value names. Indexes 3 and 4 both contain 2, so two arrows arrive at 2.", arr(a), g([2]))
    s = f = 0
    while True:
        s, f = a[s], a[a[f]]
        v(f"slow jumps once to {s}, fast jumps twice to {f}." + (" They meet, so there is a cycle." if s == f else ""), arr(a, on=[s, f], slow=s, fast=f), g([s, f], slow=s, fast=f))
        if s == f: break
    t = 0
    v("Start a second walker at index 0. From now on both move one jump at a time.", arr(a, slow=s, finder=t), g([s, t], slow=s, finder=t))
    while t != s:
        t, s = a[t], a[s]; v(f"finder is at {t}, slow is at {s}." + (" They meet at the entrance of the cycle, and that is the duplicate." if t == s else ""), arr(a, on=[t, s], slow=s, finder=t), g([s, t], slow=s, finder=t))

problem(146, mins=50, pre=["155", "138"], badge="OrderedDict",
  tool="""`OrderedDict` is a dict that can also change the order of its keys: `move_to_end(key)` makes a key the newest, `popitem(last=False)` removes the oldest. Both are O(1).
  Internally it is a dict combined with a doubly linked list, which is exactly what this problem is about.""",
  warm="""
  from collections import OrderedDict
  d = OrderedDict(a=1, b=2, c=3)
  d.move_to_end("a")
  print(list(d))
  print(d.popitem(last=False))
  """,
  swift="Swift dictionaries have no order at all. Python's plain dict keeps insertion order, and OrderedDict adds reordering.",
  desc="""Build a class `LRUCache` that holds at most `capacity` entries. `get(key)` returns the value or -1. `put(key, value)` stores or replaces a value; if there are then too many entries, the one that has not been used for the longest time is removed. Both count as use, and both must be O(1).""",
  cons=["1 ≤ capacity ≤ 3,000", "Up to 200,000 calls"],
  quiz=["Capacity 2: put 1, put 2, get 1, put 3. Which key is removed?", "2, because 1 was used more recently", "1, because it was added first", "None", "get refreshes a key. This is the difference between least recently *used* and first in, first out."],
  kind="design", cls="LRUCache",
  hints=["You need two things at once: finding a key instantly, and knowing which key was used longest ago. One structure is good at the first, another at the second.",
    "Combine a dict (key → node) with a doubly linked list ordered by use. A used node moves to the newest end. The node at the oldest end is the one to evict.",
    """```
    get: if missing return -1; move the node to the newest end; return its value
    put: if the key exists, unlink the old node
         insert a new node at the newest end
         if over capacity: unlink the oldest node and delete its key
    ```
    Two dummy nodes at the ends mean that unlinking and inserting never meet None. Helpers: `_unlink(node)` and `_append(node)`."""],
  brute="""
  class LRUCache:
      def __init__(self, capacity: int):
          self.capacity = capacity
          self.items = []

      def get(self, key: int) -> int:
          for i, (k, value) in enumerate(self.items):
              if k == key:
                  self.items.append(self.items.pop(i))
                  return value
          return -1

      def put(self, key: int, value: int) -> None:
          self.items = [item for item in self.items if item[0] != key]
          self.items.append((key, value))
          if len(self.items) > self.capacity:
              self.items.pop(0)
  """, slow="A single list in order of use: every call scans it.",
  best="""
  class Entry:
      def __init__(self, key=0, value=0):
          self.key, self.value = key, value
          self.prev = self.next = None


  class LRUCache:
      def __init__(self, capacity: int):
          self.capacity = capacity
          self.nodes = {}  # key -> its Entry in the list
          self.oldest, self.newest = Entry(), Entry()  # dummies at both ends
          self.oldest.next, self.newest.prev = self.newest, self.oldest

      def _unlink(self, node):
          node.prev.next, node.next.prev = «node.next, node.prev¦let the neighbours skip this node»

      def _append(self, node):  # insert just before the newest dummy
          last = self.newest.prev
          node.prev, node.next = «last, self.newest¦its two neighbours»
          last.next = self.newest.prev = node

      def get(self, key: int) -> int:
          if key not in self.nodes:
              return -1
          node = self.nodes[key]
          «self._unlink(node)¦take it out of its old place»
          self._append(node)  # used just now, so it is the newest
          return node.value

      def put(self, key: int, value: int) -> None:
          if key in self.nodes:
              self._unlink(self.nodes[key])
          node = self.nodes[key] = Entry(key, value)
          «self._append(node)¦a stored entry is the newest»
          if len(self.nodes) > self.capacity:
              victim = «self.oldest.next¦the least recently used entry»
              self._unlink(victim)
              del self.nodes[«victim.key¦why does an entry store its key?»]  # del removes a dict entry
  """,
  idiom="""With `OrderedDict` the whole class is about ten lines, and at work you would use that or `functools.lru_cache`. Interviewers usually want the linked list, because it shows why O(1) is possible.""",
  time="O(1) per call", space="O(capacity)", big="Every call does one dict lookup and changes a fixed number of references.",
  wrong=[("O(n) per call", "O(capacity)"), ("O(log n) per call", "O(capacity)"), ("O(1) per call", "O(1)")],
  take="Fast lookup plus order of use: a dict pointing into a doubly linked list.",
  vis=[([["LRUCache", "put", "put", "get", "put", "get", "get"], [[2], [1, 10], [2, 20], [1], [3, 30], [2], [1]]], [None, None, None, 10, None, -1, 10], "Key 2 is evicted because 1 was read more recently."), ([["LRUCache", "put", "put", "get", "get"], [[1], [1, 1], [2, 2], [1], [2]]], [None, None, None, -1, 2], "With capacity 1 every new key evicts the old one.")],
  hid=[("replace refreshes", [["LRUCache", "put", "put", "put", "put", "get", "get", "get"], [[2], [1, 1], [2, 2], [1, 9], [3, 3], [1], [2], [3]]]), ("missing key", [["LRUCache", "get"], [[3], [5]]]), ("replace at full capacity", [["LRUCache", "put", "put", "put", "get", "get"], [[2], [1, 1], [2, 2], [2, 7], [1], [2]]]), ("failed get does not count", [["LRUCache", "put", "put", "get", "put", "get"], [[2], [1, 1], [2, 2], [9], [3, 3], [1]]]), ("zero as value", [["LRUCache", "put", "get"], [[1], [0, 0], [0]]]), ("many calls", "[['LRUCache'] + ['put'] * 10000 + ['get'] * 10000, [[3000]] + [[i, i] for i in range(10000)] + [[i] for i in range(10000)]]")])

@viz(146, "Oldest on the left, newest on the right")
def _(v):
    o = [1, 2]; val = {1: 10, 2: 20}
    def show(msg, on=None, key=None): v(msg, ll([f"{k}:{val[k]}" for k in o], "order of use (oldest → newest)", on=[o.index(on)] if on in o else None), mp("nodes", {k: f"entry {k}" for k in val}, key), var(capacity=2))
    show("Two entries are stored. The dict finds a node instantly, the list knows the order of use.")
    show("get(1): the dict leads straight to entry 1.", 1, 1)
    o.remove(1); o.append(1); show("It was just used, so unlink it and insert it at the newest end. Only a few references change.", 1, 1)
    val[3] = 30; o.append(3); show("put(3, 30): add it as the newest entry. Now there are three entries, one too many.", 3, 3)
    show("The node at the oldest end is 2. It stores its own key, so we know which dict entry to delete.", 2, 2)
    o.remove(2); del val[2]; show("Entry 2 is gone from both structures. get(2) would now return -1.")

problem(23, mins=45, pre=["21"], badge="while len(x) > 1",
  tool="""A useful pattern for tournaments: combine items in pairs until one is left. `range(0, len(items), 2)` gives every second index.
  Remember that a loop variable does not change the list. Build a new list for the next round.""",
  warm="""
  items = [3, 9, 4, 1, 5]
  while len(items) > 1:
      items = [max(items[i:i + 2]) for i in range(0, len(items), 2)]
      print(items)
  """,
  swift="`stride(from: 0, to: n, by: 2)` in Swift. The slice `items[i:i + 2]` is allowed to be shorter at the end.",
  desc="""`lists` is a Python list of linked lists, each sorted in increasing order. Combine all of them into one sorted linked list and return its head.""",
  cons=["0 ≤ number of lists k ≤ 10,000", "At most 10,000 nodes in total", "Lists may be empty"],
  quiz=["What has to be returned for `lists = []`?", "None", "A node with the value 0", "It raises IndexError", "With no lists at all, `lists[0]` would fail, so this case needs its own check."],
  params=["lists"], returns="list",
  hints=["You can already merge two sorted lists. In which order should you merge k of them so that no node is touched too often?",
    "Merge in pairs, like a tournament: k lists become k / 2, then k / 4 … Each node takes part in only log k merges.",
    """```
    if there are no lists: return None
    while more than one list is left:
        merged = []
        for every pair: merged.append(merge(first, second or None))
        lists = merged
    return lists[0]
    ```
    Reuse the merge from Problem 21 as a helper method."""],
  brute="""
  class Solution:
      def mergeKLists(self, lists: list[Optional[ListNode]]) -> Optional[ListNode]:
          values = []
          for node in lists:
              while node:
                  values.append(node.val)
                  node = node.next
          head = None
          for value in sorted(values, reverse=True):
              head = ListNode(value, head)
          return head
  """, slow="Collects and sorts all values. O(n log n) with O(n) memory, and it does not use the existing order.",
  best="""
  class Solution:
      def mergeKLists(self, lists: list[Optional[ListNode]]) -> Optional[ListNode]:
          if «not lists¦are there no lists at all?»:
              return None
          while «len(lists) > 1¦is there still something to merge?»:
              merged = []
              for i in «range(0, len(lists), 2)¦every second index»:
                  second = «lists[i + 1] if i + 1 < len(lists) else None¦the partner, or None for an odd one out»
                  merged.append(self._merge(lists[i], second))
              lists = «merged¦the winners play the next round»
          return lists[0]

      def _merge(self, a, b):  # Problem 21
          dummy = tail = ListNode()
          while a and b:
              if a.val <= b.val:
                  tail.next, a = a, a.next
              else:
                  tail.next, b = b, b.next
              tail = tail.next
          tail.next = a or b
          return dummy.next
  """,
  idiom="""A heap of the k front nodes gives the same complexity, and you will learn heaps soon. Then return to this problem: `heapq` needs a tie-breaker because nodes cannot be compared with `<`.""",
  time="O(n log k)", space="O(k)", big="There are about log k rounds and every round touches each of the n nodes once. The list of heads needs O(k).",
  wrong=[("O(n · k)", "O(1)"), ("O(n)", "O(k)"), ("O(k log n)", "O(1)")],
  take="Merging many sorted lists: pair them up like a tournament, giving log k rounds.",
  vis=[([[[1, 5], [2, 4], [3]]], [1, 2, 3, 4, 5], "Three lists become one."), ([[]], [], "No lists."), ([[[]]], [], "One list, but it is empty.")],
  hid=[("single list", [[[1, 2, 3]]]), ("some empty", [[[], [1], [], [0, 2]]]), ("equal values", [[[1, 1], [1], [1, 1, 1]]]), ("negatives", [[[-5, 3], [-7, -6], [0]]]), ("five lists", [[[5], [4], [3], [2], [1]]]), ("large input", "[[[i, i + 5000] for i in range(5000)]]")])

@viz(23, "A tournament of merges")
def _(v):
    L = [[1, 5], [2, 4], [3], [0, 6]]
    v("Four sorted lists. Merging them one after another would touch the first nodes again and again. Pair them up instead.", *[ll(x, f"list {i}") for i, x in enumerate(L)])
    v("Round 1, first pair: merge list 0 and list 1.", ll(L[0], "list 0", on=[0, 1]), ll(L[1], "list 1", on=[0, 1]), ll(sorted(L[0] + L[1]), "merged A", done=range(4)))
    v("Round 1, second pair: merge list 2 and list 3.", ll(L[2], "list 2", on=[0]), ll(L[3], "list 3", on=[0, 1]), ll(sorted(L[2] + L[3]), "merged B", done=range(3)))
    v("Round 2: only two lists are left, so merge them.", ll([1, 2, 4, 5], "merged A", on=range(4)), ll([0, 3, 6], "merged B", on=range(3)))
    v("Done after 2 rounds. 4 lists need log₂ 4 = 2 rounds, and each node was moved twice.", ll(sorted(sum(L, [])), "result", done=range(7)))

problem(25, mins=50, pre=["206", "19"], badge="return in a loop",
  tool="""A `return` inside a loop leaves the whole function at once, no matter how deeply nested it is. That is often clearer than a flag variable.
  Methods can call other methods of the same object with `self.name(...)`.""",
  warm="""
  def third(node):
      for _ in range(2):
          node = node.next
          if node is None:
              return "too short"
      return node.val
  print(third(ListNode(1, ListNode(2, ListNode(3)))))
  print(third(ListNode(1)))
  """,
  swift="Nothing new here for Swift.",
  desc="""Take the list in groups of `k` nodes and reverse each group. If fewer than `k` nodes are left at the end, they keep their order. Return the new head. Only references may change, not values.""",
  cons=["1 ≤ k ≤ number of nodes ≤ 5,000", "O(1) extra memory"],
  quiz=["The list is 1 → 2 → 3 → 4 → 5 and k = 2. What happens to 5?", "It stays at the end", "It moves to the front", "It is removed", "A group with fewer than k nodes is left alone."],
  params=["list", "json"], returns="list",
  hints=["You can reverse a list. Here you reverse one piece at a time, and the challenge is connecting each piece with the part before and after it.",
    "Keep a reference to the node before the group. Find the k-th node; if it does not exist you are done. Reverse the group, connect both ends, and continue behind it.",
    """```
    dummy before head; before = dummy
    loop:
        kth = the node k steps after before; if None: return dummy.next
        after = kth.next
        reverse the nodes from before.next to kth, with prev starting at after
        first = before.next           # now the last node of the group
        before.next = kth
        before = first
    ```
    Starting the reversal with `prev = after` connects the group's end automatically."""],
  brute="""
  class Solution:
      def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
          values = []
          while head:
              values.append(head.val)
              head = head.next
          for i in range(0, len(values) - k + 1, k):
              values[i : i + k] = values[i : i + k][::-1]
          for value in reversed(values):
              head = ListNode(value, head)
          return head
  """, slow="Easy with Python slices, but it uses O(n) memory and creates new nodes.",
  best="""
  class Solution:
      def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
          dummy = ListNode(0, head)
          before = dummy  # node just before the current group
          while True:
              kth = before
              for _ in range(k):
                  kth = kth.next
                  if «kth is None¦is the group too short?»:
                      return dummy.next  # leave the rest as it is
              after = «kth.next¦the first node behind the group»
              prev, curr = «after, before.next¦start so that the group's end points to after»
              while «curr is not after¦are we still inside the group?»:
                  curr.next, prev, curr = prev, curr, curr.next  # one-line reversal step
              first = before.next  # was first, is now last in the group
              before.next = «kth¦the k-th node now leads the group»
              before = «first¦the next group starts behind this node»
  """,
  idiom="""In `curr.next, prev, curr = prev, curr, curr.next` the right side is read before anything changes. The target `curr` must come last, otherwise `curr.next` would refer to the wrong node.""",
  time="O(n)", space="O(1)", big="Each node is visited twice: once to find the k-th node, once to reverse.",
  wrong=[("O(n · k)", "O(1)"), ("O(n)", "O(n)"), ("O(n log k)", "O(1)")],
  take="Reversing part of a list: remember the node before and the node after, reverse, then reconnect both ends.",
  vis=[([[1, 2, 3, 4, 5], 2], [2, 1, 4, 3, 5], "5 has no partner and stays."), ([[1, 2, 3, 4, 5], 3], [3, 2, 1, 4, 5], "Only one complete group."), ([[1, 2], 2], [2, 1], "The whole list is one group.")],
  hid=[("k = 1 changes nothing", [[1, 2, 3], 1]), ("single node", [[9], 1]), ("k equals length", [[1, 2, 3, 4], 4]), ("exact multiple", [[1, 2, 3, 4, 5, 6], 3]), ("one short", [[1, 2, 3, 4, 5], 6 - 1]), ("equal values", [[7, 7, 8, 8], 2]), ("large input", "[list(range(5000)), 7]")])

@viz(25, "Reverse a group and reconnect it")
def _(v):
    a = ["dummy", 1, 2, 3, 4, 5]
    v("k = 2. before marks the node in front of the current group.", ll(a, "list", before=0), var(k=2))
    v("Walk k = 2 steps to find the last node of the group. It exists, so this group will be reversed.", ll(a, "list", on=[1, 2], before=0, kth=2, after=3))
    v("Reverse the group. 2 points to 1, and 1 points to the node behind the group.", ll(a, "list", [(0, 1), (2, 1, "active"), (1, 3, "active"), (3, 4), (4, 5)], on=[1, 2], before=0, kth=2, after=3))
    v("Connect the front: dummy points to 2. before moves to 1, the end of the finished group.", ll(["dummy", 2, 1, 3, 4, 5], "list", done=[1, 2], before=2))
    v("Next group: 3 and 4. The same steps again.", ll(["dummy", 2, 1, 3, 4, 5], "list", on=[3, 4], done=[1, 2], before=2, kth=4, after=5))
    v("The second group is reversed and connected.", ll(["dummy", 2, 1, 4, 3, 5], "list", done=[1, 2, 3, 4], before=4))
    v("From here, k steps lead past the end. The remaining node 5 keeps its place, so return dummy.next.", ll(["dummy", 2, 1, 4, 3, 5], "list", on=[5], done=[1, 2, 3, 4], before=4))
