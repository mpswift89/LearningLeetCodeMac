from dsl import *

problem(66, mins=15, pre=["Primer 7: Loops"], badge="reversed ranges",
  tool="""`range(len(a) - 1, -1, -1)` runs through all indexes from the last to 0. The second argument is -1, because the end is not included.
  `[1] + a` creates a new list with a 1 in front.""",
  warm="""
  a = [7, 8, 9]
  print(list(range(len(a) - 1, -1, -1)))
  print(list(reversed(a)), [1] + a)
  """,
  swift="`a.indices.reversed()` in Swift.",
  desc="""`digits` contains the digits of a whole number, the most significant one first. Add 1 and return the digits of the result.""",
  cons=["1 ≤ len(digits) ≤ 100", "No leading zeros, except for the number 0"],
  quiz=["What is the result for `[9, 9]`?", "[1, 0, 0]", "[9, 10]", "[0, 0]", "99 + 1 = 100: the result gets one digit longer."],
  hints=["How do you add 1 on paper? When do you have to go on to the next digit?",
    "From the right: a digit below 9 is increased and you are finished. A 9 becomes 0 and the carry moves on. If all were 9, a 1 is missing in front.",
    """```
    for i from the last to the first:
        if digits[i] < 9: digits[i] += 1; return digits
        digits[i] = 0
    return [1] + digits
    ```"""],
  brute="""
  class Solution:
      def plusOne(self, digits: list[int]) -> list[int]:
          number = int("".join(map(str, digits))) + 1
          return [int(ch) for ch in str(number)]
  """, slow="Python integers have no limit, so converting works. In most other languages 100 digits would overflow, and the point of the exercise is the carry.",
  best="""
  class Solution:
      def plusOne(self, digits: list[int]) -> list[int]:
          for i in range(«len(digits) - 1, -1, -1¦from the last index down to 0»):
              if «digits[i] < 9¦is there no carry?»:
                  digits[i] += 1
                  return «digits¦finished, nothing else changes»
              digits[i] = «0¦9 + 1 gives 0 and a carry»
          return «[1] + digits¦all digits were 9»
  """,
  idiom="""The early `return` replaces a carry variable. Only if all digits were 9 does the loop run to the end.""",
  time="O(n)", space="O(1)", big="At worst each digit is visited once. Only for all nines a new list is created.",
  wrong=[("O(1)", "O(n)"), ("O(n²)", "O(1)"), ("O(log n)", "O(log n)")],
  take="Adding with a carry: from the right, stop at the first digit that is not 9.",
  vis=[([[1, 2, 3]], [1, 2, 4], "123 + 1."), ([[1, 9]], [2, 0], "One carry."), ([[9]], [1, 0], "One digit more.")],
  hid=[("zero", [[0]]), ("all nines", [[9, 9, 9]]), ("nine in the middle", [[1, 9, 1]]), ("several carries", [[4, 9, 9]]), ("100 digits", [[9] * 100])])

@viz(66, "The carry moves left")
def _(v):
    a = [3, 9, 9]
    v("Begin with the last digit.", arr(a, "digits", i=2))
    for i in (2, 1): a[i] = 0; v(f"9 + 1 = 10: write 0 and carry the 1 to index {i - 1}.", arr(a, "digits", on=[i], i=i - 1), var(carry=1))
    a[0] = 4; v("3 is less than 9. Increase it and return, since there is no further carry.", arr(a, "digits", on=[0], done=[1, 2]))
    v("If all digits had been 9, a 1 would be placed in front: [1] + digits.", arr([1, 0, 0, 0], "999 + 1", on=[0]))

