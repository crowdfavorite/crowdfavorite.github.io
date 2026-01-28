#!/usr/bin/env ruby
# Link Verification Script
#
# Verifies that all internal links are valid and not broken.

require 'pathname'

class LinkVerifier
  attr_reader :stats

  def initialize(content_dir)
    @content_dir = Pathname.new(content_dir)
    @files = []
    @headings = {}  # heading_id => file_path
    @links = []     # array of {file, link_text, link_target, type}
    @errors = []
    @warnings = []
    @stats = {
      files_scanned: 0,
      headings_found: 0,
      links_found: 0,
      internal_links: 0,
      anchor_links: 0,
      external_links: 0,
      broken_links: 0
    }
  end

  def discover_markdown_files
    @content_dir.children.each do |item|
      next unless item.directory?
      next if item.basename.to_s.start_with?('.', '_')
      next if item.basename.to_s == 'dev'
      next if item.basename.to_s == 'scripts'

      item.glob('**/*.md').each do |md_file|
        @files << md_file
      end
    end

    @files.sort!
  end

  def generate_heading_id(heading_text)
    # Remove markdown heading markers
    text = heading_text.gsub(/^#+\s*/, '')

    # Remove bold markers
    text = text.gsub(/\*\*/, '')

    # Extract section number if present
    if text =~ /^(\d+(?:\.\d+)*)\s+(.+)/
      section_num = $1
      title = $2

      # Convert to slug
      slug = title.downcase
      slug = slug.gsub(/[^a-z0-9\s-]/, '')
      slug = slug.gsub(/\s+/, '-')
      slug = slug.gsub(/-+/, '-')
      slug = slug.strip.gsub(/^-+|-+$/, '')

      "#{section_num}-#{slug}"
    else
      # No section number, just slugify
      slug = text.downcase
      slug = slug.gsub(/[^a-z0-9\s-]/, '')
      slug = slug.gsub(/\s+/, '-')
      slug = slug.gsub(/-+/, '-')
      slug.strip.gsub(/^-+|-+$/, '')
    end
  end

  def scan_headings
    @files.each do |file_path|
      content = File.read(file_path)
      @stats[:files_scanned] += 1

      # Skip frontmatter
      content = content.split('---', 3)[2] if content.start_with?('---')
      next unless content

      content.each_line do |line|
        if line =~ /^(#+)\s+(.+)$/
          heading_text = $2.strip
          heading_id = generate_heading_id(heading_text)

          # Store heading with its file
          @headings[heading_id] = file_path
          @stats[:headings_found] += 1
        end
      end
    end
  end

  def scan_links
    @files.each do |file_path|
      content = File.read(file_path)

      # Skip frontmatter
      content = content.split('---', 3)[2] if content.start_with?('---')
      next unless content

      # Find markdown links: [text](url)
      content.scan(/\[([^\]]+)\]\(([^)]+)\)/) do |link_text, link_target|
        @stats[:links_found] += 1

        link_type = if link_target.start_with?('http://', 'https://')
                      :external
                    elsif link_target.start_with?('#')
                      :anchor
                    elsif link_target.start_with?('/')
                      :internal
                    else
                      :relative
                    end

        case link_type
        when :external
          @stats[:external_links] += 1
        when :anchor
          @stats[:anchor_links] += 1
        when :internal
          @stats[:internal_links] += 1
        end

        @links << {
          file: file_path,
          text: link_text,
          target: link_target,
          type: link_type
        }
      end
    end
  end

  def verify_internal_links
    @links.each do |link|
      case link[:type]
      when :anchor
        # Verify anchor exists in current file or as a heading
        anchor = link[:target].sub(/^#/, '')

        unless @headings.key?(anchor)
          @errors << "#{link[:file].relative_path_from(@content_dir)}: Broken anchor link '#{link[:target]}' (heading not found)"
          @stats[:broken_links] += 1
        end

      when :internal
        # Verify internal page link points to valid file
        # Just the Docs permalinks like /section/page/
        # We'll do a basic check - detailed validation would require permalink mapping
        if link[:target] =~ /^\/([^\/]+)\/([^\/]+)\/$/
          section = $1
          page = $2

          # Check if file exists
          expected_file = @content_dir + section + "#{page}.md"
          unless expected_file.exist?
            @warnings << "#{link[:file].relative_path_from(@content_dir)}: Internal link '#{link[:target]}' may be broken (file not found: #{expected_file})"
          end
        elsif link[:target] =~ /^\/([^\/]+)\/$/
          # Section index link
          section = $1
          expected_file = @content_dir + section + "index.md"
          unless expected_file.exist?
            @warnings << "#{link[:file].relative_path_from(@content_dir)}: Section link '#{link[:target]}' may be broken (index not found: #{expected_file})"
          end
        end

      when :relative
        # Relative file links
        expected_file = link[:file].parent + link[:target]
        unless expected_file.exist?
          @errors << "#{link[:file].relative_path_from(@content_dir)}: Broken relative link '#{link[:target]}' (file not found)"
          @stats[:broken_links] += 1
        end
      end
    end
  end

  def verify
    puts "Verifying links in: #{@content_dir}"
    puts

    # Step 1: Discover markdown files
    puts "Step 1: Discovering markdown files..."
    discover_markdown_files
    puts "  Found #{@files.length} markdown files"

    # Step 2: Scan for headings
    puts "Step 2: Scanning for headings..."
    scan_headings
    puts "  Found #{@stats[:headings_found]} headings"

    # Step 3: Scan for links
    puts "Step 3: Scanning for links..."
    scan_links
    puts "  Found #{@stats[:links_found]} links"
    puts "    Internal links: #{@stats[:internal_links]}"
    puts "    Anchor links: #{@stats[:anchor_links]}"
    puts "    External links: #{@stats[:external_links]}"
    puts

    # Step 4: Verify links
    puts "Step 4: Verifying internal links..."
    verify_internal_links
    puts
  end

  def print_report
    puts "\n" + "="*60
    puts "LINK VERIFICATION REPORT"
    puts "="*60
    puts "Files scanned: #{@stats[:files_scanned]}"
    puts "Headings found: #{@stats[:headings_found]}"
    puts "Links found: #{@stats[:links_found]}"
    puts "  Internal links: #{@stats[:internal_links]}"
    puts "  Anchor links: #{@stats[:anchor_links]}"
    puts "  External links: #{@stats[:external_links]}"
    puts "Broken links: #{@stats[:broken_links]}"
    puts "="*60

    # Print errors
    unless @errors.empty?
      puts "\nERRORS (Broken Links):"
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
    puts "\n" + "="*60
    if @stats[:broken_links].zero? && @errors.empty?
      puts "✓ NO BROKEN LINKS FOUND!"
    else
      puts "✗ VERIFICATION FAILED"
      puts "  Broken links: #{@stats[:broken_links]}"
    end
    puts "="*60
  end
end

# Main execution
if ARGV.length != 1
  puts "Usage: ruby verify_links.rb <content_dir>"
  puts
  puts "Example:"
  puts '  ruby verify_links.rb "."'
  exit 1
end

content_dir = ARGV[0]

unless Dir.exist?(content_dir)
  puts "Error: Directory not found: #{content_dir}"
  exit 1
end

verifier = LinkVerifier.new(content_dir)
verifier.verify
verifier.print_report

# Exit with error code if verification failed
exit 1 if verifier.stats[:broken_links] > 0
