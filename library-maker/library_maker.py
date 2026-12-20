"""Ask what library you want, then create it on this PC after you agree.

Run it with:
    python library_maker.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIBRARIES = ROOT / "libraries"

LANGUAGES = {
    "1": "python",
    "python": "python",
    "py": "python",
    "2": "javascript",
    "javascript": "javascript",
    "js": "javascript",
    "3": "cpp",
    "c++": "cpp",
    "cpp": "cpp",
    "c": "cpp",
}

ARITHMETIC_WORDS = {
    "add", "addition", "arithmetic", "calculate", "calculator", "divide",
    "division", "math", "multiply", "multiplication", "subtract",
    "subtraction",
}
TEXT_WORDS = {
    "count", "lower", "lowercase", "reverse", "sort", "string", "text",
    "upper", "uppercase",
}
WINDOWS_RESERVED_NAMES = {
    "con", "prn", "aux", "nul",
    *(f"com{number}" for number in range(1, 10)),
    *(f"lpt{number}" for number in range(1, 10)),
}


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise SystemExit(0)


def agreed(prompt: str) -> bool:
    answer = ask(f"{prompt} (yes/no): ").lower()
    return answer in {"y", "yes"}


def words_from(description: str) -> list[str]:
    return re.findall(r"[a-z][a-z0-9]*", description.lower())


def module_name(description: str) -> str:
    words = [word for word in words_from(description) if word not in {
        "a", "an", "the", "to", "for", "of", "and", "or", "in", "on",
        "with", "that", "this", "my", "me", "i", "is", "it", "be",
        "which", "can", "please", "make", "create", "build", "library",
        "module", "helper",
    }]
    name = "_".join(words[:3])[:40].strip("_") or "custom"
    if name[0].isdigit() or name in WINDOWS_RESERVED_NAMES:
        name = f"lib_{name}"
    return name


def library_kind(description: str) -> str | None:
    words = set(words_from(description))
    if words & ARITHMETIC_WORDS:
        return "arithmetic"
    if words & TEXT_WORDS:
        return "text"
    return None


def choose_language() -> str | None:
    print()
    print("Which language should the library support?")
    print("  1. Python")
    print("  2. JavaScript")
    print("  3. C++")
    return LANGUAGES.get(ask("Language: ").lower())


def safe_description(description: str) -> str:
    return re.sub(r"\s+", " ", description).replace("*/", "* /").replace(
        '"""', '\\"\\"\\"'
    )


def render_python(name: str, description: str, kind: str) -> str:
    header = f'"""{name}\nCreated from: {safe_description(description)}\n"""\n\n'
    if kind == "arithmetic":
        body = '''def add(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Subtract the second number from the first."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Return the product of two numbers."""
    return a * b


def divide(a: float, b: float) -> float:
    """Divide the first number by the second."""
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b
'''
    else:
        body = '''def reverse_text(text: str) -> str:
    """Return the text in reverse order."""
    return text[::-1]


def uppercase_text(text: str) -> str:
    """Return the text in uppercase."""
    return text.upper()


def lowercase_text(text: str) -> str:
    """Return the text in lowercase."""
    return text.lower()


def count_words(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def sort_words(text: str) -> str:
    """Return the words in alphabetical order, separated by spaces."""
    return " ".join(sorted(text.split()))
'''
    return header + body


def render_javascript(name: str, description: str, kind: str) -> str:
    header = f"/**\n * {name}\n * Created from: {safe_description(description)}\n */\n\n"
    if kind == "arithmetic":
        body = '''export function add(a, b) {
  return a + b;
}

export function subtract(a, b) {
  return a - b;
}

export function multiply(a, b) {
  return a * b;
}

export function divide(a, b) {
  if (b === 0) throw new RangeError("division by zero");
  return a / b;
}
'''
    else:
        body = '''function wordsIn(text) {
  return text.trim().split(/\\s+/).filter(Boolean);
}

export function reverse_text(text) {
  return Array.from(text).reverse().join("");
}

export function uppercase_text(text) {
  return text.toUpperCase();
}

export function lowercase_text(text) {
  return text.toLowerCase();
}

export function count_words(text) {
  return wordsIn(text).length;
}

export function sort_words(text) {
  return wordsIn(text).sort().join(" ");
}
'''
    return header + body


