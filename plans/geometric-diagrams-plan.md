# Plan: Adding CSS/SVG Geometric Diagrams to Std-10 Maths App

## 1. Overview

Add inline SVG geometric diagrams to the teaching content for chapters that reference figures (આકૃતિઓ). The diagrams will be rendered as inline SVGs styled with CSS variables, making them responsive and theme-aware (light/sepia/dark).

## 2. Chapters Requiring Diagrams

| Chapter | Topic | Diagram Types Needed |
|---------|-------|---------------------|
| **08** | ત્રિકોણમિતિનો પરિચય (Trigonometry) | Right triangles with labeled sides (opposite/adjacent/hypotenuse), angle markers |
| **09** | ત્રિકોણમિતિના ઉપયોગો (Applications of Trigonometry) | Tower/building with angle of elevation, ladder against wall, tree shadow, kite |
| **11** | વર્તુળ સંબંધિત ક્ષેત્રફળ (Circle Areas) | Circles with sectors, segments, arcs, chords, center point O, labels |
| **12** | ઘન પદાર્થો (Solid Shapes - Surface Areas & Volumes) | Composite shapes: cone+hemisphere, cylinder+hemisphere, cylinder+cone, cuboid |
| **A1** | ગણિતની કસરત (Mathematical Reasoning) | Parallelogram ABCD, right triangles for Pythagoras theorem proof, similar triangles |

## 3. Architecture

### 3.1 Rendering Pipeline

```
teaching_output/chapter_XX.md
        │
        ▼
  Custom syntax: ![geo:diagram-type](params)
        │
        ▼
  preProcessMarkdown() in index.html
  detects ![geo:...] patterns
        │
        ▼
  Replaces with inline <svg> HTML
        │
        ▼
  SVG styled with CSS variables
  (theme-aware, responsive)
```

### 3.2 Custom Markdown Syntax

Instead of complex raw SVG in markdown, use a simple custom syntax that gets expanded during rendering:

```
![geo:right-triangle](label=A,right=B,opposite=C,angle=30,side_opposite=BC,side_adjacent=AB,side_hypotenuse=AC)

![geo:circle-sector](radius=4,angle=30,label_center=O,label_sector=OAPB)

![geo:composite-shape](type=cone-hemisphere,radius=1.75,cone_height=3.25)

![geo:parallelogram](label=A,label=B,label=C,label_D,side_AD=5,side_AB=7)
```

### 3.3 SVG Template System

Each diagram type maps to a JavaScript function that generates SVG markup:

```javascript
const geoDiagrams = {
    'right-triangle': (params) => {
        // Returns SVG string for a right triangle with labeled sides
        // Uses CSS variables for colors: var(--primary), var(--text-main), etc.
    },
    'circle-sector': (params) => { /* ... */ },
    'composite-shape': (params) => { /* ... */ },
    'parallelogram': (params) => { /* ... */ },
    'angle-elevation': (params) => { /* ... */ },
};
```

### 3.4 CSS Styling

Add to the stylesheet in both `index.html` and `compile_to_html.py`:

```css
/* Geometric diagram container */
.geo-figure {
    display: flex;
    justify-content: center;
    margin: 1.5rem auto;
    max-width: 100%;
    overflow: visible;
}

.geo-figure svg {
    max-width: 320px;
    height: auto;
    border-radius: 8px;
    background-color: var(--bg-card);
    box-shadow: var(--shadow-sm);
    padding: 16px;
}

/* SVG text labels */
.geo-label {
    font-family: 'Noto Sans Gujarati', sans-serif;
    font-size: 13px;
    dominant-baseline: central;
    text-anchor: middle;
}

.geo-label-small {
    font-size: 11px;
    fill: var(--text-muted);
}
```

## 4. Diagram Specifications

### 4.1 Right Triangle (ત્રિકોણમિતિ - Chapter 08)

```
        B
        |\
        | \
        |  \
        |   \
   BC   |    \  AC (કર્ણ)
   (સામેની) |     \
        |      \
        |       \
        |________\
        A    AB    C
          (પાસેની)
```

- Right angle marker at vertex B (small square)
- Side labels: સામેની બાજુ (BC), પાસેની બાજુ (AB), કર્ણ (AC)
- Vertex labels: A, B, C
- Optional: angle arc at A or C with θ label

### 4.2 Circle with Sector (વર્તુળ - Chapter 11)

```
        ___A___
       /   θ   \
      /    O    \
     /   /       \
    B  /          \
     \            /
      \          /
       \________/
```

- Circle outline
- Sector shaded with semi-transparent fill
- Center point O
- Arc between A and B
- Angle θ at center
- Labels: O (center), A, B (arc endpoints), sector name

### 4.3 Composite Solid Shapes (ઘન પદાર્થો - Chapter 12)

```
      /\
     /  \    <- શંકુ (cone)
    /    \
   /______\
  |        |   <- નળાકાર (cylinder)
  |        |
  |________|
   \______/    <- અર્ધગોળો (hemisphere)
```

- 2D cross-section representation
- Dashed lines for hidden edges
- Labels for each component
- Dimension arrows (radius r, height h, slant height l)

