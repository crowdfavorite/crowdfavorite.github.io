---
layout: default
title: WordPress Plugin Structure
description: Custom plugins follow an organizational pattern compatible with PSR4
  rules, with additional consideration for plugin-specific requirements like activation
  hooks and uninstall procedures...
section: Project Structure
section_slug: project-structure
parent: Project Structure
nav_order: 4
permalink: "/project-structure/wordpress-plugin-structure/"
---

## 8.2 WordPress Plugin Structure

Custom plugins follow an organizational pattern compatible with PSR4 rules, with additional consideration for plugin-specific requirements like activation hooks and uninstall procedures. Plugin architecture focuses on modularity and proper WordPress integration. Each major feature area has its own namespace and class structure, making it easy to maintain and extend functionality over time.

```text
wp-content/plugins/project-functionality/
├── src/
│   ├── Admin/
│   │   ├── Settings.php
│   │   └── MetaBoxes.php
│   ├── Frontend/
│   │   ├── Shortcodes.php
│   │   └── TemplateLoader.php
│   ├── API/
│   │   └── Endpoints.php
│   └── Core/
│       ├── Plugin.php
│       └── Activator.php
├── assets/
│   ├── css/
│   ├── js/
│   └── images/
├── templates/
├── languages/
├── tests/
├── docs/
├── vendor/
├── composer.json
├── package.json
├── project-functionality.php
└── uninstall.php
```