def render_cpp(name: str, description: str, kind: str) -> dict[str, str]:
    safe = safe_description(description).replace("//", "/ /")
    if kind == "arithmetic":
        header = f"""#pragma once

// {name}
// Created from: {safe}
double add(double a, double b);
double subtract(double a, double b);
double multiply(double a, double b);
double divide(double a, double b);
"""
        source = f'''#include "{name}.hpp"

#include <stdexcept>

double add(double a, double b) {{
    return a + b;
}}

double subtract(double a, double b) {{
    return a - b;
}}

double multiply(double a, double b) {{
    return a * b;
}}

double divide(double a, double b) {{
    if (b == 0.0) throw std::invalid_argument("division by zero");
    return a / b;
}}
'''
    else:
        header = f"""#pragma once

#include <cstddef>
#include <string>

// {name}
// Created from: {safe}
std::string reverse_text(const std::string& text);
std::string uppercase_text(const std::string& text);
std::string lowercase_text(const std::string& text);
std::size_t count_words(const std::string& text);
std::string sort_words(const std::string& text);
"""
        source = f'''#include "{name}.hpp"

#include <algorithm>
#include <cctype>
#include <sstream>
#include <vector>

std::string reverse_text(const std::string& text) {{
    return std::string(text.rbegin(), text.rend());
}}

std::string uppercase_text(const std::string& text) {{
    std::string result = text;
    std::transform(result.begin(), result.end(), result.begin(),
        [](unsigned char ch) {{ return static_cast<char>(std::toupper(ch)); }});
    return result;
}}

std::string lowercase_text(const std::string& text) {{
    std::string result = text;
    std::transform(result.begin(), result.end(), result.begin(),
        [](unsigned char ch) {{ return static_cast<char>(std::tolower(ch)); }});
    return result;
}}

std::size_t count_words(const std::string& text) {{
    std::istringstream input(text);
    std::string word;
    std::size_t count = 0;
    while (input >> word) ++count;
    return count;
}}

std::string sort_words(const std::string& text) {{
    std::istringstream input(text);
    std::vector<std::string> words;
    std::string word;
    while (input >> word) words.push_back(word);
    std::sort(words.begin(), words.end());
    std::string result;
    for (const std::string& item : words) {{
        if (!result.empty()) result += ' ';
        result += item;
    }}
    return result;
}}
'''
    return {f"{name}.hpp": header, f"{name}.cpp": source}


def render_files(name: str, description: str, language: str, kind: str) -> dict[str, str]:
    if language == "python":
        return {f"{name}.py": render_python(name, description, kind)}
    if language == "javascript":
        return {f"{name}.js": render_javascript(name, description, kind)}
    return render_cpp(name, description, kind)


def main() -> None:
    print("Library maker")
    print("Describe the library you want, such as an arithmetic or text utility library.")
    description = ask("Your idea: ")
    if not description:
        print("Nothing was created, because the description was empty.")
        return

    kind = library_kind(description)
    if kind is None:
        print("I don't yet have a useful template for that library.")
        print("Try describing an arithmetic library or text utilities.")
        return

    name = module_name(description)
    folder = LIBRARIES / name
    print()
    print(f"Library type: {kind}")
    print(f"Library name: {name}")
    print(f"Folder: {folder}")
    if not agreed("May I create this library on your PC?"):
        print("Stopped. Nothing was written.")
        return

    if folder.exists():
        print(f"A library named {name} is already on this PC. Nothing was changed.")
        return

    language = choose_language()
    if language is None:
        print("That language is not one of the three choices. Nothing was written.")
        return

    if not agreed(f"May I write the {name} library in {language}?"):
        print("Stopped. Nothing was written.")
        return

    files = render_files(name, description, language, kind)
    folder.mkdir(parents=True, exist_ok=False)
    for filename, contents in files.items():
        (folder / filename).write_text(contents, encoding="utf-8")
    print()
    print(f"Created {kind} library '{name}' in {folder}")
    for filename in files:
        print(f"  {filename}")


if __name__ == "__main__":
    main()
