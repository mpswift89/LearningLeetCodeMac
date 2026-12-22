from dsl import *

problem(136, mins=15, pre=["217"], badge="^ (XOR)",
  tool="""`a ^ b` is XOR: a bit is 1 if the two bits differ. Two rules make it useful: `x ^ x == 0` and `x ^ 0 == x`. The order does not matter.
  `bin(6)` shows `0b110`.""",
  warm="""
  print(bin(6), bin(3), bin(6 ^ 3))
  print(5 ^ 5, 5 ^ 0)
  print(5 ^ 9 ^ 5)
  """,
  swift="Same operator in Swift. `String(6, radix: 2)` corresponds to `bin(6)`.",
  desc="""In `nums` each number occurs exactly twice, except for one that occurs only once. Return this number. Use only constant additional space.""",
  cons=["1 ≤ len(nums) ≤ 30,000", "Numbers may be negative"],
  quiz=["What is 7 ^ 4 ^ 7?", "4", "7", "0", "The two 7s cancel each other out, wherever they stand."],
  hints=["You are looking for an operation in which two equal numbers cancel each other out.",
    "XOR does exactly that. If you XOR all numbers, all pairs disappear and the single number remains.",
    """```
    result = 0
    for n in nums: result ^= n
    return result
    ```"""],
  brute="""
  from collections import Counter


  class Solution:
      def singleNumber(self, nums: list[int]) -> int:
          return next(n for n, count in Counter(nums).items() if count == 1)
  """, slow="Just as fast, but the Counter needs O(n) space.",
  best="""
  class Solution:
      def singleNumber(self, nums: list[int]) -> int:
          result = «0¦the neutral element of XOR»
          for n in nums:
              result «^=¦XOR in place» n
          return «result¦the pairs have cancelled out»
  """,
  idiom="""`functools.reduce(operator.xor, nums)` does it in one line. The loop is easier to read.""",
  time="O(n)", space="O(1)", big="One operation per number and a single variable.",
  wrong=[("O(n)", "O(n)"), ("O(n log n)", "O(1)"), ("O(n²)", "O(1)")],
  take="Everything in pairs except one: XOR all numbers.",
  vis=[([[2, 2, 1]], 1, "The 2s cancel out."), ([[4, 1, 2, 1, 2]], 4, "Pairs need not be neighbours."), ([[7]], 7, "Only one number.")],
  hid=[("negatives", [[-1, -1, -2]]), ("zero is alone", [[3, 0, 3]]), ("at the end", [[5, 6, 5, 6, 9]]), ("negative and positive", [[-4, 4, -4]]), ("large input", "[[n for n in range(1, 10000) for _ in range(2)] + [12345]]")])

@viz(136, "Pairs cancel out")
def _(v):
    a = [4, 1, 2, 1, 2]; r = 0
    v("XOR compares bit by bit: equal gives 0, different gives 1.", arr(a, "nums"), bits([("result", 0)], 4))
    for i, n in enumerate(a):
        o = r; r ^= n; v(f"XOR with the next number: {o} ^ {n} = {r}." + (f" This was the second {n}, so its bits disappear again." if n in a[:i] else ""), arr(a, "nums", on=[i], done=range(i)), bits([("before", o), (f"n = {n}", n), ("result", r)], 4))
    v(f"Only the {r} is left.", arr(a, "nums", done=[0]), bits([("result", r)], 4))

problem(191, mins=15, pre=["136"], badge="& and >>",
  tool="""`n & 1` gives the last bit, `n >> 1` moves all bits one place to the right. `n & (n - 1)` removes the lowest 1 bit: 12 (1100) becomes 8 (1000).""",
  warm="""
  n = 12
  print(bin(n), n & 1, bin(n >> 1))
  print(bin(n & (n - 1)))
  print(n.bit_count())
  """,
  swift="`n.nonzeroBitCount` in Swift.",
  desc="""Return how many 1 bits the positive integer `n` has in binary notation.""",
  cons=["1 ≤ n < 2³¹"],
  quiz=["How many 1 bits does 8 have?", "1", "3", "4", "8 is 1000 in binary."],
  hints=["You could look at every bit. Can you also jump directly from one 1 bit to the next?",
    "n - 1 turns the lowest 1 into 0 and all zeros behind it into 1. AND with n therefore removes exactly the lowest 1. Count how often this is possible.",
    """```
    count = 0
    while n:
        n = n & (n - 1)      # removes the lowest 1
        count += 1
    return count
    ```"""],
  brute="""
  class Solution:
      def hammingWeight(self, n: int) -> int:
          return bin(n).count("1")
  """, slow="Practical and short, but through a string. In an interview you should also know the bit version.",
  best="""
  class Solution:
      def hammingWeight(self, n: int) -> int:
          count = 0
          while «n¦is there a 1 bit left?»:
              n &= «n - 1¦removes the lowest 1 bit»
              «count += 1¦one bit was removed»
          return «count¦number of removed bits»
  """,
  idiom="""Since Python 3.10 there is `n.bit_count()`, which is fastest. The loop runs only as often as there are 1 bits.""",
  time="O(k)", space="O(1)", big="k is the number of 1 bits, at most 31 here. That is why O(1) is often given as well.",
  wrong=[("O(n)", "O(1)"), ("O(n log n)", "O(1)"), ("O(2ⁿ)", "O(1)")],
  take="Count 1 bits: n & (n - 1) removes the lowest one each time.",
  vis=[([11], 3, "1011."), ([128], 1, "10000000."), ([2147483645], 30, "Only one bit is missing.")],
  hid=[("one", [1]), ("three", [3]), ("largest", [2147483647]), ("power of two", [1073741824]), ("alternating", [1431655765]), ("255", [255])])

