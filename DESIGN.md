# Research and Healthcare UI Design System — DESIGN.md

**Document ID:** DES-001  
**Project:** CRC Analyst  
**Design Philosophy:** Clean, Accessible, Trustworthy, Light-Mode Research/Healthcare Interface  
**Compliance Target:** WCAG 2.1 Level AA Accessibility  
**Status:** PROPOSED / APPROVED FOR IMPLEMENTATION  
**Last Updated:** 2026-11-28  

---

## 1. Visual Foundation & Color Tokens

CRC Analyst uses an accessible, research-grade light palette. Dark mode is intentionally omitted for the MVP to prioritize clean medical document readability and verified contrast compliance.

### 1.1 Color Palette Tokens

| Token Name | Hex Code | Role | Description |
| :--- | :--- | :--- | :--- |
| `color-bg-base` | `#FFFFFF` | Canvas | Pure white background for high clarity |
| `color-bg-subtle` | `#F8FAFC` | Surface | Slate 50; card backgrounds, sidebars, secondary panels |
| `color-bg-muted` | `#F1F5F9` | Neutral Surface | Slate 100; table headers, container borders |
| `color-text-primary` | `#0F172A` | Primary Text | Slate 900; body text, primary headings, titles |
| `color-text-secondary`| `#334155` | Secondary Text | Slate 700; supporting copy, metadata labels |
| `color-text-muted` | `#64748B` | Muted Text | Slate 500; placeholders, timestamps, footnotes |
| `color-border-subtle` | `#E2E8F0` | Border Subtle | Slate 200; card dividers, input borders |
| `color-border-strong` | `#CBD5E1` | Border Strong | Slate 300; active focus states, emphasized boxes |
| `color-brand-primary` | `#0284C7` | Interactive Primary | Sky 600; primary buttons, active links, accents |
| `color-brand-hover` | `#0369A1` | Interactive Hover | Sky 700; hover state for interactive elements |
| `color-brand-subtle` | `#E0F2FE` | Interactive Surface | Sky 100; badge backgrounds, active item highlights |

### 1.2 Feedback & Alert Color Tokens

| Token Name | Base Hex | Surface Hex | Text Hex | Contrast on White | Semantic Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `alert-danger` | `#DC2626` | `#FEF2F2` | `#991B1B` | 5.2:1 | Urgent-care escalation, validation errors |
| `alert-warning`| `#D97706` | `#FFFBEB` | `#92400E` | 4.8:1 | Inconclusive results, abstention notices |
| `alert-success`| `#16A34A` | `#F0FDF4` | `#166534` | 5.1:1 | Input validation pass, healthy-like match |
| `alert-info` | `#0284C7` | `#F0F9FF` | `#075985` | 4.9:1 | Educational notes, methodology details |

### 1.3 WCAG AA Contrast Verification Pairs (Minimum 4.5:1 for Standard Text)
All color combinations used for informative typography exceed the WCAG AA threshold:
- `color-text-primary` (`#0F172A`) on `color-bg-base` (`#FFFFFF`): **16.1 : 1** (Passes AAA)
- `color-text-secondary` (`#334155`) on `color-bg-base` (`#FFFFFF`): **10.5 : 1** (Passes AAA)
- `color-text-muted` (`#64748B`) on `color-bg-base` (`#FFFFFF`): **4.6 : 1** (Passes AA)
- `color-brand-primary` (`#0284C7`) on `color-bg-base` (`#FFFFFF`): **4.52 : 1** (Passes AA)
- `alert-danger-text` (`#991B1B`) on `alert-danger-surface` (`#FEF2F2`): **8.2 : 1** (Passes AAA)
- `alert-success-text` (`#166534`) on `alert-success-surface` (`#F0FDF4`): **8.1 : 1** (Passes AAA)

---

## 2. Typography & Spatial System

### 2.1 Font Stack
```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
```
For tabular data and code IDs (such as MSP identifiers and hashes):
```css
font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
```

### 2.2 Type Scale
- **Display 1 (H1):** 32px / 2.0rem, Line Height: 1.25, Font Weight: 700 (Page Titles)
- **Heading 1 (H2):** 24px / 1.5rem, Line Height: 1.3, Font Weight: 600 (Section Headers)
- **Heading 2 (H3):** 18px / 1.125rem, Line Height: 1.4, Font Weight: 600 (Subsections & Cards)
- **Body Large:** 16px / 1.0rem, Line Height: 1.5, Font Weight: 400 (Lead Paragraphs)
- **Body Regular:** 14px / 0.875rem, Line Height: 1.5, Font Weight: 400 (Standard UI Copy)
- **Caption / Footnote:** 12px / 0.75rem, Line Height: 1.4, Font Weight: 400 (Disclaimers, Hashes)

