---
layout: default
title: CSRF Protection
description: Cross-Site Request Forgery (CSRF) attacks trick users into performing
  actions they didn't intend...
section: Security
section_slug: security
parent: Security
nav_order: 2
permalink: "/security/csrf-protection/"
---

## 10.4 CSRF Protection

Cross-Site Request Forgery (CSRF) attacks trick users into performing actions they didn't intend. Both WordPress and Laravel provide built-in CSRF protection that we implement consistently across all forms and state-changing requests.

WordPress nonces provide CSRF protection for forms and AJAX requests. We include nonces in all forms that modify data and verify them before processing submissions.

```php
```

Laravel's CSRF protection works automatically for all forms, but we ensure proper implementation in our Blade templates and AJAX requests.

```php
{{-- Laravel CSRF token in forms --}}
<form method="POST" action="{{ route('settings.update') }}">
    @csrf
    @method('PUT')
    
    <input type="text" name="site_title" value="{{ old('site_title', $settings->site_title) }}">
    <button type="submit">Save Settings</button>
</form>
```

```javascript
```

