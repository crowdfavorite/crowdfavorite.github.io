#!/usr/bin/env python3
"""
Test Suite for Slug Generation Function

Tests the SlugGenerator.generate_slug() function from split_markdown.py
Covers all transformation rules and edge cases.

Usage:
    python3 test_slug_generation.py
"""

import sys
import re


class SlugGenerator:
    """Copy of slug generation logic for testing"""

    @staticmethod
    def generate_slug(heading: str) -> str:
        """Generate slug from heading text."""
        # Remove markdown heading markers
        text = re.sub(r'^#+\s*', '', heading)

        # Remove bold markers
        text = text.replace('**', '')

        # Strip section numbers (e.g., "4.3.4.1 ", "10.7 ")
        text = re.sub(r'^\d+(\.\d+)*\s+', '', text)

        # Convert ampersands to 'and'
        text = text.replace('&', ' and ')

        # Convert to lowercase
        text = text.lower()

        # Replace spaces with hyphens
        text = text.replace(' ', '-')

        # Remove special characters except hyphens and alphanumeric
        text = re.sub(r'[^a-z0-9-]', '', text)

        # Collapse multiple hyphens
        text = re.sub(r'-+', '-', text)

        # Remove leading/trailing hyphens
        text = text.strip('-')

        return text


def run_tests():
    """Run all test cases"""

    tests_passed = 0
    tests_failed = 0
    failures = []

    # Test suite
    test_cases = [
        # Basic H1 tests
        ("# 1 Philosophy", "philosophy", "H1 simple"),
        ("# 1 Philosophy & Approach", "philosophy-and-approach", "H1 with ampersand"),
        ("# 2 Markup & HTML", "markup-and-html", "H1 with ampersand"),
        ("# 3 CSS & Styling", "css-and-styling", "H1 with ampersand"),

        # H2 tests with numbers
        ("## 2.1 Accessibility Standards", "accessibility-standards", "H2 with section number"),
        ("## 4.3 Testing and Code Quality", "testing-and-code-quality", "H2 with section number"),
        ("## 10.7 Security Headers", "security-headers", "H2 with two-digit section"),

        # H3 tests with bold
        ("### **3.3.1 Print Styles**", "print-styles", "H3 with bold and number"),
        ("### **4.2.1 WordPress Performance Considerations**", "wordpress-performance-considerations", "H3 bold with long title"),
        ("### **6.3.1 Commit types**", "commit-types", "H3 bold lowercase types"),

        # H4 tests with complex numbering
        ("#### **4.3.4.1 PSR-12 Foundation**", "psr-12-foundation", "H4 with 4-part number"),
        ("#### **4.3.4.2 WordPress-Specific Standards Integration**", "wordpress-specific-standards-integration", "H4 long title"),
        ("#### **4.3.4.3 PSR-4 Autoloading**", "psr-4-autoloading", "H4 with PSR-4"),

        # H5 tests
        ("##### **Laravel Projects**", "laravel-projects", "H5 simple"),
        ("##### **WordPress Projects with PSR4**", "wordpress-projects-with-psr4", "H5 with PSR4"),

        # Special characters
        ("## Content Security Policy (CSP)", "content-security-policy-csp", "Parentheses"),
        ("### **10.7.1 Content Security Policy (CSP)**", "content-security-policy-csp", "Number + parentheses + bold"),
        ("## Frame Protection and Content Type Security", "frame-protection-and-content-type-security", "Long title with 'and'"),

        # Edge cases - multiple spaces
        ("## Test  Multiple  Spaces", "test-multiple-spaces", "Multiple spaces"),
        ("## Test    Feature", "test-feature", "Many spaces"),

        # Edge cases - special characters
        ("## Testing: Advanced", "testing-advanced", "Colon"),
        ("## API/Service", "apiservice", "Slash"),
        ("## Don't Worry", "dont-worry", "Apostrophe"),
        ("## Test's Feature", "tests-feature", "Apostrophe mid-word"),
        ("## \"Quoted\" Text", "quoted-text", "Quotes"),

        # Edge cases - hyphens
        ("## --Test--", "test", "Leading/trailing hyphens"),
        ("## Test---Feature", "test-feature", "Multiple hyphens"),
        ("## -Testing-", "testing", "Wrapped in hyphens"),

        # Edge cases - numbers only
        ("## 123", "", "Numbers only (should be empty after stripping)"),
        ("## 4.3.4", "", "Section number only"),

        # Mixed case preservation before lowercase
        ("## WordPress Development", "wordpress-development", "Mixed case"),
        ("## PSR-12 Standards", "psr-12-standards", "Uppercase acronym"),
        ("## JavaScript API", "javascript-api", "Uppercase words"),

        # Real examples from document
        ("# 4 PHP Development", "php-development", "Real H1"),
        ("## 5.4 WordPress and JavaScript", "wordpress-and-javascript", "Real H2"),
        ("### **5.4.1 When to Use admin-ajax.php**", "when-to-use-admin-ajaxphp", "Real H3 with filename"),
        ("## 7.1 Local Development", "local-development", "Real H2 simple"),
        ("### **7.1.1 WordPress Development Environments**", "wordpress-development-environments", "Real H3 long"),

        # Ampersand variations
        ("## A & B", "a-and-b", "Simple ampersand"),
        ("## A&B", "aandb", "No spaces around ampersand"),
        ("## A & B & C", "a-and-b-and-c", "Multiple ampersands"),

        # Numbers preserved when not at start
        ("## React 18 Features", "react-18-features", "Number mid-title"),
        ("## PHP 8 Support", "php-8-support", "Number mid-title"),
        ("## HTTP/2 Protocol", "http2-protocol", "Number after slash"),

        # Very long titles
        ("## This Is A Very Long Title That Should Still Generate A Proper Slug", "this-is-a-very-long-title-that-should-still-generate-a-proper-slug", "Long title"),

        # Periods and decimals
        ("## 4.2.3 Avoid the NOT in the Query", "avoid-the-not-in-the-query", "Decimal number + capitals"),
        ("## Testing 3.0 vs. 2.0", "testing-30-vs-20", "Decimal versions"),
    ]

    print("="*80)
    print("SLUG GENERATION TEST SUITE")
    print("="*80)
    print()

    for heading, expected, description in test_cases:
        result = SlugGenerator.generate_slug(heading)

        if result == expected:
            tests_passed += 1
            status = "✓ PASS"
        else:
            tests_failed += 1
            status = "✗ FAIL"
            failures.append({
                'description': description,
                'heading': heading,
                'expected': expected,
                'actual': result
            })

        print(f"{status} - {description}")
        print(f"  Input:    '{heading}'")
        print(f"  Expected: '{expected}'")
        print(f"  Actual:   '{result}'")
        print()

    # Print summary
    print("="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total tests: {tests_passed + tests_failed}")
    print(f"Passed: {tests_passed}")
    print(f"Failed: {tests_failed}")
    print()

    if tests_failed > 0:
        print("="*80)
        print("FAILURES")
        print("="*80)
        for failure in failures:
            print(f"\n{failure['description']}:")
            print(f"  Input:    {failure['heading']}")
            print(f"  Expected: {failure['expected']}")
            print(f"  Actual:   {failure['actual']}")

        return 1
    else:
        print("✓ All tests passed!")
        return 0


def test_validation():
    """Test slug validation rules"""
    print("\n" + "="*80)
    print("VALIDATION TESTS")
    print("="*80)
    print()

    def is_valid_slug(slug: str) -> bool:
        """Validate slug meets all requirements"""
        if not slug:
            # Empty is valid (numbers-only headings)
            return True
        if re.search(r'[^a-z0-9-]', slug):
            return False
        if slug.startswith('-') or slug.endswith('-'):
            return False
        if '--' in slug:
            return False
        return True

    test_slugs = [
        ("philosophy-and-approach", True, "Valid slug"),
        ("testing-and-code-quality", True, "Valid slug with hyphens"),
        ("psr-12-foundation", True, "Valid slug with numbers"),
        ("Test-Invalid", False, "Uppercase letters"),
        ("test_invalid", False, "Underscore"),
        ("-test", False, "Leading hyphen"),
        ("test-", False, "Trailing hyphen"),
        ("test--feature", False, "Double hyphen"),
        ("test feature", False, "Space"),
        ("test/feature", False, "Slash"),
        ("", True, "Empty (valid for numbers-only headings)"),
    ]

    validation_passed = 0
    validation_failed = 0

    for slug, should_be_valid, description in test_slugs:
        is_valid = is_valid_slug(slug)

        if is_valid == should_be_valid:
            validation_passed += 1
            status = "✓ PASS"
        else:
            validation_failed += 1
            status = "✗ FAIL"

        print(f"{status} - {description}")
        print(f"  Slug: '{slug}'")
        print(f"  Expected valid: {should_be_valid}, Actual: {is_valid}")
        print()

    print("Validation tests passed:", validation_passed)
    print("Validation tests failed:", validation_failed)
    print()

    return 0 if validation_failed == 0 else 1


if __name__ == '__main__':
    result1 = run_tests()
    result2 = test_validation()

    sys.exit(result1 or result2)
