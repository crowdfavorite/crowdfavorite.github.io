#!/usr/bin/env python3
"""
Frontmatter Generator Script for Crowd Favorite Development Standards

This script adds YAML frontmatter to markdown files created by split_markdown.py.
It processes both section index files (index.md) and content pages (H2 pages).

Features:
- Extracts title from first heading
- Extracts description from first paragraph
- Sets parent relationships for Just the Docs hierarchy
- Assigns nav_order based on original document order
- Sets has_children: true for section indexes
- Generates permalinks

Usage:
    python3 generate_frontmatter.py <content_dir>

Example:
    python3 generate_frontmatter.py "."
"""

import os
import re
import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class FrontmatterGenerator:
    """Generates YAML frontmatter for Jekyll pages"""

    def __init__(self, content_dir: str):
        self.content_dir = Path(content_dir)
        self.sections = []  # Track all sections for ordering

        # Statistics
        self.stats = {
            'sections_processed': 0,
            'pages_processed': 0,
            'frontmatter_added': 0,
            'frontmatter_skipped': 0
        }

    def extract_heading(self, content: str) -> Optional[str]:
        """Extract first heading from content"""
        lines = content.split('\n')
        for line in lines:
            if line.strip().startswith('#'):
                # Remove markdown heading markers
                heading = re.sub(r'^#+\s*', '', line.strip())
                # Remove section numbers
                heading = re.sub(r'^\d+(\.\d+)*\s+', '', heading)
                # Remove bold markers
                heading = heading.replace('**', '')
                return heading.strip()
        return None

    def extract_description(self, content: str) -> str:
        """Extract first paragraph after heading for description"""
        lines = content.split('\n')
        in_paragraph = False
        paragraph_lines = []

        # Skip until after first heading
        found_heading = False
        for line in lines:
            if not found_heading:
                if line.strip().startswith('#'):
                    found_heading = True
                continue

            # Skip empty lines
            if not line.strip():
                if in_paragraph:
                    # End of paragraph
                    break
                continue

            # Skip code blocks
            if line.strip().startswith('```'):
                break

            # Skip headings
            if line.strip().startswith('#'):
                if in_paragraph:
                    break
                continue

            # This is paragraph content
            in_paragraph = True
            paragraph_lines.append(line.strip())

            # Stop if we have enough (about 160 chars for SEO)
            if len(' '.join(paragraph_lines)) >= 160:
                break

        description = ' '.join(paragraph_lines)

        # Truncate at sentence boundary if too long
        if len(description) > 160:
            # Try to find last sentence within 160 chars
            sentences = description.split('. ')
            truncated = sentences[0]
            for sentence in sentences[1:]:
                if len(truncated + '. ' + sentence) <= 157:  # 160 - 3 for "..."
                    truncated += '. ' + sentence
                else:
                    break
            description = truncated
            if not description.endswith('.'):
                description += '...'

        return description or "Development standards and best practices"

    def generate_slug(self, heading: str) -> str:
        """Generate slug from heading (same logic as split_markdown.py)"""
        text = heading

        # Remove bold markers
        text = text.replace('**', '')

        # Strip section numbers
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

    def has_frontmatter(self, content: str) -> bool:
        """Check if content already has frontmatter"""
        return content.strip().startswith('---')

    def generate_section_frontmatter(
        self,
        title: str,
        description: str,
        slug: str,
        nav_order: int,
        has_children: bool
    ) -> str:
        """Generate frontmatter for section index page (H1)"""
        return f"""---
layout: default
title: {title}
description: {description}
section: {slug}
has_children: {str(has_children).lower()}
nav_order: {nav_order}
permalink: /{slug}/
---

"""

    def generate_page_frontmatter(
        self,
        title: str,
        description: str,
        section_title: str,
        section_slug: str,
        page_slug: str,
        nav_order: int
    ) -> str:
        """Generate frontmatter for content page (H2)"""
        return f"""---
layout: default
title: {title}
description: {description}
section: {section_title}
section_slug: {section_slug}
parent: {section_slug}
nav_order: {nav_order}
permalink: /{section_slug}/{page_slug}/
---

"""

    def process_section_index(
        self,
        index_path: Path,
        section_slug: str,
        nav_order: int
    ) -> Tuple[str, bool]:
        """
        Process a section index.md file
        Returns: (section_title, has_children)
        """
        # Read current content
        with open(index_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Skip if already has frontmatter
        if self.has_frontmatter(content):
            self.stats['frontmatter_skipped'] += 1
            # Still extract title for parent pages
            title = self.extract_heading(content)
            return title, True

        # Extract metadata
        title = self.extract_heading(content)
        if not title:
            title = section_slug.replace('-', ' ').title()

        description = self.extract_description(content)

        # Check if this section has child pages
        section_dir = index_path.parent
        child_pages = list(section_dir.glob('*.md'))
        # Exclude index.md itself
        child_pages = [p for p in child_pages if p.name != 'index.md']
        has_children = len(child_pages) > 0

        # Generate frontmatter
        frontmatter = self.generate_section_frontmatter(
            title, description, section_slug, nav_order, has_children
        )

        # Write updated content
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter)
            f.write(content)

        self.stats['frontmatter_added'] += 1
        self.stats['sections_processed'] += 1

        print(f"✓ Added frontmatter to {section_slug}/index.md")

        return title, has_children

    def process_content_page(
        self,
        page_path: Path,
        section_title: str,
        section_slug: str,
        page_nav_order: int
    ):
        """Process a content page (H2 page)"""
        # Read current content
        with open(page_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Skip if already has frontmatter
        if self.has_frontmatter(content):
            self.stats['frontmatter_skipped'] += 1
            return

        # Extract metadata
        title = self.extract_heading(content)
        page_slug = page_path.stem  # filename without .md

        if not title:
            title = page_slug.replace('-', ' ').title()

        description = self.extract_description(content)

        # Generate frontmatter
        frontmatter = self.generate_page_frontmatter(
            title, description, section_title, section_slug,
            page_slug, page_nav_order
        )

        # Write updated content
        with open(page_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter)
            f.write(content)

        self.stats['frontmatter_added'] += 1
        self.stats['pages_processed'] += 1

        print(f"  ✓ Added frontmatter to {section_slug}/{page_path.name}")

    def discover_sections(self) -> List[Path]:
        """Discover all section directories (those with index.md)"""
        sections = []

        # Find all directories with index.md
        for item in self.content_dir.iterdir():
            if item.is_dir():
                index_path = item / 'index.md'
                if index_path.exists():
                    sections.append(item)

        # Sort alphabetically (assumes split_markdown created them in order)
        # Or we could use numeric prefix if available
        sections.sort()

        return sections

    def process(self):
        """Main processing method"""
        print(f"Processing content in: {self.content_dir}")
        print()

        # Discover all sections
        sections = self.discover_sections()

        if not sections:
            print("No sections found! Make sure you've run split_markdown.py first.")
            return

        # Process each section
        for section_nav_order, section_dir in enumerate(sections, start=1):
            section_slug = section_dir.name
            index_path = section_dir / 'index.md'

            # Process section index
            section_title, has_children = self.process_section_index(
                index_path, section_slug, section_nav_order
            )

            # Process child pages if any
            if has_children:
                child_pages = sorted([
                    p for p in section_dir.glob('*.md')
                    if p.name != 'index.md'
                ])

                for page_nav_order, page_path in enumerate(child_pages, start=1):
                    self.process_content_page(
                        page_path, section_title, section_slug, page_nav_order
                    )

    def print_statistics(self):
        """Print processing statistics"""
        print("\n" + "="*60)
        print("FRONTMATTER GENERATION STATISTICS")
        print("="*60)
        print(f"Sections processed: {self.stats['sections_processed']}")
        print(f"Pages processed: {self.stats['pages_processed']}")
        print(f"Frontmatter added: {self.stats['frontmatter_added']}")
        print(f"Frontmatter skipped (already exists): {self.stats['frontmatter_skipped']}")
        print("="*60)


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python3 generate_frontmatter.py <content_dir>")
        print()
        print("Example:")
        print('  python3 generate_frontmatter.py "."')
        print()
        print("Note: Run this after split_markdown.py has created the content structure")
        sys.exit(1)

    content_dir = sys.argv[1]

    if not os.path.exists(content_dir):
        print(f"Error: Directory not found: {content_dir}")
        sys.exit(1)

    generator = FrontmatterGenerator(content_dir)
    generator.process()
    generator.print_statistics()

    print("\n✓ Frontmatter generation complete!")


if __name__ == '__main__':
    main()