@viz(191, "Removing the lowest 1")
def _(v):
    n = 44; c = 0
    v("44 is 101100 in binary. We remove one 1 bit at a time.", bits([("n", n)], 6), var(count=0))
    while n:
        o = n; n &= n - 1; c += 1; v(f"{o} & {o - 1} = {n}. Subtracting 1 flips the lowest 1 and everything behind it, so AND removes that 1.", bits([("n", o), ("n - 1", o - 1), ("n & (n - 1)", n)], 6), var(count=c))
    v(f"n is 0, so all {c} bits have been counted.", bits([("n", 0)], 6), var(count=c))

problem(338, mins=20, pre=["191", "70"], badge="DP with bits",
  tool="""`i >> 1` is `i // 2`: the number without its last bit. `i & 1` is that last bit. Together they split a number into “already known” and “new”.""",
  warm="""
  for i in (6, 7):
      print(bin(i), bin(i >> 1), i & 1)
  """,
  swift="Same operators in Swift.",
  desc="""Return a list with `n + 1` entries in which place i contains the number of 1 bits of i, for all i from 0 to `n`.""",
  cons=["0 ≤ n ≤ 100,000"],
  quiz=["5 has two 1 bits. How many does 10 have?", "2", "4", "3", "10 is 5 · 2: the same bits with a 0 appended."],
  hints=["How do the bits of i differ from those of i // 2?",
    "i // 2 is i without the last bit. The result for it is already in the list. So bits[i] = bits[i // 2] + last bit.",
    """```
    bits = [0] * (n + 1)
    for i from 1 to n:
        bits[i] = bits[i >> 1] + (i & 1)
    return bits
    ```"""],
  brute="""
  class Solution:
      def countBits(self, n: int) -> list[int]:
          return [bin(i).count("1") for i in range(n + 1)]
  """, slow="Counts every number from the beginning: O(n log n).",
  best="""
  class Solution:
      def countBits(self, n: int) -> list[int]:
          bits = «[0] * (n + 1)¦one place for each number from 0 to n»
          for i in range(«1, n + 1¦0 is already right»):
              bits[i] = «bits[i >> 1]¦result for i without its last bit» + («i & 1¦the last bit»)
          return bits
  """,
  idiom="""The parentheses around `i & 1` are necessary: `+` binds more tightly than `&` in Python.""",
  time="O(n)", space="O(1)", big="One step per number. The returned list is not counted.",
  wrong=[("O(n log n)", "O(n)"), ("O(n²)", "O(1)"), ("O(log n)", "O(1)")],
  take="Bit counts from 0 to n: bits[i] = bits[i >> 1] + (i & 1).",
  vis=[([2], [0, 1, 1], "0, 1, 10."), ([5], [0, 1, 1, 2, 1, 2], "Up to 101."), ([0], [0], "Only zero.")],
  hid=[("one", [1]), ("up to a power of two", [16]), ("just below one", [15]), ("hundred", [100]), ("large input", [20000])])

@viz(338, "Half the number is already solved")
def _(v):
    b = [0]
    v("0 has no 1 bits.", arr(b, "bits", on=[0]))
    for i in range(1, 9):
        b.append(b[i >> 1] + (i & 1)); v(f"{i} is {i:b}. Without the last bit it is {i >> 1:b} = {i >> 1}, which has {b[i >> 1]}. The last bit adds {i & 1}.", bits([(f"i = {i}", i), (f"i >> 1 = {i >> 1}", i >> 1)], 4, on=[3]), arr(b, "bits", on=[i], done=[i >> 1]))

