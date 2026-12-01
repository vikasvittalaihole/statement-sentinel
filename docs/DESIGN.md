# Statement Sentinel: Design

Version 0.1. Read together with `PRD.md`, `SRS.md` and `RULES.md`. Figma is the source of truth for visuals; this file is the source of truth for decisions and tokens.

## 1. Design principles

1. **Calm, not alarming.** The product deals with money and worry. Flags say "worth a look", never "fraud detected".
2. **Explain every flag.** A flag without a reason and source transactions is never shown (NFR-15).
3. **Honest about uncertainty.** Show confidence as Low, Medium or High. Label AI-written text as AI-written.
4. **The user is in control.** Every decision is reversible, and deleting data is always one clear step away.
5. **Clarity over decoration.** Few colors, strong type, generous spacing, one primary action per screen.
6. **Accessible by default.** WCAG 2.2 AA is a build requirement, not a polish step.

## 2. Visual direction

Quiet, trustworthy and modern: neutral surfaces, one blue accent, soft borders, minimal shadows. Numbers are the hero, so amounts use tabular figures and are right-aligned. Light and dark themes are both supported from the start.

## 3. Design tokens

### 3.1 Color

| Token | Light | Dark | Use |
|---|---|---|---|
| `bg` | `#FFFFFF` | `#0F1217` | Page background |
| `surface` | `#F6F7F9` | `#171B22` | Cards, panels |
| `border` | `#E3E6EB` | `#2A303A` | Dividers, outlines |
| `text` | `#14181F` | `#F3F4F6` | Primary text |
| `text-muted` | `#4B5563` | `#A3ABB8` | Secondary text |
| `primary` | `#1D4ED8` | `#8AA4FF` | Main actions, links, focus |
| `success` | `#15803D` | `#4ADE80` | Confirmed as expected |
| `warning` | `#B45309` | `#FBBF24` | Flags that need review |
| `danger` | `#B91C1C` | `#F87171` | Errors, destructive actions, items the user marked suspicious |

Rules: text and key UI must meet 4.5:1 contrast (3:1 for large text and UI borders). Flags use `warning`, not `danger`, so the default state stays calm. Color is never the only signal; always pair it with an icon and a text label.

### 3.2 Typography

- **UI font:** Inter, with system-font fallback. **Numbers:** Inter with `font-variant-numeric: tabular-nums`.
- **Scale (px):** 12, 14, 16, 20, 24, 32. Body is 16, table text 14, captions 12.
- **Weights:** 400 body, 500 labels, 600 headings.
- **Line height:** 1.5 for body, 1.25 for headings.

### 3.3 Space, shape and motion

- **Spacing:** 4 px base: 4, 8, 12, 16, 24, 32, 48.
- **Radius:** 6 (inputs, buttons), 10 (cards), 16 (dialogs).
- **Elevation:** borders first, one soft shadow for dialogs and popovers only.
- **Motion:** 150 ms for small changes, 250 ms for panels. Ease-out. Everything respects `prefers-reduced-motion`.
- **Breakpoints:** 640, 1024, 1280. Mobile first.

### 3.4 Starter CSS variables

```css
:root {
  --bg: #ffffff;
  --surface: #f6f7f9;
  --border: #e3e6eb;
  --text: #14181f;
  --text-muted: #4b5563;
  --primary: #1d4ed8;
  --success: #15803d;
  --warning: #b45309;
  --danger: #b91c1c;
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 16px;
}

:root[data-theme="dark"] {
  --bg: #0f1217;
  --surface: #171b22;
  --border: #2a303a;
  --text: #f3f4f6;
  --text-muted: #a3abb8;
  --primary: #8aa4ff;
  --success: #4ade80;
  --warning: #fbbf24;
  --danger: #f87171;
}

@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
```

Tailwind maps these variables to named colors, so changing a token changes the whole app.

## 4. Components

Built on Radix primitives with Tailwind, documented in Storybook.

