#!/usr/bin/env python3
"""
Link Updater Script for Crowd Favorite Development Standards

This script updates internal anchor links to page links after content has been
split by split_markdown.py. It handles cross-section references and preserves
external links.

Features:
- Identifies anchor links in format [text](#anchor)
- Builds heading-to-file mapping from split content
- Converts cross-page anchors to page links
- Preserves same-page anchors
- Leaves external links unchanged

Usage:
    python3 update_links.py <content_dir>

Example:
    python3 update_links.py "."
"""

import os
import re
import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class HeadingMapper:
    """Maps heading anchors to file paths"""

    def __init__(self, content_dir: str):
        self.content_dir = Path(content_dir)
        self.heading_map: Dict[str, str] = {}  # anchor -> file path
        self.file_headings: Dict[str, List[str]] = {}  # file path -> list of anchors

    def generate_anchor(self, heading: str) -> str:
        """
        Generate anchor from heading text (same logic as GitHub/Jekyll).
        This matches the anchors that would be in the original document.
        """
        # Remove markdown heading markers
        text = re.sub(r'^#+\s*', '', heading.strip())

        # Remove bold markers
        text = text.replace('**', '')

        # Extract section number if present (e.g., "4.2" from "4.2 Performance...")
        section_match = re.match(r'^(\d+(?:\.\d+)*)\s+(.+)', text)
        if section_match:
            section_num = section_match.group(1)
            title = section_match.group(2)

            # Generate anchor: section-number + slug
            # Example: "4.2 Performance and Database Optimization" -> "4.2-performance-and-database-optimization"
            slug = self.generate_slug(title)
            anchor = f"{section_num}-{slug}"
        else:
            # No section number, just slugify
            anchor = self.generate_slug(text)

        return anchor

    def generate_slug(self, text: str) -> str:
        """Generate URL-safe slug from text"""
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

    def extract_file_path(self, file_path: Path) -> str:
        """
        Convert file path to URL path.
        Example: php-development/performance.md -> /php-development/performance
        """
        rel_path = file_path.relative_to(self.content_dir)

        # Remove .md extension
        path_str = str(rel_path).replace('.md', '')

        # Replace index with just directory
        if path_str.endswith('/index'):
            path_str = path_str.replace('/index', '')

        # Ensure leading slash
        if not path_str.startswith('/'):
            path_str = '/' + path_str

        # Ensure trailing slash for directories (index files)
        if file_path.name == 'index.md' and not path_str.endswith('/'):
            path_str += '/'

        return path_str

    def scan_file(self, file_path: Path):
        """Scan a file and extract all headings"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Skip frontmatter if present
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    content = parts[2]

            url_path = self.extract_file_path(file_path)
            file_anchors = []

            # Find all headings
            for line in content.split('\n'):
                if line.strip().startswith('#'):
                    anchor = self.generate_anchor(line)
                    file_anchors.append(anchor)

                    # Map anchor to file
                    self.heading_map[anchor] = url_path

            self.file_headings[str(file_path)] = file_anchors

        except Exception as e:
            print(f"Warning: Could not scan {file_path}: {e}")

    def build_map(self):
        """Build complete heading-to-file mapping"""
        print("Building heading-to-file mapping...")

        # Find all markdown files
        md_files = list(self.content_dir.rglob('*.md'))

        for md_file in md_files:
            self.scan_file(md_file)

        print(f"  Found {len(self.heading_map)} headings across {len(md_files)} files")

    def get_target_path(self, anchor: str, current_file: Path) -> Optional[str]:
        """
        Get target path for an anchor link.
        Returns None if anchor should stay as-is (same page).
        """
        # Remove leading # if present
        anchor = anchor.lstrip('#')

        # Check if this anchor exists in our map
        if anchor in self.heading_map:
            target_path = self.heading_map[anchor]
            current_path = self.extract_file_path(current_file)

            # If target is in same file, keep as anchor
            if target_path == current_path:
                return None

            # Return page path
            return target_path

        # Unknown anchor - leave as-is
        return None


class LinkUpdater:
    """Updates internal links in markdown files"""

    def __init__(self, content_dir: str):
        self.content_dir = Path(content_dir)
        self.mapper = HeadingMapper(content_dir)

        # Statistics
        self.stats = {
            'files_processed': 0,
            'files_updated': 0,
            'links_updated': 0,
            'anchors_preserved': 0,
            'external_links': 0
        }

    def is_external_link(self, url: str) -> bool:
        """Check if a link is external"""
        return url.startswith('http://') or url.startswith('https://') or url.startswith('//')

    def update_file_links(self, file_path: Path) -> bool:
        """
        Update links in a single file.
        Returns True if file was modified.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            original_content = content
            modifications = []

            # Pattern for markdown links: [text](url)
            # This captures anchor links, page links, and external links
            link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'

            def replace_link(match):
                link_text = match.group(1)
                link_url = match.group(2)

                # Skip external links
                if self.is_external_link(link_url):
                    self.stats['external_links'] += 1
                    return match.group(0)

                # Handle anchor links (#anchor)
                if link_url.startswith('#'):
                    anchor = link_url[1:]  # Remove #

                    # Try to find target path
                    target_path = self.mapper.get_target_path(anchor, file_path)

                    if target_path:
                        # Convert to page link
                        modifications.append({
                            'from': link_url,
                            'to': target_path,
                            'text': link_text
                        })
                        self.stats['links_updated'] += 1
                        return f'[{link_text}]({target_path})'
                    else:
                        # Keep as anchor (same page or unknown)
                        self.stats['anchors_preserved'] += 1
                        return match.group(0)

                # Other links (relative, absolute) - leave as-is
                return match.group(0)

            # Update links
            updated_content = re.sub(link_pattern, replace_link, content)

            # Write if changed
            if updated_content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(updated_content)

                if modifications:
                    print(f"  ✓ Updated {file_path.name}")
                    for mod in modifications:
                        print(f"    - [{mod['text']}]({mod['from']}) → ({mod['to']})")

                return True

            return False

        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return False

    def process(self):
        """Main processing method"""
        print(f"Processing links in: {self.content_dir}")
        print()

        # Build heading map first
        self.mapper.build_map()
        print()

        # Find all markdown files
        md_files = sorted(self.content_dir.rglob('*.md'))

        if not md_files:
            print("No markdown files found!")
            return

        print(f"Updating links in {len(md_files)} files...")
        print()

        # Process each file
        for md_file in md_files:
            self.stats['files_processed'] += 1
            if self.update_file_links(md_file):
                self.stats['files_updated'] += 1

    def print_statistics(self):
        """Print processing statistics"""
        print("\n" + "="*60)
        print("LINK UPDATE STATISTICS")
        print("="*60)
        print(f"Files processed: {self.stats['files_processed']}")
        print(f"Files updated: {self.stats['files_updated']}")
        print(f"Links updated (anchor → page): {self.stats['links_updated']}")
        print(f"Anchors preserved (same page): {self.stats['anchors_preserved']}")
        print(f"External links (unchanged): {self.stats['external_links']}")
        print("="*60)


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python3 update_links.py <content_dir>")
        print()
        print("Example:")
        print('  python3 update_links.py "."')
        print()
        print("Note: Run this after split_markdown.py and generate_frontmatter.py")
        sys.exit(1)

    content_dir = sys.argv[1]

    if not os.path.exists(content_dir):
        print(f"Error: Directory not found: {content_dir}")
        sys.exit(1)

    updater = LinkUpdater(content_dir)
    updater.process()
    updater.print_statistics()

    print("\n✓ Link update complete!")


if __name__ == '__main__':
    main()
