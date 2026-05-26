from __future__ import annotations


def parity_label(value: int) -> str:
    return "even" if value % 2 == 0 else "odd"


def main() -> int:
    for value in range(4):
        print(f"{value}:{parity_label(value)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
