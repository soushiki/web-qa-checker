# Web QA report

Generated 2026-12-08T10:03:28+00:00 by web-qa-checker 0.1.0 with axe-core 4.14.1.

## Summary

| URL | HTTP status | KB transferred | Requests | h1 | axe violations | Own findings |
|---|---|---|---|---|---|---|
| https://sebherr.netlify.app/ | 200 | 343.2 | 18 | 1 | 1 serious | 0 |
| https://sebherr.netlify.app/services.html | 200 | 270.8 | 14 | 1 | 1 serious | 0 |
| https://sebherr.netlify.app/nyc311.html | 200 | 320.3 | 14 | 1 | 2 serious | 0 |
| https://sebherr.netlify.app/secop.html | 200 | 316.4 | 13 | 1 | 1 serious | 0 |
| https://soushiki.github.io/data-science/ | 200 | 75.2 | 5 | 2 | 2 serious | 3 |
| https://soushiki.github.io/data-science/nyc-311-delays/ | 200 | 103.0 | 5 | 2 | 4 serious | 4 |
| https://soushiki.github.io/data-science/email-uplift/ | 200 | 131.0 | 6 | 2 | 3 serious | 4 |
| https://soushiki.github.io/data-science/gb-electricity-demand/ | 200 | 129.4 | 5 | 2 | 3 serious | 4 |

## Checks per page

| URL | Title | Description | Canonical | Open Graph | One h1 | Image alt | Reduced motion | HTTP ok |
|---|---|---|---|---|---|---|---|---|
| https://sebherr.netlify.app/ | pass | pass | pass | pass | pass | pass | pass | pass |
| https://sebherr.netlify.app/services.html | pass | pass | pass | pass | pass | pass | pass | pass |
| https://sebherr.netlify.app/nyc311.html | pass | pass | pass | pass | pass | pass | pass | pass |
| https://sebherr.netlify.app/secop.html | pass | pass | pass | pass | pass | pass | pass | pass |
| https://soushiki.github.io/data-science/ | pass | pass | fail | pass | fail | pass | fail | pass |
| https://soushiki.github.io/data-science/nyc-311-delays/ | pass | pass | fail | fail | fail | pass | fail | pass |
| https://soushiki.github.io/data-science/email-uplift/ | pass | pass | fail | fail | fail | pass | fail | pass |
| https://soushiki.github.io/data-science/gb-electricity-demand/ | pass | pass | fail | fail | fail | pass | fail | pass |

## https://sebherr.netlify.app/

Title: Sebastian Herrera · Portfolio

- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: .lang-toggle

## https://sebherr.netlify.app/services.html

Title: Servicios · Sebastian Herrera

- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: .lang-toggle

## https://sebherr.netlify.app/nyc311.html

Title: Un robot que llama cada mañana a la línea de quejas de Nueva York · Sebastian Herrera

- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: .lang-toggle
- **serious**: axe `listitem`: &lt;li&gt; elements must be contained in a &lt;ul&gt; or &lt;ol&gt; (3 node(s)) https://dequeuniversity.com/rules/axe/4.14/listitem?application=axeAPI on: .stat:nth-child(1), .stat:nth-child(2), .stat:nth-child(3)

## https://sebherr.netlify.app/secop.html

Title: El número escondido en la letra pequeña · Sebastian Herrera

- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: .lang-toggle

## https://soushiki.github.io/data-science/

Title: Data Science Portfolio

- **moderate**: Page has 2 h1 elements (1 visible) (expected 1).
- **moderate**: No prefers-reduced-motion rule found in the stylesheets.
- **minor**: Page has no canonical link.
- **serious**: axe `color-contrast`: Elements must meet minimum color contrast ratio thresholds (5 node(s)) https://dequeuniversity.com/rules/axe/4.14/color-contrast?application=axeAPI on: .eyebrow:nth-child(1), span[data-c="es"], a[href="nyc-311-delays/?lang=en"] &gt; .stat:nth-child(1)
- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: #langbtn

