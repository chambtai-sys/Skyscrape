# Built-in sample English corpus based on high frequency words with counts to avoid loading massive external files.
# This represents a broad, realistic sample of English text.
ENGLISH_CORPUS = {
    "the": 10000, "of": 5000, "and": 4500, "to": 4000, "a": 3500, "in": 3000, "is": 2500, "you": 2200, "that": 2000, "it": 1900,
    "he": 1800, "was": 1700, "for": 1600, "on": 1500, "are": 1400, "as": 1300, "with": 1200, "his": 1100, "they": 1000, "i": 950,
    "at": 900, "be": 850, "this": 800, "have": 750, "from": 700, "or": 650, "one": 600, "had": 580, "by": 560, "word": 540,
    "but": 520, "not": 500, "what": 480, "all": 460, "were": 440, "we": 420, "when": 400, "your": 380, "can": 360, "said": 350,
    "there": 340, "use": 330, "an": 320, "each": 310, "which": 300, "she": 290, "do": 280, "how": 270, "their": 260, "if": 250,
    "will": 240, "up": 230, "other": 220, "about": 210, "out": 200, "many": 190, "then": 180, "them": 170, "these": 160, "so": 150,
    "some": 140, "her": 135, "would": 130, "make": 125, "like": 120, "him": 115, "into": 110, "time": 105, "has": 100, "look": 95,
    "two": 90, "more": 85, "write": 80, "go": 75, "see": 70, "number": 65, "no": 60, "way": 55, "could": 50, "people": 45,
    "my": 40, "than": 35, "first": 30, "water": 25, "been": 20, "call": 15, "who": 10, "oil": 5, "its": 4, "now": 3, "find": 2
}

# Standard ANSI visual finger assignments for keyboard rows
# Rows:
# 0: ` 1 2 3 4 5 6 7 8 9 0 - =
# 1: q w e r t y u i o p [ ] \
# 2: a s d f g h j k l ; '
# 3: z x c v b n m , . /
# Hands: L = Left, R = Right
# Fingers: LP (Left Pinky), LR (Left Ring), LM (Left Middle), LI (Left Index)
#          RI (Right Index), RM (Right Middle), RR (Right Ring), RP (Right Pinky)
# Thumb (LT, RT) is typically used for space (not in character map).

FINGER_MAP = {
    # Row 0
    (0, 0): "LP", (0, 1): "LP", (0, 2): "LR", (0, 3): "LM", (0, 4): "LI", (0, 5): "LI",
    (0, 6): "RI", (0, 7): "RI", (0, 8): "RM", (0, 9): "RR", (0, 10): "RP", (0, 11): "RP", (0, 12): "RP",
    # Row 1
    (1, 0): "LP", (1, 1): "LR", (1, 2): "LM", (1, 3): "LI", (1, 4): "LI",
    (1, 5): "RI", (1, 6): "RI", (1, 7): "RM", (1, 8): "RR", (1, 9): "RP", (1, 10): "RP", (1, 11): "RP", (1, 12): "RP",
    # Row 2
    (2, 0): "LP", (2, 1): "LR", (2, 2): "LM", (2, 3): "LI", (2, 4): "LI",
    (2, 5): "RI", (2, 6): "RI", (2, 7): "RM", (2, 8): "RR", (2, 9): "RP", (2, 10): "RP",
    # Row 3
    (3, 0): "LP", (3, 1): "LR", (3, 2): "LM", (3, 3): "LI", (3, 4): "LI",
    (3, 5): "RI", (3, 6): "RI", (3, 7): "RM", (3, 8): "RR", (3, 9): "RP"
}

# Key effort/weight based on how easy/ergonomic they are to press (Home Row is lowest, corners are highest)
# Home row standard positions (Row 2, cols 1-4, 5-8) have effort of 1.0.
# Top rows, bottom rows have more.
EFFORT_MAP = {
    # Row 0 (Number Row)
    (0, 0): 6.0, (0, 1): 5.0, (0, 2): 4.5, (0, 3): 4.0, (0, 4): 4.0, (0, 5): 4.5,
    (0, 6): 4.5, (0, 7): 4.0, (0, 8): 4.0, (0, 9): 4.5, (0, 10): 5.0, (0, 11): 5.5, (0, 12): 6.0,
    # Row 1 (Top Row)
    (1, 0): 3.0, (1, 1): 2.5, (1, 2): 2.0, (1, 3): 2.0, (1, 4): 3.0,
    (1, 5): 3.0, (1, 6): 2.0, (1, 7): 2.0, (1, 8): 2.5, (1, 9): 3.0, (1, 10): 4.0, (1, 11): 4.5, (1, 12): 5.0,
    # Row 2 (Home Row)
    (2, 0): 1.0, (2, 1): 1.0, (2, 2): 1.0, (2, 3): 1.0, (2, 4): 2.0,
    (2, 5): 2.0, (2, 6): 1.0, (2, 7): 1.0, (2, 8): 1.0, (2, 9): 1.0, (2, 10): 2.5,
    # Row 3 (Bottom Row)
    (3, 0): 3.5, (3, 1): 3.0, (3, 2): 2.5, (3, 3): 2.5, (3, 4): 3.5,
    (3, 5): 3.5, (3, 6): 2.5, (3, 7): 2.5, (3, 8): 3.0, (3, 9): 3.5
}

