# =============================================================================
# A simple Matrix class: an example of Object-Oriented Programming (OOP)
# =============================================================================
# Key OOP ideas shown in this file:
#   1. A CLASS is a blueprint. Here, "Matrix" describes what every matrix
#      object stores (its data, rows, cols) and what it can do (add, multiply...).
#   2. An OBJECT (or INSTANCE) is one concrete matrix built from that blueprint,
#      e.g. m1 = Matrix([[1, 2], [3, 4]]).
#   3. ATTRIBUTES are variables that belong to an object (self.data, self.rows).
#   4. METHODS are functions that belong to a class (is_square, inverse, ...).
#   5. OPERATOR OVERLOADING: special "dunder" (double-underscore) methods such
#      as __add__ and __mul__ let us use normal operators (+, -, *, **) on
#      our own objects, so we can write  m1 + m2  instead of  m1.add(m2).
#      __str__ and __repr__ similarly control how print() and the shell
#      display our objects.
#   6. A STATIC METHOD (identity) belongs to the class itself and does not
#      need an existing object to be called: Matrix.identity(3).
# =============================================================================


class Matrix:
    # -------------------------------------------------------------------------
    # The constructor
    # -------------------------------------------------------------------------
    # __init__ runs automatically every time a new Matrix object is created:
    #     m = Matrix([[1, 2], [3, 4]])
    # "self" refers to the object being created. Anything stored as
    # self.<name> becomes an attribute that the object keeps.
    def __init__(self, data):
        self.data = data                                # a list of lists (each inner list is one row)
        self.rows = len(data)                           # number of rows = number of inner lists
        self.cols = len(data[0]) if data else 0         # number of columns = length of the first row
                                                        # (0 if the matrix is empty)
        # This class only supports square matrices (rows == cols).
        # If the input is not square, we stop immediately by raising an error.
        if not self.is_square():
            raise ValueError("Only square matrices are supported for this operation.")

    # -------------------------------------------------------------------------
    # A regular method: returns True if the matrix is square
    # -------------------------------------------------------------------------
    # Methods always take "self" as the first parameter, which gives them
    # access to the object's own attributes (self.rows, self.cols, ...).
    def is_square(self):
        return self.rows == self.cols

    # -------------------------------------------------------------------------
    # Operator overloading: +
    # -------------------------------------------------------------------------
    # Python translates   a + b   into   a.__add__(b)
    # so inside this method, "self" is a and "other" is b.
    def __add__(self, other):
        # Two matrices can only be added if they have the same shape.
        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Incompatible dimensions for matrix addition")

        # Nested list comprehension: build a new 2-D list where each element
        # is the sum of the corresponding elements:  result[i][j] = a[i][j] + b[i][j]
        #   - the outer loop (for i ...) creates each row
        #   - the inner loop (for j ...) creates each element in that row
        result = [
            [self.data[i][j] + other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ]
        # Return a NEW Matrix object; the original matrices are not changed.
        return Matrix(result)

    # -------------------------------------------------------------------------
    # Operator overloading: -
    # -------------------------------------------------------------------------
    # Python translates   a - b   into   a.__sub__(b)
    # Works exactly like __add__, but subtracts element by element.
    def __sub__(self, other):
        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Incompatible dimensions for matrix subtraction")

        result = [
            [self.data[i][j] - other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ]
        return Matrix(result)

    # -------------------------------------------------------------------------
    # Operator overloading: *  (matrix multiplication)
    # -------------------------------------------------------------------------
    # Python translates   a * b   into   a.__mul__(b)
    # Matrix multiplication rule:
    #     result[i][j] = sum over k of  a[i][k] * b[k][j]
    # i.e. (row i of a) "dot" (column j of b).
    def __mul__(self, other):
        # The number of columns of a must equal the number of rows of b.
        if self.cols != other.rows:
            raise ValueError("Incompatible dimensions for matrix multiplication")

        # Start with a matrix full of zeros with shape (self.rows x other.cols).
        # Note: we use a list comprehension instead of [[0]*n]*m, because the
        # latter would make every row the SAME list object in memory.
        result = [[0] * other.cols for _ in range(self.rows)]

        # Three nested loops:
        #   i -> which row of the result
        #   j -> which column of the result
        #   k -> walk along row i of self and column j of other, adding products
        for i in range(self.rows):
            for j in range(other.cols):
                for k in range(self.cols):
                    result[i][j] += self.data[i][k] * other.data[k][j]
        return Matrix(result)

    # -------------------------------------------------------------------------
    # Operator overloading: **  (matrix power)
    # -------------------------------------------------------------------------
    # Python translates   a ** n   into   a.__pow__(n)
    # Supported values of n (n must be an integer):
    #   n < 0   -> (a ** -1) ** |n|, i.e. the inverse multiplied |n| times
    #   n == 0  -> the identity matrix
    #   n > 0   -> a * a * ... * a  (n times)
    def __pow__(self, exponent):
        # Matrix powers only make sense for whole numbers here, so reject
        # anything else (e.g. 2.5 or "2") with a clear error message.
        # isinstance(x, int) checks whether x is an object of class int.
        if not isinstance(exponent, int):
            raise TypeError("Matrix powers must be integers.")

        if exponent < 0:
            # A ** -n = (A ** -1) ** n
            # Invert the matrix once with inverse(), then raise the result to
            # the positive power -exponent. The "**" here calls __pow__ again,
            # this time with a positive exponent, so the code below is reused.
            return self.inverse() ** (-exponent)
        elif exponent == 0:
            # Any matrix to the power 0 is the identity matrix (like x**0 == 1).
            return Matrix.identity(self.rows)
        else:
            # "Exponentiation by squaring": a fast way to compute powers.
            # Instead of multiplying n times, we only need about log2(n) steps.
            # Idea: write the exponent in binary. For example, A**5 with 5 = 101 (binary):
            #     A**5 = A**4 * A**1
            # Each loop step:
            #   - if the lowest bit of exponent is 1, multiply the result by base
            #   - square the base (A -> A**2 -> A**4 -> A**8 ...)
            #   - shift the exponent right by one bit (integer divide by 2)
            result = Matrix.identity(self.rows)   # start from "1" (the identity)
            base = self
            while exponent > 0:
                if exponent % 2 == 1:             # lowest bit is 1
                    result = result * base        # uses our own __mul__ method!
                base = base * base                # square the base
                exponent //= 2                    # move to the next bit
            return result

    # -------------------------------------------------------------------------
    # Matrix inverse using Gauss-Jordan elimination
    # -------------------------------------------------------------------------
    # Idea: put the matrix A and the identity I side by side: [ A | I ].
    # Use row operations to turn the left half into I.
    # The same operations turn the right half into A^-1: [ I | A^-1 ].
    def inverse(self):
        # A matrix has an inverse only if it is square and its determinant != 0.
        if not self.is_square() or self.determinant() == 0:
            raise ValueError("Matrix is not invertible")

        size = self.rows
        identity = Matrix.identity(size)

        # Build the "augmented" matrix [ A | I ].
        # self.data[i] + identity.data[i] joins two lists into one longer list,
        # so each row has 2*size elements. "+" on lists creates a NEW list,
        # so the original matrix data is not modified.
        augmented = [self.data[i] + identity.data[i] for i in range(size)]

        # Process one column (i) at a time.
        for i in range(size):
            # --- Step 1: make sure the pivot (diagonal element) is not zero ---
            # If augmented[i][i] is 0, look below for a row with a non-zero
            # value in column i and swap the two rows.
            if augmented[i][i] == 0:
                for j in range(i + 1, size):
                    if augmented[j][i] != 0:
                        # Python's tuple-swap: exchange two rows in one line
                        augmented[i], augmented[j] = augmented[j], augmented[i]
                        break

            # --- Step 2: divide the whole row by the pivot so the diagonal becomes 1 ---
            divisor = augmented[i][i]
            if divisor == 0:
                raise ValueError("Matrix is not invertible")
            for j in range(2 * size):
                augmented[i][j] /= divisor

            # --- Step 3: make every other entry in column i equal to 0 ---
            # For each other row k, subtract (factor * row i) from row k,
            # where factor is the value currently in row k, column i.
            for k in range(size):
                if k == i:
                    continue          # skip the pivot row itself
                factor = augmented[k][i]
                for j in range(2 * size):
                    augmented[k][j] -= factor * augmented[i][j]

        # Now the left half is the identity; the right half is the inverse.
        # row[size:] takes the elements from index "size" to the end (list slicing).
        inverse_data = [row[size:] for row in augmented]
        return Matrix(inverse_data)

    # -------------------------------------------------------------------------
    # Determinant using cofactor (Laplace) expansion along the first row
    # -------------------------------------------------------------------------
    # This method is RECURSIVE: it calls itself on smaller matrices until it
    # reaches a 1x1 or 2x2 matrix, which have simple formulas.
    def determinant(self):
        if not self.is_square():
            raise ValueError("Determinant is only defined for square matrices.")

        # Base case: for a 1x1 matrix [[a]], det = a
        if self.rows == 1:
            return self.data[0][0]

        # Base case: for a 2x2 matrix [[a, b], [c, d]], det = a*d - b*c
        if self.rows == 2:
            return self.data[0][0] * self.data[1][1] - self.data[0][1] * self.data[1][0]

        # Recursive case: expand along the first row (row 0).
        #   det(A) = sum over c of  (-1)^c * A[0][c] * det(minor(0, c))
        # where minor(0, c) is A with row 0 and column c removed.
        det = 0
        for c in range(self.cols):
            # Build the minor: keep rows 1..end, and every column except c.
            submatrix = [
                [self.data[r][col] for col in range(self.cols) if col != c]
                for r in range(1, self.rows)
            ]
            # (-1) ** c gives the alternating sign pattern  + - + - ...
            # Matrix(submatrix).determinant() is the recursive call.
            det += ((-1) ** c) * self.data[0][c] * Matrix(submatrix).determinant()
        return det

    # -------------------------------------------------------------------------
    # Static method: create an identity matrix
    # -------------------------------------------------------------------------
    # @staticmethod means this method does NOT receive "self".
    # It belongs to the class, not to a particular object, so we call it as
    #     Matrix.identity(3)
    # The identity matrix has 1 on the diagonal (i == j) and 0 elsewhere.
    @staticmethod
    def identity(size):
        return Matrix([[1 if i == j else 0 for j in range(size)] for i in range(size)])

    # -------------------------------------------------------------------------
    # Special methods: how the object is displayed as text
    # -------------------------------------------------------------------------
    # Python has TWO special methods for turning an object into text:
    #
    #   __str__  -> a readable display for USERS
    #               used by print(m) and str(m)
    #
    #   __repr__ -> an exact, unambiguous form for PROGRAMMERS
    #               used by repr(m), by typing m in the interactive shell,
    #               and when the object is inside a container, e.g. print([m1, m2])
    #
    # If a class defines only __repr__, Python uses it for print() too.
    # If a class defines only __str__, the shell and lists still show the
    # unhelpful default <__main__.Matrix object at 0x...>.
    # That is why it is good practice to define both.

    # __str__: a neat grid.
    # Each number is formatted with 2 decimal places (f"{x:0.2f}"),
    # numbers in a row are separated by spaces, and rows by new lines ("\n").
    def __str__(self):
        return "\n".join([" ".join(f"{x:0.2f}" for x in row) for row in self.data])

    # __repr__: looks like the Python code that would create this object,
    # e.g. Matrix([[1, 2], [3, 4]]), and shows the exact values (no rounding).
    # In an f-string, {value!r} inserts repr(value) instead of str(value).
    def __repr__(self):
        return f"Matrix({self.data!r})"


# =============================================================================
# Test code
# =============================================================================
# The block below runs ONLY when this file is executed directly
# (python matrix_stlin.py). If another file does "import matrix_stlin",
# this block is skipped, so the Matrix class can be reused without
# running these tests.
if __name__ == "__main__":
    # Create two Matrix objects (instances of the Matrix class).
    m1 = Matrix([[8, 2, 3], [-3, 5, 6], [7, 8, 9]])
    m2 = Matrix([[9, 8, 7], [6, 9, 4], [3, 2, 1]])


    m = m1*m2                  # calls m1.__mul__(m2)
    print("Original matrix m:")
    print(m)                   # calls m.__str__()

    print(m+m)                 # calls m.__add__(m)
    print(m-m)                 # calls m.__sub__(m)  -> should be all zeros

    # Compare repeated multiplication with the ** operator.
    # Each pair below should print the same matrix.
    print(m*m)
    print(m**2)                # calls m.__pow__(2)
    print(m*m*m)
    print(m**3)
    print(m*m*m*m)
    print(m**4)

    # A matrix times its inverse should give the identity matrix
    # (values may show tiny rounding errors because of floating-point math).
    print(m*(m**-1))           # m**-1 calls m.__pow__(-1) -> m.inverse()
    n=m**-1
    print(m*n)
    print(n)

    # __str__ vs __repr__: compare the two text forms of the same object.
    print(m1)                  # __str__  : neat grid
    print(repr(m1))            # __repr__ : Matrix([[8, 2, 3], [-3, 5, 6], [7, 8, 9]])
    print([m1, m2])            # a list shows its items with __repr__
