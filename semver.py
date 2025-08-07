import re
from typing import Literal
from functools import total_ordering


@total_ordering
class Version:
    def __init__(self, version: str) -> None:
        self.original = version
        self.version, self.prerelease = self._parse()

    def __eq__(self, other: "Version") -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return self.version == other.version and self.prerelease == other.prerelease

    def __lt__(self, other: "Version") -> bool:
        if self.version != other.version:
            return self.version < other.version
        return self._compare_prerelease(self.prerelease, other.prerelease) < 0

    def _parse(self) -> tuple[tuple[int, int, int], tuple[int | str]]:
        """Split original version into parts: vesrion and prerelease."""
        main_part = re.match(r"^([0-9]+)\.([0-9]+)\.([0-9]+)", self.original)
        if not main_part:
            raise ValueError(f"Invalid version: {self.original}")

        major, minor, patch = map(int, main_part.groups())
        prerelease_part = self.original[main_part.end():]
        prerelease = None

        if prerelease_part:
            prerelease_part = self._clean_prerelease(prerelease_part)
            prerelease = tuple(self._split_prerelease(prerelease_part))
        else:
            prerelease = ()

        return (major, minor, patch), prerelease

    @staticmethod
    def _clean_prerelease(s: str) -> str:
        """Remove metadata and leading "+" or "-" from prerelease."""
        s = s.split("+")[0]
        return re.sub(r"^[-+]", "", s)

    @staticmethod
    def _split_prerelease(s: str) -> list[int | str]:
        """Split prerelease into list of int and str."""
        parts = re.split(r"[.\-]", s)
        result = []

        for part in parts:
            if part.isdigit():
                result.append(int(part))
            else:
                result.append(part)

        return result

    @staticmethod
    def _compare_prerelease(
        a: tuple[int | str], b: tuple[int | str]
    ) -> Literal[-1, 0, 1]:
        """
        Compare prerelease according to semantic rules.

        return 1 when a > b;
        return -1 when a < b;
        return 0 when a == b
        """

        if not a and b:
            return 1
        if a and not b:
            return -1
        if not a and not b:
            return 0

        for x, y in zip(a, b):
            if x == y:
                continue
            if isinstance(x, int) and isinstance(y, int):
                return -1 if x < y else 1
            if isinstance(x, int):
                return -1
            if isinstance(y, int):
                return 1
            return -1 if x < y else 1

        if len(a) < len(b):
            return -1
        if len(a) > len(b):
            return 1
        return 0


def main():
    to_test = [
        ("1.0.0", "2.0.0"),
        ("1.0.0", "1.42.0"),
        ("1.2.0", "1.2.42"),
        ("1.1.0-alpha", "1.1.0-alpha.1"),
        ("1.0.1b", "1.0.10-alpha.beta"),
        ("1.0.0-rc.1", "1.0.0"),
        ("1.0.0-alpha", "1.0.0-beta"),
    ]

    for left, right in to_test:
        assert Version(left) < Version(right), "le failed"
        assert Version(right) > Version(left), "ge failed"
        assert Version(right) != Version(left), "neq failed"


if __name__ == "__main__":
    main()