def build_character_map(layout):
    """
    Returns a dictionary mapping characters (both normal and shift)
    to (row, col) coordinates.
    """
    char_map = {}
    for layer in ["normal", "shift"]:
        for r_idx, row in enumerate(layout.layers.get(layer, [])):
            for c_idx, char in enumerate(row):
                if char not in char_map:
                    char_map[char] = (r_idx, c_idx)
    return char_map

def analyze_layout(layout, corpus=None):
    """
    Analyzes keyboard layout metrics using the provided corpus (or default English corpus).
    Returns a dictionary with standard ergonomic metrics.
    """
    if corpus is None:
        corpus = ENGLISH_CORPUS

    char_map = build_character_map(layout)

    # Initialize statistics
    finger_counts = {f: 0 for f in ["LP", "LR", "LM", "LI", "RI", "RM", "RR", "RP"]}
    hand_counts = {"Left": 0, "Right": 0}
    row_counts = {"Number": 0, "Top": 0, "Home": 0, "Bottom": 0}

    total_chars = 0
    total_effort = 0.0

    # Track Same-Finger Bigrams (SFBs).
    # An SFB occurs when consecutive keys in a word are typed with the same finger (excluding repeat letters).
    sfb_count = 0
    total_bigrams = 0

    for word, freq in corpus.items():
        word_len = len(word)
        last_finger = None
        last_char = None

        for i, char in enumerate(word):
            # Try to get key position
            pos = char_map.get(char)
            if not pos:
                # Try lower/upper fallback
                pos = char_map.get(char.lower()) or char_map.get(char.upper())

            if pos:
                r, c = pos
                finger = FINGER_MAP.get((r, c), "LP")
                effort = EFFORT_MAP.get((r, c), 3.0)

                # Update finger usage
                finger_counts[finger] += freq

                # Update hand usage
                if finger.startswith("L"):
                    hand_counts["Left"] += freq
                else:
                    hand_counts["Right"] += freq

                # Update row usage
                if r == 0:
                    row_counts["Number"] += freq
                elif r == 1:
                    row_counts["Top"] += freq
                elif r == 2:
                    row_counts["Home"] += freq
                elif r == 3:
                    row_counts["Bottom"] += freq

                total_chars += freq
                total_effort += effort * freq

                # Track Same-Finger Bigrams
                if last_finger is not None and char != last_char:
                    total_bigrams += freq
                    if finger == last_finger:
                        sfb_count += freq

                last_finger = finger
                last_char = char

    # Calculate percentages
    finger_percentages = {}
    if total_chars > 0:
        for f, count in finger_counts.items():
            finger_percentages[f] = (count / total_chars) * 100

        left_hand = hand_counts["Left"]
        right_hand = hand_counts["Right"]
        total_hands = left_hand + right_hand
        hand_percentages = {
            "Left": (left_hand / total_hands) * 100 if total_hands > 0 else 0,
            "Right": (right_hand / total_hands) * 100 if total_hands > 0 else 0
        }

        row_percentages = {
            "Number": (row_counts["Number"] / total_chars) * 100,
            "Top": (row_counts["Top"] / total_chars) * 100,
            "Home": (row_counts["Home"] / total_chars) * 100,
            "Bottom": (row_counts["Bottom"] / total_chars) * 100
        }

        average_effort = total_effort / total_chars
        sfb_percentage = (sfb_count / total_bigrams) * 100 if total_bigrams > 0 else 0
    else:
        finger_percentages = {f: 0.0 for f in finger_counts}
        hand_percentages = {"Left": 0.0, "Right": 0.0}
        row_percentages = {"Number": 0.0, "Top": 0.0, "Home": 0.0, "Bottom": 0.0}
        average_effort = 0.0
        sfb_percentage = 0.0

    return {
        "finger_usage": finger_percentages,
        "hand_balance": hand_percentages,
        "row_distribution": row_percentages,
        "average_effort": average_effort,
        "sfb_rate": sfb_percentage
    }
