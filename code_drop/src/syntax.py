
from src.ui.color_utils import hex_to_rgb

# VS Code Dark+ inspired colors
COLORS = {
    "keyword": hex_to_rgb("#569CD6"),       # blue
    "string": hex_to_rgb("#CE9178"),        # orange-brown
    "comment": hex_to_rgb("#6A9955"),       # green
    "number": hex_to_rgb("#B5CEA8"),        # light green
    "builtin": hex_to_rgb("#DCDCAA"),       # yellow
    "operator": hex_to_rgb("#D4D4D4"),      # light gray
    "decorator": hex_to_rgb("#D7BA7D"),     # gold
    "self": hex_to_rgb("#569CD6"),          # blue
    "function_name": hex_to_rgb("#DCDCAA"), # yellow
    "default": hex_to_rgb("#D4D4D4"),       # light gray
}

# Language-specific definitions
SYNTAX = {
    "python": {
        "keywords": {
            "False", "None", "True", "and", "as", "assert", "async", "await",
            "break", "class", "continue", "def", "del", "elif", "else", "except",
            "finally", "for", "from", "global", "if", "import", "in", "is",
            "lambda", "nonlocal", "not", "or", "pass", "raise", "return",
            "try", "while", "with", "yield",
        },
        "builtins": {
            "print", "range", "len", "int", "float", "str", "list", "dict",
            "tuple", "set", "bool", "type", "isinstance", "issubclass",
            "hasattr", "getattr", "setattr", "delattr", "super", "object",
            "property", "classmethod", "staticmethod", "enumerate", "zip",
            "map", "filter", "sorted", "reversed", "open", "input", "abs",
            "min", "max", "sum", "any", "all", "round", "ord", "chr",
        },
        "comment_char": "#"
    },
    "cpp": {
        "keywords": {
            "auto", "break", "case", "char", "const", "continue", "default", "do",
            "double", "else", "enum", "extern", "float", "for", "goto", "if",
            "int", "long", "register", "return", "short", "signed", "sizeof",
            "static", "struct", "switch", "typedef", "union", "unsigned",
            "void", "volatile", "while", "class", "public", "private", "protected",
            "#include",
        },
        "builtins": {
            "printf", "scanf", "cout", "cin", "endl", "main",
        },
        "comment_char": "//"
    },
    "java": {
        "keywords": {
            "abstract", "assert", "boolean", "break", "byte", "case", "catch",
            "char", "class", "const", "continue", "default", "do", "double",
            "else", "enum", "extends", "final", "finally", "float", "for",
            "goto", "if", "implements", "import", "instanceof", "int", "interface",
            "long", "native", "new", "package", "private", "protected", "public",
            "return", "short", "static", "strictfp", "super", "switch",
            "synchronized", "this", "throw", "throws", "transient", "try",
            "void", "volatile", "while",
        },
        "builtins": {
            "System", "out", "println", "main", "String", "ArrayList",
        },
        "comment_char": "//"
    },
    "arduino": {
        "keywords": {
            "void", "int", "long", "float", "char", "unsigned", "boolean",
            "if", "else", "for", "while", "do", "switch", "case", "break",
            "continue", "return", "struct", "class", "public", "private",
            "HIGH", "LOW", "INPUT", "OUTPUT", "INPUT_PULLUP",
        },
        "builtins": {
            "setup", "loop", "pinMode", "digitalWrite", "digitalRead",
            "analogRead", "analogWrite", "delay", "millis", "micros",
            "Serial", "begin", "println", "print", "available", "map",
            "Servo", "attach", "write", "Wire", "requestFrom",
        },
        "comment_char": "//"
    }
}
