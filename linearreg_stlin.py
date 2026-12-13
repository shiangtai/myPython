# =============================================================================
# A simple LinearRegression class: an example of Object-Oriented Programming
# =============================================================================
# This class fits a straight line  y = a + b * x  to a set of (x, y) points
# using the least-squares method.
#
# Key OOP ideas shown in this file:
#   1. A CLASS bundles DATA and the FUNCTIONS that work on that data.
#      Here the data is the list of points (self.x, self.y) and the results
#      (self.stats); the functions are read, add, stat and output.
#   2. An OBJECT keeps its own STATE between method calls. When you call
#      data.add(...) three times, the points are remembered inside the object,
#      so stat() can use them later without passing them in again.
#   3. Each METHOD does one job:
#          read()   / add()  -> put data INTO the object
#          stat()            -> compute results and store them in the object
#          output()          -> show the stored results
#      A typical "life cycle" of the object is:
#          create  ->  add/read data  ->  stat()  ->  output()
#   4. ENCAPSULATION: code that uses the class only calls these methods.
#      It does not need to know how the sums or formulas are computed inside.
#   5. Several objects can exist at once, each with its own data:
#          exp1 = LinearRegression()
#          exp2 = LinearRegression()
#      Adding points to exp1 does not change exp2.
#
# Compare with the Matrix class: there, each operation returned a NEW object
# (m1 + m2 creates a new Matrix). Here, the methods CHANGE the object itself
# (add() appends to self.x and self.y; stat() fills in self.stats).
# =============================================================================


