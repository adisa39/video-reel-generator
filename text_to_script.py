"""
script_agent.py
Transforms plain text into SCRIPT_LINES for reel generation.
"""

from typing import List, Tuple


def load_script_from_txt(filepath: str, default_duration: int = 6) -> List[Tuple[str, int]]:
    """
    Read a text file and convert it into SCRIPT_LINES format.
    Each line becomes (text, duration).
    Duration defaults to `default_duration` unless specified inline.

    Example input file (script.txt):
        Welcome to PropTriz – a decentralized real estate platform. | 4
        It connects agents, landlords, and investors seamlessly. | 5
        Future updates will add fraud protection.   # duration defaults to 6

    Output:
        [
            ("Welcome to PropTriz – a decentralized real estate platform.", 4),
            ("It connects agents, landlords, and investors seamlessly.", 5),
            ("Future updates will add fraud protection.", 6)
        ]
    """
    script_lines = []
    with open(filepath, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):  # skip empty or commented lines
                continue

            # Split on '|' for optional duration
            if "|" in line:
                text, dur = line.split("|", 1)
                script_lines.append((text.strip(), int(dur.strip())))
            else:
                script_lines.append((line, default_duration))

    return script_lines


if __name__ == "__main__":
    # Demo usage
    script = load_script_from_txt("script.txt")
    print("SCRIPT_LINES =")
    for s in script:
        print(s)