problem(202, mins=20, pre=["141", "217"], badge="divmod()",
  tool="""`divmod(n, 10)` returns quotient and remainder in one go: `n, digit = divmod(n, 10)` removes the last digit from n and gives it to you.""",
  warm="""
  n = 472
  while n:
      n, digit = divmod(n, 10)
      print(n, digit)
  """,
  swift="`n.quotientAndRemainder(dividingBy: 10)` in Swift.",
  desc="""Replace a number by the sum of the squares of its digits, again and again. If you arrive at 1, the number is happy. Unhappy numbers run in a circle forever. Return whether `n` is happy.""",
  cons=["1 ≤ n ≤ 2³¹ - 1"],
  quiz=["Can the sequence grow without limit?", "No, large numbers quickly become smaller", "Yes, for unhappy numbers", "Yes, if it contains a 9", "Even ten nines give only 10 · 81 = 810. So the values must repeat at some point."],
  hints=["If the sequence never reaches 1, what must happen sooner or later?",
    "A value repeats. Remember all values seen, or use slow and fast pointers as in Linked List Cycle.",
    """```
    seen = empty set
    while n != 1 and n not in seen:
        add n to seen
        n = sum of the squares of its digits
    return n == 1
    ```"""],
  brute="""
  class Solution:
      def isHappy(self, n: int) -> bool:
          for _ in range(1000):
              n = sum(int(ch) ** 2 for ch in str(n))
          return n == 1
  """, slow="Simply calculates 1,000 steps and looks at the result. It works, because 1 stays 1, but it gives no reason why 1,000 are enough.",
  best="""
  class Solution:
      def isHappy(self, n: int) -> bool:
          def next_number(n):
              total = 0
              while «n¦are there digits left?»:
                  n, digit = «divmod(n, 10)¦split off the last digit»
                  total += «digit * digit¦the square of the digit»
              return total

          seen = set()
          while n != 1 and «n not in seen¦is this value new?»:
              «seen.add(n)¦remember it»
              n = next_number(n)
          return «n == 1¦goal, or a circle?»
  """,
  idiom="""Shorter: `sum(int(ch) ** 2 for ch in str(n))`. `divmod` avoids the detour through text and works the same way in every language.""",
  time="O(log n)", space="O(log n)", big="The first step looks at log n digits. After that the values are small, and at most a few dozen different ones follow.",
  wrong=[("O(n)", "O(n)"), ("O(√n)", "O(1)"), ("O(n log n)", "O(1)")],
  take="Repeated calculation: it either arrives or runs in a circle; a set detects the repetition.",
  vis=[([19], True, "19 → 82 → 68 → 100 → 1."), ([2], False, "Runs in a circle."), ([1], True, "Already there.")],
  hid=[("seven", [7]), ("four, inside the circle", [4]), ("ten", [10]), ("large and happy", [1111111]), ("large number", [2147483647]), ("116", [116])])

@viz(202, "Arriving at 1 or going round")
def _(v):
    for n, end in ((19, "1 is reached: 19 is happy."), (20, "")):
        seen = []; x = n; v(f"Begin with {n} and square its digits.", arr([n], "sequence", on=[0]), st("seen", seen))
        while x != 1 and x not in seen:
            seen.append(x); y = sum(int(c) ** 2 for c in str(x)); v(f"Square the digits of {x} and add them: {' + '.join(c + '²' for c in str(x))} = {y}.", arr(seen + [y], "sequence", on=[len(seen)]), st("seen", seen)); x = y
        v(end or f"{x} was seen before. From here everything repeats, so {n} is not happy.", arr(seen + [x], "sequence", on=[len(seen)] + ([seen.index(x)] if x in seen else [])), st("seen", seen, x))

problem(48, mins=30, pre=["36"], badge="zip(*matrix)",
  tool="""`zip(*matrix)` swaps rows and columns: the star passes each row as a separate argument. `matrix[:] = ...` replaces the *contents* of the list, while `matrix = ...` would only give the name a new list.""",
  warm="""
  m = [[1, 2], [3, 4]]
  print([list(col) for col in zip(*m)])
  print([list(col) for col in zip(*m[::-1])])
  """,
  swift="Swift has no short form for transposing; two loops are needed.",
  desc="""Rotate the square `matrix` clockwise by 90 degrees. Change the given matrix itself, without creating a second one.""",
  cons=["1 ≤ n ≤ 20"],
  quiz=["Where does the number from the top left corner go?", "To the top right", "To the bottom left", "It stays", "Clockwise the top row becomes the right column."],
  params=["json"], returns="arg0",
  hints=["Rotating is hard to do in one go. Can you combine it from two simple reflections?",
    "First swap rows and columns (reflect along the diagonal). Then reverse each row.",
    """```
    for r in range(n):
        for c from r + 1 to n - 1:            # only above the diagonal
            swap matrix[r][c] and matrix[c][r]
    reverse every row
    ```
    If c started at 0, everything would be swapped twice."""],
  brute="""
  class Solution:
      def rotate(self, matrix: list[list[int]]) -> None:
          matrix[:] = [list(column) for column in zip(*matrix[::-1])]
  """, slow="Fast to write and good to know, but it needs a second matrix: O(n²) space.",
  best="""
  class Solution:
      def rotate(self, matrix: list[list[int]]) -> None:
          n = len(matrix)
          for r in range(n):
              for c in range(«r + 1, n¦only cells above the diagonal»):
                  matrix[r][c], matrix[c][r] = «matrix[c][r], matrix[r][c]¦swap the two mirror cells»
          for row in «matrix¦every row»:
              «row.reverse()¦reflect left and right in place»
  """,
  idiom="""`row.reverse()` changes the row in place, whereas `row[::-1]` would create a new one without changing the matrix. For a rotation to the left, reverse the *columns* after transposing.""",
  time="O(n²)", space="O(1)", big="Every cell is moved at most twice.",
  wrong=[("O(n)", "O(1)"), ("O(n²)", "O(n²)"), ("O(n² log n)", "O(1)")],
  take="Rotate by 90° clockwise: transpose, then reverse each row.",
  vis=[([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[7, 4, 1], [8, 5, 2], [9, 6, 3]], "The first row becomes the last column."), ([[[1]]], [[1]], "One cell.")],
  hid=[("2 × 2", [[[1, 2], [3, 4]]]), ("4 × 4", [[[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]]]), ("negatives", [[[-1, 0], [0, 1]]]), ("5 × 5", "[[[r * 5 + c for c in range(5)] for r in range(5)]]"), ("20 × 20", "[[[r * 20 + c for c in range(20)] for r in range(20)]]")])

