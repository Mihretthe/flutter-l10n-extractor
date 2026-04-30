import sys
import json
import re
from pathlib import Path

# ====================== PATTERNS ======================
patterns = [
    # Text widgets and similar
    re.compile(r'Text(?:\.\w+)?\s*\(\s*["\']([^"\']+?)["\']', re.DOTALL),
    re.compile(r'Text(?:\.\w+)?\s*\(\s*"""(.*?)"""', re.DOTALL),
    re.compile(r"Text(?:\.\w+)?\s*\(\s*'''(.*?)'''", re.DOTALL),

    # Common properties
    re.compile(r'(?:labelText|hintText|helperText|errorText|title|subtitle|'
                r'buttonText|tooltip|semanticsLabel|text|value|message|'
                r'content|description|successMessage|errorMessage):\s*["\']([^"\']+?)["\']', re.DOTALL),

    # Custom text widgets (add more if you have them)
    re.compile(r'(?:CustomLabelText|CustomText|AppText|MyText|TitleText|'
                r'LocalizedText|ButtonText)\s*\(\s*["\']([^"\']+?)["\']', re.DOTALL),
]

# Keywords to completely skip
SKIP_KEYWORDS = {'print(', 'debugPrint(', 'log(', 'logger.', 'TODO', 'FIXME', 'HACK'}
SKIP_DIRECTORIES = {'build', '.dart_tool', 'android', 'ios', 'web', 'linux', 'windows', 'macos'}

def should_skip(value: str) -> bool:
    value = value.strip()
    if len(value) < 2:
        return True
    if value.isdigit():
        return True
    if any(keyword in value for keyword in SKIP_KEYWORDS):
        return True
    if "http://" in value or "https://" in value:
        return True
    # Skip interpolated strings like "Hello $name" or "${name}"
    if '$' in value and ('{' in value or value.count('$') > 1 or re.search(r'\$\w', value)):
        return True
    return False


def to_camel_case(text: str) -> str:
    """Convert string to camelCase"""
    # Remove special characters and keep only letters and numbers
    cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', text.lower())
    words = cleaned.split()
    
    if not words:
        return "text"
    
    # First word lowercase, rest capitalized
    return words[0] + ''.join(word.capitalize() for word in words[1:])


def extract_strings(root: str):
    results = {}
    root_path = Path(root)
    scanned_files = 0
    scanned_lines = 0
    skipped_files = 0
    unreadable_files = 0
    report_lines = [
        "Flutter L10N Extractor scan report",
        f"Project: {root_path.resolve()}",
        "",
        "Files scanned:",
    ]

    print(f"Scanning Flutter project at: {root_path.resolve()}\n")
    print("Files scanned:")

    dart_files = sorted(
        root_path.rglob("*.dart"),
        key=lambda file_path: str(file_path.relative_to(root_path)).lower()
    )

    for dart_file in dart_files:
        # Skip hidden directories and build folders
        skipped_part = next(
            (part for part in dart_file.relative_to(root_path).parts
             if part.startswith('.') or part in SKIP_DIRECTORIES),
            None
        )
        if skipped_part:
            skipped_files += 1
            report_lines.append(f"   SKIPPED {dart_file.relative_to(root_path)} - inside {skipped_part}")
            continue

        try:
            with open(dart_file, encoding="utf-8") as f:
                content = f.read()
        except Exception as error:
            unreadable_files += 1
            report_lines.append(f"   ERROR {dart_file.relative_to(root_path)} - {error}")
            continue

        line_count = content.count("\n") + (1 if content else 0)
        file_string_count = 0
        scanned_files += 1
        scanned_lines += line_count

        for pattern in patterns:
            for match in pattern.finditer(content):
                value = match.group(1).strip()

                if should_skip(value):
                    continue

                key = to_camel_case(value)

                # Handle duplicate keys
                original_key = key
                counter = 1
                while key in results and results[key] != value:
                    key = f"{original_key}{counter}"
                    counter += 1

                if key not in results:
                    file_string_count += 1

                results[key] = value

        relative_path = dart_file.relative_to(root_path)
        file_report = f"   {relative_path} - {line_count} lines, {file_string_count} strings"
        print(file_report)
        report_lines.append(file_report)

    print(f"\nScan summary: {scanned_files} files, {scanned_lines} lines")
    report_lines.extend([
        "",
        f"Scan summary: {scanned_files} files, {scanned_lines} lines",
        f"Skipped files: {skipped_files}",
        f"Unreadable files: {unreadable_files}",
        f"Strings extracted: {len(results)}",
    ])

    return results, report_lines


def main():
    if len(sys.argv) < 2:
        print("Usage: python extractor.py <project_path>")
        print("Example: python extractor.py .")
        return

    project_path = sys.argv[1]

    output_path = Path(project_path) / "lib" / "l10n" / "app_en.arb"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data, report_lines = extract_strings(project_path)

    # Add @@locale for proper ARB format
    arb_data = {"@@locale": "en", **data}
    report_path = output_path.with_name("app_en_scan_report.txt")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(arb_data, f, indent=2, ensure_ascii=False)

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    print("\nExtraction completed!")
    print(f"   Strings extracted: {len(data)}")
    print(f"   Saved to: {output_path.resolve()}")
    print(f"   Scan report: {report_path.resolve()}")


if __name__ == "__main__":
    main()
