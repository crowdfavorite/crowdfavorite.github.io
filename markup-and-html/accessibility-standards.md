---
layout: default
title: Accessibility Standards
description: All projects must meet [WCAG 2 Level AA standards](https://www.w3.org/WAI/WCAG22/quickref/)
  at minimum...
section: Markup & HTML
section_slug: markup-and-html
parent: Markup & HTML
nav_order: 1
permalink: "/markup-and-html/accessibility-standards/"
---

## 2.1 Accessibility Standards

All projects must meet [WCAG 2 Level AA standards](https://www.w3.org/WAI/WCAG22/quickref/) at minimum. This isn't just about legal compliance needs: it's about creating inclusive experiences that work for everyone and our development approach is to support these standards. 

Every form element must have an associated label, either through explicit labeling or appropriate ARIA attributes. Interactive elements must be keyboard navigable, keyboard operable, and with visible focus indicators that meet contrast requirements. We test our markup with assistive technology and keyboard-only navigation to better meet real-world accessibility needs.

```php
<!-- WordPress form with proper accessibility -->
<form method="post" action="<?php echo esc_url(admin_url('admin-post.php')); ?>">
    <?php wp_nonce_field('contact_form_action', 'contact_form_nonce'); ?>
    <input type="hidden" name="action" value="submit_contact_form">
    
    <div class="form-group">
        <label for="contact-name">Full Name</label>
        <input type="text" id="contact-name" name="name" required 
               aria-describedby="name-help">
        <small id="name-help">Please enter your first and last name</small>
    </div>
    
    <button type="submit">Send Message</button>
</form>

<!-- Laravel equivalent with Blade templating -->
<form method="POST" action="{{ route('contact.store') }}">
    @csrf
    
    <div class="form-group">
        <label for="contact-name">Full Name</label>
        <input type="text" id="contact-name" name="name" 
               value="{{ old('name') }}" required
               aria-describedby="name-help {{ $errors->has('name') ? 'name-error' : '' }}">
        <small id="name-help">Please enter your first and last name</small>
        @error('name')
            <span class="error" id="name-error" role="alert">{{ $message }}</span>
        @enderror
    </div>
    
    <button type="submit">Send Message</button>
</form>
```

