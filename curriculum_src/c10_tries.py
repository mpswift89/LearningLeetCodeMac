from dsl import *


def trie_panel(words, title="trie", on="", done=""):
    """Draw a trie. on/done are prefixes whose nodes are highlighted."""
    labels, edges, index = ["•"], [], {"": 0}
    for w in words:
        for i in range(1, len(w) + 1):
            if w[:i] not in index:
                index[w[:i]] = len(labels); labels.append(w[i - 1]); edges.append((index[w[:i - 1]], index[w[:i]]))
    path = [index[done[:i]] for i in range(len(done) + 1) if done[:i] in index]
    return ntree(labels, edges, title, on=[index[on]] if on in index else None, done=path, badge={index[w]: "end" for w in words if w in index})


problem(208, mins=35, pre=["155", "104"], badge="setdefault()",
  tool="""`d.setdefault(key, {})` returns the value for key and first stores the default if the key is missing. This makes nested dicts very short.
  A **trie** is a tree in which each edge is a letter; words with the same beginning share a path.""",
  warm="""
  root = {}
  node = root
  for ch in "at":
      node = node.setdefault(ch, {})
  node["end"] = True
  print(root)
  """,
  swift="Like `d[key, default: X()]` with classes as values, except that setdefault really stores the default.",
  desc="""Build a class `Trie`: `insert(word)` stores a word, `search(word)` says whether exactly this word was stored, and `startsWith(prefix)` says whether any stored word begins with `prefix`.""",
  cons=["Lowercase letters, 1 to 2,000 characters", "Up to 30,000 calls"],
  quiz=["Only \"apple\" was inserted. What does `search(\"app\")` return?", "False, app was not stored as a word", "True, the path exists", "True, because startsWith is true", "The path exists, but no word ends there. That is why each node needs an end marker."],
  kind="design", cls="Trie",
  hints=["How does a paper dictionary use the fact that many words begin the same way?",
    "Each node has a dict from letter to child node and a flag that says whether a word ends here. All three methods walk letter by letter from the root.",
    """```
    class TrieNode: children = {}, is_word = False
    insert: walk, creating missing children; mark the last node
    walk(text): follow the letters; return the last node or None
    search: node exists and node.is_word
    startsWith: node exists
    ```
    A shared helper `_walk` saves repeating the loop."""],
  brute="""
  class Trie:
      def __init__(self):
          self.words = set()

      def insert(self, word: str) -> None:
          self.words.add(word)

      def search(self, word: str) -> bool:
          return word in self.words

      def startsWith(self, prefix: str) -> bool:
          return any(w.startswith(prefix) for w in self.words)
  """, slow="A set is perfect for whole words, but startsWith has to look at every word.",
  best="""
  class TrieNode:
      def __init__(self):
          self.children = «{}¦letter -> child node»
          self.is_word = False  # does a word end here?


  class Trie:
      def __init__(self):
          self.root = TrieNode()

      def insert(self, word: str) -> None:
          node = self.root
          for ch in word:
              node = node.children.setdefault(ch, «TrieNode()¦used only if the letter is missing»)
          «node.is_word = True¦mark the end of a word»

      def _walk(self, text):  # the node reached by text, or None
          node = self.root
          for ch in text:
              if «ch not in node.children¦does the path end here?»:
                  return None
              node = «node.children[ch]¦follow the letter»
          return node

      def search(self, word: str) -> bool:
          node = self._walk(word)
          return «node is not None and node.is_word¦path exists and a word ends there»

      def startsWith(self, prefix: str) -> bool:
          return «self._walk(prefix) is not None¦the path alone is enough»
  """,
  idiom="""A dict per node holds only letters that occur, whereas other languages often use an array of 26. The helper `_walk` starts with an underscore: this is Python's convention for "internal".""",
  time="O(L) per call", space="O(total letters)", big="L is the length of the word. It does not matter how many words are stored.",
  wrong=[("O(n · L) per call", "O(n)"), ("O(log n) per call", "O(n)"), ("O(1) per call", "O(1)")],
  take="Questions about prefixes: a trie with a children dict and an end-of-word flag per node.",
  vis=[([["Trie", "insert", "search", "search", "startsWith", "insert", "search"], [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]]], [None, None, True, False, True, None, True], "app only counts as a word after it has been inserted."), ([["Trie", "search", "startsWith"], [[], ["a"], ["a"]]], [None, False, False], "An empty trie knows nothing.")],
  hid=[("shared beginning", [["Trie", "insert", "insert", "search", "search", "startsWith"], [[], ["car"], ["cat"], ["car"], ["ca"], ["ca"]]]), ("longer than the word", [["Trie", "insert", "search", "startsWith"], [[], ["in"], ["inn"], ["inn"]]]), ("inserted twice", [["Trie", "insert", "insert", "search"], [[], ["go"], ["go"], ["go"]]]), ("different first letter", [["Trie", "insert", "startsWith"], [[], ["dog"], ["og"]]]), ("one inside the other", [["Trie", "insert", "insert", "search", "search", "search"], [[], ["abc"], ["ab"], ["ab"], ["abc"], ["a"]]]), ("many calls", "(lambda ws: [['Trie'] + ['insert'] * 5000 + ['startsWith'] * 5000, [[]] + [[w] for w in ws] + [[w[:4]] for w in ws]])([''.join(random.choice('abcd') for _ in range(8)) for _ in range(5000)])")])