@viz(48, "Two reflections make one rotation")
def _(v):
    m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    v("Step 1: reflect along the diagonal from top left to bottom right.", grid(m, "matrix", dep=[(0, 0), (1, 1), (2, 2)]))
    for r in range(3):
        for c in range(r + 1, 3): m[r][c], m[c][r] = m[c][r], m[r][c]; v(f"Swap ({r}, {c}) and ({c}, {r}).", grid(m, "matrix", on=[(r, c), (c, r)], dep=[(0, 0), (1, 1), (2, 2)]))
    v("Rows and columns are swapped. Step 2: reverse each row.", grid(m, "matrix"))
    for r in range(3): m[r].reverse(); v(f"Reverse row {r}: left and right are swapped.", grid(m, "matrix", on=[(r, c) for c in range(3)], done=[(k, c) for k in range(r) for c in range(3)]))

problem(54, mins=30, pre=["48"], badge="shrinking borders",
  tool="""`matrix.pop(0)` removes the first row and returns it. `result += row` appends all items, while `result.append(row)` would add the list as a single item.""",
  warm="""
  result = [1]
  result += [2, 3]
  result.append([4])
  print(result)
  print(list(range(3, 0, -1)))
  """,
  swift="`result += row` works the same way in Swift.",
  desc="""Return all numbers of `matrix` in spiral order: along the top row to the right, down the right side, back along the bottom, up the left side, and so on inwards.""",
  cons=["1 ≤ rows, columns ≤ 10", "The matrix need not be square"],
  quiz=["What is the spiral order of [[1, 2], [3, 4]]?", "1, 2, 4, 3", "1, 2, 3, 4", "1, 3, 4, 2", "To the right, down, then back to the left."],
  hints=["After the top row has been read, it is no longer needed. What does the remaining part look like?",
    "Keep four borders: top, bottom, left, right. After each side move the matching border inwards. Before the way back, check whether a row or a column is left at all.",
    """```
    while top <= bottom and left <= right:
        top row, left to right;      top += 1
        right column, downwards;     right -= 1
        if top <= bottom: bottom row, right to left;  bottom -= 1
        if left <= right: left column, upwards;       left += 1
    ```"""],
  brute="""
  class Solution:
      def spiralOrder(self, matrix: list[list[int]]) -> list[int]:
          result = []
          while matrix:
              result += matrix[0]
              matrix = [list(row) for row in zip(*matrix[1:])][::-1]
          return result
  """, slow="Reads the top row and rotates the rest to the left. Elegant, but every rotation copies the remaining matrix.",
  best="""
  class Solution:
      def spiralOrder(self, matrix: list[list[int]]) -> list[int]:
          top, bottom = 0, len(matrix) - 1
          left, right = 0, len(matrix[0]) - 1
          result = []
          while «top <= bottom and left <= right¦is anything left?»:
              for c in range(left, right + 1):
                  result.append(matrix[top][c])
              «top += 1¦the top row is finished»
              for r in range(top, bottom + 1):
                  result.append(«matrix[r][right]¦the right column»)
              right -= 1
              if «top <= bottom¦is there still a row for the way back?»:
                  for c in range(«right, left - 1, -1¦from right to left»):
                      result.append(matrix[bottom][c])
                  bottom -= 1
              if left <= right:
                  for r in range(«bottom, top - 1, -1¦from bottom to top»):
                      result.append(matrix[r][left])
                  left += 1
          return result
  """,
  idiom="""The two `if`s are the usual source of errors: without them a single remaining row or column would be read twice.""",
  time="O(m · n)", space="O(1)", big="Each number is read exactly once. The result itself is not counted.",
  wrong=[("O(m + n)", "O(1)"), ("O((m · n)²)", "O(1)"), ("O(m · n · log n)", "O(m · n)")],
  take="Spiral: four borders that move inwards, and a check before each way back.",
  vis=[([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [1, 2, 3, 6, 9, 8, 7, 4, 5], "The 5 comes last."), ([[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]], [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7], "A row remains in the middle."), ([[[7]]], [7], "One number.")],
  hid=[("one row", [[[1, 2, 3]]]), ("one column", [[[1], [2], [3]]]), ("2 × 2", [[[1, 2], [3, 4]]]), ("3 × 2", [[[1, 2], [3, 4], [5, 6]]]), ("2 × 4", [[[1, 2, 3, 4], [5, 6, 7, 8]]]), ("10 × 10", "[[[r * 10 + c for c in range(10)] for r in range(10)]]")])

@viz(54, "Four borders move inwards")
def _(v):
    m = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]; t, b, l, r = 0, 2, 0, 3; res = []; done = []
    v("Four borders enclose what has not been read yet.", grid(m, "matrix"), var(top=t, bottom=b, left=l, right=r))
    def side(cells, m_):
        res.extend(m[x][y] for x, y in cells); v(m_, grid(m, "matrix", on=cells, done=list(done)), arr(res, "result", on=range(len(res) - len(cells), len(res))), var(top=t, bottom=b, left=l, right=r)); done.extend(cells)
    while t <= b and l <= r:
        c = [(t, y) for y in range(l, r + 1)]; t += 1; side(c, "Top row to the right. Then the upper border moves down.")
        c = [(x, r) for x in range(t, b + 1)]; r -= 1
        if c: side(c, "Right column downwards. Then the right border moves to the left.")
        if t <= b: c = [(b, y) for y in range(r, l - 1, -1)]; b -= 1; side(c, "A row is left, so read the bottom row backwards.")
        if l <= r and t <= b: c = [(x, l) for x in range(b, t - 1, -1)]; l += 1; side(c, "A column is left, so read the left column upwards.")
        elif l <= r: l += 1
    v("The borders have crossed: everything has been read.", grid(m, "matrix", done=done), arr(res, "result", done=range(12)))

