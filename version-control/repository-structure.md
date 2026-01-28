---
layout: default
title: Repository Structure
description: Every project begins with a clear repository structure that separates
  concerns and makes it easy for team members to locate and modify code...
section: Version Control
section_slug: version-control
parent: Version Control
nav_order: 5
permalink: "/version-control/repository-structure/"
---

## 6.1 Repository Structure

Every project begins with a clear repository structure that separates concerns and makes it easy for team members to locate and modify code. Our folder structure accommodates both WordPress and Laravel projects while maintaining consistency in organization principles.

```text
project-root/
├── .env.example
├── .gitignore
├── .editorconfig
├── composer.json
├── package.json
├── phpcs.xml
├── README.md
├── CHANGELOG.md
├── .github [workflow-specific items]
├── [build and tooling-specific files and folders]
└── [framework-specific files and folders]
```

Each repository includes comprehensive documentation in the README file that covers local development setup, deployment procedures, and any special configuration requirements. The CHANGELOG maintains a human-readable record of changes between versions, making it easier to understand project evolution and communicate updates to clients.

