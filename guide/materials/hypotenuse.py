def hypotenuse(a, b):
    """Length of the side opposite the right angle."""
    return (a**2 + b**2) ** 0.5


# The group's test cases, each with its reason.
def test_hypotenuse():
    assert hypotenuse(3, 4) == 5  # the classic whole-number triangle
    assert hypotenuse(4, 3) == 5  # the order of the sides does not matter
    assert hypotenuse(0, 7) == 7  # a degenerate triangle: one side is zero
    assert hypotenuse(5, 12) == 13  # a second whole-number triangle


if __name__ == "__main__":
    test_hypotenuse()
    print("all tests pass")
