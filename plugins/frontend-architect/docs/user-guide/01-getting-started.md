# Getting started

## Activate and confirm
1. Open the private plugin link in the README. Follow any enable/install prompts offered by the app.
2. Start a new conversation and select `@Frontend Architect` if available. Typing the name alone does not prove activation.
3. Ask: “Describe the frontend skills actually available in this session, and tell me what you cannot verify.” A self-report alone is not proof of execution.
4. Begin with a small task, such as a screenshot critique. Confirm the answer distinguishes evidence from assumptions.

## What to provide
- Goal and target users: what should they accomplish?
- Application type: enterprise, SaaS, marketing or consumer.
- Evidence: screenshots at relevant viewports, sanitized code, public URL, design reference or authorized repository.
- Stack and constraints: versions, existing design system, browser/locale requirements, dependencies and non-goals.
- Deliverable: audit, wireframe, mockup, code, implementation prompt or review.
- Permission: read-only, design only, or scoped implementation; significant changes require separate approval.

## First prompt
```text
/AUDIT /UX /LAYOUT
Review the attached dashboard screenshot for a staff member who needs to find a record quickly.
Keep the existing navigation and components. Read-only review.
Return prioritized findings, visible evidence, proposed changes and limitations.
Do not claim measured performance or accessibility compliance from the screenshot.
```
Expected: concise findings and feasible improvements, with unassessed dimensions called out. If no screenshot is accessible, the response should say so rather than invent visual details.

## Working safely
Use fake or anonymized data. Remove credentials, private identifiers and production logs. Optional tools may require separate access; never assume the plugin has local filesystem or repository access. Request confirmation of actual changes and tests before applying generated code.
