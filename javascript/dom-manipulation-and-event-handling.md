---
layout: default
title: DOM Manipulation and Event Handling
description: We use modern DOM APIs rather than jQuery for new projects, as browser
  support for these APIs is now excellent...
section: JavaScript
section_slug: javascript
parent: JavaScript
nav_order: 3
permalink: "/javascript/dom-manipulation-and-event-handling/"
---

## 5.3 DOM Manipulation and Event Handling

We use modern DOM APIs rather than jQuery for new projects, as browser support for these APIs is now excellent. Event delegation helps us handle events efficiently, particularly for dynamically generated content.

```javascript
// Event delegation for dynamic content
document.addEventListener('click', (e) => {
    // Handle modal triggers
    if (e.target.matches('[data-modal-trigger]')) {
        e.preventDefault();
        const modalId = e.target.dataset.modalTrigger;
        openModal(modalId);
    }

    // Handle form submissions
    if (e.target.matches('.ajax-form button[type="submit"]')) {
        e.preventDefault();
        handleFormSubmission(e.target.closest('form'));
    }
});

async function handleFormSubmission(form) {
    const formData = new FormData(form);

    try {
        const response = await fetch(form.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });
        const result = await response.json();

        if (result.success) {
            showSuccessMessage(result.message);
            form.reset();
        } else {
            showErrorMessage(result.message);
        }
    } catch (error) {
        showErrorMessage('An error occurred. Please try again.');
    }
}
```

