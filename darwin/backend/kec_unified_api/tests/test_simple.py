"""
Simple Test - Verify Test Infrastructure Works

Basic test to verify pytest configuration and structure.
"""

import pytest


def test_basic_assertion():
    """Test basic assertion works."""
    assert 1 + 1 == 2


def test_string_operations():
    """Test string operations."""
    text = "DARWIN"
    assert text.lower() == "darwin"
    assert len(text) == 6


@pytest.mark.unit
def test_list_operations():
    """Test list operations with unit marker."""
    items = [1, 2, 3]
    assert len(items) == 3
    assert 2 in items


@pytest.mark.parametrize("input,expected", [
    (2, 4),
    (3, 9),
    (4, 16),
])
def test_square_function(input, expected):
    """Test parametrized test works."""
    result = input ** 2
    assert result == expected


class TestBasicMath:
    """Test class structure."""

    def test_addition(self):
        """Test addition."""
        assert 5 + 3 == 8

    def test_subtraction(self):
        """Test subtraction."""
        assert 10 - 4 == 6

    @pytest.mark.unit
    def test_multiplication(self):
        """Test multiplication with marker."""
        assert 6 * 7 == 42
