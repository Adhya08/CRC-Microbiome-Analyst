"""WCAG 2.1 AA Contrast Ratio Verification Script (Prompt 13)."""

import math
import sys


def parse_hex(hex_str: str) -> tuple[int, int, int]:
    """Convert hex color (#RRGGBB) to (r, g, b) integers."""
    hex_str = hex_str.strip().lstrip("#")
    if len(hex_str) == 3:
        hex_str = "".join([c * 2 for c in hex_str])
    return int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    """Calculate relative luminance using W3C WCAG formula."""
    sRGB = [v / 255.0 for v in rgb]
    transformed = []
    for c in sRGB:
        if c <= 0.03928:
            transformed.append(c / 12.92)
        else:
            transformed.append(math.pow((c + 0.055) / 1.055, 2.4))
    r, g, b = transformed
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(hex1: str, hex2: str) -> float:
    """Calculate contrast ratio between two hex colors."""
    l1 = relative_luminance(parse_hex(hex1))
    l2 = relative_luminance(parse_hex(hex2))
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def main() -> int:
    # Color tokens from DESIGN.md
    palette_pairs = [
        ("Slate Text on Light Cream Background", "#0F172A", "#F8FAFC", 4.5),
        ("Deep Teal on White Card", "#0F4C5C", "#FFFFFF", 4.5),
        ("Slate Text on White Card", "#0F172A", "#FFFFFF", 4.5),
        ("Coral Alert Text on Pale Warning Box", "#9A3412", "#FFEDD5", 4.5),
        ("White Text on Deep Teal Button", "#FFFFFF", "#0F4C5C", 4.5),
        ("White Text on Coral Button (Large / UI)", "#FFFFFF", "#C2410C", 3.0),
    ]

    print("=" * 60)
    print("WCAG 2.1 AA COLOR CONTRAST COMPLIANCE AUDIT")
    print("=" * 60)

    all_passed = True
    for name, fg, bg, min_required in palette_pairs:
        ratio = contrast_ratio(fg, bg)
        passed = ratio >= min_required
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False
        print(f"[{status}] {name}")
        print(f"       FG: {fg} | BG: {bg} | Ratio: {ratio:.2f}:1 (Target >= {min_required:.1f}:1)")

    print("=" * 60)
    if all_passed:
        print("RESULT: ALL COLOR PALETTE PAIRS MEET WCAG 2.1 AA STANDARDS.")
        return 0
    else:
        print("RESULT: CONTRAST AUDIT FAILED.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
