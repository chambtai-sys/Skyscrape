import json
import os

DEFAULT_QWERTY = {
    "name": "Qwerty",
    "author": "Christopher Latham Sholes",
    "description": "The standard keyboard layout designed for typewriters in the 1870s.",
    "layers": {
        "normal": [
            ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="],
            ["q", "w", "e", "r", "t", "y", "u", "i", "o", "p", "[", "]", "\\"],
            ["a", "s", "d", "f", "g", "h", "j", "k", "l", ";", "'"],
            ["z", "x", "c", "v", "b", "n", "m", ",", ".", "/"]
        ],
        "shift": [
            ["~", "!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "_", "+"],
            ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "{", "}", "|"],
            ["A", "S", "D", "F", "G", "H", "J", "K", "L", ":", "\""],
            ["Z", "X", "C", "V", "B", "N", "M", "<", ">", "?"]
        ]
    }
}

DEFAULT_COLEMAK = {
    "name": "Colemak",
    "author": "Shai Coleman",
    "description": "A modern, ergonomic layout designed for English typing, keeping Qwerty's ZXCV keys intact.",
    "layers": {
        "normal": [
            ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="],
            ["q", "w", "f", "p", "g", "j", "l", "u", "y", ";", "[", "]", "\\"],
            ["a", "r", "s", "t", "d", "h", "n", "e", "i", "o", "'"],
            ["z", "x", "c", "v", "b", "k", "m", ",", ".", "/"]
        ],
        "shift": [
            ["~", "!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "_", "+"],
            ["Q", "W", "F", "P", "G", "J", "L", "U", "Y", ":", "{", "}", "|"],
            ["A", "R", "S", "T", "D", "H", "N", "E", "I", "O", "\""],
            ["Z", "X", "C", "V", "B", "K", "M", "<", ">", "?"]
        ]
    }
}

DEFAULT_DVORAK = {
    "name": "Dvorak",
    "author": "August Dvorak",
    "description": "An ergonomic layout designed to reduce finger travel and fatigue by placing common keys on the home row.",
    "layers": {
        "normal": [
            ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "[", "]"],
            ["'", ",", ".", "p", "y", "f", "g", "c", "r", "l", "/", "=", "\\"],
            ["a", "o", "e", "u", "i", "d", "h", "t", "n", "s", "-"],
            [";", "q", "j", "k", "x", "b", "m", "w", "v", "z"]
        ],
        "shift": [
            ["~", "!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "{", "}"],
            ["\"", "<", ">", "P", "Y", "F", "G", "C", "R", "L", "?", "+", "|"],
            ["A", "O", "E", "U", "I", "D", "H", "T", "N", "S", "_"],
            [":", "Q", "J", "K", "X", "B", "M", "W", "V", "Z"]
        ]
    }
}

class KeyboardLayout:
    def __init__(self, name="Custom", author="Anonymous", description="", layers=None):
        self.name = name
        self.author = author
        self.description = description
        self.layers = layers or {"normal": [], "shift": []}

    @classmethod
    def load_from_dict(cls, data):
        name = data.get("name", "Custom")
        author = data.get("author", "Anonymous")
        description = data.get("description", "")
        layers = data.get("layers", {"normal": [], "shift": []})
        return cls(name=name, author=author, description=description, layers=layers)

    @classmethod
    def load_from_json(cls, filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.load_from_dict(data)

    @classmethod
    def load_from_text(cls, text):
        """
        Parses layout from a simple text diagram format:
        Name: MyLayout
        Author: Me
        Description: A custom layout

        Normal:
        ` 1 2 3 4 5 6 7 8 9 0 - =
        q w e r t y u i o p [ ] \
        a s d f g h j k l ; '
        z x c v b n m , . /

        Shift:
        ~ ! @ # $ % ^ & * ( ) _ +
        Q W E R T Y U I O P { } |
        A S D F G H J K L : "
        Z X C V B N M < > ?
        """
        lines = text.strip().split("\n")
        name = "Custom"
        author = "Anonymous"
        description = ""
        layers = {"normal": [], "shift": []}

        current_layer = None

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            if line_str.lower().startswith("name:"):
                name = line_str[5:].strip()
            elif line_str.lower().startswith("author:"):
                author = line_str[7:].strip()
            elif line_str.lower().startswith("description:"):
                description = line_str[12:].strip()
            elif line_str.lower().startswith("normal:") or line_str.lower() == "normal":
                current_layer = "normal"
            elif line_str.lower().startswith("shift:") or line_str.lower() == "shift":
                current_layer = "shift"
            elif current_layer is not None:
                # Parse keys on this row. Handle double characters or spaces.
                # Usually keys are single characters separated by spaces or tabs.
                # To support spaces as actual values, we splits, but if someone types standard keys, they are spaced.
                # A simple split by space works wonderfully!
                row_keys = line_str.split()
                layers[current_layer].append(row_keys)

        return cls(name=name, author=author, description=description, layers=layers)

    @classmethod
    def load_from_file(cls, filepath):
        _, ext = os.path.splitext(filepath.lower())
        if ext == ".json":
            return cls.load_from_json(filepath)
        else:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            # Try parsing as JSON first, if failing parse as text diagram
            try:
                data = json.loads(content)
                return cls.load_from_dict(data)
            except json.JSONDecodeError:
                return cls.load_from_text(content)

    def to_dict(self):
        return {
            "name": self.name,
            "author": self.author,
            "description": self.description,
            "layers": self.layers
        }

    def to_json(self, filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    def to_text_diagram(self):
        output = []
        output.append(f"Name: {self.name}")
        output.append(f"Author: {self.author}")
        if self.description:
            output.append(f"Description: {self.description}")
        output.append("")

        for layer_name in ["normal", "shift"]:
            output.append(f"{layer_name.capitalize()}:")
            for row in self.layers.get(layer_name, []):
                output.append(" " + " ".join(row))
            output.append("")

        return "\n".join(output)

    def get_key(self, layer, row_idx, col_idx):
        try:
            return self.layers[layer][row_idx][col_idx]
        except (IndexError, KeyError):
            return None