class LinearRegression:
    # -------------------------------------------------------------------------
    # The constructor
    # -------------------------------------------------------------------------
    # __init__ runs automatically when an object is created:
    #     data = LinearRegression()
    # It sets up the attributes every LinearRegression object needs.
    # "self" is the object being created; self.<name> stores an attribute
    # that belongs to that object and lives as long as the object does.
    def __init__(self):
        # Initialize empty lists for x and y data points
        self.x = []
        self.y = []
        # Dictionary to store computed statistics after regression.
        # It starts empty; stat() fills it in. An empty dict counts as False
        # in an if-statement, which output() uses to check whether stat() ran.
        self.stats = {}

    # -------------------------------------------------------------------------
    # Method: read data from a file
    # -------------------------------------------------------------------------
    # The text in triple quotes right below "def" is a DOCSTRING.
    # It documents what the method does; you can see it with help(LinearRegression.read).
    def read(self, filename):
        """Read data from a file where x and y values are stored alternatively."""
        # Expected file format: numbers separated by spaces or new lines,
        # in the order  x1 y1 x2 y2 x3 y3 ...  for example:
        #     1.0 2.1
        #     2.0 4.1
        #     3.0 6.0
        #
        # "with open(...) as f:" opens the file and closes it automatically
        # when the block ends, even if an error happens inside.
        with open(filename, "r") as f:
            # f.read() reads the whole file as one string;
            # .split() breaks it into a list of strings at every space/new line.
            data = f.read().split()
            # List slicing with a step:
            #   data[::2]  -> items 0, 2, 4, ... (the x values)
            #   data[1::2] -> items 1, 3, 5, ... (the y values)
            # map(float, ...) converts each string to a float, and list(...)
            # turns the result into a list.
            # Note: this REPLACES any points that were already in the object.
            self.x = list(map(float, data[::2]))  # even-indexed items go to x
            self.y = list(map(float, data[1::2]))  # odd-indexed items go to y
        print(f"Data successfully read from {filename}. Total points: {len(self.x)}")

    # -------------------------------------------------------------------------
    # Method: add one data point
    # -------------------------------------------------------------------------
    # This method CHANGES the object's state: each call makes the lists longer.
    # Because the lists are stored in self, the points are still there
    # the next time any method of this object is called.
    def add(self, x_val, y_val):
        """Add a single data point to x and y lists."""
        self.x.append(x_val)
        self.y.append(y_val)

    # -------------------------------------------------------------------------
    # Method: compute the regression and statistics
    # -------------------------------------------------------------------------
    # This method reads the stored data (self.x, self.y), does the math, and
    # saves the results in self.stats. It does not return anything; instead,
    # the results become part of the object's state for output() to use.
    def stat(self):
        """Calculate statistics and perform linear regression."""
        # Check if data is valid: non-empty and equal length.
        # (An empty list counts as False, so "not self.x" is True when x is empty.)
        # Raising an error stops the method early with a clear message,
        # instead of failing later with a confusing one.
        if not self.x or not self.y or len(self.x) != len(self.y):
            raise ValueError("Data lists x and y must be non-empty and of the same length.")

        # If every x value is the same, the points lie on a vertical line and
        # the slope b = Sxy / Sxx would divide by zero (Sxx = 0).
        # set(self.x) keeps only the DIFFERENT values, so its length is 1
        # exactly when all x values are equal. (This also catches a single point.)
        # We check this directly instead of testing "Sxx == 0", because
        # floating-point round-off can make Sxx a tiny non-zero number.
        if len(set(self.x)) == 1:
            raise ValueError("All x values are the same; the slope of the line is undefined.")

        # Number of data points
        npt = len(self.x)
        # Sum of x and y values
        sum_x = sum(self.x)
        sum_y = sum(self.y)
        # Averages of x and y
        avg_x = sum_x / npt
        avg_y = sum_y / npt

        # Sums of squares and cross-products about the mean:
        #   Sxx = sum((x - avg_x)^2)               = sum(x^2) - n * avg_x^2
        #   Syy = sum((y - avg_y)^2)               = sum(y^2) - n * avg_y^2
        #   Sxy = sum((x - avg_x) * (y - avg_y))   = sum(x*y) - n * avg_x * avg_y
        # "sum(x ** 2 for x in self.x)" uses a generator expression: it computes
        # x**2 for each x and adds them up, without building a separate list.
        # zip(self.x, self.y) pairs the lists up: (x1, y1), (x2, y2), ...
        Sxx = sum(x ** 2 for x in self.x) - npt * avg_x ** 2
        Syy = sum(y ** 2 for y in self.y) - npt * avg_y ** 2
        Sxy = sum(x * y for x, y in zip(self.x, self.y)) - npt * avg_x * avg_y

        # Least-squares slope (b) and intercept (a) of the line y = a + b * x
        #   b = Sxy / Sxx
        #   a = avg_y - b * avg_x   (the best-fit line passes through (avg_x, avg_y))
        b = Sxy / Sxx
        a = avg_y - (b * avg_x)

        # R-squared (coefficient of determination): how well the line fits.
        # 1 means a perfect fit; 0 means the line explains none of the variation.
        # (R2 is the square of the correlation coefficient r, which runs from -1 to 1.)
        # If every y value is the same, Syy = 0 and R2 would divide by zero.
        # The fit is still valid (a horizontal line, b = 0), but R2 has no
        # meaning, so we store float("nan"), which means "Not a Number".
        if len(set(self.y)) == 1:
            R2 = float("nan")
        else:
            R2 = (Sxy ** 2) / (Sxx * Syy)

        # Standard error calculations
        # s = standard deviation of the residuals (the scatter of points
        #     around the line); we divide by (npt - 2) because two parameters
        #     (a and b) were estimated from the data.
        # With only 2 points, npt - 2 = 0: the line goes exactly through both
        # points, so a and b are known but their errors cannot be estimated.
        # In that case we store "nan" for the standard errors.
        if npt == 2:
            SEa = SEb = float("nan")
        else:
            # max(0.0, ...) guards against round-off: for points that lie
            # exactly on a line, Syy - b * Sxy should be 0 but may come out as
            # a tiny negative number, and a negative number ** 0.5 gives a
            # complex number in Python.
            s = (max(0.0, Syy - b * Sxy) / (npt - 2)) ** 0.5
            SEa = s * ((1.0 / npt) + (avg_x ** 2 / Sxx)) ** 0.5  # SE of a
            SEb = s / (Sxx ** 0.5)  # SE of b

        # Sample standard deviations of x and y (divide by npt - 1)
        std_x = (Sxx / (npt - 1)) ** 0.5
        std_y = (Syy / (npt - 1)) ** 0.5

        # Store all computed statistics in the stats dictionary for easy access.
        # Because self.stats is an attribute, the results stay in the object
        # after this method ends. Local variables like Sxx and b, which are
        # not stored in self, disappear when the method returns.
        # A dictionary maps a "key" (the name) to a "value" (the number):
        #     self.stats["b"]  -> the slope
        self.stats = {
            "npt": npt,
            "avg_x": avg_x,
            "avg_y": avg_y,
            "std_x": std_x,
            "std_y": std_y,
            "a": a,
            "b": b,
            "R2": R2,
            "SEa": SEa,
            "SEb": SEb
        }

    # -------------------------------------------------------------------------
    # Method: print the results
    # -------------------------------------------------------------------------
    # This method only READS the object's state (self.stats); it changes nothing.
    # Keeping "computing" (stat) separate from "displaying" (output) is good
    # design: you could later add a method that writes the results to a file
    # without touching the math.
    def output(self):
        """Print the calculated statistics."""
        # Check if stat() has been run and stats are available.
        # self.stats is still the empty dict from __init__ if stat() was
        # never called, and an empty dict counts as False.
        if not self.stats:
            print("No statistics available. Run stat() first.")
            return

        # Output results of regression analysis.
        # In an f-string, {value:.6f} formats a number with 6 decimal places.
        # self.stats['a'] looks up the value stored under the key 'a'.
        print(f"Total number of data read: {self.stats['npt']}")
        print(f"Average and standard deviation of data x: {self.stats['avg_x']:.6f}, {self.stats['std_x']:.6f}")
        print(f"Average and standard deviation of data y: {self.stats['avg_y']:.6f}, {self.stats['std_y']:.6f}")
        print(f"Coefficients a and b of the best fit line y = a + b * x: a = {self.stats['a']:.6f}, b = {self.stats['b']:.6f}")
        print(f"Standard errors in a and b (SE(a) and SE(b)): SE(a) = {self.stats['SEa']:.6f}, SE(b) = {self.stats['SEb']:.6f}")
        print(f"Coefficient of determination R2: {self.stats['R2']:.6f}")


# =============================================================================
# Test code
# =============================================================================
# The block below runs ONLY when this file is executed directly
# (python linearreg_stlin.py). If another file does
# "from linearreg_stlin import LinearRegression", it is skipped.
if __name__ == "__main__":
    # Example usage
    # Step 1: create an object (an instance of the LinearRegression class).
    # This calls __init__, so data.x, data.y and data.stats start empty.
    data = LinearRegression()

    # Step 2: put data into the object.
    # Read data from a file (replace 'data.txt' with your file name)
    # data.read('data.txt')

    # Alternatively, add data points manually.
    # data.add(1.0, 2.1) is the same as LinearRegression.add(data, 1.0, 2.1):
    # Python passes the object "data" in automatically as "self".
    data.add(1.0, 2.1)
    data.add(2.0, 4.1)
    data.add(3.0, 6.0)

    # Step 3: perform the linear regression calculation.
    # The results are stored inside the object (data.stats).
    data.stat()

    # Step 4: output the results stored in the object.
    data.output()