problem(190, mins=20, pre=["191"], badge="<< and |",
  tool="""`x << 1` moves all bits to the left and appends a 0. `x | bit` puts a bit in this free place. This way a number can be built bit by bit, like a decimal number with `x * 10 + digit`.""",
  warm="""
  result = 0
  for bit in [1, 0, 1]:
      result = result << 1 | bit
      print(bin(result))
  print(f"{5:08b}")
  """,
  swift="Same operators, but a UInt32 in Swift has a fixed width. Python integers are unlimited, so you have to count to 32 yourself.",
  desc="""Treat `n` as a number with exactly 32 bits and reverse their order: the first becomes the last. Return the resulting number.""",
  cons=["0 ≤ n < 2³²", "Always 32 bits, including zeros at the front"],
  quiz=["What becomes of n = 1?", "2³¹", "1", "0", "The last bit moves to the very front of the 32 places."],
  hints=["How would you reverse a decimal number digit by digit?",
    "Take the last bit from n, append it to the result, and move n to the right. Do this exactly 32 times, even if n is already 0.",
    """```
    result = 0
    repeat 32 times:
        result = (result << 1) | (n & 1)
        n >>= 1
    return result
    ```"""],
  brute="""
  class Solution:
      def reverseBits(self, n: int) -> int:
          return int(f"{n:032b}"[::-1], 2)
  """, slow="Through a string: fill up to 32 places, reverse, read as binary. Short and correct; with bits you avoid the text.",
  best="""
  class Solution:
      def reverseBits(self, n: int) -> int:
          result = 0
          for _ in range(«32¦always all places»):
              result = «result << 1¦make room at the end» | «(n & 1)¦the last bit of n»
              n «>>=¦move the bits to the right» 1
          return result
  """,
  idiom="""`f"{n:032b}"` formats as binary with 32 places and leading zeros, which is very useful for debugging.""",
  time="O(1)", space="O(1)", big="Always exactly 32 steps.",
  wrong=[("O(n)", "O(1)"), ("O(log n)", "O(n)"), ("O(n)", "O(n)")],
  take="Reverse bits: 32 times take the last bit and append it to the result.",
  vis=[([43261596], 964176192, "00000010100101000001111010011100 reversed."), ([1], 2147483648, "From the back to the front."), ([0], 0, "Only zeros.")],
  hid=[("all ones", [4294967295]), ("only the first bit", [2147483648]), ("almost all ones", [4294967293]), ("small number", [6]), ("symmetrical", [2147483649])])

@viz(190, "Taking off and appending")
def _(v):
    n, r = 0b00010110, 0
    v("Shown with 8 instead of 32 bits. The last bit of n is always appended to the result.", bits([("n", n), ("result", r)], 8, on=[7]))
    for k in range(8):
        b = n & 1; r = r << 1 | b; n >>= 1
        v(f"Step {k + 1}: the last bit was {b}. Move the result to the left and append it; move n to the right.", bits([("n", n), ("result", r)], 8, on=[7]))
    v("All places are done: 00010110 has become 01101000. With 32 bits it works the same way.", bits([("result", r)], 8))

problem(268, mins=15, pre=["136"], badge="sum(range())",
  tool="""`sum(range(n + 1))` is 0 + 1 + … + n, which equals `n * (n + 1) // 2`. Use `//` so that the result stays an int; `/` would give a float.""",
  warm="""
  n = 4
  print(sum(range(n + 1)), n * (n + 1) // 2, n * (n + 1) / 2)
  """,
  swift="`(0...n).reduce(0, +)` in Swift.",
  desc="""`nums` contains `n` different numbers from the range 0 to n. So exactly one number of this range is missing. Return it.""",
  cons=["1 ≤ n ≤ 10,000", "All numbers are different"],
  quiz=["`nums = [0, 1]`. Which number is missing?", "2", "0", "None", "n is 2, so the range is 0, 1, 2."],
  hints=["You know what the sum would be if nothing were missing.",
    "The difference between the full sum and the actual sum is the missing number. With XOR it works too: all numbers from 0 to n together with all in nums, and only the missing one has no partner.",
    """```
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)
    ```"""],
  brute="""
  class Solution:
      def missingNumber(self, nums: list[int]) -> int:
          present = set(nums)
          return next(i for i in range(len(nums) + 1) if i not in present)
  """, slow="Just as fast, but the set needs O(n) space.",
  best="""
  class Solution:
      def missingNumber(self, nums: list[int]) -> int:
          result = «len(nums)¦the index loop does not reach n itself»
          for i, n in enumerate(nums):
              result ^= «i ^ n¦index and value: each pair cancels out»
          return «result¦the number without a partner»
  """,
  idiom="""The sum formula is shorter: `len(nums) * (len(nums) + 1) // 2 - sum(nums)`. In languages with fixed integers XOR has the advantage that nothing can overflow.""",
  time="O(n)", space="O(1)", big="One pass and one variable.",
  wrong=[("O(n log n)", "O(1)"), ("O(n)", "O(n)"), ("O(n²)", "O(1)")],
  take="One number missing from 0..n: full sum minus sum, or XOR of indexes and values.",
  vis=[([[3, 0, 1]], 2, "0, 1, 3 are there."), ([[0, 1]], 2, "The last one is missing."), ([[1]], 0, "Zero is missing.")],
  hid=[("only zero", [[0]]), ("unsorted", [[9, 6, 4, 2, 3, 5, 7, 0, 1]]), ("first missing", [[2, 1, 3]]), ("middle missing", [[0, 1, 2, 4]]), ("large input", "[[i for i in range(10000) if i != 4321]]")])

