#!/usr/bin/env python3
"""
YAML Frontmatter Validation Script

Validates YAML syntax and structure in all markdown files with frontmatter.
Checks for:
- Valid YAML syntax
- Required fields present
- Correct data types
- Logical consistency (parent relationships, nav_order)

Usage:
    python3 validate_frontmatter.py <content_dir>

Example:
    python3 validate_frontmatter.py "."
"""

import os
import sys
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class FrontmatterValidator:
    """Validates YAML frontmatter in Jekyll markdown files"""

    def __init__(self, content_dir: str):
        self.content_dir = Path(content_dir)
        self.errors = []
        self.warnings = []
        self.stats = {
            'files_checked': 0,
            'valid_files': 0,
            'invalid_files': 0,
            'warnings_found': 0
        }

    def extract_frontmatter(self, file_path: Path) -> Optional[Dict]:
        """Extract and parse YAML frontmatter from markdown file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check if file has frontmatter
            if not content.strip().startswith('---'):
                return None

            # Extract frontmatter between --- delimiters
            parts = content.split('---', 2)
            if len(parts) < 3:
                self.errors.append(f"{file_path}: Invalid frontmatter format (missing closing ---)")
                return None

            frontmatter_text = parts[1]

            # Parse YAML
            try:
                frontmatter = yaml.safe_load(frontmatter_text)
                return frontmatter
            except yaml.YAMLError as e:
                self.errors.append(f"{file_path}: YAML syntax error - {str(e)}")
                return None

        except Exception as e:
            self.errors.append(f"{file_path}: Error reading file - {str(e)}")
            return None

    def validate_section_index(self, file_path: Path, frontmatter: Dict) -> bool:
        """Validate section index frontmatter"""
        required_fields = ['layout', 'title', 'section', 'has_children', 'nav_order', 'permalink']
        is_valid = True

        # Check required fields
        for field in required_fields:
            if field not in frontmatter:
                self.errors.append(f"{file_path}: Missing required field '{field}'")
                is_valid = False

        if not is_valid:
            return False

        # Validate field types and values
        if frontmatter.get('layout') != 'default':
            self.warnings.append(f"{file_path}: Layout should be 'default', got '{frontmatter.get('layout')}'")

        if not isinstance(frontmatter.get('has_children'), bool):
            self.errors.append(f"{file_path}: has_children must be boolean, got {type(frontmatter.get('has_children'))}")
            is_valid = False

        if frontmatter.get('has_children') is not True:
            self.warnings.append(f"{file_path}: Section index should have has_children: true")

        if not isinstance(frontmatter.get('nav_order'), int):
            self.errors.append(f"{file_path}: nav_order must be integer, got {type(frontmatter.get('nav_order'))}")
            is_valid = False

        # Validate permalink format
        permalink = frontmatter.get('permalink', '')
        if not permalink.startswith('/') or not permalink.endswith('/'):
            self.errors.append(f"{file_path}: permalink should start and end with '/', got '{permalink}'")
            is_valid = False

        return is_valid

    def validate_content_page(self, file_path: Path, frontmatter: Dict) -> bool:
        """Validate content page frontmatter"""
        required_fields = ['layout', 'title', 'section', 'section_slug', 'parent', 'nav_order', 'permalink']
        is_valid = True

        # Check required fields
        for field in required_fields:
            if field not in frontmatter:
                self.errors.append(f"{file_path}: Missing required field '{field}'")
                is_valid = False

        if not is_valid:
            return False

        # Validate field types and values
        if frontmatter.get('layout') != 'default':
            self.warnings.append(f"{file_path}: Layout should be 'default', got '{frontmatter.get('layout')}'")

        if not isinstance(frontmatter.get('nav_order'), int):
            self.errors.append(f"{file_path}: nav_order must be integer, got {type(frontmatter.get('nav_order'))}")
            is_valid = False

        # Validate parent matches section_slug
        if frontmatter.get('parent') != frontmatter.get('section_slug'):
            self.errors.append(f"{file_path}: parent should match section_slug")
            is_valid = False

        # Validate permalink format
        permalink = frontmatter.get('permalink', '')
        section_slug = frontmatter.get('section_slug', '')
        if not permalink.startswith(f'/{section_slug}/') or not permalink.endswith('/'):
            self.errors.append(f"{file_path}: permalink format incorrect, expected '/{section_slug}/page-slug/', got '{permalink}'")
            is_valid = False

        return is_valid

    def validate_file(self, file_path: Path) -> bool:
        """Validate a single markdown file"""
        self.stats['files_checked'] += 1

        # Extract frontmatter
        frontmatter = self.extract_frontmatter(file_path)

        if frontmatter is None:
            self.stats['invalid_files'] += 1
            return False

        # Determine file type and validate accordingly
        if file_path.name == 'index.md':
            is_valid = self.validate_section_index(file_path, frontmatter)
        else:
            is_valid = self.validate_content_page(file_path, frontmatter)

        if is_valid:
            self.stats['valid_files'] += 1
        else:
            self.stats['invalid_files'] += 1

        return is_valid

    def discover_markdown_files(self) -> List[Path]:
        """Discover all markdown files in content directories"""
        files = []

        # Find all directories with index.md (sections)
        for item in self.content_dir.iterdir():
            if item.is_dir() and not item.name.startswith('.') and not item.name.startswith('_'):
                # Check if this is a section directory
                index_path = item / 'index.md'
                if index_path.exists():
                    files.append(index_path)
                    # Add all other .md files in the section
                    for md_file in item.glob('*.md'):
                        if md_file.name != 'index.md':
                            files.append(md_file)

        return sorted(files)

    def validate(self):
        """Main validation method"""
        print(f"Validating frontmatter in: {self.content_dir}")
        print()

        # Discover all markdown files
        markdown_files = self.discover_markdown_files()

        if not markdown_files:
            print("No markdown files found!")
            return

        print(f"Found {len(markdown_files)} markdown files to validate")
        print()

        # Validate each file
        for file_path in markdown_files:
            relative_path = file_path.relative_to(self.content_dir)
            is_valid = self.validate_file(file_path)

            if is_valid:
                print(f"✓ {relative_path}")
            else:
                print(f"✗ {relative_path}")

        # Count warnings
        self.stats['warnings_found'] = len(self.warnings)

    def print_report(self):
        """Print validation report"""
        print("\n" + "="*60)
        print("FRONTMATTER VALIDATION REPORT")
        print("="*60)
        print(f"Files checked: {self.stats['files_checked']}")
        print(f"Valid files: {self.stats['valid_files']}")
        print(f"Invalid files: {self.stats['invalid_files']}")
        print(f"Warnings: {self.stats['warnings_found']}")
        print("="*60)

        # Print errors
        if self.errors:
            print("\nERRORS:")
            print("-" * 60)
            for error in self.errors:
                print(f"  ✗ {error}")

        # Print warnings
        if self.warnings:
            print("\nWARNINGS:")
            print("-" * 60)
            for warning in self.warnings:
                print(f"  ⚠ {warning}")

        # Final status
        print("\n" + "="*60)
        if self.stats['invalid_files'] == 0 and not self.errors:
            print("✓ ALL FRONTMATTER VALID!")
        else:
            print(f"✗ VALIDATION FAILED: {self.stats['invalid_files']} invalid files")
        print("="*60)


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python3 validate_frontmatter.py <content_dir>")
        print()
        print("Example:")
        print('  python3 validate_frontmatter.py "."')
        sys.exit(1)

    content_dir = sys.argv[1]

    if not os.path.exists(content_dir):
        print(f"Error: Directory not found: {content_dir}")
        sys.exit(1)

    validator = FrontmatterValidator(content_dir)
    validator.validate()
    validator.print_report()

    # Exit with error code if validation failed
    if validator.stats['invalid_files'] > 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