Button, IconButton, TextInput, FileDropzone, StatusBadge, ConfidenceBadge, StatCard, ChartCard, DataTable, FlagCard, ExplanationPanel, SourceTransactionList, Dialog, Toast, EmptyState, Skeleton, ThemeToggle.

Each component needs: default, hover, focus, disabled, loading and error states; keyboard behavior; and a Storybook page with an accessibility check.

## 5. Screens

| Screen | Purpose | Key elements |
|---|---|---|
| Sign-in | Get in with no password | Email field, "Send me a link", clear confirmation and expiry note |
| Upload | Add a statement | Large dropzone, supported formats, size limit, privacy note ("The original file is deleted after processing") |
| Processing | Show progress | Status steps (uploaded, reading, checking), estimated wait, safe to leave |
| Dashboard | See where money goes | Period picker, category breakdown, monthly trend, recurring payments, flag count with link |
| Review queue | Work through flags | List sorted by priority, filter by status, flag cards, split view with explanation panel on desktop |
| Flag detail | Understand one flag | Explanation panel (section 6) |
| Data and privacy | Control data | Statement list, delete statement, delete all data, what is stored |
| Model monitoring (internal) | Check model health | Model version, prediction volume, drift status, baseline vs model metrics |

## 6. The flag-explanation panel

This is the signature screen. It decides whether the product feels useful or scary.

**Structure, top to bottom**

1. **Plain headline.** One sentence, for example: "₹18,400 at Zenith Electronics is about 6 times your usual electronics spending."
2. **Status and confidence.** `Worth a look` badge with an icon, plus a Low, Medium or High confidence badge.
3. **Why it was flagged.** Up to three reasons in words. Rule flags show the rule. Model flags show the top SHAP factors translated into plain language.
4. **Context.** A small chart comparing this transaction with the user's usual range for the category.
5. **Source transactions.** The exact rows the flag and explanation are based on.
6. **Written explanation.** The LLM text, labeled "Written by AI from your transactions". Shown only if every statement links to a source row.
7. **Actions.** Three equal choices: `This was me`, `Looks suspicious`, `Not sure yet`. All reversible with an undo toast.

**After "Looks suspicious":** show calm, generic next steps (check your bank app, contact your bank, and the national cybercrime helpline 1930 for India). No advice about money decisions, and no claims that fraud has occurred.

**Fallback:** if the explanation could not be generated, show the rule or SHAP reason and the source rows. The panel never looks empty or broken.

## 7. Microcopy and tone

- Plain, short, human. Reading level of a friendly bank notification.
- Prefer "unusual" and "worth a look" over "suspicious" or "fraud". The word "suspicious" appears only on the user's own action.
- Never state certainty about intent. Use "may", "looks like" and "is higher than usual".
- Errors say what happened and what to do next, never blame the user.
- Privacy statements are specific: say what is stored, for how long, and how to delete it.

## 8. States and edge cases

- **Loading:** skeletons shaped like the final content, not spinners alone.
- **Empty:** explain the next action ("Upload your first statement to see your spending").
- **Partial parse:** show the transactions that worked and list the rows that did not, with reasons.
- **No flags:** a positive, honest message ("Nothing unusual found in this statement"), without implying the statement is safe.
- **Failures:** retry button, plain explanation, no technical jargon.

## 9. Accessibility checklist

- Keyboard-only use of every screen, with a visible focus ring (2 px `primary`, 2 px offset).
- Logical heading order and landmarks. Skip-to-content link.
- Charts have text alternatives and a data table view.
- Touch targets at least 44 by 44 px.
- Status changes announced to screen readers (processing complete, flag marked).
- Forms have labels, helpful errors and no time-limited actions.
- Tested with axe-core, keyboard-only and a screen reader before each phase closes.

## 10. Figma and validation plan

1. Create variables from the tokens in section 3, in light and dark modes.
2. Build the component library with states from section 4.
3. Prototype three flows: first upload, reviewing a flag, deleting data.
4. Run five usability tests on the prototype before building the screens. Record where people hesitate, and what they think a flag means.
5. Keep a change log of design decisions in `MEMORY.md`.