@viz(208, "Words that share a path")
def _(v):
    v("The root stands for the empty text. Each edge below it is one letter.", trie_panel([]))
    v("insert(\"car\"): create c, a and r, then mark r as the end of a word.", trie_panel(["car"], on="car", done="ca"))
    v("insert(\"cat\"): c and a exist already and are reused. Only t is new.", trie_panel(["car", "cat"], on="cat", done="ca"))
    v("insert(\"do\"): a different first letter starts a new branch.", trie_panel(["car", "cat", "do"], on="do", done="d"))
    v("search(\"ca\"): the path exists, but the node a has no end marker, so the answer is False.", trie_panel(["car", "cat", "do"], on="ca", done="c"), var(is_word=False))
    v("startsWith(\"ca\"): for a prefix the existing path is enough, so True.", trie_panel(["car", "cat", "do"], on="ca", done="c"), var(result=True))
    v("search(\"cow\"): below c there is no o. Stop and return False.", trie_panel(["car", "cat", "do"], on="c"), var(missing="o"))

problem(211, mins=35, pre=["208", "79"], badge="any() over branches",
  tool="""`any(search(child) for child in node.children.values())` tries all branches and stops at the first True. Without a hit the result is False, also for an empty dict.""",
  warm="""
  children = {"a": 3, "b": 8}
  print(any(v > 5 for v in children.values()))
  print(any(v > 5 for v in {}.values()))
  """,
  swift="`children.values.contains { $0 > 5 }` in Swift.",
  desc="""Build a class `WordDictionary`: `addWord(word)` stores a word. `search(word)` says whether a stored word matches, where a dot `.` in the search text stands for any single letter.""",
  cons=["1 to 25 lowercase letters", "At most 2 dots in a search", "Up to 10,000 calls"],
  quiz=["\"at\" is stored. Does `search(\"...\")` match?", "No, the length has to match exactly", "Yes, dots match anything", "Yes, extra dots are ignored", "Each dot stands for exactly one letter."],
  kind="design", cls="WordDictionary",
  hints=["Without dots this is an ordinary trie. What changes at a dot?",
    "At a letter follow one child. At a dot try all children: that is a small depth-first search in the trie.",
    """```
    match(i, node):
        if i == len(word): return node.is_word
        if word[i] == ".": return whether any child matches from i + 1
        if the letter is missing: return False
        return match(i + 1, that child)
    ```"""],
  brute="""
  class WordDictionary:
      def __init__(self):
          self.words = []

      def addWord(self, word: str) -> None:
          self.words.append(word)

      def search(self, word: str) -> bool:
          return any(len(w) == len(word) and all(a in (b, ".") for a, b in zip(word, w)) for w in self.words)
  """, slow="Compares the pattern with every stored word.",
  best="""
  class TrieNode:
      def __init__(self):
          self.children = {}
          self.is_word = False


  class WordDictionary:
      def __init__(self):
          self.root = TrieNode()

      def addWord(self, word: str) -> None:
          node = self.root
          for ch in word:
              node = «node.children.setdefault(ch, TrieNode())¦get or create the child»
          node.is_word = True

      def search(self, word: str) -> bool:
          def match(i, node):  # does word[i:] match below node?
              if i == len(word):
                  return «node.is_word¦does a word end exactly here?»
              if word[i] == ".":
                  return any(«match(i + 1, child)¦try this branch for the next letter» for child in node.children.values())
              if word[i] not in node.children:
                  return False
              return «match(i + 1, node.children[word[i]])¦follow the one matching child»

          return match(0, self.root)
  """,
  idiom="""The recursion works on an index instead of slices like `word[1:]`, so no strings are copied.""",
  time="O(26^d · L) per search", space="O(total letters)", big="d is the number of dots; each of them can branch 26 times. Without dots it is O(L).",
  wrong=[("O(L) per search", "O(1)"), ("O(2^L) per search", "O(L)"), ("O(1) per search", "O(n)")],
  take="Wildcard search: walk a trie, and at a wildcard try every child.",
  vis=[([["WordDictionary", "addWord", "addWord", "search", "search", "search", "search"], [[], ["bad"], ["mad"], ["pad"], ["bad"], [".ad"], ["b.."]]], [None, None, None, False, True, True, True], "The dot matches b as well as m."), ([["WordDictionary", "addWord", "search", "search"], [[], ["at"], ["..."], [".."]]], [None, None, False, True], "The length must match.")],
  hid=[("empty dictionary", [["WordDictionary", "search"], [[], ["."]]]), ("prefix is not a word", [["WordDictionary", "addWord", "search", "search"], [[], ["ab"], ["a"], ["a."]]]), ("dot at the end", [["WordDictionary", "addWord", "addWord", "search", "search"], [[], ["run"], ["runs"], ["run."], ["ru."]]]), ("only one branch fits", [["WordDictionary", "addWord", "addWord", "search", "search"], [[], ["abx"], ["cby"], [".bx"], [".bz"]]]), ("two dots", [["WordDictionary", "addWord", "search", "search"], [[], ["tree"], ["t..e"], ["t..s"]]]), ("many calls", "(lambda ws: [['WordDictionary'] + ['addWord'] * 3000 + ['search'] * 3000, [[]] + [[w] for w in ws] + [['.' + w[1:3] + '.' + w[4:]] for w in ws]])([''.join(random.choice(string.ascii_lowercase) for _ in range(7)) for _ in range(3000)])")])

