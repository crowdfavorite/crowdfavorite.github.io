---
layout: default
title: Output Escaping
description: Output escaping prevents cross-site scripting (XSS) attacks by ensuring
  that user-generated content cannot execute malicious scripts in browsers...
section: Security
section_slug: security
parent: Security
nav_order: 6
permalink: "/security/output-escaping/"
---

## 10.2 Output Escaping

Output escaping prevents cross-site scripting (XSS) attacks by ensuring that user-generated content cannot execute malicious scripts in browsers. We escape output as close to the display point as possible, using context-appropriate escaping functions.

WordPress provides escaping functions for different output contexts, and we use them consistently throughout our templates and admin interfaces.

```php
```

Laravel's Blade templating engine automatically escapes output by default, but we're explicit about our escaping intentions and use unescaped output only when appropriate.

```php
{{-- Laravel Blade escaping examples --}}
<h1>{{ $post->title }}</h1>
<a href="{{ $post->url }}">{{ $post->link_text }}</a>
<img src="{{ $image->url }}" alt="{{ $image->alt_text }}">

{{-- For rich content that should allow HTML --}}
<div class="content">{!! $post->content !!}</div>

{{-- JavaScript data with proper JSON encoding --}}
<script>
    var postData = @json($post);
    var userName = @json($user->name);
</script>
```