### 4.4 Angle of Elevation (ત્રિકોણમિતિના ઉપયોગો - Chapter 09)

```
          T (ટાવર ટોચ)
          |\
          | \
          |  \
        h |   \   ઉત્સેધકોણ
          |    \  θ = 60°
          |     \
          |______\
          P   d   B (અવલોકન બિંદુ)
```

- Vertical tower/object
- Ground line
- Observer point
- Angle of elevation arc
- Labels: height (h), distance (d), angle (θ)

## 5. Implementation Steps

### Step 1: Add CSS styles
- Add `.geo-figure`, `.geo-label` CSS classes to `index.html` and `compile_to_html.py`
- Ensure theme variables work with SVG fills and strokes

### Step 2: Create JavaScript diagram generator
- Add `geoDiagrams` object with generator functions in the `<script>` section
- Each function takes params object, returns SVG string
- Use CSS variable references like `var(--primary)` in SVG attributes

### Step 3: Integrate with preProcessMarkdown()
- Add regex detection for `![geo:...]` syntax
- Parse parameters from the markdown syntax
- Call appropriate generator function
- Wrap result in `<div class="geo-figure">`

### Step 4: Add diagrams to teaching content
- Insert `![geo:...]` syntax at appropriate locations in `teaching_output/chapter_08.md`, `chapter_09.md`, `chapter_11.md`, `chapter_12.md`, `chapter_A1.md`
- Each diagram placed near the text that references it (e.g., "જુઓ આકૃતિ 8.8")

### Step 5: Test and refine
- Verify rendering in light/sepia/dark themes
- Check responsive behavior on mobile
- Ensure Gujarati labels render correctly with Noto Sans Gujarati font

## 6. Technical Considerations

### 6.1 Theme Compatibility
SVG elements use `fill` and `stroke` attributes. To support themes, use CSS custom properties:
```svg
<line stroke="var(--primary)" stroke-width="2"/>
<text fill="var(--text-main)">Label</text>
```

### 6.2 Responsive Design
- SVGs use `viewBox` for scaling
- Max-width constrained to 320px via CSS
- On mobile, diagrams stack vertically with text

### 6.3 Font Rendering
- SVG `<text>` elements use `font-family: 'Noto Sans Gujarati', sans-serif`
- This ensures Gujarati labels (સામેની બાજુ, કર્ણ, etc.) render correctly
- Already solved the MathJax font issue in previous work

### 6.4 Print Compatibility
- SVGs print well since they're vector-based
- Ensure `@media print` styles don't hide diagrams

## 7. File Changes Summary

| File | Change |
|------|--------|
| `index.html` | Add CSS classes, add `geoDiagrams` JS object, update `preProcessMarkdown()` |
| `compile_to_html.py` | Mirror CSS changes with `{{}}` escaping, mirror JS changes |
| `teaching_output/chapter_08.md` | Add `![geo:right-triangle]` at relevant locations |
| `teaching_output/chapter_09.md` | Add `![geo:angle-elevation]` diagrams |
| `teaching_output/chapter_11.md` | Add `![geo:circle-sector]` diagrams |
| `teaching_output/chapter_12.md` | Add `![geo:composite-shape]` diagrams |
| `teaching_output/chapter_A1.md` | Add `![geo:parallelogram]` and `![geo:right-triangle]` diagrams |

## 8. Mermaid Diagram: Data Flow

```mermaid
flowchart LR
    A[teaching_output/chapter_XX.md] --> B[preProcessMarkdown]
    B --> C{Detects ![geo:...]?}
    C -->|Yes| D[Parse diagram type and params]
    D --> E[Call geoDiagrams.generator]
    E --> F[Return SVG string]
    F --> G[marked.parse]
    G --> H[postProcessHTML]
    H --> I[MathJax typeset]
    I --> J[Render in browser]
    C -->|No| G
```

## 9. Mermaid Diagram: Component Architecture

```mermaid
flowchart TD
    subgraph "CSS Layer"
        S1[.geo-figure container]
        S2[.geo-label typography]
        S3[Theme variables: --primary, --text-main]
    end
    subgraph "JS Layer"
        J1[geoDiagrams object]
        J2[Right triangle generator]
        J3[Circle sector generator]
        J4[Composite shape generator]
        J5[Angle elevation generator]
        J6[Parallelogram generator]
    end
    subgraph "Markdown Layer"
        M1[![geo:right-triangle]...]
        M2[![geo:circle-sector]...]
    end
    M1 --> J1 --> J2
    M2 --> J1 --> J3
    J2 --> S1 --> S2 --> S3
    J3 --> S1
```

## 10. First Implementation Priority

Start with **Chapter 08 (ત્રિકોણમિતિ)** as proof of concept:
1. Right triangle diagram with labeled sides (opposite/adjacent/hypotenuse)
2. Used in Examples 1 and 2 where `△ABC` with `∠B = 90°` is described
3. This single diagram type covers ~80% of the chapter's visual needs

Then expand to:
- Chapter 09: Angle of elevation diagrams
- Chapter 11: Circle sector/segment diagrams
- Chapter 12: Composite solid shape diagrams
- Chapter A1: Parallelogram and Pythagoras theorem diagrams
