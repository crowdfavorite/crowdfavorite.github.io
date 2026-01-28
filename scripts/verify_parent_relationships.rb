#!/usr/bin/env ruby
# Parent Relationship Verification Script
#
# Verifies that all parent relationships are correctly configured
# for Just the Docs navigation hierarchy.

require 'yaml'
require 'pathname'

class ParentRelationshipVerifier
  attr_reader :stats

  def initialize(content_dir)
    @content_dir = Pathname.new(content_dir)
    @sections = {}  # section_slug => section data
    @pages = []     # all content pages
    @errors = []
    @warnings = []
    @stats = {
      sections_found: 0,
      pages_found: 0,
      valid_relationships: 0,
      invalid_relationships: 0,
      orphaned_pages: 0
    }
  end

  def extract_frontmatter(file_path)
    content = File.read(file_path)
    return nil unless content.strip.start_with?('---')

    parts = content.split('---', 3)
    return nil if parts.length < 3

    YAML.safe_load(parts[1])
  rescue => e
    @errors << "#{file_path}: Error reading frontmatter - #{e.message}"
    nil
  end

  def discover_sections
    @content_dir.children.each do |item|
      next unless item.directory?
      next if item.basename.to_s.start_with?('.', '_')

      index_path = item + 'index.md'
      next unless index_path.exist?

      frontmatter = extract_frontmatter(index_path)
      next if frontmatter.nil?

      section_slug = frontmatter['section'] || item.basename.to_s

      @sections[section_slug] = {
        directory: item.basename.to_s,
        index_path: index_path,
        title: frontmatter['title'],
        nav_order: frontmatter['nav_order'],
        has_children: frontmatter['has_children'],
        children: []
      }

      @stats[:sections_found] += 1
    end
  end

  def discover_pages
    @sections.each_key do |section_slug|
      section_dir = @content_dir + @sections[section_slug][:directory]

      section_dir.glob('*.md').each do |md_file|
        next if md_file.basename.to_s == 'index.md'

        frontmatter = extract_frontmatter(md_file)
        next if frontmatter.nil?

        page_data = {
          file_path: md_file,
          relative_path: md_file.relative_path_from(@content_dir),
          title: frontmatter['title'],
          parent: frontmatter['parent'],
          section_slug: frontmatter['section_slug'],
          nav_order: frontmatter['nav_order'],
          permalink: frontmatter['permalink']
        }

        @pages << page_data
        @stats[:pages_found] += 1
      end
    end
  end

  def verify_parent_relationships
    @pages.each do |page|
      # Check 1: Page has a parent field
      unless page[:parent]
        @errors << "#{page[:relative_path]}: Missing parent field"
        @stats[:invalid_relationships] += 1
        next
      end

      # Check 2: Parent matches section_slug
      if page[:parent] != page[:section_slug]
        @errors << "#{page[:relative_path]}: parent (#{page[:parent]}) doesn't match section_slug (#{page[:section_slug]})"
        @stats[:invalid_relationships] += 1
        next
      end

      # Check 3: Parent section exists
      unless @sections.key?(page[:parent])
        @errors << "#{page[:relative_path]}: parent '#{page[:parent]}' doesn't exist as a section"
        @stats[:orphaned_pages] += 1
        @stats[:invalid_relationships] += 1
        next
      end

      # Check 4: Add page to section's children
      @sections[page[:parent]][:children] << page
      @stats[:valid_relationships] += 1
    end
  end

  def verify_section_has_children
    @sections.each do |slug, data|
      expected_has_children = !data[:children].empty?
      actual_has_children = data[:has_children]

      if expected_has_children && !actual_has_children
        @warnings << "#{data[:directory]}/index.md: has_children should be true (has #{data[:children].length} child pages)"
      elsif !expected_has_children && actual_has_children
        @warnings << "#{data[:directory]}/index.md: has_children is true but no child pages found"
      end
    end
  end

  def verify
    puts "Verifying parent relationships in: #{@content_dir}"
    puts

    # Step 1: Discover all sections
    puts "Step 1: Discovering sections..."
    discover_sections
    puts "  Found #{@stats[:sections_found]} sections"

    # Step 2: Discover all pages
    puts "Step 2: Discovering content pages..."
    discover_pages
    puts "  Found #{@stats[:pages_found]} content pages"
    puts

    # Step 3: Verify parent relationships
    puts "Step 3: Verifying parent relationships..."
    verify_parent_relationships
    puts

    # Step 4: Verify has_children flags
    puts "Step 4: Verifying has_children flags..."
    verify_section_has_children
    puts

    # Count warnings
    @stats[:warnings_found] = @warnings.length
  end

  def print_hierarchy
    puts "\n" + "="*60
    puts "NAVIGATION HIERARCHY"
    puts "="*60

    sorted_sections = @sections.sort_by { |_, data| data[:nav_order] || 999 }

    sorted_sections.each do |slug, data|
      puts "\n#{data[:nav_order]}. #{data[:title]} (#{slug})"
      puts "   #{data[:index_path].relative_path_from(@content_dir)}"

      if data[:children].empty?
        puts "   (no children)"
      else
        sorted_children = data[:children].sort_by { |child| child[:nav_order] || 999 }
        sorted_children.each do |child|
          puts "   #{data[:nav_order]}.#{child[:nav_order]} #{child[:title]}"
          puts "      #{child[:relative_path]}"
        end
      end
    end
  end

  def print_report
    puts "\n" + "="*60
    puts "PARENT RELATIONSHIP VERIFICATION REPORT"
    puts "="*60
    puts "Sections found: #{@stats[:sections_found]}"
    puts "Pages found: #{@stats[:pages_found]}"
    puts "Valid relationships: #{@stats[:valid_relationships]}"
    puts "Invalid relationships: #{@stats[:invalid_relationships]}"
    puts "Orphaned pages: #{@stats[:orphaned_pages]}"
    puts "Warnings: #{@stats[:warnings_found]}"
    puts "="*60

    # Print errors
    unless @errors.empty?
      puts "\nERRORS:"
      puts "-" * 60
      @errors.each do |error|
        puts "  ✗ #{error}"
      end
    end

    # Print warnings
    unless @warnings.empty?
      puts "\nWARNINGS:"
      puts "-" * 60
      @warnings.each do |warning|
        puts "  ⚠ #{warning}"
      end
    end

    # Print hierarchy
    print_hierarchy

    # Final status
    puts "\n" + "="*60
    if @stats[:invalid_relationships].zero? && @errors.empty?
      puts "✓ ALL PARENT RELATIONSHIPS VALID!"
      puts "✓ Navigation hierarchy is correctly configured"
    else
      puts "✗ VERIFICATION FAILED"
      puts "  Invalid relationships: #{@stats[:invalid_relationships]}"
      puts "  Orphaned pages: #{@stats[:orphaned_pages]}"
    end
    puts "="*60
  end
end

# Main execution
if ARGV.length != 1
  puts "Usage: ruby verify_parent_relationships.rb <content_dir>"
  puts
  puts "Example:"
  puts '  ruby verify_parent_relationships.rb "."'
  exit 1
end

content_dir = ARGV[0]

unless Dir.exist?(content_dir)
  puts "Error: Directory not found: #{content_dir}"
  exit 1
end

verifier = ParentRelationshipVerifier.new(content_dir)
verifier.verify
verifier.print_report

# Exit with error code if verification failed
exit 1 if verifier.stats[:invalid_relationships] > 0
