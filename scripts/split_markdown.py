#!/usr/bin/env python3
"""
Markdown Splitter Script for Crowd Favorite Development Standards

This script splits a large markdown document into multiple files organized by:
- H1 headings → directories with index.md
- H2 headings → individual pages within directories
- H3/H4/H5 headings → remain within their H2 parent pages

Features:
- Tracks code block state to avoid splitting inside code blocks
- Auto-detects and adds language specifiers to code blocks without them
- Removes code fences from prose text blocks
- Generates slug-based filenames and directory names
- Preserves document structure and formatting

Usage:
    python3 split_markdown.py <input_file> <output_dir>

Example:
    python3 split_markdown.py "../Crowd Favorite Development Standards-July2025.md" "."
"""

import os
import re
import sys
from pathlib import Path
from typing import List, Tuple, Optional, Dict


class LanguageDetector:
    """Detects programming language from code block content"""

    @staticmethod
    def detect_language(content: str, context_lines: List[str], section: str) -> Tuple[Optional[str], str, str]:
        """
        Detect language using priority rules.

        Returns:
            (language, confidence, reason)
            language can be None if block should have fence removed (prose)
        """
        # Join content for analysis
        content_str = '\n'.join(content) if isinstance(content, list) else content
        context = ' '.join(context_lines).lower()

        # Rule 1: Strong language markers (highest priority)
        if '<?php' in content_str or '<?=' in content_str:
            return 'php', 'high', 'has <?php tag'

        if 'namespace ' in content_str and not '<' in content_str:
            return 'php', 'high', 'has namespace declaration'

        if content_str.strip().startswith('<?xml'):
            return 'xml', 'high', 'starts with <?xml'

        if content_str.strip().startswith('#!'):
            return 'bash', 'high', 'has shebang'

        # Rule 2: Mixed content (host language priority)
        has_php = ('<?php' in content_str or '<?=' in content_str or
                   ('$' in content_str and '->' in content_str))
        has_html = any(tag in content_str for tag in ['<div', '<html', '<head', '<body', '<header', '<nav', '<main'])

        if has_php and has_html:
            return 'php', 'high', 'mixed PHP+HTML (PHP is host)'

        if has_php:
            return 'php', 'high', 'has PHP syntax'

        # Rule 3: Language-specific patterns
        js_patterns = ['const ', 'let ', 'var ', 'function(', '=>', 'console.log', '.then(', 'async ', 'await ']
        if any(pattern in content_str for pattern in js_patterns):
            return 'javascript', 'high', 'has modern JS syntax'

        # CSS patterns
        if re.search(r'\.[a-z-]+\s*\{[^}]*:[^}]*;', content_str, re.DOTALL):
            return 'css', 'high', 'has CSS selector patterns'

        # HTML patterns (only if no PHP detected)
        if has_html:
            return 'html', 'high', 'has HTML tags'

        # JSON patterns
        if content_str.strip().startswith('{') and '"' in content_str and ':' in content_str:
            # Check if it looks like JSON
            if content_str.count('"') >= 4:
                return 'json', 'medium', 'looks like JSON object'

        # YAML patterns
        if re.search(r'^[a-z_-]+:\s*$', content_str, re.MULTILINE) and '<' not in content_str:
            return 'yaml', 'medium', 'has YAML key: value patterns'

        # Rule 4: Single-line PHP parameters
        if "'=>" in content_str and '//' in content_str and len(content_str.splitlines()) <= 3:
            return 'php', 'medium', 'single-line PHP array parameter'

        # Rule 5: Directory/file structures
        if '├──' in content_str or '└──' in content_str or '│' in content_str:
            return 'text', 'medium', 'file tree structure'

        # Bash/Shell commands
        bash_cmds = ['npm ', 'git ', 'composer ', 'echo ', 'cd ', 'mkdir ', 'rm ', 'cp ', 'mv ']
        if any(cmd in content_str for cmd in bash_cmds):
            return 'bash', 'medium', 'has shell commands'

        # Rule 6: Prose detection (remove code fence)
        if LanguageDetector.is_prose(content_str):
            return None, 'high', 'prose text (remove fence)'

        # Rule 7: Section context (lowest priority)
        section_lower = section.lower()
        if 'php' in section_lower:
            return 'php', 'low', 'section context: PHP'
        elif 'javascript' in section_lower:
            return 'javascript', 'low', 'section context: JavaScript'
        elif 'css' in section_lower or 'styling' in section_lower:
            return 'css', 'low', 'section context: CSS'
        elif 'bash' in section_lower or 'shell' in section_lower:
            return 'bash', 'low', 'section context: Bash'

        # Check one more time for prose before defaulting to text
        # If it's mostly plain text without code indicators, it might be prose
        if len(content_str) > 50 and not any(indicator in content_str for indicator in ['<?', '{', '=>', 'function', '()', '</', '$']):
            # Likely prose or documentation
            return None, 'medium', 'likely prose (no code indicators)'

        # Unknown - default to text
        return 'text', 'unknown', 'cannot determine language'

    @staticmethod
    def is_prose(content: str) -> bool:
        """Detect if content is prose text rather than code"""
        lines = content.strip().split('\n')

        # Empty content
        if not content.strip():
            return True

        # Check if it starts with markdown heading
        if lines[0].startswith('#'):
            return True

        # Check for multiple sentences (prose characteristic)
        sentence_count = content.count('. ')
        if sentence_count >= 2 and len(content) > 100:
            # Check it doesn't have code markers
            code_markers = ['<', '{', '(', '=>', '$', 'function', 'const ', 'let ']
            if not any(marker in content for marker in code_markers):
                return True

        # Long paragraphs without code structure
        if len(content) > 200 and '\n\n' in content:
            # Check if it's paragraph text
            if not any(marker in content for marker in ['```', '<', '{', 'function', '=>']):
                return True

        return False