@viz(268, "Index and value as partners")
def _(v):
    a = [3, 0, 1]; r = 3
    v("n is 3. Every number from 0 to 3 occurs once as an index or as n; the values occur too, except one.", arr(a, "nums"), bits([("result = n", r)], 2))
    for i, n in enumerate(a):
        o = r; r ^= i ^ n; v(f"XOR with the index {i} and the value {n}: {o} ^ {i} ^ {n} = {r}.", arr(a, "nums", on=[i], i=i), bits([("before", o), ("index", i), ("value", n), ("result", r)], 2))
    v("0, 1 and 3 occurred twice and cancelled out. 2 is missing.", arr(a, "nums", done=range(3)), bits([("result", r)], 2))

problem(371, mins=35, pre=["190", "136"], badge="32-bit masks",
  tool="""Python integers have no fixed width, and negative numbers behave as if they had infinitely many 1 bits in front. `x & 0xFFFFFFFF` limits a number to 32 bits. `0xFFFFFFFF` is 2³² - 1.""",
  warm="""
  MASK = 0xFFFFFFFF
  print(-1 & MASK, MASK == 2 ** 32 - 1)
  x = -5 & MASK
  print(x, ~(x ^ MASK))
  """,
  swift="In Swift `&+` adds with overflow in a fixed width. In Python you have to simulate the width with a mask.",
  desc="""Return the sum of the integers `a` and `b` without using the operators `+` and `-`.""",
  cons=["-1,000 ≤ a, b ≤ 1,000"],
  quiz=["What do XOR and AND of two bits correspond to when adding?", "XOR is the sum digit, AND the carry", "XOR is the carry, AND the sum digit", "Both are the sum", "1 + 1 = 10 in binary: sum digit 0 (XOR), carry 1 (AND)."],
  hints=["Add two binary numbers on paper. What do you write down for 1 + 1, and what do you carry?",
    "a ^ b is the sum without carries, (a & b) << 1 are the carries. Add both again until there is no carry left. For negative numbers limit everything to 32 bits.",
    """```
    MASK = 0xFFFFFFFF
    while b & MASK:
        a, b = a ^ b, (a & b) << 1
    if b is 0: a is the result
    otherwise the carry left the 32 bits: use a & MASK
    ```
    Simpler: mask both at each step and convert the result back if it is larger than 0x7FFFFFFF."""],
  brute="""
  class Solution:
      def getSum(self, a: int, b: int) -> int:
          return sum([a, b])
  """, slow="Avoids the operator but not the addition. The task is meant to show how a processor adds.",
  best="""
  class Solution:
      def getSum(self, a: int, b: int) -> int:
          MASK = «0xFFFFFFFF¦32 one bits»
          a, b = a & MASK, b & MASK
          while «b¦is there a carry left?»:
              carry = «(a & b) << 1¦both bits are 1: carry to the left»
              a = «a ^ b¦sum without the carry»
              b = «carry & MASK¦stay within 32 bits»
          return a if «a <= 0x7FFFFFFF¦is the sign bit not set?» else ~(a ^ MASK)
  """,
  idiom="""If the top bit is set, the 32-bit number is negative. `~(a ^ MASK)` converts it into the matching negative Python number.""",
  time="O(1)", space="O(1)", big="The carry moves at least one place to the left in each step, so there are at most 32 steps.",
  wrong=[("O(a + b)", "O(1)"), ("O(log n)", "O(log n)"), ("O(n)", "O(n)")],
  take="Adding with bits: XOR is the sum, AND shifted left is the carry; repeat until no carry is left.",
  vis=[([1, 2], 3, "No carry at all."), ([2, 3], 5, "With a carry."), ([-1, 1], 0, "The carry runs through all 32 bits.")],
  hid=[("zero", [0, 0]), ("one is zero", [7, 0]), ("both negative", [-5, -7]), ("negative result", [-10, 3]), ("positive result", [10, -3]), ("largest", [1000, 1000]), ("smallest", [-1000, -1000]), ("many carries", [255, 1])])

