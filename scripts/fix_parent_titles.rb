#!/usr/bin/env ruby
# Fix Parent Titles Script
#
# Updates content page frontmatter to use section titles instead of slugs
# for the parent field (required by Just the Docs)

require 'yaml'
require 'pathname'

class ParentTitleFixer
  # Mapping of section slugs to titles
  SECTION_TITLES = {
    'css-and-styling' => 'CSS & Styling',
    'javascript' => 'JavaScript',
    'markup-and-html' => 'Markup & HTML',
    'performance' => 'Performance',
    'philosophy-and-approach' => 'Philosophy & Approach',
    'php-development' => 'PHP Development',
    'project-structure' => 'Project Structure',
    'security' => 'Security',
    'tools-and-environment' => 'Tools & Environment',
    'version-control' => 'Version Control'
  }

  def initialize(content_dir)
    @content_dir = Pathname.new(content_dir)
    @stats = {
      files_checked: 0,
      files_updated: 0,
      errors: 0
    }
  end

  def fix_file(file_path)
    @stats[:files_checked] += 1

    content = File.read(file_path)

    # Skip if no frontmatter
    return unless content.start_with?('---')

    parts = content.split('---', 3)
    return unless parts.length == 3

    frontmatter_text = parts[1]
    body = parts[2]

    begin
      frontmatter = YAML.safe_load(frontmatter_text)
    rescue => e
      puts "  ✗ Error parsing YAML in #{file_path}: #{e.message}"
      @stats[:errors] += 1
      return
    end

    # Skip if no parent field (like index.md files)
    return unless frontmatter['parent']

    # Get the current parent value (should be a slug)
    current_parent = frontmatter['parent']

    # If parent is already a title (has spaces or &), skip
    return if current_parent.include?(' ') || current_parent.include?('&')

    # Look up the correct title
    correct_title = SECTION_TITLES[current_parent]

    unless correct_title
      puts "  ⚠ Unknown section slug: #{current_parent} in #{file_path}"
      return
    end

    # Update the parent field
    frontmatter['parent'] = correct_title

    # Rebuild the file
    new_frontmatter = YAML.dump(frontmatter).sub(/^---\n/, '')
    new_content = "---\n#{new_frontmatter}---#{body}"

    # Write back to file
    File.write(file_path, new_content)

    @stats[:files_updated] += 1
    puts "  ✓ Updated #{file_path.relative_path_from(@content_dir)}: parent: #{correct_title}"
  rescue => e
    puts "  ✗ Error processing #{file_path}: #{e.message}"
    @stats[:errors] += 1
  end

  def process
    puts "Fixing parent titles in: #{@content_dir}"
    puts

    SECTION_TITLES.each_key do |section_slug|
      section_dir = @content_dir + section_slug
      next unless section_dir.directory?

      # Process all content pages (not index.md)
      section_dir.glob('*.md').each do |file_path|
        next if file_path.basename.to_s == 'index.md'
        fix_file(file_path)
      end
    end
  end

  def print_summary
    puts
    puts "=" * 60
    puts "PARENT TITLE FIX SUMMARY"
    puts "=" * 60
    puts "Files checked: #{@stats[:files_checked]}"
    puts "Files updated: #{@stats[:files_updated]}"
    puts "Errors: #{@stats[:errors]}"
    puts "=" * 60

    if @stats[:errors].zero?
      puts "✓ All parent titles fixed successfully!"
    else
      puts "⚠ Completed with #{@stats[:errors]} errors"
    end
  end
end

# Main execution
if ARGV.length != 1
  puts "Usage: ruby fix_parent_titles.rb <content_dir>"
  puts
  puts "Example:"
  puts '  ruby fix_parent_titles.rb "."'
  exit 1
end

content_dir = ARGV[0]

unless Dir.exist?(content_dir)
  puts "Error: Directory not found: #{content_dir}"
  exit 1
end

fixer = ParentTitleFixer.new(content_dir)
fixer.process
fixer.print_summary