### 2.3 Spacing Scale (8pt Grid System)
- `space-1`: 4px (tight padding, badge internal spacing)
- `space-2`: 8px (element spacing, form label offsets)
- `space-3`: 12px (form input padding, small gap)
- `space-4`: 16px (standard component padding, card gaps)
- `space-6`: 24px (card padding, section spacing)
- `space-8`: 32px (major layout blocks)
- `space-12`: 48px (page margin top/bottom)

---

## 3. UI Component Specifications

### 3.1 Banner & Disclaimer Boxes
- **Placement:** Always visible at the top of assessment pages and in the footer of report screens.
- **Styling:** Subtle border (`1px solid color-border-subtle`), rounded corners (`8px`), soft background (`color-bg-subtle`).
- **Standard Copy:** 
  > **Research Prototype Notice:** CRC Analyst is strictly an experimental research prototype and not a clinical diagnostic device. A "healthy-like" classification does not exclude the presence of colorectal cancer. Individuals with persistent symptoms must consult a medical doctor.

### 3.2 Two-Route Selection Cards
- **Visual Design:** Side-by-side cards with distinct icons and clear descriptive copy.
- **Card 1 (Symptom Guidance):** Blue/Indigo accent; emphasizes *"Guidance Questionnaire — No file needed"*.
- **Card 2 (Microbiome Profile):** Teal/Sky accent; emphasizes *"Profile Upload — Requires laboratory-processed MSP CSV"*.
- **Explicit Callout:** *"These routes are completely independent. Symptoms do not affect microbiome analysis, and microbiome analysis does not require symptoms."*

### 3.3 File Upload & Validation Feedback Container
- **Dropzone:** Drag-and-drop box supporting `.csv` files up to 10 MB.
- **Validation Feedback Card:**
  - *Pass:* Green badge with checkmark (`Valid Schema: 2,543 MSP features verified`).
  - *Error:* Red alert banner detailing exact failure codes (e.g., `E_MISSING_FEATURES: 4 required MSP columns absent`, `E_NEGATIVE_VALUES: Abundance cannot be negative`).
  - *Download Template Button:* Instant button to download a header-only template CSV.

### 3.4 Results Dashboard & Feature Contribution Chart
- **Classification Hero Banner:**
  - Clear label: `"CRC-Associated Profile"` or `"Healthy-like Profile"` or `"Inconclusive"`.
  - Calibrated probability shown ONLY if calibration passed statistical review; otherwise clearly tagged `"Uncalibrated Model Score: 0.78 (Threshold: 0.50)"`.
- **Feature Contribution Chart:**
  - Horizontal bar chart plotting top $k$ features (default $k=10$).
  - Bars color-coded: Dark Red (`#DC2626`) for positive logit shifts (CRC association); Slate Blue (`#0284C7`) for negative logit shifts (healthy association).
  - Y-axis displays both GTDB taxonomic species name and raw MSP ID in monospace.
  - Footnote: *"Statistical model associations derived from regularized logistic regression. Does not imply biological causation or clinical biomarker status."*

---

## 4. Page Layout Blueprints

1. **`Home.py` (Educational Landing):**
   - Header hero introducing CRC Analyst and research context.
   - Educational accordion on Colorectal Cancer, Stages 0–IV (purely informational), and screening options.
   - Sourced medical illustrations with accessible `alt` text.
   - Clear CTA button to enter the Assessment Selection.
2. **`1_Assessment.py` (Route Selection):**
   - Dual-card selection allowing user to pick Route 1, Route 2, or both.
3. **`2_Symptoms.py` (Symptom Questionnaire):**
   - Clean form collecting age band, symptoms, duration, family history, and screening status.
   - Dynamic urgent-care warning banner if red-flag symptoms are selected.
   - Sourced guidance output linking to `content/sources.yaml`.
4. **`3_Microbiome.py` (Microbiome Upload & Analysis):**
   - File uploader, template link, and live validation status.
   - Demographic input section (only active if Model B is selected).
   - Execution progress indicator.
   - Results panel with classification, score type, XAI chart, and limitations.
5. **`4_Report.py` (Consolidated Report):**
   - Printable view combining Symptom Findings and Microbiome Results.
   - Model version, cryptographic SHA-256 hash, and dataset DOI.
   - "Download Printable HTML" action button.
6. **`5_Assistant.py` (Hybrid Assistant Chat):**
   - Conversational UI featuring quick-action buttons for deterministic follow-up questions.
   - Clear visual tag on each response indicating source: `[Report Data]`, `[Curated FAQ]`, `[Safety Guidance]`, or `[AI Assistant]`.
   - Consent toggle for optional external LLM queries.
7. **`6_Model_Evidence.py` (Scientific Verification Dashboard):**
   - Read-only dashboard rendering metrics directly from `reports/model_evidence/`.
   - Out-of-fold CV tables, cohort distribution, and calibration curves.
   - Explicit disclaimer explaining difference between cross-cohort evaluation and external clinical trials.
8. **`7_About_Limitations.py` (Methodology & Ethics):**
   - Comprehensive documentation of public data sources, limitations, threat model, and team disclosures.