@viz(371, "Sum and carry")
def _(v):
    a, b = 6, 7
    v("6 + 7 without the plus sign. XOR adds without carries, AND finds the carries.", bits([("a", a), ("b", b)], 4))
    while b:
        c = (a & b) << 1; s = a ^ b; v(f"a ^ b = {s} is the sum without carries. (a & b) << 1 = {c} are the carries, one place further left.", bits([("a", a), ("b", b), ("a ^ b", s), ("carry", c)], 5)); a, b = s, c
    v(f"There is no carry left, so a = {a} is the sum.", bits([("a", a)], 5), var(result=a))

problem(7, mins=25, pre=["202", "190"], badge="% with negatives",
  tool="""`%` and `//` behave differently for negative numbers than in Swift: `-123 % 10` is 7 in Python, not -3. Therefore it is safest to calculate with `abs(x)` and to put the sign back at the end.""",
  warm="""
  print(-123 % 10, -123 // 10)
  print(abs(-123) % 10)
  sign = -1 if -123 < 0 else 1
  print(sign)
  """,
  swift="-123 % 10 is -3 in Swift, since the remainder follows the sign of the dividend there.",
  desc="""Reverse the digits of the integer `x` and keep its sign. If the result does not fit in a signed 32-bit integer (from -2³¹ to 2³¹ - 1), return 0.""",
  cons=["-2³¹ ≤ x ≤ 2³¹ - 1"],
  quiz=["What is the result for x = 120?", "21", "021", "12", "Zeros at the front disappear in a number."],
  hints=["You know how to split off the last digit. How do you append a digit to a number?",
    "`result * 10 + digit` appends a digit. Work with the absolute value and check the 32-bit limit at the end.",
    """```
    sign = -1 if x < 0 else 1
    x = abs(x); result = 0
    while x:
        x, digit = divmod(x, 10)
        result = result * 10 + digit
    result *= sign
    return result if it is within the limits, else 0
    ```"""],
  brute="""
  class Solution:
      def reverse(self, x: int) -> int:
          result = int(str(abs(x))[::-1]) * (-1 if x < 0 else 1)
          return result if -(2**31) <= result <= 2**31 - 1 else 0
  """, slow="Through a string. Equally fast in practice, but the arithmetic version is what is asked for.",
  best="""
  class Solution:
      def reverse(self, x: int) -> int:
          sign = «-1 if x < 0 else 1¦remember the sign»
          x = abs(x)
          result = 0
          while x:
              x, digit = «divmod(x, 10)¦split off the last digit»
              result = «result * 10 + digit¦append the digit»
          result *= «sign¦put the sign back»
          return result if «-(2**31) <= result <= 2**31 - 1¦does it fit into 32 bits?» else 0
  """,
  idiom="""Python never overflows, so the check can wait until the end. In languages with 32-bit integers it has to happen *before* each multiplication. Write `-(2**31)` with parentheses to avoid doubt about the precedence.""",
  time="O(log x)", space="O(1)", big="One step per digit, at most ten.",
  wrong=[("O(x)", "O(1)"), ("O(1)", "O(x)"), ("O(x log x)", "O(1)")],
  take="Reverse digits: divmod takes one off, times 10 plus digit appends it; check the limits.",
  vis=[([123], 321, "Three digits."), ([-123], -321, "The sign stays."), ([120], 21, "The zero disappears.")],
  hid=[("zero", [0]), ("one digit", [7]), ("too large", [1534236469]), ("too small", [-2147483648]), ("largest that fits", [1463847412]), ("just too large", [1563847412]), ("zeros inside", [1002])])

@viz(7, "Off the end, onto the end")
def _(v):
    x, r = 1204, 0
    v("-1204 is to be reversed. Remember the sign and calculate with 1204.", var(sign=-1, x=x, result=r))
    while x:
        x, d = divmod(x, 10); r = r * 10 + d; v(f"Split off the {d}. The result becomes {r // 10} · 10 + {d} = {r}.", arr(list(str(x)) if x else [], "x (remaining)"), arr(list(str(r)), "result", on=[len(str(r)) - 1]), var(x=x, digit=d, result=r))
    v("Put the sign back: -4021. It lies within the 32-bit limits, so return it.", var(result=-4021))