class SlugGenerator:
    """Generates URL-safe slugs from heading text"""

    @staticmethod
    def generate_slug(heading: str) -> str:
        """
        Generate slug from heading text.

        Rules:
        1. Strip section numbers (e.g., "4.3.4.1", "10.7.2")
        2. Remove bold markers (**)
        3. Convert to lowercase
        4. Replace spaces with hyphens
        5. Remove special characters (except hyphens)
        6. Handle ampersands (& → and)
        7. Remove leading/trailing hyphens
        8. Collapse multiple hyphens to single hyphen

        Examples:
            "# 1 Philosophy & Approach" → "philosophy-and-approach"
            "## 4.3 Testing and Code Quality" → "testing-and-code-quality"
            "### **4.3.4.1 PSR-12 Foundation**" → "psr-12-foundation"
        """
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

    @staticmethod
    def extract_title(heading: str) -> str:
        """Extract clean title from heading (remove numbers, keep formatting)"""
        # Remove markdown heading markers
        text = re.sub(r'^#+\s*', '', heading)

        # Remove bold markers
        text = text.replace('**', '')

        # Strip section numbers
        text = re.sub(r'^\d+(\.\d+)*\s+', '', text)

        return text.strip()


class MarkdownSplitter:
    """Main class for splitting markdown document"""

    def __init__(self, input_file: str, output_dir: str):
        self.input_file = input_file
        self.output_dir = output_dir
        self.current_h1 = None
        self.current_h2 = None
        self.current_section = None
        self.sections = []

        # Statistics
        self.stats = {
            'h1_count': 0,
            'h2_count': 0,
            'h3_count': 0,
            'h4_count': 0,
            'h5_count': 0,
            'code_blocks_processed': 0,
            'languages_added': 0,
            'fences_removed': 0
        }

    def read_file(self) -> List[str]:
        """Read input file and return lines"""
        with open(self.input_file, 'r', encoding='utf-8') as f:
            return f.readlines()

    def process_document(self):
        """Main processing method"""
        lines = self.read_file()

        in_code_block = False
        code_block_content = []
        code_block_start = 0
        context_lines = []

        buffer = []  # Current content buffer

        for line_num, line in enumerate(lines, 1):
            # Track context (last 3 non-empty lines)
            if line.strip() and not in_code_block:
                context_lines.append(line.strip())
                if len(context_lines) > 3:
                    context_lines.pop(0)

            # Handle code blocks
            if line.strip() == '```' or line.strip().startswith('```'):
                if not in_code_block:
                    # Starting code block
                    in_code_block = True
                    code_block_start = line_num
                    code_block_content = []

                    # Check if language is already specified
                    if len(line.strip()) > 3:
                        # Has language, keep as-is
                        buffer.append(line)
                    else:
                        # No language, will detect later
                        code_block_content.append(('start', line_num, line))
                else:
                    # Ending code block
                    in_code_block = False

                    if code_block_content and code_block_content[0][0] == 'start':
                        # This block needs language detection
                        self.stats['code_blocks_processed'] += 1

                        # Extract content (skip start marker)
                        content = [item[2].rstrip() for item in code_block_content[1:]]

                        # Detect language
                        section_name = self.current_section or ''
                        lang, conf, reason = LanguageDetector.detect_language(
                            content, context_lines, section_name
                        )

                        if lang is None:
                            # Remove code fence (prose text)
                            self.stats['fences_removed'] += 1
                            # Add content without fences
                            for item in code_block_content[1:]:
                                buffer.append(item[2])
                        else:
                            # Add fence with language
                            self.stats['languages_added'] += 1
                            buffer.append(f'```{lang}\n')
                            for item in code_block_content[1:]:
                                buffer.append(item[2])
                            buffer.append(line)

                        code_block_content = []
                    else:
                        # Had language already, just append
                        buffer.append(line)

                continue

            if in_code_block:
                code_block_content.append(('content', line_num, line))
                continue

            # Process headings (not in code block)
            if line.startswith('# ') and not line.startswith('## '):
                # H1 - new section
                self.save_current_h2(buffer)
                buffer = []

                self.current_h1 = {
                    'heading': line.strip(),
                    'slug': SlugGenerator.generate_slug(line),
                    'title': SlugGenerator.extract_title(line),
                    'content': [line],
                    'h2_pages': []
                }
                self.sections.append(self.current_h1)
                self.current_section = line.strip()
                self.current_h2 = None
                self.stats['h1_count'] += 1

            elif line.startswith('## ') and not line.startswith('### '):
                # H2 - new page
                self.save_current_h2(buffer)
                buffer = [line]

                self.current_h2 = {
                    'heading': line.strip(),
                    'slug': SlugGenerator.generate_slug(line),
                    'title': SlugGenerator.extract_title(line),
                    'content': []
                }

                if self.current_h1:
                    self.current_h1['h2_pages'].append(self.current_h2)

                self.stats['h2_count'] += 1

            elif line.startswith('### ') and not line.startswith('#### '):
                # H3 - stays in current H2 page
                buffer.append(line)
                self.stats['h3_count'] += 1

            elif line.startswith('#### ') and not line.startswith('##### '):
                # H4 - stays in current H2 page
                buffer.append(line)
                self.stats['h4_count'] += 1

            elif line.startswith('##### ') and not line.startswith('###### '):
                # H5 - stays in current H2 page
                buffer.append(line)
                self.stats['h5_count'] += 1

            else:
                # Regular content
                buffer.append(line)

        # Save final H2
        self.save_current_h2(buffer)

    def save_current_h2(self, buffer: List[str]):
        """Save current H2 content"""
        if self.current_h2 and buffer:
            self.current_h2['content'] = buffer
        elif self.current_h1 and buffer:
            # Content before first H2 goes into H1 section
            self.current_h1['content'].extend(buffer)

    def write_files(self):
        """Write split files to output directory"""
        output_path = Path(self.output_dir)

        for section in self.sections:
            # Create directory for H1 section
            section_dir = output_path / section['slug']
            section_dir.mkdir(parents=True, exist_ok=True)

            # Write section index.md
            index_path = section_dir / 'index.md'
            with open(index_path, 'w', encoding='utf-8') as f:
                f.writelines(section['content'])

            print(f"✓ Created {section_dir / 'index.md'}")

            # Write H2 pages
            for h2_page in section['h2_pages']:
                page_path = section_dir / f"{h2_page['slug']}.md"
                with open(page_path, 'w', encoding='utf-8') as f:
                    f.writelines(h2_page['content'])

                print(f"  ✓ Created {page_path.name}")

    def print_statistics(self):
        """Print processing statistics"""
        print("\n" + "="*60)
        print("PROCESSING STATISTICS")
        print("="*60)
        print(f"H1 sections: {self.stats['h1_count']}")
        print(f"H2 pages: {self.stats['h2_count']}")
        print(f"H3 subsections: {self.stats['h3_count']}")
        print(f"H4 subsections: {self.stats['h4_count']}")
        print(f"H5 subsections: {self.stats['h5_count']}")
        print(f"\nCode blocks processed: {self.stats['code_blocks_processed']}")
        print(f"Languages added: {self.stats['languages_added']}")
        print(f"Fences removed (prose): {self.stats['fences_removed']}")
        print("="*60)

    def split(self):
        """Main entry point"""
        print(f"Reading: {self.input_file}")
        print(f"Output directory: {self.output_dir}")
        print()

        self.process_document()
        self.write_files()
        self.print_statistics()


def main():
    """Main entry point"""
    if len(sys.argv) != 3:
        print("Usage: python3 split_markdown.py <input_file> <output_dir>")
        print()
        print("Example:")
        print('  python3 split_markdown.py "../Crowd Favorite Development Standards-July2025.md" "."')
        sys.exit(1)

    input_file = sys.argv[1]
    output_dir = sys.argv[2]

    if not os.path.exists(input_file):
        print(f"Error: Input file not found: {input_file}")
        sys.exit(1)

    splitter = MarkdownSplitter(input_file, output_dir)
    splitter.split()

    print("\n✓ Splitting complete!")


if __name__ == '__main__':
    main()