problem(73, mins=30, pre=["36", "48"], badge="first row as storage",
  tool="""`any(x == 0 for x in row)` or shorter `0 in row` tests a row; `any(row[0] == 0 for row in matrix)` tests a column. Do this test *before* changing anything.""",
  warm="""
  m = [[1, 0], [3, 4]]
  print(0 in m[0], any(row[0] == 0 for row in m))
  """,
  swift="`m[0].contains(0)` and `m.contains { $0[0] == 0 }` in Swift.",
  desc="""If a cell of `matrix` contains 0, its entire row and its entire column are to become 0. Only zeros from the original matrix count. Change the matrix in place.""",
  cons=["1 ≤ rows, columns ≤ 200"],
  quiz=["Why must you not simply write zeros as soon as you find one?", "The new zeros would trigger further rows and columns", "Python does not allow it", "It would be too slow", "In the end the whole matrix could be 0."],
  params=["json"], returns="arg0",
  hints=["You need to remember which rows and columns contain a zero. Where in the matrix itself is there space for that?",
    "Use the first row and the first column as notes: a 0 there means “clear this column / row”. Whether they themselves contained a zero must be noted separately beforehand.",
    """```
    first_row = 0 in the first row; first_col = 0 in the first column
    for all other cells with 0: write 0 at the start of the row and the column
    for all other cells: if either note is 0, set the cell to 0
    if first_row: clear the first row
    if first_col: clear the first column
    ```"""],
  brute="""
  class Solution:
      def setZeroes(self, matrix: list[list[int]]) -> None:
          rows = {r for r, row in enumerate(matrix) if 0 in row}
          cols = {c for row in matrix for c, x in enumerate(row) if x == 0}
          for r in range(len(matrix)):
              for c in range(len(matrix[0])):
                  if r in rows or c in cols:
                      matrix[r][c] = 0
  """, slow="Just as fast, with two sets: O(m + n) space. In practice this is the better, clearer version.",
  best="""
  class Solution:
      def setZeroes(self, matrix: list[list[int]]) -> None:
          rows, cols = len(matrix), len(matrix[0])
          first_row = «0 in matrix[0]¦does the first row itself contain a zero?»
          first_col = «any(row[0] == 0 for row in matrix)¦does the first column contain one?»
          for r in range(1, rows):
              for c in range(1, cols):
                  if matrix[r][c] == 0:
                      matrix[r][0] = «matrix[0][c] = 0¦note it for the row and the column»
          for r in range(1, rows):
              for c in range(1, cols):
                  if «matrix[r][0] == 0 or matrix[0][c] == 0¦is there a note?»:
                      matrix[r][c] = 0
          if first_row:
              matrix[0] = «[0] * cols¦clear the first row last»
          if first_col:
              for row in matrix:
                  «row[0] = 0¦clear the first column last»
  """,
  idiom="""`a = b = 0` assigns the same value to both. The first row and column are cleared at the very end, because they hold the notes until then.""",
  time="O(m · n)", space="O(1)", big="Two passes over the matrix and two extra variables.",
  wrong=[("O(m · n · (m + n))", "O(1)"), ("O(m + n)", "O(m + n)"), ("O(m · n)", "O(m · n)")],
  take="Marking rows and columns without extra space: use the first row and column as notes.",
  vis=[([[[1, 1, 1], [1, 0, 1], [1, 1, 1]]], [[1, 0, 1], [0, 0, 0], [1, 0, 1]], "A cross of zeros."), ([[[0, 1, 2], [3, 4, 5]]], [[0, 0, 0], [0, 4, 5]], "Zero in the corner."), ([[[1]]], [[1]], "Nothing to do.")],
  hid=[("one row", [[[1, 0, 3]]]), ("one column", [[[1], [0], [3]]]), ("zero only in the first row", [[[1, 0], [3, 4]]]), ("zero only in the first column", [[[1, 2], [0, 4]]]), ("no zero", [[[1, 2], [3, 4]]]), ("several", [[[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]]), ("larger", "[[[0 if random.random() < 0.01 else 7 for _ in range(60)] for _ in range(60)]]")])

@viz(73, "Notes at the edge")
def _(v):
    m = [[1, 2, 3, 4], [5, 0, 7, 8], [9, 10, 11, 0]]; E = [(0, c) for c in range(4)] + [(1, 0), (2, 0)]
    v("The first row and column will serve as notes. They contain no zero themselves, so remember False for both.", grid(m, "matrix", dep=E), var(first_row=False, first_col=False))
    for r, c in ((1, 1), (2, 3)): m[r][0] = m[0][c] = 0; v(f"Zero at ({r}, {c}): write a 0 at the start of row {r} and at the top of column {c}.", grid(m, "matrix", on=[(r, c)], dep=[(r, 0), (0, c)]))
    for r in (1, 2):
        ch = [(r, c) for c in range(1, 4) if m[r][0] == 0 or m[0][c] == 0]
        for x, y in ch: m[x][y] = 0
        v(f"Row {r} has a note at its start, so clear the rest of the row.", grid(m, "matrix", on=ch, dep=E))
    v("The first row and column stay as they are, because they had no zero originally. Their notes are correct results at the same time.", grid(m, "matrix", done=[(r, c) for r in range(3) for c in range(4) if m[r][c] == 0]))

problem(50, mins=30, pre=["704", "Primer 9: Recursion"], badge="** and //",
  tool="""`x ** n` raises to a power in Python. `n // 2` halves and rounds down, and `n % 2` tells whether n is odd. For negative numbers `//` also rounds *down*: `-7 // 2` is -4.""",
  warm="""
  print(2 ** 10, 2 ** -1)
  print(7 // 2, -7 // 2, 7 % 2)
  """,
  swift="`pow(x, Double(n))` in Swift. There -7 / 2 is -3, because Swift rounds towards zero.",
  desc="""Calculate `x` to the power of `n` without using `**` or `pow`. n is an integer and may be negative; then the result is 1 / x to the power of -n.""",
  cons=["-100 < x < 100", "-2³¹ ≤ n ≤ 2³¹ - 1", "x is not 0 if n is not positive"],
  quiz=["What is x to the power of 0?", "1", "0", "x", "The empty product is 1."],
  compare="float", params=["json", "json"],
  hints=["If you already know x⁸, how many multiplications do you need for x¹⁶?",
    "Squaring doubles the exponent. x¹³ = x⁸ · x⁴ · x¹: multiply exactly those squares whose bit in n is 1.",
    """```
    if n < 0: x = 1 / x; n = -n
    result = 1
    while n > 0:
        if n is odd: result *= x
        x *= x
        n //= 2
    return result
    ```"""],
  brute="""
  class Solution:
      def myPow(self, x: float, n: int) -> float:
          result = 1.0
          for _ in range(abs(n)):
              result *= x
          return result if n >= 0 else 1 / result
  """, slow="Multiplies n times. With n = 2 billion that takes minutes.",
  best="""
  class Solution:
      def myPow(self, x: float, n: int) -> float:
          if n < 0:
              x, n = «1 / x, -n¦the reciprocal with a positive exponent»
          result = «1.0¦the neutral element of multiplication»
          while n:
              if «n % 2 == 1¦is the current bit set?»:
                  «result *= x¦this square belongs to the result»
              x *= «x¦the next square»
              n «//=¦integer division in place» 2
          return result
  """,
  idiom="""Python integers never overflow, so `-n` is safe even for the smallest 32-bit number. In Java or C++ this very case is a trap.""",
  time="O(log n)", space="O(1)", big="n is halved in each step: about 31 steps for 2 billion.",
  wrong=[("O(n)", "O(1)"), ("O(√n)", "O(1)"), ("O(n log n)", "O(log n)")],
  take="Fast powers: square x and halve n; multiply whenever n is odd.",
  vis=[([2.0, 10], 1024.0, "2¹⁰."), ([2.0, -2], 0.25, "1 / 4."), ([5.0, 0], 1.0, "Exponent 0.")],
  hid=[("odd exponent", [3.0, 5]), ("exponent 1", [2.1, 1]), ("negative base", [-2.0, 3]), ("negative base, even", [-2.0, 4]), ("fraction", [0.5, 3]), ("minus one, large", [-1.0, 2147483647]), ("one, very negative", [1.0, -2147483648]), ("nearly one", [1.0000001, 1000000])])

@viz(50, "Squaring instead of multiplying")
def _(v):
    x, n, r = 3, 13, 1; k = 1
    v("13 is 1101 in binary, so 3¹³ = 3⁸ · 3⁴ · 3¹.", bits([("n", 13)], 4, "exponent"), var(x=x, n=n, result=r))
    while n:
        odd = n % 2; r = r * x if odd else r
        v(f"n = {n} is {'odd: multiply the result by 3^' + str(k) if odd else 'even: this square is not needed'}. Then square x and halve n.", bits([("n", n)], 4, "exponent", on=[3]), var(x=x, power=f"3^{k}", n=n, result=r)); x *= x; n //= 2; k *= 2
    v(f"Four steps instead of thirteen multiplications: {r}.", var(result=r))

problem(43, mins=40, pre=["66", "Primer 2: Strings"], badge="ord() & digit arithmetic",
  tool="""`ord("7") - ord("0")` is 7: digits have consecutive character codes. `int("7")` does the same thing for a single digit. `lstrip("0")` removes zeros at the front.""",
  warm="""
  print(ord("7") - ord("0"))
  print("".join(map(str, [0, 4, 2])).lstrip("0"))
  print("000".lstrip("0") or "0")
  """,
  swift="`Character(\"7\").wholeNumberValue` in Swift.",
  desc="""`num1` and `num2` are whole numbers given as text. Return their product as text. Do not convert the complete numbers with `int`; single digits are allowed.""",
  cons=["1 ≤ length ≤ 200", "No leading zeros, except for \"0\""],
  quiz=["How many digits can the product of a 3-digit and a 2-digit number have at most?", "5", "6", "4", "999 · 99 = 98,901. The product has at most as many digits as both together."],
  hints=["Multiply 23 · 45 on paper. At which position does the product of the digits 2 and 4 end up?",
    "The digits at i and j contribute to positions i + j (tens) and i + j + 1 (ones) of a result with m + n places. Add everything up there and pass on the carry.",
    """```
    places = [0] * (m + n)
    for i from right to left, for j from right to left:
        total = digit i * digit j + places[i + j + 1]
        places[i + j + 1] = total % 10
        places[i + j] += total // 10
    join the places, remove zeros at the front, "0" if nothing remains
    ```"""],
  brute="""
  class Solution:
      def multiply(self, num1: str, num2: str) -> str:
          total = 0
          for a in num1:
              row = 0
              for b in num2:
                  row = row * 10 + int(a) * int(b)
              total = total * 10 + row
          return str(total)
  """, slow="Uses Python's unlimited integers for the sums. Nice, but it leaves the actual work to the language.",
  best="""
  class Solution:
      def multiply(self, num1: str, num2: str) -> str:
          m, n = len(num1), len(num2)
          places = «[0] * (m + n)¦room for the longest possible product»
          for i in range(m - 1, -1, -1):
              for j in range(n - 1, -1, -1):
                  total = int(num1[i]) * int(num2[j]) + «places[i + j + 1]¦what is already there»
                  places[i + j + 1] = «total % 10¦the ones digit stays»
                  places[i + j] += «total // 10¦the carry goes one place to the left»
          return «"".join(map(str, places)).lstrip("0")¦join and remove zeros in front» or «"0"¦if everything was zero»
  """,
  idiom="""`text or "0"` returns "0" if the text is empty. This works because an empty string counts as False.""",
  time="O(m · n)", space="O(m + n)", big="Every digit is multiplied by every digit of the other number.",
  wrong=[("O(m + n)", "O(1)"), ("O((m + n)²)", "O(m · n)"), ("O(10^(m+n))", "O(1)")],
  take="Long multiplication: digit i times digit j belongs to places i + j and i + j + 1.",
  vis=[(["2", "3"], "6", "One digit each."), (["123", "456"], "56088", "Three digits each."), (["0", "52"], "0", "No “00”.")],
  hid=[("both zero", ["0", "0"]), ("carries everywhere", ["999", "999"]), ("different lengths", ["9", "123456789"]), ("zeros inside", ["1001", "2002"]), ("powers of ten", ["100", "1000"]), ("200 digits", ["9" * 200, "8" * 200])])

@viz(43, "Every product has its place")
def _(v):
    a, b = "23", "45"; p = [0] * 4
    v("23 · 45 has at most 4 digits. The digits at i and j belong to places i + j and i + j + 1.", arr(a, "num1"), arr(b, "num2"), arr(p, "places"))
    for i in (1, 0):
        for j in (1, 0):
            x = int(a[i]) * int(b[j]); t = x + p[i + j + 1]; o = p[i + j + 1]; p[i + j + 1] = t % 10; p[i + j] += t // 10
            v(f"{a[i]} · {b[j]} = {x}, plus {o} already there = {t}. Write {t % 10}, carry {t // 10} to the left.", arr(a, "num1", on=[i], i=i), arr(b, "num2", on=[j], j=j), arr(p, "places", on=[i + j + 1, i + j]))
    v("Join the digits: 1035.", arr(p, "places", done=range(4)), var(result="1035"))

problem(2013, mins=35, pre=["49", "355"], badge="Counter with tuple keys",
  tool="""Points as tuples can be keys: `Counter()[(x, y)]`. Attention: *reading* a missing key from a Counter gives 0 and creates no entry, whereas a defaultdict would create one.""",
  warm="""
  from collections import Counter
  points = Counter()
  points[(3, 4)] += 1
  points[(3, 4)] += 1
  print(points[(3, 4)], points[(0, 0)], len(points))
  """,
  swift="Tuples are not Hashable in Swift; you would define a struct.",
  desc="""Build a class `DetectSquares`. `add(point)` stores a point `[x, y]`; the same point may be added several times. `count(point)` returns in how many ways three stored points together with `point` form a square with sides parallel to the axes and an area greater than 0.""",
  cons=["0 ≤ x, y ≤ 1,000", "Up to 3,000 calls"],
  quiz=["A corner of the square was added twice. How often does the square count?", "Twice", "Once", "Not at all", "Each copy of the point gives a different selection."],
  kind="design", cls="DetectSquares",
  hints=["If you know two opposite corners of such a square, what about the other two?",
    "They are determined. So for each stored point that could lie diagonally opposite (equal distance in x and y, not 0), multiply the numbers of the other two corners.",
    """```
    add: count[(x, y)] += 1
    count(px, py):
        total = 0
        for (x, y), n in all different points:
            if |x - px| == |y - py| and x != px:
                total += n * count[(x, py)] * count[(px, y)]
        return total
    ```"""],
  brute="""
  class DetectSquares:
      def __init__(self):
          self.points = []

      def add(self, point: list[int]) -> None:
          self.points.append(tuple(point))

      def count(self, point: list[int]) -> int:
          px, py = point
          return sum(self.points.count((px, y)) * self.points.count((x, py))
                     for x, y in self.points if x != px and abs(x - px) == abs(y - py))
  """, slow="`list.count` searches the complete list for each corner: O(n²) per call.",
  best="""
  from collections import Counter


  class DetectSquares:
      def __init__(self):
          self.points = «Counter()¦(x, y) -> how often»

      def add(self, point: list[int]) -> None:
          self.points[«tuple(point)¦lists cannot be keys»] += 1

      def count(self, point: list[int]) -> int:
          px, py = point
          total = 0
          for (x, y), n in self.points.items():
              if x != px and «abs(x - px) == abs(y - py)¦does it lie on a diagonal?»:
                  total += «n¦copies of the opposite corner» * self.points[(x, py)] * «self.points[(px, y)]¦the fourth corner»
          return total
  """,
  idiom="""If a corner is missing, its number is 0 and the product becomes 0. No `if` is necessary. A defaultdict would raise an error here, because reading would change it during the loop.""",
  time="O(n) per count", space="O(n)", big="n is the number of different points. `add` costs O(1).",
  wrong=[("O(1) per count", "O(n)"), ("O(n³) per count", "O(1)"), ("O(log n) per count", "O(n)")],
  take="Count axis-parallel squares: choose the diagonal corner and multiply the counts of the other two.",
  vis=[([["DetectSquares", "add", "add", "add", "count", "count", "add", "count"], [[], [[3, 10]], [[11, 2]], [[3, 2]], [[11, 10]], [[14, 8]], [[11, 2]], [[11, 10]]]], [None, None, None, None, 1, 0, None, 2], "The copy of (11, 2) doubles the result."), ([["DetectSquares", "count"], [[], [[1, 1]]]], [None, 0], "No points.")],
  hid=[("only the same point", [["DetectSquares", "add", "add", "add", "count"], [[], [[1, 1]], [[1, 1]], [[1, 1]], [[1, 1]]]]), ("two squares", [["DetectSquares"] + ["add"] * 6 + ["count"], [[], [[0, 1]], [[1, 0]], [[1, 1]], [[0, -1]], [[-1, 0]], [[-1, -1]], [[0, 0]]]]), ("rectangle is not a square", [["DetectSquares", "add", "add", "add", "count"], [[], [[0, 2]], [[1, 0]], [[1, 2]], [[0, 0]]]]), ("copies multiply", [["DetectSquares"] + ["add"] * 5 + ["count"], [[], [[0, 1]], [[0, 1]], [[1, 0]], [[1, 0]], [[1, 1]], [[0, 0]]]]), ("many calls", "(lambda ps: [['DetectSquares'] + ['add'] * 800 + ['count'] * 200, [[]] + [[p] for p in ps]])([[random.randint(0, 25), random.randint(0, 25)] for _ in range(1000)])")])

@viz(2013, "The diagonal determines the square")
def _(v):
    P = [(0, 0), (2, 2), (0, 2), (3, 1)]; Q = (2, 0)
    def g(on=(), dep=(), done=()):
        c = [["" for _ in range(4)] for _ in range(4)]
        for x, y in P: c[3 - y][x] = "1"
        c[3][2] = "2" if (2, 0) in P else "?"; f = lambda s: [(3 - y, x) for x, y in s]
        return grid(c, "points (x to the right, y upwards)", on=f(on), dep=f(dep), done=f(done), rl=[3, 2, 1, 0], cl=range(4))
    v("Four points are stored. count((2, 0)) looks for squares with the question mark as a corner.", g(on=[Q]))
    v("(0, 0) has the same y, so the distance in y is 0. It cannot lie diagonally opposite.", g(on=[(0, 0)], dep=[Q]), var(dx=2, dy=0))
    v("(2, 2) has the same x, so it is not diagonal either.", g(on=[(2, 2)], dep=[Q]), var(dx=0, dy=2))
    v("(0, 2) is 2 away in both directions. The other corners must be (0, 0) and (2, 2), and both exist: 1 · 1 · 1 = 1.", g(on=[(0, 2)], dep=[Q, (0, 0), (2, 2)]), var(dx=2, dy=2, total=1))
    v("(3, 1) is 1 away in both directions, but (3, 0) and (2, 1) are missing: 1 · 0 · 0 = 0.", g(on=[(3, 1)], dep=[Q, (3, 0), (2, 1)]), var(dx=1, dy=1, total=1))
    v("There is one square.", g(done=[(0, 0), (2, 2), (0, 2), Q]), var(result=1))
