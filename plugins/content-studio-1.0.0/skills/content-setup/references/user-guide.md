# Content Studio 1.0.0 — user guide

An independent MIT-licensed workflow adaptation for Lucio A. Da Silva. Not an official Blotato product. Source: https://github.com/blotato/contentskills (reviewed commit de6683dfe457dde0a5e1def31a8ca9371a9f0c77). Original code and assets are not bundled. Original copyright notice included at the plugin root.

## Quick start

Select Content Studio in ChatGPT. Mention a command by name (e.g. content-brand or /content-brand where slash invocation is supported), or describe the workflow naturally. Start with brand context, then draft/plan, review and export. The skill names are routing cues, not a promise that every client has slash-command UI.

## Workflows

| Command | Purpose | Upstream inspiration |

|---|---|---|

| `/content-brand` | Create or refresh a reusable brand brief, audience, positioning and editorial voice. | brand-brief |

| `/content-plan` | Plan a week or campaign of brand-aligned content, carousels, scripts and review checkpoints. | personal-brand-os |

| `/content-write` | Draft or rewrite a platform-specific social media post with hook, body, CTA and final quality review. | post-writer |

| `/content-grade` | Evaluate a draft for accuracy, clarity, engagement potential, credibility and conversion, with prioritized fixes. | post-grader |

| `/content-hooks` | Generate truthful varied opening lines for posts, articles, short videos and campaigns. | viral-hooks |

| `/content-repurpose` | Turn an article, newsletter, transcript or long-form asset into distinct channel-native posts and scripts. | repurpose |

| `/content-coach` | Guide broad content creation or distribution requests from brand context to approval-ready content. | content-coach |

| `/content-reverse` | Analyze visual references or videos to infer reusable creative patterns and produce an original design recipe. | reverse-engineer |

| `/content-video` | Write short video scripts, shot plans, visual prompts, narration, captions and production handoffs. | make-video |

| `/content-video-qa` | Review a storyboard or finished video for technical, content, accessibility and platform quality. | quality-check |

| `/content-reaction` | Plan original reaction-plus-demo videos from user-provided clips, with editing and caption guidance. | reaction-video |

| `/content-generate` | Create original image and video generation prompts, shot assets and budget-aware generation plans. | generate |

| `/content-schedule` | Prepare an approval-ready publishing schedule or use a verified publishing connector when authorized. | post-scheduler |

| `/content-linkedin` | Design a LinkedIn content workflow for professional authority, education, and business distribution. | automate-linkedin |

| `/content-facebook` | Create Facebook page or group content, short video concepts and educational/community engagement plans. | automate-facebook |

| `/content-instagram` | Design Instagram caption, Reel, carousel and ethical comment-to-DM plans. | automate-instagram |

| `/content-youtube` | Plan YouTube Shorts and video discovery assets, titles, descriptions and scripts. | automate-youtube |

| `/content-x` | Plan concise X posts or threads from verified ideas, articles and product updates. | automate-twitter |

| `/content-setup` | Help the user configure the adapted plugin and optionally run the original ContentSkills studio on their own machine. | setup |

| `/content-review` | Analyze real content performance, test acquisition hypotheses and improve next week's calendar. | personal-brand-os |

## Example prompts

- /content-brand — Establish UniAtlas voice, audiences and proof-backed claims. Ask for missing facts; save a reusable brief if file tools are available.

- /content-repurpose — Turn this UniAtlas article into LinkedIn, Facebook, a carousel, and a 30-second Reel. Keep every claim grounded in the article.

- /content-plan — Create a seven-day plan for AI Daily in English and Brazilian Portuguese. No automatic publishing.

- /content-video — Create a 30-second technical explainer on .NET dependency injection. Give timed narration, storyboard and captions.

- /content-review — Analyze these real impressions, clicks and registrations; suggest one test with a stopping rule.

## Capability boundaries

This is a skills-only package. It cannot start the upstream studio, run its effects, render an FFmpeg video, store persistent brand state, schedule posts or access analytics by itself. Use actual connected tools only when available and approved; otherwise supply export-ready text or specs.

For optional local setup, use content-setup. For paid services, require explicit approval and verify pricing. No credential secrets in the package.

## Attribution and versioning

Upstream original: Blotato ContentSkills, MIT copyright 2026 Blotato. All 19 workflows mapped to independent portable instructions, plus content-review. Original visual assets, renderer, web app, third-party models and API integrations are excluded. The neutral icon is newly created for this adaptation.
