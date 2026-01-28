---
layout: default
title: WordPress Theme Structure
description: WordPress themes follow WordPress conventions while organizing custom
  code in a maintainable way...
section: Project Structure
section_slug: project-structure
parent: Project Structure
nav_order: 5
permalink: "/project-structure/wordpress-theme-structure/"
---

## 8.1 WordPress Theme Structure

WordPress themes follow WordPress conventions while organizing custom code in a maintainable way. We separate template files, PHP classes, and assets into logical groupings that make it easy to locate and modify specific functionality.

```text
wp-content/themes/project-theme/
├── assets/
│   ├── sass/
│   │   ├── base/
│   │   ├── components/
│   │   ├── layout/
│   │   └── pages/
│   ├── js/
│   │   ├── components/
│   │   ├── modules/
│   │   └── main.js
│   ├── images/
│   └── fonts/
├── build/
│   ├── css/
│   ├── js/
├── includes/
│   ├── classes/
│   │   ├── Theme.php
│   │   ├── AssetLoader.php
│   │   ├── CustomPostTypes.php
│   │   └── CustomTaxonomies.php
│   ├── functions/
│   │   ├── setup.php
│   │   ├── enqueue.php
│   │   └── customizer.php
│   └── admin/
├── template-parts/
│   ├── components/
│   ├── navigation/
│   └── content/
├── templates/
│   ├── page-landing.php
│   └── single-portfolio.php
├── functions.php
├── index.php
├── style.css
└── README.md
```

The `includes` directory contains all PHP logic organized into classes and functional groupings. This separation keeps template files focused on presentation while maintaining clean, testable PHP code for business logic.

Template parts are organized by their purpose rather than just following WordPress naming conventions. This organization makes it easier to find and reuse template components across different page types.