## https://soushiki.github.io/data-science/nyc-311-delays/

Title: NYC 311 Delays

- **moderate**: Page has 2 h1 elements (1 visible) (expected 1).
- **moderate**: No prefers-reduced-motion rule found in the stylesheets.
- **minor**: Page has no canonical link.
- **minor**: Missing Open Graph tags: og:title, og:description, og:image.
- **serious**: axe `color-contrast`: Elements must meet minimum color contrast ratio thresholds (5 node(s)) https://dequeuniversity.com/rules/axe/4.14/color-contrast?application=axeAPI on: .eyebrow[data-l="en"], span[data-c="es"], .card:nth-child(1) &gt; .n &gt; span[data-l="en"]
- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: #langbtn
- **serious**: axe `scrollable-region-focusable`: Scrollable region must have keyboard access (2 node(s)) https://dequeuniversity.com/rules/axe/4.14/scrollable-region-focusable?application=axeAPI on: #t_s1, #t_s2
- **serious**: axe `svg-img-alt`: &lt;svg&gt; elements with an img or image role must have alternative text (7 node(s)) https://dequeuniversity.com/rules/axe/4.14/svg-img-alt?application=axeAPI on: #c_types &gt; svg[viewBox="0 0 480 448"], #c_p75 &gt; svg[viewBox="0 0 480 448"], svg[viewBox="0 0 480 320"]

## https://soushiki.github.io/data-science/email-uplift/

Title: Email Uplift Test

- **moderate**: Page has 2 h1 elements (1 visible) (expected 1).
- **moderate**: No prefers-reduced-motion rule found in the stylesheets.
- **minor**: Page has no canonical link.
- **minor**: Missing Open Graph tags: og:title, og:description, og:image.
- **serious**: axe `color-contrast`: Elements must meet minimum color contrast ratio thresholds (5 node(s)) https://dequeuniversity.com/rules/axe/4.14/color-contrast?application=axeAPI on: .eyebrow[data-l="en"], span[data-c="es"], .card:nth-child(1) &gt; .n &gt; span[data-l="en"]
- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: #langbtn
- **serious**: axe `svg-img-alt`: &lt;svg&gt; elements with an img or image role must have alternative text (6 node(s)) https://dequeuniversity.com/rules/axe/4.14/svg-img-alt?application=axeAPI on: svg[viewBox="0 0 480 206"], svg[viewBox="0 0 960 246"], svg[viewBox="0 0 480 110"]

## https://soushiki.github.io/data-science/gb-electricity-demand/

Title: GB Demand Forecast

- **moderate**: Page has 2 h1 elements (1 visible) (expected 1).
- **moderate**: No prefers-reduced-motion rule found in the stylesheets.
- **minor**: Page has no canonical link.
- **minor**: Missing Open Graph tags: og:title, og:description, og:image.
- **serious**: axe `color-contrast`: Elements must meet minimum color contrast ratio thresholds (7 node(s)) https://dequeuniversity.com/rules/axe/4.14/color-contrast?application=axeAPI on: .eyebrow[data-l="en"], span[data-c="es"], #t_hh &gt; table &gt; tbody &gt; .hl &gt; td:nth-child(1) &gt; .tag
- **serious**: axe `label-content-name-mismatch`: Elements must have their visible text as part of their accessible name (1 node(s)) https://dequeuniversity.com/rules/axe/4.14/label-content-name-mismatch?application=axeAPI on: #langbtn
- **serious**: axe `svg-img-alt`: &lt;svg&gt; elements with an img or image role must have alternative text (6 node(s)) https://dequeuniversity.com/rules/axe/4.14/svg-img-alt?application=axeAPI on: #c_temp &gt; svg[viewBox="0 0 480 300"], #c_duck &gt; svg[viewBox="0 0 480 300"], svg[viewBox="0 0 960 300"]
