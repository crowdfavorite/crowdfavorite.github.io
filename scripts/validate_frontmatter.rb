#!/usr/bin/env ruby
# YAML Frontmatter Validation Script
#
# Validates YAML syntax and structure in all markdown files with frontmatter.

require 'yaml'
require 'pathname'

class FrontmatterValidator
  attr_reader :stats

  def initialize(content_dir)
    @content_dir = Pathname.new(content_dir)
    @errors = []
    @warnings = []
    @stats = {
      files_checked: 0,
      valid_files: 0,
      invalid_files: 0,
      warnings_found: 0
    }
  end

  def extract_frontmatter(file_path)
    content = File.read(file_path)

    # Check if file has frontmatter
    return nil unless content.strip.start_with?('---')

    # Extract frontmatter between --- delimiters
    parts = content.split('---', 3)
    return nil if parts.length < 3

    frontmatter_text = parts[1]

    begin
      YAML.safe_load(frontmatter_text)
    rescue Psych::SyntaxError => e
      @errors << "#{file_path}: YAML syntax error - #{e.message}"
      nil
    end
  rescue => e
    @errors << "#{file_path}: Error reading file - #{e.message}"
    nil
  end

  def validate_section_index(file_path, frontmatter)
    required_fields = %w[layout title section has_children nav_order permalink]
    is_valid = true

    # Check required fields
    required_fields.each do |field|
      unless frontmatter.key?(field)
        @errors << "#{file_path}: Missing required field '#{field}'"
        is_valid = false
      end
    end

    return false unless is_valid

    # Validate field types and values
    if frontmatter['layout'] != 'default'
      @warnings << "#{file_path}: Layout should be 'default', got '#{frontmatter['layout']}'"
    end

    unless frontmatter['has_children'].is_a?(TrueClass) || frontmatter['has_children'].is_a?(FalseClass)
      @errors << "#{file_path}: has_children must be boolean"
      is_valid = false
    end

    if frontmatter['has_children'] != true
      @warnings << "#{file_path}: Section index should have has_children: true"
    end

    unless frontmatter['nav_order'].is_a?(Integer)
      @errors << "#{file_path}: nav_order must be integer"
      is_valid = false
    end

    # Validate permalink format
    permalink = frontmatter['permalink'] || ''
    unless permalink.start_with?('/') && permalink.end_with?('/')
      @errors << "#{file_path}: permalink should start and end with '/', got '#{permalink}'"
      is_valid = false
    end

    is_valid
  end

  def validate_content_page(file_path, frontmatter)
    required_fields = %w[layout title section section_slug parent nav_order permalink]
    is_valid = true

    # Check required fields
    required_fields.each do |field|
      unless frontmatter.key?(field)
        @errors << "#{file_path}: Missing required field '#{field}'"
        is_valid = false
      end
    end

    return false unless is_valid

    # Validate field types and values
    if frontmatter['layout'] != 'default'
      @warnings << "#{file_path}: Layout should be 'default', got '#{frontmatter['layout']}'"
    end

    unless frontmatter['nav_order'].is_a?(Integer)
      @errors << "#{file_path}: nav_order must be integer"
      is_valid = false
    end

    # Validate parent matches section_slug
    if frontmatter['parent'] != frontmatter['section_slug']
      @errors << "#{file_path}: parent should match section_slug"
      is_valid = false
    end

    # Validate permalink format
    permalink = frontmatter['permalink'] || ''
    section_slug = frontmatter['section_slug'] || ''
    unless permalink.start_with?("/#{section_slug}/") && permalink.end_with?('/')
      @errors << "#{file_path}: permalink format incorrect, expected '/#{section_slug}/page-slug/', got '#{permalink}'"
      is_valid = false
    end

    is_valid
  end

  def validate_file(file_path)
    @stats[:files_checked] += 1

    # Extract frontmatter
    frontmatter = extract_frontmatter(file_path)

    if frontmatter.nil?
      @stats[:invalid_files] += 1
      return false
    end

    # Determine file type and validate accordingly
    is_valid = if file_path.basename.to_s == 'index.md'
                 validate_section_index(file_path, frontmatter)
               else
                 validate_content_page(file_path, frontmatter)
               end

    if is_valid
      @stats[:valid_files] += 1
    else
      @stats[:invalid_files] += 1
    end

    is_valid
  end

  def discover_markdown_files
    files = []

    # Find all directories with index.md (sections)
    @content_dir.children.each do |item|
      next unless item.directory?
      next if item.basename.to_s.start_with?('.', '_')

      index_path = item + 'index.md'
      if index_path.exist?
        files << index_path
        # Add all other .md files in the section
        item.glob('*.md').each do |md_file|
          files << md_file unless md_file.basename.to_s == 'index.md'
        end
      end
    end

    files.sort
  end

  def validate
    puts "Validating frontmatter in: #{@content_dir}"
    puts

    # Discover all markdown files
    markdown_files = discover_markdown_files

    if markdown_files.empty?
      puts "No markdown files found!"
      return
    end

    puts "Found #{markdown_files.length} markdown files to validate"
    puts

    # Validate each file
    markdown_files.each do |file_path|
      relative_path = file_path.relative_path_from(@content_dir)
      is_valid = validate_file(file_path)

      if is_valid
        puts "✓ #{relative_path}"
      else
        puts "✗ #{relative_path}"
      end
    end

    # Count warnings
    @stats[:warnings_found] = @warnings.length
  end

  def print_report
    puts "\n#{'=' * 60}"
    puts "FRONTMATTER VALIDATION REPORT"
    puts "#{'=' * 60}"
    puts "Files checked: #{@stats[:files_checked]}"
    puts "Valid files: #{@stats[:valid_files]}"
    puts "Invalid files: #{@stats[:invalid_files]}"
    puts "Warnings: #{@stats[:warnings_found]}"
    puts "#{'=' * 60}"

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

    # Final status
    puts "\n#{'=' * 60}"
    if @stats[:invalid_files].zero? && @errors.empty?
      puts "✓ ALL FRONTMATTER VALID!"
    else
      puts "✗ VALIDATION FAILED: #{@stats[:invalid_files]} invalid files"
    end
    puts "#{'=' * 60}"
  end
end

# Main execution
if ARGV.length != 1
  puts "Usage: ruby validate_frontmatter.rb <content_dir>"
  puts
  puts "Example:"
  puts '  ruby validate_frontmatter.rb "."'
  exit 1
end

content_dir = ARGV[0]

unless Dir.exist?(content_dir)
  puts "Error: Directory not found: #{content_dir}"
  exit 1
end

validator = FrontmatterValidator.new(content_dir)
validator.validate
validator.print_report

# Exit with error code if validation failed
exit 1 if validator.stats[:invalid_files] > 0