@viz(211, "A dot tries every branch")
def _(v):
    w = ["bad", "dad", "man"]
    v("Three words are stored. Search for “.an”.", trie_panel(w), arr(".an", "word", i=0))
    v("The dot matches any letter, so try b, d and m one after another.", trie_panel(w, on=""), arr(".an", "word", on=[0], i=0))
    v("Branch b: a follows, but below it there is only d and no n. Go back.", trie_panel(w, on="ba", done="b"), arr(".an", "word", on=[2], done=[0, 1], i=2))
    v("Branch d: the same, da is followed only by d. Go back.", trie_panel(w, on="da", done="d"), arr(".an", "word", on=[2], done=[0, 1], i=2))
    v("Branch m: a and then n exist, and n has an end marker. any() stops here and returns True.", trie_panel(w, on="man", done="ma"), arr(".an", "word", done=range(3)))

problem(212, mins=55, pre=["79", "208"], badge="dict.pop & pruning",
  tool="""`d.pop(key)` removes an entry and returns its value. `d.pop(key, None)` does not fail if it is missing.
  Storing the complete word at the end node avoids putting it together from single letters.""",
  warm="""
  node = {"a": {}, "word": "cat"}
  print(node.pop("word"))
  print(node.pop("word", None))
  print(node, not node["a"])
  """,
  swift="`d.removeValue(forKey:)` in Swift, which returns an optional.",
  desc="""You get a grid of letters `board` and a list `words`. Return all words from the list that can be read along a path of neighbouring cells, using no cell twice within a word. Each word appears once in the result.""",
  cons=["1 ≤ rows, columns ≤ 12", "Up to 30,000 words with up to 10 letters", "All words are different"],
  quiz=["Why not simply run Word Search for every word?", "Words with the same beginning would repeat the same paths", "It would give wrong results", "Cells could be used twice", "With 30,000 words the board would be searched 30,000 times. A trie follows all words at once."],
  compare="unordered",
  hints=["Turn the question around: walk through the board and ask at each step whether *any* word still begins like this.",
    "Put all words in a trie. Start a depth-first search at each cell and follow the trie at the same time. If the letter is not a child, stop. If a word ends here, record it.",
    """```
    build a trie; store the word at its end node
    search(r, c, node):
        if outside or the letter is not in node: return
        child = node[letter]
        if a word is stored at child: add it to the result and remove it
        mark the cell; search the 4 neighbours with child; restore the cell
        if child is now empty: remove it from node      # pruning
    ```
    Removing found words prevents repeats."""],
  brute="""
  class Solution:
      def findWords(self, board: list[list[str]], words: list[str]) -> list[str]:
          rows, cols = len(board), len(board[0])

          def exists(word, i, r, c, used):
              if i == len(word):
                  return True
              if not (0 <= r < rows and 0 <= c < cols) or (r, c) in used or board[r][c] != word[i]:
                  return False
              used = used | {(r, c)}
              return any(exists(word, i + 1, r + dr, c + dc, used) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))

          return [w for w in words if any(exists(w, 0, r, c, frozenset()) for r in range(rows) for c in range(cols))]
  """, slow="Searches the board again for every single word.",
  best="""
  class Solution:
      def findWords(self, board: list[list[str]], words: list[str]) -> list[str]:
          trie = {}  # nested dicts; the key "word" marks an end
          for word in words:
              node = trie
              for ch in word:
                  node = «node.setdefault(ch, {})¦get or create the child dict»
              node["word"] = word
          rows, cols = len(board), len(board[0])
          found = []

          def search(r, c, node):
              if not (0 <= r < rows and 0 <= c < cols) or «board[r][c] not in node¦does no word continue like this?»:
                  return  # a used cell contains "#", which is never in the trie
              letter = board[r][c]
              child = node[letter]
              if «"word" in child¦does a word end here?»:
                  found.append(«child.pop("word")¦take the word out, so it is found only once»)
              board[r][c] = "#"
              for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                  search(«r + dr, c + dc, child¦the neighbour, one level deeper in the trie»)
              board[r][c] = letter
              if «not child¦is this branch completely used up?»:
                  del node[letter]  # never walk here again

          for r in range(rows):
              for c in range(cols):
                  search(r, c, trie)
          return found
  """,
  idiom="""Nested dicts make a complete trie without a class. Deleting used-up branches looks like a detail, but on boards with many equal letters it makes a large difference.""",
  time="O(m · n · 4 · 3^(L-1))", space="O(total letters)", big="From each cell at most 4 and then 3 directions are followed, for words of length L. The number of words only affects building the trie.",
  wrong=[("O(words · m · n)", "O(1)"), ("O(m · n)", "O(L)"), ("O(L · words)", "O(m · n)")],
  take="Many words in one grid: put the words in a trie and let a grid DFS follow it.",
  vis=[([[["o", "a", "t"], ["e", "t", "h"], ["i", "n", "k"]], ["oath", "think", "tea", "note"]], ["oath"], "o → a → t → h. The others would need cells that are not neighbours."), ([[["a", "b"], ["c", "d"]], ["abdc", "abcd"]], ["abdc"], "b and c are only diagonal neighbours."), ([[["a"]], ["b"]], [], "Not on the board.")],
  hid=[("single cell", [[["a"]], ["a"]]), ("one inside the other", [[["c", "a", "r", "t"]], ["car", "cart", "art", "arc"]]), ("no cell twice", [[["a", "a"]], ["aa", "aaa"]]), ("word found on two paths", [[["a", "b"], ["b", "a"]], ["ab", "ba", "aba"]]), ("classic", [[["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]], ["oath", "pea", "eat", "rain", "hike"]]), ("many equal letters", "[[['a'] * 6 for _ in range(6)], ['a' * n for n in range(1, 9)] + ['a' * 8 + 'b']]")])

@viz(212, "Board and trie at the same time")
def _(v):
    b = [list("oat"), list("eth")]; w = ["oat", "oath", "eat"]
    v("All words are in one trie. oat and oath share their beginning.", grid(b, "board"), trie_panel(w))
    v("Start at o. The trie has a branch o, so it is worth going on.", grid(b, "board", on=[(0, 0)]), trie_panel(w, on="o"))
    v("Neighbours of o are a and e. The trie allows only a after o, so e is ignored.", grid(b, "board", on=[(0, 1)], dep=[(1, 0)], done=[(0, 0)]), trie_panel(w, on="oa", done="o"))
    v("t is reached on the right. A word ends here: record “oat” and remove its marker.", grid(b, "board", on=[(0, 2)], done=[(0, 0), (0, 1)]), trie_panel(["oath", "eat"], on="oat", done="oa"), st("found", ["oat"]))
    v("Do not stop: the trie continues with h, and h lies below. “oath” is found on the same path.", grid(b, "board", on=[(1, 2)], done=[(0, 0), (0, 1), (0, 2)]), trie_panel(["oath", "eat"], on="oath", done="oat"), st("found", ["oat", "oath"]))
    v("The branch o is used up, so it is deleted from the trie. Later searches will not enter it again.", grid(b, "board"), trie_panel(["eat"]), st("found", ["oat", "oath"]))
    v("Starting at e: a is only a diagonal neighbour of e, so “eat” cannot be read.", grid(b, "board", on=[(1, 0)], dep=[(0, 0), (1, 1)]), trie_panel(["eat"], on="e"), st("found", ["oat", "oath"]))
