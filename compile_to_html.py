import os
import re
import json
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def get_chapter_title(content, default_id):
    # Try to find the first H1 tag
    match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return f"પ્રકરણ {default_id}"

def compile_chapters():
    output_dir = "teaching_output"
    chapters = []
    
    # List and sort files
    if not os.path.exists(output_dir):
        print(f"Error: {output_dir} directory not found.")
        return
        
    files = [f for f in os.listdir(output_dir) if f.startswith("chapter_") and f.endswith(".md")]
    
    # Custom sort to handle 'A1' and 'A2' correctly
    def ch_sort_key(filename):
        parts = re.search(r'chapter_([A-Za-z0-9]+)\.md', filename)
        if not parts:
            return 999
        ch_id = parts.group(1)
        if ch_id.startswith('A'):
            return 100 + int(ch_id[1:])
        try:
            return int(ch_id)
        except ValueError:
            return 999

    files.sort(key=ch_sort_key)
    
    for filename in files:
        filepath = os.path.join(output_dir, filename)
        parts = re.search(r'chapter_([A-Za-z0-9]+)\.md', filename)
        if not parts:
            continue
        ch_id = parts.group(1)
        
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        title = get_chapter_title(content, ch_id)
        # Clean title prefix for sidebar
        sidebar_title = title
        if title.startswith("પ્રકરણ "):
            # e.g., "પ્રકરણ 01: વાસ્તવિક સંખ્યાઓ" -> "વાસ્તવિક સંખ્યાઓ"
            sidebar_title = title.split(":", 1)[1].strip() if ":" in title else title
        elif title.startswith("પરિશિષ્ટ "):
            sidebar_title = title.split("-", 1)[1].strip() if "-" in title else title
            
        chapters.append({
            "id": ch_id,
            "title": title,
            "sidebar_title": sidebar_title,
            "content": content
        })
        print(f"Loaded {filename} - {title}")
        
    return chapters

def main():
    chapters = compile_chapters()
    if not chapters:
        print("No chapters found to compile!")
        return

    # Embed data as JSON
    chapters_json = json.dumps(chapters, ensure_ascii=False)

    # HTML/CSS/JS Template
    html_template = f"""<!DOCTYPE html>
<html lang="gu">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ધોરણ ૧૦ ગણિત - ડિજિટલ શિક્ષણ પ્લેટફોર્મ</title>
    
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Noto+Sans+Gujarati:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
    
    <!-- Markdown Parser -->
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    
    <!-- MathJax for Math Rendering -->
    <script>
        window.MathJax = {{
            tex: {{
                inlineMath: [['\\\\(', '\\\\)']],
                displayMath: [['\\\\[', '\\\\]']],
                processEscapes: true
            }},
            options: {{
                ignoreHtmlClass: 'tex2jax_ignore',
                processHtmlClass: 'tex2jax_process'
            }},
            chtml: {{
                // Use Noto Sans Gujarati for \text{{}} content containing Gujarati script
                fontURL: 'https://cdn.jsdelivr.net/npm/mathjax@3/es5/output/chtml/fonts/woff-v2'
            }}
        }};
    </script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>

    <style>
        :root {{
            /* Light Theme (Default) */
            --bg-primary: #f8fafc;
            --bg-card: #ffffff;
            --bg-sidebar: rgba(255, 255, 255, 0.85);
            --border-color: #e2e8f0;
            --text-main: #0f172a;
            --text-muted: #475569;
            --primary: #6366f1;
            --primary-hover: #4f46e5;
            --accent: #10b981;
            --shadow-sm: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.03);
            --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03);
            --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.05), 0 4px 6px -2px rgba(0,0,0,0.02);
            --font-ui: 'Inter', -apple-system, sans-serif;
            --font-text: 'Noto Sans Gujarati', -apple-system, sans-serif;
            --font-math: 'Playfair Display', Georgia, serif;
            
            /* Custom Colors for Textbook Boxes */
            --box-tip-bg: #fffbeb;
            --box-tip-border: #f59e0b;
            --box-tip-text: #78350f;
            
            --box-error-bg: #fff5f5;
            --box-error-border: #f87171;
            --box-error-text: #7f1d1d;
            
            --box-example-bg: #f0fdf4;
            --box-example-border: #34d399;
            --box-example-text: #064e3b;
            
            --box-concept-bg: #eff6ff;
            --box-concept-border: #60a5fa;
            --box-concept-text: #1e3a8a;
        }}

        [data-theme="sepia"] {{
            --bg-primary: #f4ecd8;
            --bg-card: #fdf6e3;
            --bg-sidebar: rgba(253, 246, 227, 0.85);
            --border-color: #e4d7ba;
            --text-main: #5c4636;
            --text-muted: #836753;
            --primary: #b58900;
            --primary-hover: #cb4b16;
            --accent: #859900;
            --box-tip-bg: #faf1d8;
            --box-tip-border: #cb4b16;
            --box-tip-text: #5c2000;
            --box-error-bg: #fbe3dc;
            --box-error-border: #dc322f;
            --box-error-text: #700000;
            --box-example-bg: #eef3e1;
            --box-example-border: #859900;
            --box-concept-bg: #e2ebf1;
            --box-concept-border: #268bd2;
        }}

        [data-theme="dark"] {{
            --bg-primary: #0f172a;
            --bg-card: #1e293b;
            --bg-sidebar: rgba(30, 41, 59, 0.85);
            --border-color: #334155;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --primary: #818cf8;
            --primary-hover: #6366f1;
            --accent: #34d399;
            --box-tip-bg: #2d2a1e;
            --box-tip-border: #fbbf24;
            --box-tip-text: #fef08a;
            --box-error-bg: #2d1d1f;
            --box-error-border: #f87171;
            --box-error-text: #fecaca;
            --box-example-bg: #142a22;
            --box-example-border: #34d399;
            --box-example-text: #d1fae5;
            --box-concept-bg: #1b263b;
            --box-concept-border: #60a5fa;
            --box-concept-text: #dbeafe;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            transition: background-color 0.3s ease, border-color 0.3s ease;
        }}

        body {{
            background-color: var(--bg-primary);
            color: var(--text-main);
            font-family: var(--font-text);
            display: flex;
            height: 100vh;
            overflow: hidden;
            -webkit-font-smoothing: antialiased;
        }}

        /* App Layout */
        .app-container {{
            display: flex;
            width: 100%;
            height: 100%;
            position: relative;
        }}

        /* Sidebar Styling (Glassmorphism) */
        .sidebar {{
            width: 320px;
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            height: 100%;
            z-index: 10;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
        }}

        .sidebar-header {{
            padding: 24px;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}

        .sidebar-header h1 {{
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--text-main);
            display: flex;
            align-items: center;
            gap: 8px;
            line-height: 1.3;
        }}

        .sidebar-header h1 span.logo-badge {{
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: white;
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 0.85rem;
            font-weight: bold;
        }}

        .search-container {{
            position: relative;
        }}

        .search-input {{
            width: 100%;
            padding: 10px 12px 10px 36px;
            border-radius: 8px;
            border: 1px solid var(--border-color);
            background-color: var(--bg-primary);
            color: var(--text-main);
            font-family: var(--font-ui);
            font-size: 0.9rem;
            outline: none;
        }}

        .search-input:focus {{
            border-color: var(--primary);
            box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.15);
        }}

        .search-icon {{
            position: absolute;
            left: 12px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            pointer-events: none;
            width: 16px;
            height: 16px;
        }}

        .chapter-list {{
            flex: 1;
            overflow-y: auto;
            padding: 16px 12px;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .chapter-item {{
            display: flex;
            align-items: flex-start;
            padding: 12px;
            border-radius: 8px;
            cursor: pointer;
            text-decoration: none;
            color: var(--text-main);
            transition: all 0.2s ease;
            gap: 10px;
            border: 1px solid transparent;
        }}

        .chapter-item:hover {{
            background-color: rgba(99, 102, 241, 0.08);
            transform: translateX(4px);
        }}

        .chapter-item.active {{
            background-color: var(--primary);
            color: white;
            font-weight: 500;
            box-shadow: var(--shadow-md);
        }}

        .chapter-num {{
            font-family: var(--font-ui);
            font-weight: 700;
            background-color: rgba(99, 102, 241, 0.12);
            color: var(--primary);
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 0.8rem;
            min-width: 32px;
            text-align: center;
        }}

        .chapter-item.active .chapter-num {{
            background-color: rgba(255, 255, 255, 0.2);
            color: white;
        }}

        .chapter-title {{
            font-size: 0.95rem;
            line-height: 1.4;
        }}

        /* Main Content Panel */
        .content-panel {{
            flex: 1;
            display: flex;
            flex-direction: column;
            height: 100%;
            overflow: clip;
            position: relative;
        }}

        /* Toolbar / Header */
        .top-toolbar {{
            height: 70px;
            border-bottom: 1px solid var(--border-color);
            background-color: var(--bg-card);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 32px;
            z-index: 5;
            box-shadow: var(--shadow-sm);
        }}

        .toolbar-title {{
            font-weight: 600;
            font-size: 1.1rem;
            color: var(--text-main);
        }}

        .toolbar-actions {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}

        .control-group {{
            display: flex;
            align-items: center;
            background-color: var(--bg-primary);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 4px;
            gap: 4px;
        }}

        .btn-icon {{
            background: none;
            border: none;
            color: var(--text-main);
            cursor: pointer;
            padding: 6px 10px;
            border-radius: 6px;
            font-size: 0.85rem;
            font-family: var(--font-ui);
            font-weight: 500;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            transition: all 0.2s ease;
        }}

        .btn-icon:hover {{
            background-color: var(--border-color);
        }}

        .btn-theme.active {{
            background-color: var(--bg-card);
            box-shadow: var(--shadow-sm);
            font-weight: 600;
        }}

        .btn-primary-action {{
            background-color: var(--primary);
            color: white;
            padding: 8px 16px;
            border-radius: 8px;
            border: none;
            cursor: pointer;
            font-family: var(--font-ui);
            font-weight: 600;
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            gap: 8px;
            box-shadow: var(--shadow-md);
            transition: all 0.2s ease;
        }}

        .btn-primary-action:hover {{
            background-color: var(--primary-hover);
            transform: translateY(-1px);
        }}

        /* Document Pane */
        .document-pane {{
            flex: 1;
            overflow-y: auto;
            padding: 48px 32px;
            scroll-behavior: smooth;
        }}

        .document-wrapper {{
            max-width: 820px;
            margin: 0 auto;
            background-color: var(--bg-card);
            border-radius: 16px;
            border: 1px solid var(--border-color);
            padding: 56px 64px;
            box-shadow: var(--shadow-lg);
            position: relative;
            min-height: 80vh;
        }}

        /* Markdown styling custom system */
        .book-content {{
            font-size: var(--content-font-size, 1.05rem);
            line-height: 1.9;
            color: var(--text-main);
            /* Extra space for Gujarati matras (top/bottom extensions) */
            padding-top: 8px;
            padding-bottom: 8px;
        }}

        /* LaTeX elements alignment */
        .book-content mjx-container {{
            margin: 0.4em 0;
            outline: none;
            overflow-x: auto;
            overflow-y: visible;
            max-width: 100%;
        }}

        /* Force MathJax \\text{{}} Gujarati content to use Noto Sans Gujarati font */
        .book-content mjx-container mtext,
        .book-content mjx-container mtext *,
        .book-content mjx-container mi[mathvariant="normal"] {{
            font-family: 'Noto Sans Gujarati', 'Noto Sans', sans-serif !important;
        }}

        /* Typography */
        .book-content h1 {{
            font-size: 2.2rem;
            font-weight: 800;
            margin-bottom: 1.5rem;
            color: var(--primary);
            border-bottom: 2px solid var(--border-color);
            padding-bottom: 12px;
            line-height: 1.3;
        }}

        .book-content h2 {{
            font-size: 1.6rem;
            font-weight: 700;
            margin-top: 2.5rem;
            margin-bottom: 1.25rem;
            color: var(--text-main);
            border-left: 4px solid var(--primary);
            padding-left: 14px;
            line-height: 1.4;
        }}

        .book-content h3 {{
            font-size: 1.2rem;
            font-weight: 600;
            margin-top: 1.8rem;
            margin-bottom: 0.8rem;
            color: var(--text-main);
            line-height: 1.4;
        }}

        .book-content p {{
            margin-bottom: 1.2rem;
            text-align: justify;
            overflow: visible;
        }}

        .book-content ul, .book-content ol {{
            margin-bottom: 1.5rem;
            padding-left: 24px;
        }}

        .book-content li {{
            margin-bottom: 0.5rem;
        }}

        .book-content hr {{
            border: 0;
            height: 1px;
            background: linear-gradient(to right, transparent, var(--border-color) 20%, var(--border-color) 80%, transparent);
            margin: 2.5rem 0;
        }}

        /* Premium custom textbook styled boxes */
        .custom-box {{
            margin: 1.8rem 0;
            padding: 28px 24px;
            border-radius: 12px;
            border-left: 5px solid transparent;
            box-shadow: var(--shadow-sm);
            position: relative;
            overflow: visible;
        }}

        .box-badge {{
            display: inline-flex;
            align-items: center;
            font-weight: 700;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 10px;
            padding: 4px 10px;
            border-radius: 4px;
        }}

        /* Tip Box (ટિપ) */
        .tip-box {{
            background-color: var(--box-tip-bg);
            border-left-color: var(--box-tip-border);
            color: var(--box-tip-text);
        }}
        .tip-badge {{
            background-color: rgba(245, 158, 11, 0.15);
            color: var(--box-tip-border);
        }}

        /* Error Box (સામાન્ય ભૂલ) */
        .error-box {{
            background-color: var(--box-error-bg);
            border-left-color: var(--box-error-border);
            color: var(--box-error-text);
        }}
        .error-badge {{
            background-color: rgba(244, 63, 94, 0.15);
            color: var(--box-error-border);
        }}

        /* Solved Example Box (ઉદાહરણ / પ્રશ્ન) */
        .example-box {{
            background-color: var(--box-example-bg);
            border-left-color: var(--box-example-border);
            color: var(--box-example-text);
            margin: 2rem 0;
            border-radius: 12px;
            border: 1px solid var(--border-color);
            border-left: 6px solid var(--box-example-border);
        }}
        .example-badge {{
            background-color: rgba(16, 185, 129, 0.15);
            color: var(--box-example-border);
        }}

        /* Concept Box (મૂળભૂત ખ્યાલ) */
        .concept-box {{
            background-color: var(--box-concept-bg);
            border-left-color: var(--box-concept-border);
            color: var(--box-concept-text);
        }}
        .concept-badge {{
            background-color: rgba(59, 130, 246, 0.15);
            color: var(--box-concept-border);
        }}

        /* Step Badge */
        .step-badge {{
            display: inline-block;
            background-color: var(--primary);
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8rem;
            font-weight: 600;
            margin-right: 6px;
            box-shadow: var(--shadow-sm);
            line-height: 1.4;
        }}

        /* Geometric Diagram Figures */
        .geo-figure {{
            display: flex;
            justify-content: center;
            margin: 1.5rem auto;
            max-width: 100%;
            overflow: visible;
        }}
        .geo-figure svg {{
            max-width: 340px;
            width: 100%;
            height: auto;
            border-radius: 10px;
            background-color: var(--bg-card);
            box-shadow: var(--shadow-sm);
            padding: 16px;
            border: 1px solid var(--border-color);
        }}
        .geo-label {{
            font-family: 'Noto Sans Gujarati', 'Noto Sans', sans-serif;
            font-size: 13px;
            dominant-baseline: central;
            text-anchor: middle;
        }}
        .geo-label-small {{
            font-size: 11px;
            fill: var(--text-muted);
        }}

        /* Loading Spinner */
        .loader-overlay {{
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: var(--bg-card);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 100;
            opacity: 0.9;
            border-radius: 16px;
            pointer-events: none;
            display: none;
        }}

        .spinner {{
            width: 50px;
            height: 50px;
            border: 4px solid var(--border-color);
            border-top: 4px solid var(--primary);
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }}

        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}

        /* Responsive */
        @media (max-width: 1024px) {{
            .sidebar {{
                position: absolute;
                left: -320px;
                transition: left 0.3s ease;
            }}
            .sidebar.open {{
                left: 0;
            }}
            .menu-toggle {{
                display: block !important;
            }}
        }}

        .menu-toggle {{
            display: none;
        }}

        /* PRINT STYLES */
        @media print {{
            body {{
                background-color: white !important;
                color: black !important;
                height: auto !important;
                overflow: visible !important;
            }}
            .sidebar, .top-toolbar, .btn-icon, .toolbar-actions {{
                display: none !important;
            }}
            .app-container {{
                display: block !important;
            }}
            .content-panel {{
                display: block !important;
                overflow: visible !important;
                height: auto !important;
            }}
            .document-pane {{
                padding: 0 !important;
                overflow: visible !important;
                height: auto !important;
            }}
            .document-wrapper {{
                max-width: 100% !important;
                border: none !important;
                padding: 0 !important;
                box-shadow: none !important;
                min-height: 0 !important;
            }}
            .book-content {{
                font-size: 11pt !important;
                line-height: 1.6 !important;
            }}
            .custom-box {{
                page-break-inside: avoid;
                border: 1px solid #ccc !important;
                border-left: 4px solid #333 !important;
                background-color: #fafafa !important;
                color: black !important;
            }}
            .step-badge {{
                background-color: #333 !important;
                color: white !important;
            }}
            mjx-container {{
                overflow-x: visible !important;
            }}
        }}
    </style>
</head>
<body data-theme="light">

    <div class="app-container">
        
        <!-- Sidebar Navigation -->
        <aside class="sidebar" id="sidebar">
            <div class="sidebar-header">
                <h1><span class="logo-badge">ગણિત</span> ધોરણ ૧૦ શિક્ષક મદદનીશ</h1>
                <div class="search-container">
                    <svg class="search-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                    </svg>
                    <input type="text" id="searchInput" class="search-input" placeholder="પ્રકરણ શોધો...">
                </div>
            </div>
            
            <div class="chapter-list" id="chapterList">
                <!-- Javascript will populate this -->
            </div>
        </aside>

        <!-- Main Content -->
        <main class="content-panel">
            
            <!-- Toolbar -->
            <header class="top-toolbar">
                <button class="btn-icon menu-toggle" id="menuToggleBtn">
                    <svg style="width:20px;height:20px;" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path>
                    </svg>
                </button>
                
                <div class="toolbar-title" id="activeChapterTitle">લોડ થઈ રહ્યું છે...</div>
                
                <div class="toolbar-actions">
                    <!-- Font Size Controls -->
                    <div class="control-group">
                        <button class="btn-icon" id="btnFontDec" title="અક્ષરો નાના કરો">A-</button>
                        <button class="btn-icon" id="btnFontInc" title="અક્ષરો મોટા કરો">A+</button>
                    </div>
                    
                    <!-- Themes -->
                    <div class="control-group">
                        <button class="btn-icon btn-theme active" data-theme-val="light">Light</button>
                        <button class="btn-icon btn-theme" data-theme-val="sepia">Sepia</button>
                        <button class="btn-icon btn-theme" data-theme-val="dark">Dark</button>
                    </div>
                    
                    <!-- Print PDF -->
                    <button class="btn-primary-action" id="btnPrint" title="પીડીએફ તરીકે સેવ કરો">
                        <svg style="width:16px;height:16px" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z"></path>
                        </svg>
                        પ્રિન્ટ / PDF
                    </button>
                </div>
            </header>
            
            <!-- Document Reader Panel -->
            <div class="document-pane" id="documentPane">
                <div class="document-wrapper">
                    
                    <!-- Spinner overlay -->
                    <div class="loader-overlay" id="loader">
                        <div class="spinner"></div>
                    </div>
                    
                    <!-- Markdown Reader Target -->
                    <article class="book-content tex2jax_process" id="readerContent">
                        <!-- Content injected via JS -->
                    </article>
                    
                </div>
            </div>
            
        </main>
        
    </div>

    <script>
        // Compiled Chapters Data
        const CHAPTERS = {chapters_json};
        
        let activeChapterId = CHAPTERS[0].id;
        let contentFontSize = 1.05; // rem
        
        // Initializer
        window.addEventListener('DOMContentLoaded', () => {{
            buildSidebar();
            loadChapter(activeChapterId);
            setupEventListeners();
        }});
        
        function buildSidebar() {{
            const listContainer = document.getElementById('chapterList');
            listContainer.innerHTML = '';
            
            CHAPTERS.forEach(ch => {{
                const item = document.createElement('a');
                item.className = 'chapter-item' + (ch.id === activeChapterId ? ' active' : '');
                item.href = '#';
                item.dataset.id = ch.id;
                
                const numBadge = document.createElement('span');
                numBadge.className = 'chapter-num';
                numBadge.textContent = ch.id;
                
                const titleSpan = document.createElement('span');
                titleSpan.className = 'chapter-title';
                titleSpan.textContent = ch.sidebar_title;
                
                item.appendChild(numBadge);
                item.appendChild(titleSpan);
                
                item.addEventListener('click', (e) => {{
                    e.preventDefault();
                    document.querySelectorAll('.chapter-item').forEach(el => el.classList.remove('active'));
                    item.classList.add('active');
                    loadChapter(ch.id);
                    
                    // Close sidebar on mobile
                    document.getElementById('sidebar').classList.remove('open');
                }});
                
                listContainer.appendChild(item);
            }});
        }}
        
        const mathBlocks = [];
        
        // Geometric Diagram Generators
        const geoDiagrams = {{
            /**
             * Generate a right triangle SVG diagram.
             * @param {{Object}} params - Parameters for the diagram
             * @param {{string}} [params.right] - Label for the right-angle vertex (default: 'B')
             * @param {{string}} [params.angle] - Label for the acute-angle vertex (default: 'A')
             * @param {{string}} [params.opposite] - Label for the opposite vertex (default: 'C')
             * @param {{string}} [params.side_opposite] - Label for the side opposite the angle (default: 'BC')
             * @param {{string}} [params.side_adjacent] - Label for the side adjacent to the angle (default: 'AB')
             * @param {{string}} [params.side_hypotenuse] - Label for the hypotenuse (default: 'AC')
             * @param {{string}} [params.label_opposite] - Gujarati label for opposite side (default: 'સામેની બાજુ')
             * @param {{string}} [params.label_adjacent] - Gujarati label for adjacent side (default: 'પાસેની બાજુ')
             * @param {{string}} [params.label_hypotenuse] - Gujarati label for hypotenuse (default: 'કર્ણ')
             * @returns {{string}} SVG HTML string
             */
            'right-triangle': function(params = {{}}) {{
                const A = params.angle || 'A';
                const B = params.right || 'B';
                const C = params.opposite || 'C';
                const sideOpp = params.side_opposite || 'BC';
                const sideAdj = params.side_adjacent || 'AB';
                const sideHyp = params.side_hypotenuse || 'AC';
                const labelOpp = params.label_opposite || 'સામેની બાજુ';
                const labelAdj = params.label_adjacent || 'પાસેની બાજુ';
                const labelHyp = params.label_hypotenuse || 'કર્ણ';
                
                // Triangle coordinates: B at origin, A on x-axis, C on y-axis
                // Using a 3-4-5 triangle scaled to fit
                const scale = 40;
                const bx = 160, by = 200;
                const ax = bx + 4 * scale, ay = by;
                const cx = bx, cy = by - 3 * scale;
                
                // Midpoints for side labels
                const hypMx = (ax + cx) / 2, hypMy = (ay + cy) / 2;
                const adjMx = (ax + bx) / 2, adjMy = (ay + by) / 2 + 18;
                const oppMx = (bx + cx) / 2 - 22, oppMy = (by + cy) / 2;
                
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <!-- Right angle marker at B -->
                    <polyline points="${{bx + 12}},${{by}} ${{bx + 12}},${{by - 12}} ${{bx}},${{by - 12}}"
                              fill="none" stroke="var(--text-main)" stroke-width="1.5" stroke-linecap="round"/>
                    
                    <!-- Triangle sides -->
                    <line x1="${{ax}}" y1="${{ay}}" x2="${{bx}}" y2="${{by}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="${{bx}}" y1="${{by}}" x2="${{cx}}" y2="${{cy}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{ax}}" y2="${{ay}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    
                    <!-- Vertex dots -->
                    <circle cx="${{ax}}" cy="${{ay}}" r="4" fill="var(--primary)"/>
                    <circle cx="${{bx}}" cy="${{by}}" r="4" fill="var(--primary)"/>
                    <circle cx="${{cx}}" cy="${{cy}}" r="4" fill="var(--primary)"/>
                    
                    <!-- Vertex labels -->
                    <text x="${{ax}}" y="${{ay - 12}}" class="geo-label" fill="var(--text-main)">${{A}}</text>
                    <text x="${{bx}}" y="${{by + 18}}" class="geo-label" fill="var(--text-main)">${{B}}</text>
                    <text x="${{cx - 16}}" y="${{cy - 8}}" class="geo-label" fill="var(--text-main)">${{C}}</text>
                    
                    <!-- Side labels (Gujarati descriptions) -->
                    <text x="${{hypMx + 2}}" y="${{hypMy - 14}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{labelHyp}}</text>
                    <text x="${{adjMx}}" y="${{adjMy}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{labelAdj}}</text>
                    <text x="${{oppMx}}" y="${{oppMy}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{labelOpp}}</text>
                    
                    <!-- Side length labels -->
                    <text x="${{hypMx + 2}}" y="${{hypMy + 4}}" class="geo-label geo-label-small" fill="var(--accent)">${{sideHyp}}</text>
                    <text x="${{adjMx}}" y="${{adjMy + 16}}" class="geo-label geo-label-small" fill="var(--accent)">${{sideAdj}}</text>
                    <text x="${{oppMx}}" y="${{oppMy + 14}}" class="geo-label geo-label-small" fill="var(--accent)">${{sideOpp}}</text>
                </svg>
                </div>`;
            }},

            /**
             * Generate a circle sector diagram showing sector, segment, and arc.
             * @param {{Object}} params
             * @param {{string}} [params.center] - Center label (default: 'O')
             * @param {{string}} [params.radius] - Radius label (default: 'r')
             * @param {{string}} [params.angle] - Sector angle in degrees (default: '60')
             * @param {{string}} [params.label_sector] - Gujarati label for sector (default: 'વૃત્તાંશ')
             * @param {{string}} [params.label_segment] - Gujarati label for segment (default: 'વૃત્તખંડ')
             * @param {{string}} [params.label_arc] - Gujarati label for arc (default: 'ચાપ')
             * @returns {{string}} SVG HTML string
             */
            'circle-sector': function(params = {{}}) {{
                const O = params.center || 'O';
                const r = params.radius || 'r';
                const theta = parseFloat(params.angle) || 60;
                
                const cx = 160, cy = 120, radius = 80;
                const thetaRad = theta * Math.PI / 180;
                
                // Points on circle
                const ax = cx + radius * Math.cos(-thetaRad/2 - Math.PI/2);
                const ay = cy + radius * Math.sin(-thetaRad/2 - Math.PI/2);
                const bx = cx + radius * Math.cos(thetaRad/2 - Math.PI/2);
                const by = cy + radius * Math.sin(thetaRad/2 - Math.PI/2);
                
                // Arc path (large-arc-flag = 0 if theta <= 180)
                const largeArc = theta > 180 ? 1 : 0;
                const arcPath = `M ${{ax.toFixed(1)}} ${{ay.toFixed(1)}} A ${{radius}} ${{radius}} 0 ${{largeArc}} 1 ${{bx.toFixed(1)}} ${{by.toFixed(1)}}`;
                
                // Chord midpoint for segment label
                const chordMx = (ax + bx) / 2, chordMy = (ay + by) / 2;
                // Arc midpoint for arc label
                const arcMx = cx + (radius + 20) * Math.cos(-Math.PI/2);
                const arcMy = cy + (radius + 20) * Math.sin(-Math.PI/2);
                
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <!-- Full circle (dashed) -->
                    <circle cx="${{cx}}" cy="${{cy}}" r="${{radius}}" fill="none" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="4,4" opacity="0.4"/>
                    
                    <!-- Sector fill -->
                    <path d="M ${{cx}} ${{cy}} L ${{ax.toFixed(1)}} ${{ay.toFixed(1)}} A ${{radius}} ${{radius}} 0 ${{largeArc}} 1 ${{bx.toFixed(1)}} ${{by.toFixed(1)}} Z"
                          fill="var(--primary)" opacity="0.12"/>
                    
                    <!-- Arc -->
                    <path d="${{arcPath}}" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>
                    
                    <!-- Radii -->
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{ax}}" y2="${{ay}}" stroke="var(--primary)" stroke-width="2" stroke-linecap="round"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{bx}}" y2="${{by}}" stroke="var(--primary)" stroke-width="2" stroke-linecap="round"/>
                    
                    <!-- Chord (for segment) -->
                    <line x1="${{ax}}" y1="${{ay}}" x2="${{bx}}" y2="${{by}}" stroke="var(--text-muted)" stroke-width="1.5" stroke-dasharray="5,3" stroke-linecap="round"/>
                    
                    <!-- Center dot -->
                    <circle cx="${{cx}}" cy="${{cy}}" r="3" fill="var(--primary)"/>
                    
                    <!-- Labels -->
                    <text x="${{cx}}" y="${{cy + 22}}" class="geo-label" fill="var(--text-main)">${{O}}</text>
                    <text x="${{(cx + ax) / 2 - 14}}" y="${{(cy + ay) / 2 - 6}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{r}}</text>
                    
                    <!-- Sector label -->
                    <text x="${{cx + 10}}" y="${{cy - 10}}" class="geo-label geo-label-small" fill="var(--primary)">${{params.label_sector || 'વૃત્તાંશ'}}</text>
                    
                    <!-- Segment label -->
                    <text x="${{chordMx}}" y="${{chordMy + 18}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{params.label_segment || 'વૃત્તખંડ'}}</text>
                    
                    <!-- Arc label -->
                    <text x="${{arcMx}}" y="${{arcMy - 10}}" class="geo-label geo-label-small" fill="var(--accent)">${{params.label_arc || 'ચાપ'}}</text>
                    
                    <!-- Angle arc -->
                    <path d="M ${{cx + 20 * Math.cos(-thetaRad/2 - Math.PI/2)}} ${{cy + 20 * Math.sin(-thetaRad/2 - Math.PI/2)}} A 20 20 0 0 1 ${{cx + 20 * Math.cos(thetaRad/2 - Math.PI/2)}} ${{cy + 20 * Math.sin(thetaRad/2 - Math.PI/2)}}"
                          fill="none" stroke="var(--accent)" stroke-width="1.2"/>
                    <text x="${{cx + 28 * Math.cos(-Math.PI/2)}}" y="${{cy + 28 * Math.sin(-Math.PI/2) + 4}}" class="geo-label geo-label-small" fill="var(--accent)">θ</text>
                </svg>
                </div>`;
            }},

            /**
             * Generate an angle of elevation diagram (tower + observer).
             * @param {{Object}} params
             * @param {{string}} [params.tower_label] - Tower label (default: 'ટાવર')
             * @param {{string}} [params.height] - Height label (default: 'h')
             * @param {{string}} [params.distance] - Distance label (default: 'd')
             * @param {{string}} [params.angle] - Elevation angle in degrees (default: '60')
             * @param {{string}} [params.label_angle] - Angle label (default: 'ઉત્સેધકોણ')
             * @returns {{string}} SVG HTML string
             */
            'angle-elevation': function(params = {{}}) {{
                const towerLabel = params.tower_label || 'ટાવર';
                const h = params.height || 'h';
                const d = params.distance || 'd';
                const theta = parseFloat(params.angle) || 60;
                const labelAngle = params.label_angle || 'ઉત્સેધકોણ';
                
                const thetaRad = theta * Math.PI / 180;
                
                // Observer at bottom-left, tower at bottom-right going up
                const ox = 60, oy = 200;  // Observer position
                const tx = 260, ty = 200; // Tower base
                const tt = 60;            // Tower top y
                
                // Ground line
                const gx1 = 20, gx2 = 300;
                const gy = 200;
                
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <!-- Ground -->
                    <line x1="${{gx1}}" y1="${{gy}}" x2="${{gx2}}" y2="${{gy}}" stroke="var(--text-main)" stroke-width="2" stroke-linecap="round"/>
                    <line x1="${{gx1}}" y1="${{gy + 4}}" x2="${{gx2}}" y2="${{gy + 4}}" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="3,3"/>
                    
                    <!-- Tower -->
                    <rect x="${{tx - 8}}" y="${{tt}}" width="16" height="${{ty - tt}}" fill="var(--primary)" opacity="0.15" stroke="var(--primary)" stroke-width="2" rx="2"/>
                    
                    <!-- Line of sight -->
                    <line x1="${{ox}}" y1="${{oy}}" x2="${{tx}}" y2="${{tt}}" stroke="var(--accent)" stroke-width="2" stroke-dasharray="6,3" stroke-linecap="round"/>
                    
                    <!-- Angle arc -->
                    <path d="M ${{ox + 30 * Math.cos(0)}} ${{oy + 30 * Math.sin(0)}} A 30 30 0 0 1 ${{ox + 30 * Math.cos(-thetaRad)}} ${{oy + 30 * Math.sin(-thetaRad)}}"
                          fill="none" stroke="var(--accent)" stroke-width="1.5"/>
                    <text x="${{ox + 38}}" y="${{oy - 12}}" class="geo-label geo-label-small" fill="var(--accent)">${{theta}}°</text>
                    
                    <!-- Observer stick figure -->
                    <circle cx="${{ox}}" cy="${{oy - 12}}" r="6" fill="none" stroke="var(--text-main)" stroke-width="1.5"/>
                    <line x1="${{ox}}" y1="${{oy - 6}}" x2="${{ox}}" y2="${{oy + 10}}" stroke="var(--text-main)" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="${{ox - 8}}" y1="${{oy}}" x2="${{ox + 8}}" y2="${{oy}}" stroke="var(--text-main)" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="${{ox}}" y1="${{oy + 10}}" x2="${{ox - 8}}" y2="${{oy + 20}}" stroke="var(--text-main)" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="${{ox}}" y1="${{oy + 10}}" x2="${{ox + 8}}" y2="${{oy + 20}}" stroke="var(--text-main)" stroke-width="1.5" stroke-linecap="round"/>
                    
                    <!-- Labels -->
                    <text x="${{tx}}" y="${{tt - 10}}" class="geo-label" fill="var(--primary)">${{towerLabel}}</text>
                    <text x="${{tx + 16}}" y="${{(tt + ty) / 2 + 4}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{h}}</text>
                    <text x="${{(ox + tx) / 2}}" y="${{gy + 18}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{d}}</text>
                    <text x="${{ox + 45}}" y="${{oy - 28}}" class="geo-label geo-label-small" fill="var(--accent)">${{labelAngle}}</text>
                    
                    <!-- Right angle at tower base -->
                    <polyline points="${{tx - 12}},${{gy}} ${{tx - 12}},${{gy - 12}} ${{tx}},${{gy - 12}}"
                              fill="none" stroke="var(--text-main)" stroke-width="1.2" stroke-linecap="round"/>
                </svg>
                </div>`;
            }},

            /**
             * Generate a composite solid shape diagram (cylinder + hemispheres).
             * @param {{Object}} params
             * @param {{string}} [params.label] - Shape label (default: 'સો-પીસ')
             * @param {{string}} [params.height] - Cylinder height label (default: 'h')
             * @param {{string}} [params.radius] - Radius label (default: 'r')
             * @returns {{string}} SVG HTML string
             */
            'composite-shape': function(params = {{}}) {{
                const label = params.label || 'સો-પીસ';
                const h = params.height || 'h';
                const r = params.radius || 'r';
                
                const cx = 160;
                const topY = 30, midTopY = 70, midBotY = 170, botY = 210;
                const halfW = 50;
                
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <!-- Top hemisphere (dome) -->
                    <path d="M ${{cx - halfW}} ${{midTopY}} A ${{halfW}} ${{halfW * 0.5}} 0 0 1 ${{cx + halfW}} ${{midTopY}}"
                          fill="var(--primary)" opacity="0.12" stroke="var(--primary)" stroke-width="2"/>
                    
                    <!-- Cylinder body -->
                    <rect x="${{cx - halfW}}" y="${{midTopY}}" width="${{halfW * 2}}" height="${{midBotY - midTopY}}"
                          fill="var(--primary)" opacity="0.08" stroke="var(--primary)" stroke-width="2"/>
                    
                    <!-- Bottom hemisphere (dome) -->
                    <path d="M ${{cx - halfW}} ${{midBotY}} A ${{halfW}} ${{halfW * 0.5}} 0 0 0 ${{cx + halfW}} ${{midBotY}}"
                          fill="var(--primary)" opacity="0.12" stroke="var(--primary)" stroke-width="2"/>
                    
                    <!-- Vertical dashed center line -->
                    <line x1="${{cx}}" y1="${{topY + 5}}" x2="${{cx}}" y2="${{botY - 5}}" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="4,3"/>
                    
                    <!-- Dimension arrows for height -->
                    <line x1="${{cx + halfW + 15}}" y1="${{midTopY}}" x2="${{cx + halfW + 15}}" y2="${{midBotY}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <text x="${{cx + halfW + 22}}" y="${{(midTopY + midBotY) / 2 + 4}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{h}}</text>
                    
                    <!-- Dimension for radius -->
                    <line x1="${{cx}}" y1="${{midBotY + 20}}" x2="${{cx + halfW}}" y2="${{midBotY + 20}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <text x="${{cx + halfW / 2}}" y="${{midBotY + 34}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{r}}</text>
                    
                    <!-- Shape label -->
                    <text x="${{cx}}" y="${{topY - 5}}" class="geo-label" fill="var(--primary)">${{label}}</text>
                </svg>
                </div>`;
            }},

            /**
             * Generate a parallelogram diagram.
             * @param {{Object}} params
             * @param {{string}} [params.top_left] - Top-left vertex label (default: 'D')
             * @param {{string}} [params.top_right] - Top-right vertex label (default: 'C')
             * @param {{string}} [params.bottom_left] - Bottom-left vertex label (default: 'A')
             * @param {{string}} [params.bottom_right] - Bottom-right vertex label (default: 'B')
             * @param {{string}} [params.side1] - Side 1 label (default: 'AD')
             * @param {{string}} [params.side2] - Side 2 label (default: 'AB')
             * @param {{string}} [params.label1] - Gujarati label for side 1 (default: 'બાજુ')
             * @param {{string}} [params.label2] - Gujarati label for side 2 (default: 'બાજુ')
             * @returns {{string}} SVG HTML string
             */
            'parallelogram': function(params = {{}}) {{
                const A = params.bottom_left || 'A';
                const B = params.bottom_right || 'B';
                const C = params.top_right || 'C';
                const D = params.top_left || 'D';
                const side1 = params.side1 || 'AD';
                const side2 = params.side2 || 'AB';
                const label1 = params.label1 || 'બાજુ';
                const label2 = params.label2 || 'બાજુ';
                
                // Parallelogram coordinates
                const ax = 60, ay = 170;
                const bx = 260, by = 170;
                const cx = 220, cy = 70;
                const dx = 60, dy = 70;
                
                // Midpoints
                const abMx = (ax + bx) / 2, abMy = (ay + by) / 2 + 18;
                const adMx = (ax + dx) / 2 - 22, adMy = (ay + dy) / 2;
                const bcMx = (bx + cx) / 2 + 22, bcMy = (by + cy) / 2;
                const dcMx = (dx + cx) / 2, dcMy = (dy + cy) / 2 - 18;
                
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <!-- Parallelogram sides -->
                    <line x1="${{ax}}" y1="${{ay}}" x2="${{bx}}" y2="${{by}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="${{bx}}" y1="${{by}}" x2="${{cx}}" y2="${{cy}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{dx}}" y2="${{dy}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    <line x1="${{dx}}" y1="${{dy}}" x2="${{ax}}" y2="${{ay}}" stroke="var(--primary)" stroke-width="2.5" stroke-linecap="round"/>
                    
                    <!-- Vertex dots -->
                    <circle cx="${{ax}}" cy="${{ay}}" r="4" fill="var(--primary)"/>
                    <circle cx="${{bx}}" cy="${{by}}" r="4" fill="var(--primary)"/>
                    <circle cx="${{cx}}" cy="${{cy}}" r="4" fill="var(--primary)"/>
                    <circle cx="${{dx}}" cy="${{dy}}" r="4" fill="var(--primary)"/>
                    
                    <!-- Vertex labels -->
                    <text x="${{ax}}" y="${{ay + 18}}" class="geo-label" fill="var(--text-main)">${{A}}</text>
                    <text x="${{bx}}" y="${{by + 18}}" class="geo-label" fill="var(--text-main)">${{B}}</text>
                    <text x="${{cx + 14}}" y="${{cy - 8}}" class="geo-label" fill="var(--text-main)">${{C}}</text>
                    <text x="${{dx - 14}}" y="${{dy - 8}}" class="geo-label" fill="var(--text-main)">${{D}}</text>
                    
                    <!-- Side labels -->
                    <text x="${{abMx}}" y="${{abMy}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{side2}} = ${{label2}}</text>
                    <text x="${{adMx}}" y="${{adMy}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{side1}} = ${{label1}}</text>
                    
                    <!-- Parallel markers on AB and DC -->
                    <line x1="${{(ax + bx) / 2 - 10}}" y1="${{ay - 14}}" x2="${{(ax + bx) / 2 - 10}}" y2="${{ay - 8}}" stroke="var(--text-muted)" stroke-width="1.5"/>
                    <line x1="${{(ax + bx) / 2 - 4}}" y1="${{ay - 14}}" x2="${{(ax + bx) / 2 - 4}}" y2="${{ay - 8}}" stroke="var(--text-muted)" stroke-width="1.5"/>
                    <line x1="${{(dx + cx) / 2 - 10}}" y1="${{dy + 8}}" x2="${{(dx + cx) / 2 - 10}}" y2="${{dy + 14}}" stroke="var(--text-muted)" stroke-width="1.5"/>
                    <line x1="${{(dx + cx) / 2 - 4}}" y1="${{dy + 8}}" x2="${{(dx + cx) / 2 - 4}}" y2="${{dy + 14}}" stroke="var(--text-muted)" stroke-width="1.5"/>
                </svg>
                </div>`;
            }},

            'shed-shape': function(params = {{}}) {{
                const label = params.label || 'શેડ';
                const w = params.width || '7';
                const l = params.length || '15';
                const h = params.height || '8';
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <polygon points="50,180 170,180 230,140 110,140" fill="none" stroke="var(--border-color)" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="110" y1="140" x2="110" y2="90" stroke="var(--text-muted)" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="230" y1="140" x2="230" y2="90" stroke="var(--text-muted)" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="110" y1="90" x2="230" y2="90" stroke="var(--text-muted)" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="50" y1="180" x2="50" y2="130" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="170" y1="180" x2="170" y2="130" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="50" y1="180" x2="170" y2="180" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="50" y1="130" x2="110" y2="90" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="170" y1="130" x2="230" y2="90" stroke="var(--primary)" stroke-width="2"/>
                    <path d="M 50 130 A 60 40 0 0 1 170 130" fill="var(--primary)" opacity="0.12" stroke="var(--primary)" stroke-width="2"/>
                    <path d="M 110 90 A 60 40 0 0 1 230 90" fill="none" stroke="var(--text-muted)" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="110" y1="90" x2="50" y2="130" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="230" y1="90" x2="170" y2="130" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="110" y1="50" x2="230" y2="50" stroke="var(--accent)" stroke-width="2" stroke-dasharray="5,2"/>
                    <line x1="110" y1="50" x2="110" y2="90" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="230" y1="50" x2="230" y2="90" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="2,2"/>
                    <text x="110" y="210" class="geo-label geo-label-small" fill="var(--text-muted)">લંબાઈ = ${{l}} મી</text>
                    <text x="210" y="170" class="geo-label geo-label-small" fill="var(--text-muted)">પહોળાઈ = ${{w}} મી</text>
                    <text x="32" y="155" class="geo-label geo-label-small" fill="var(--text-muted)">${{h}} મી</text>
                    <text x="140" y="32" class="geo-label" fill="var(--primary)">${{label}}</text>
                </svg>
                </div>`;
            }},

            'cylinder-hemisphere-bottom': function(params = {{}}) {{
                const label = params.label || 'વાસણ';
                const h = params.height || '10';
                const d = params.diameter || '5';
                const cx = 160;
                const topY = 50, botY = 190;
                const halfW = 45;
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <ellipse cx="${{cx}}" cy="${{topY}}" rx="${{halfW}}" ry="12" fill="none" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx - halfW}}" y1="${{topY}}" x2="${{cx - halfW}}" y2="${{botY}}" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx + halfW}}" y1="${{topY}}" x2="${{cx + halfW}}" y2="${{botY}}" stroke="var(--primary)" stroke-width="2"/>
                    <path d="M ${{cx - halfW}} ${{botY}} A ${{halfW}} 12 0 0 0 ${{cx + halfW}} ${{botY}}" fill="none" stroke="var(--primary)" stroke-width="2"/>
                    <path d="M ${{cx - halfW}} ${{botY}} A ${{halfW}} 12 0 0 1 ${{cx + halfW}} ${{botY}}" fill="none" stroke="var(--primary)" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <path d="M ${{cx - halfW}} ${{botY}} A ${{halfW}} ${{halfW}} 0 0 1 ${{cx + halfW}} ${{botY}}" fill="var(--primary)" opacity="0.12" stroke="var(--accent)" stroke-width="2" stroke-dasharray="4,2"/>
                    <line x1="${{cx - halfW - 20}}" y1="${{topY}}" x2="${{cx - halfW - 20}}" y2="${{botY}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <line x1="${{cx - halfW - 24}}" y1="${{topY}}" x2="${{cx - halfW - 16}}" y2="${{topY}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <line x1="${{cx - halfW - 24}}" y1="${{botY}}" x2="${{cx - halfW - 16}}" y2="${{botY}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <text x="${{cx - halfW - 35}}" y="${{(topY + botY) / 2}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{h}} સેમી</text>
                    <line x1="${{cx - halfW}}" y1="${{botY + 15}}" x2="${{cx + halfW}}" y2="${{botY + 15}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <text x="${{cx}}" y="${{botY + 28}}" class="geo-label geo-label-small" fill="var(--text-muted)">વ્યાસ = ${{d}} સેમી</text>
                    <line x1="${{cx}}" y1="${{topY}}" x2="${{cx}}" y2="${{botY}}" stroke="var(--text-muted)" stroke-width="0.8" stroke-dasharray="5,5"/>
                    <text x="${{cx}}" y="${{topY - 18}}" class="geo-label" fill="var(--primary)">${{label}}</text>
                </svg>
                </div>`;
            }},

            'cone-hemisphere-toy': function(params = {{}}) {{
                const label = params.label || 'રમકડું';
                const r = params.radius || '2';
                const h = params.height || '2';
                const cx = 160;
                const toyTopY = 50, joinY = 140;
                const halfW = 60;
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <path d="M ${{cx - halfW}} ${{joinY}} A ${{halfW}} ${{halfW}} 0 0 0 ${{cx + halfW}} ${{joinY}}" fill="var(--primary)" opacity="0.12" stroke="var(--primary)" stroke-width="2"/>
                    <ellipse cx="${{cx}}" cy="${{joinY}}" rx="${{halfW}}" ry="15" fill="none" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx}}" y1="${{toyTopY}}" x2="${{cx - halfW}}" y2="${{joinY}}" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx}}" y1="${{toyTopY}}" x2="${{cx + halfW}}" y2="${{joinY}}" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx}}" y1="${{toyTopY}}" x2="${{cx}}" y2="${{joinY}}" stroke="var(--text-muted)" stroke-width="1.2" stroke-dasharray="4,3"/>
                    <line x1="${{cx}}" y1="${{joinY}}" x2="${{cx + halfW}}" y2="${{joinY}}" stroke="var(--text-muted)" stroke-width="1.2" stroke-dasharray="4,3"/>
                    <line x1="${{cx}}" y1="${{joinY}}" x2="${{cx}}" y2="${{joinY + halfW}}" stroke="var(--text-muted)" stroke-width="1.2" stroke-dasharray="4,3"/>
                    <circle cx="${{cx}}" cy="${{joinY}}" r="3.5" fill="var(--primary)"/>
                    <text x="${{cx + halfW/2}}" y="${{joinY - 6}}" class="geo-label geo-label-small" fill="var(--text-muted)">r = ${{r}} સેમી</text>
                    <text x="${{cx - 15}}" y="${{(toyTopY + joinY)/2}}" class="geo-label geo-label-small" fill="var(--accent)">h = ${{h}} સેમી</text>
                    <text x="${{cx - 15}}" y="${{joinY + halfW/2 + 4}}" class="geo-label geo-label-small" fill="var(--text-muted)">r = ${{r}} સેમી</text>
                    <text x="${{cx}}" y="${{toyTopY - 14}}" class="geo-label" fill="var(--primary)">${{label}}</text>
                </svg>
                </div>`;
            }},

            'cylinder-hemisphere-ends': function(params = {{}}) {{
                const label = params.label || 'ગુલાબજાંબુ';
                const l = params.length || '5';
                const d = params.diameter || '2.8';
                const cy = 120;
                const leftX = 60, rightX = 260;
                const r_scale = 30;
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <rect x="${{leftX}}" y="${{cy - r_scale}}" width="${{rightX - leftX}}" height="${{r_scale * 2}}" fill="var(--primary)" opacity="0.08" stroke="var(--primary)" stroke-width="2"/>
                    <path d="M ${{leftX}} ${{cy - r_scale}} A ${{r_scale}} ${{r_scale}} 0 0 0 ${{leftX}} ${{cy + r_scale}}" fill="var(--primary)" opacity="0.15" stroke="var(--primary)" stroke-width="2"/>
                    <path d="M ${{rightX}} ${{cy - r_scale}} A ${{r_scale}} ${{r_scale}} 0 0 1 ${{rightX}} ${{cy + r_scale}}" fill="var(--primary)" opacity="0.15" stroke="var(--primary)" stroke-width="2"/>
                    <ellipse cx="${{leftX}}" cy="${{cy}}" rx="8" ry="${{r_scale}}" fill="none" stroke="var(--primary)" stroke-width="1.5" stroke-dasharray="3,2"/>
                    <ellipse cx="${{rightX}}" cy="${{cy}}" rx="8" ry="${{r_scale}}" fill="none" stroke="var(--primary)" stroke-width="1.5" stroke-dasharray="3,2"/>
                    <line x1="${{leftX - r_scale}}" y1="${{cy}}" x2="${{rightX + r_scale}}" y2="${{cy}}" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="4,3"/>
                    <line x1="${{leftX - r_scale}}" y1="${{cy + r_scale + 15}}" x2="${{rightX + r_scale}}" y2="${{cy + r_scale + 15}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <text x="160" y="${{cy + r_scale + 28}}" class="geo-label geo-label-small" fill="var(--text-muted)">કુલ લંબાઈ = ${{l}} સેમી</text>
                    <line x1="${{rightX + r_scale + 15}}" y1="${{cy - r_scale}}" x2="${{rightX + r_scale + 15}}" y2="${{cy + r_scale}}" stroke="var(--text-muted)" stroke-width="1"/>
                    <text x="${{rightX + r_scale + 32}}" y="${{cy + 4}}" class="geo-label geo-label-small" fill="var(--text-muted)">${{d}} સેમી</text>
                    <text x="160" y="${{cy - r_scale - 14}}" class="geo-label" fill="var(--primary)">${{label}}</text>
                </svg>
                </div>`;
            }},

            'pen-stand': function(params = {{}}) {{
                const label = params.label || 'પેન-સ્ટેન્ડ';
                const l = params.length || '15';
                const w = params.width || '10';
                const h = params.height || '3.5';
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <polygon points="40,80 240,80 270,50 70,50" fill="var(--primary)" opacity="0.12" stroke="var(--primary)" stroke-width="2"/>
                    <polygon points="40,80 240,80 240,150 40,150" fill="var(--primary)" opacity="0.08" stroke="var(--primary)" stroke-width="2"/>
                    <polygon points="240,80 270,50 270,120 240,150" fill="var(--primary)" opacity="0.1" stroke="var(--primary)" stroke-width="2"/>
                    <ellipse cx="80" cy="65" rx="10" ry="4" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
                    <path d="M 70 65 L 80 90 L 90 65" fill="none" stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="3,1"/>
                    <ellipse cx="130" cy="65" rx="10" ry="4" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
                    <path d="M 120 65 L 130 90 L 140 65" fill="none" stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="3,1"/>
                    <ellipse cx="180" cy="65" rx="10" ry="4" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
                    <path d="M 170 65 L 180 90 L 190 65" fill="none" stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="3,1"/>
                    <ellipse cx="230" cy="65" rx="10" ry="4" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
                    <path d="M 220 65 L 230 90 L 240 65" fill="none" stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="3,1"/>
                    <text x="140" y="175" class="geo-label geo-label-small" fill="var(--text-muted)">લંબાઈ = ${{l}} સેમી</text>
                    <text x="278" y="90" class="geo-label geo-label-small" fill="var(--text-muted)">પહોળાઈ = ${{w}} સેમી</text>
                    <text x="252" y="145" class="geo-label geo-label-small" fill="var(--text-muted)">ઊંચાઈ = ${{h}} સેમી</text>
                    <text x="160" y="30" class="geo-label" fill="var(--primary)">${{label}}</text>
                </svg>
                </div>`;
            }},

            'square-sector-grazing': function(params = {{}}) {{
                const side = params.side || '15';
                const rope = params.rope || '5';
                const cx = 80, cy = 160;
                const s_len = 120;
                const r_len = 40;
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <rect x="${{cx}}" y="${{cy - s_len}}" width="${{s_len}}" height="${{s_len}}" fill="var(--primary)" opacity="0.05" stroke="var(--primary)" stroke-width="2.5"/>
                    <path d="M ${{cx}} ${{cy - r_len}} A ${{r_len}} ${{r_len}} 0 0 1 ${{cx + r_len}} ${{cy}}" fill="var(--accent)" opacity="0.25" stroke="var(--accent)" stroke-width="2"/>
                    <circle cx="${{cx}}" cy="${{cy}}" r="4.5" fill="var(--primary)"/>
                    <text x="${{cx - 24}}" y="${{cy + 4}}" class="geo-label geo-label-small" fill="var(--text-main)">ખીલો</text>
                    <text x="${{cx + s_len/2}}" y="${{cy + 24}}" class="geo-label geo-label-small" fill="var(--text-muted)">ખેતરની બાજુ = ${{side}} મી</text>
                    <text x="${{cx + s_len + 15}}" y="${{cy - s_len/2}}" class="geo-label geo-label-small" fill="var(--text-muted)" style="writing-mode: vertical-rl;">${{side}} મી</text>
                    <line x1="${{cx}}" y1="${{cy + 6}}" x2="${{cx + r_len}}" y2="${{cy + 6}}" stroke="var(--accent)" stroke-width="1.2"/>
                    <text x="${{cx + 25}}" y="${{cy - 12}}" class="geo-label geo-label-small" fill="var(--accent)">દોરડું = ${{rope}} મી</text>
                    <text x="160" y="24" class="geo-label" fill="var(--primary)">ચોરસ ખેતરમાં ઘોડો બાંધેલ છે</text>
                </svg>
                </div>`;
            }},

            'circle-chord-perpendicular': function(params = {{}}) {{
                const r = params.radius || '21';
                const theta = params.angle || '120';
                const cx = 160, cy = 70, radius = 90;
                const rad = 60 * Math.PI / 180;
                const ax = cx - radius * Math.sin(rad);
                const ay = cy + radius * Math.cos(rad);
                const bx = cx + radius * Math.sin(rad);
                const by = cy + radius * Math.cos(rad);
                const mx = cx, my = (ay + by) / 2;
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="${{cx}}" cy="${{cy}}" r="${{radius}}" fill="none" stroke="var(--text-muted)" stroke-width="1" stroke-dasharray="3,3" opacity="0.5"/>
                    <path d="M ${{cx}} ${{cy}} L ${{ax}} ${{ay}} A ${{radius}} ${{radius}} 0 0 0 ${{bx}} ${{by}} Z" fill="var(--primary)" opacity="0.1"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{ax}}" y2="${{ay}}" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{bx}}" y2="${{by}}" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{ax}}" y1="${{ay}}" x2="${{bx}}" y2="${{by}}" stroke="var(--accent)" stroke-width="2.5"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{mx}}" y2="${{my}}" stroke="var(--text-main)" stroke-width="1.5" stroke-dasharray="3,2"/>
                    <rect x="${{mx}}" y="${{my - 8}}" width="8" height="8" fill="none" stroke="var(--text-main)" stroke-width="1"/>
                    <circle cx="${{cx}}" cy="${{cy}}" r="3.5" fill="var(--primary)"/>
                    <circle cx="${{ax}}" cy="${{ay}}" r="3.5" fill="var(--primary)"/>
                    <circle cx="${{bx}}" cy="${{by}}" r="3.5" fill="var(--primary)"/>
                    <circle cx="${{mx}}" cy="${{my}}" r="3" fill="var(--accent)"/>
                    <text x="${{cx}}" y="${{cy - 12}}" class="geo-label" fill="var(--text-main)">O</text>
                    <text x="${{ax - 12}}" y="${{ay + 6}}" class="geo-label" fill="var(--text-main)">A</text>
                    <text x="${{bx + 12}}" y="${{by + 6}}" class="geo-label" fill="var(--text-main)">B</text>
                    <text x="${{mx}}" y="${{my + 16}}" class="geo-label" fill="var(--text-main)">M</text>
                    <text x="${{cx - 28}}" y="${{cy + 42}}" class="geo-label geo-label-small" fill="var(--text-muted)">r = ${{r}}</text>
                    <text x="${{cx + 28}}" y="${{cy + 42}}" class="geo-label geo-label-small" fill="var(--text-muted)">r = ${{r}}</text>
                    <text x="${{cx}}" y="${{cy + 22}}" class="geo-label geo-label-small" fill="var(--accent)">${{theta}}°</text>
                </svg>
                </div>`;
            }},

            'circle-tangents': function(params = {{}}) {{
                const angleO = params.angle_o || '110';
                const angleT = 180 - parseInt(angleO);
                const cx = 110, cy = 120, radius = 70;
                const rad = 55 * Math.PI / 180;
                const px = cx + radius * Math.cos(-rad);
                const py = cy + radius * Math.sin(-rad);
                const qx = cx + radius * Math.cos(rad);
                const qy = cy + radius * Math.sin(rad);
                const tx = cx + radius / Math.cos(rad);
                const ty = cy;
                return `<div class="geo-figure">
                <svg viewBox="0 0 320 240" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="${{cx}}" cy="${{cy}}" r="${{radius}}" fill="none" stroke="var(--primary)" stroke-width="2"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{px}}" y2="${{py}}" stroke="var(--primary)" stroke-width="1.5" stroke-dasharray="3,2"/>
                    <line x1="${{cx}}" y1="${{cy}}" x2="${{qx}}" y2="${{qy}}" stroke="var(--primary)" stroke-width="1.5" stroke-dasharray="3,2"/>
                    <line x1="${{tx}}" y1="${{ty}}" x2="${{px}}" y2="${{py}}" stroke="var(--accent)" stroke-width="2.5"/>
                    <line x1="${{tx}}" y1="${{ty}}" x2="${{qx}}" y2="${{qy}}" stroke="var(--accent)" stroke-width="2.5"/>
                    <circle cx="${{cx}}" cy="${{cy}}" r="3.5" fill="var(--primary)"/>
                    <circle cx="${{px}}" cy="${{py}}" r="3.5" fill="var(--accent)"/>
                    <circle cx="${{qx}}" cy="${{qy}}" r="3.5" fill="var(--accent)"/>
                    <circle cx="${{tx}}" cy="${{ty}}" r="3.5" fill="var(--accent)"/>
                    <text x="${{cx - 12}}" y="${{cy + 4}}" class="geo-label" fill="var(--text-main)">O</text>
                    <text x="${{px}}" y="${{py - 12}}" class="geo-label" fill="var(--text-main)">P</text>
                    <text x="${{qx}}" y="${{qy + 16}}" class="geo-label" fill="var(--text-main)">Q</text>
                    <text x="${{tx + 12}}" y="${{ty + 4}}" class="geo-label" fill="var(--text-main)">T</text>
                    <text x="${{cx + 25}}" y="${{cy + 4}}" class="geo-label geo-label-small" fill="var(--primary)">${{angleO}}°</text>
                    <text x="${{tx - 35}}" y="${{ty - 6}}" class="geo-label geo-label-small" fill="var(--accent)">${{angleT}}°</text>
                </svg>
                </div>`;
            }}
        }};
        
        // Custom Text Processing to style Solved Examples, Steps, Tips and Mistakes
        function preProcessMarkdown(text) {{
            mathBlocks.length = 0; // Clear previous blocks
            
            // 0. Convert LaTeX tabular environments to HTML tables (before math extraction to avoid MathJax errors)
            text = text.replace(/\\\\begin\\\\{{tabular\\\\}}\\\\{{([^}}]*)\\\\}}\\\\s*([\\\\s\\\\S]*?)\\\\end\\\\{{tabular\\\\}}/g, (match, cols, body) => {{
                // Determine column count from column spec (count 'l', 'c', 'r', 'p', 'm', 'b')
                const colCount = (cols.match(/[lcr]/g) || []).length || (cols.match(/[^|]/g) || []).length;
                if (colCount === 0) return match;
                
                // Split into rows by \\ (but not \\hline)
                const rows = body.split(/\\\\\\\\/).map(r => r.replace(/\\\\hline\\s*/g, '').trim()).filter(r => r.length > 0);
                
                let tableHTML = '<div style="overflow-x:auto; margin:1rem 0;"><table style="border-collapse:collapse; width:100%; max-width:600px; margin:0 auto; font-family:var(--font-text); font-size:0.95rem;">';
                
                rows.forEach((row, ri) => {{
                    const cells = row.split('&').map(c => c.trim());
                    tableHTML += '<tr>';
                    cells.forEach((cell, ci) => {{
                        const isHeader = ri === 0;
                        const tag = isHeader ? 'th' : 'td';
                        const style = 'border:1px solid var(--border-color); padding:8px 12px; text-align:center;' +
                            (isHeader ? ' font-weight:600; background-color:var(--primary); color:white;' : '');
                        tableHTML += `<${{tag}} style="${{style}}">${{cell}}</${{tag}}>`;
                    }});
                    tableHTML += '</tr>';
                }});
                
                tableHTML += '</table></div>';
                return tableHTML;
            }});
            
            // 0a. Process geometric diagram placeholders ![geo:diagram-type](params)
            text = text.replace(/!\\[geo:([a-z-]+)\\]\\(((?:[^()]*|\\([^()]*\\))*)\\)/g, (match, type, paramStr) => {{
                const generator = geoDiagrams[type];
                if (!generator) return match; // Unknown diagram type, leave as-is
                
                // Parse parameters: key=value,key=value
                const params = {{}};
                if (paramStr.trim()) {{
                    paramStr.split(',').forEach(pair => {{
                        const eqIdx = pair.indexOf('=');
                        if (eqIdx > 0) {{
                            const key = pair.substring(0, eqIdx).trim();
                            const val = pair.substring(eqIdx + 1).trim();
                            if (key && val) params[key] = val;
                        }}
                    }});
                }}
                
                return generator(params).replace(/^\\s+/gm, '').replace(/\\r?\\n/g, '');
            }});
            
            // 1. Extract display math [ ... ]
            text = text.replace(/\\\\\\[([\\s\\S]*?)\\\\\\]/g, (match, math) => {{
                const placeholder = `%%%MATH_DISP_PLACEHOLDER_${{mathBlocks.length}}%%%`;
                mathBlocks.push({{ type: 'display', content: math }});
                return placeholder;
            }});
            
            // 2. Extract inline math ( ... )
            text = text.replace(/\\\\\\(([\\s\\S]*?)\\\\\\)/g, (match, math) => {{
                const placeholder = `%%%MATH_INL_PLACEHOLDER_${{mathBlocks.length}}%%%`;
                mathBlocks.push({{ type: 'inline', content: math }});
                return placeholder;
            }});

            // 3. Process boxes (Tips, Errors, Concepts) with colons inside or outside asterisks
            // Replace **ટિપ:**, **ટિપ્સ:**, **ટિપ**: etc. with stylized boxes
            text = text.replace(
                /\\*\\*(ટિપ|ટિપ્સ|શિક્ષકની ટિપ):?\\*\\*:?\\s*([^\\n]+(?:\\n(?!\\*\\*|---|##|###)[^\\n]+)*)/gi,
                '<div class="custom-box tip-box"><span class="box-badge tip-badge">💡 $1</span><p>$2</p></div>'
            );
            
            // Replace **સામાન્ય ભૂલ:**, **સામાન્ય ભૂલો:**, **સામાન્ય ભૂલ**: with stylized boxes
            text = text.replace(
                /\\*\\*(સામાન્ય ભૂલ|સામાન્ય ભૂલો):?\\*\\*:?\\s*([^\\n]+(?:\\n(?!\\*\\*|---|##|###)[^\\n]+)*)/gi,
                '<div class="custom-box error-box"><span class="box-badge error-badge">⚠️ $1</span><p>$2</p></div>'
            );
            
            // Replace **યાદ રાખો:**, **યાદ રાખો**: with concept boxes
            text = text.replace(
                /\\*\\*યાદ રાખો:?\\*\\*:?\\s*([^\\n]+(?:\\n(?!\\*\\*|---|##|###)[^\\n]+)*)/gi,
                '<div class="custom-box concept-box"><span class="box-badge concept-badge">📌 યાદ રાખો</span><p>$1</p></div>'
            );

            // Replace **ઉકેલ:**, **ઉકેલ**: with styled heading
            text = text.replace(
                /\\*\\*ઉકેલ:?\\*\\*:?/gi,
                '<h3 style="color:var(--accent); font-weight:700; margin-top:1.2rem;">📖 ઉકેલ:</h3>'
            );

            // Replace step markers like **પગલું 1:**
            text = text.replace(
                /\\*\\*(પગલું\\s*(?:\\d+|[૧૨૩૪૫૬૭૮૯૦]+)):?\\*\\*:?/gi,
                '<span class="step-badge">$1</span>'
            );
            
            return text;
        }}
        
        function postProcessHTML(html) {{
            // Restore math blocks
            mathBlocks.forEach((block, index) => {{
                if (block.type === 'display') {{
                    const placeholder = `%%%MATH_DISP_PLACEHOLDER_${{index}}%%%`;
                    html = html.replace(placeholder, `\\\\[${{block.content}}\\\\]`);
                }} else if (block.type === 'inline') {{
                    const placeholder = `%%%MATH_INL_PLACEHOLDER_${{index}}%%%`;
                    html = html.replace(placeholder, `\\\\(${{block.content}}\\\\)`);
                }}
            }});
            return html;
        }}
        
        function loadChapter(id) {{
            activeChapterId = id;
            const chapter = CHAPTERS.find(ch => ch.id === id);
            if (!chapter) return;
            
            // Set title
            document.getElementById('activeChapterTitle').textContent = chapter.title;
            
            // Display loader
            const loader = document.getElementById('loader');
            loader.style.display = 'flex';
            
            // Render markdown content
            setTimeout(() => {{
                try {{
                    const processedMD = preProcessMarkdown(chapter.content);
                    let renderedHTML = marked.parse(processedMD);
                    renderedHTML = postProcessHTML(renderedHTML);
                    
                    const container = document.getElementById('readerContent');
                    container.innerHTML = renderedHTML;
                    
                    // DOM Post-processing to style headings
                    container.querySelectorAll('h2').forEach(h2 => {{
                        const text = h2.textContent;
                        if (text.includes('ઉદાહરણ')) {{
                            h2.style.borderColor = 'var(--box-example-border)';
                            h2.style.color = 'var(--box-example-text)';
                            h2.classList.add('example-header');
                        }} else if (text.includes('સ્વાધ્યાય')) {{
                            h2.style.borderColor = 'var(--primary)';
                            h2.style.color = 'var(--primary)';
                            h2.classList.add('swadhyaya-header');
                        }}
                    }});
                    
                    container.querySelectorAll('h3').forEach(h3 => {{
                        const text = h3.textContent;
                        if (text.includes('પ્રશ્ન')) {{
                            h3.style.color = 'var(--primary)';
                            h3.style.fontWeight = '600';
                            h3.style.marginTop = '1.5rem';
                        }}
                    }});
                    
                    // Trigger MathJax typeset
                    if (window.MathJax && MathJax.typesetPromise) {{
                        MathJax.typesetPromise([container])
                            .then(() => {{
                                loader.style.display = 'none';
                            }})
                            .catch((err) => {{
                                console.error("MathJax typesetting failed: ", err);
                                loader.style.display = 'none';
                            }});
                    }} else {{
                        loader.style.display = 'none';
                    }}
                    
                    // Reset scroll position
                    document.getElementById('documentPane').scrollTop = 0;
                }} catch (e) {{
                    console.error("Failed parsing markdown: ", e);
                    loader.style.display = 'none';
                }}
            }}, 50);
        }}
        
        function setupEventListeners() {{
            // Search filter
            document.getElementById('searchInput').addEventListener('input', (e) => {{
                const query = e.target.value.toLowerCase();
                const items = document.querySelectorAll('.chapter-item');
                
                items.forEach(item => {{
                    const titleText = item.querySelector('.chapter-title').textContent.toLowerCase();
                    const numText = item.querySelector('.chapter-num').textContent.toLowerCase();
                    if (titleText.includes(query) || numText.includes(query)) {{
                        item.style.display = 'flex';
                    }} else {{
                        item.style.display = 'none';
                    }}
                }});
            }});
            
            // Font controls
            document.getElementById('btnFontInc').addEventListener('click', () => {{
                contentFontSize = Math.min(contentFontSize + 0.05, 1.5);
                document.getElementById('readerContent').style.setProperty('--content-font-size', `${{contentFontSize}}rem`);
            }});
            
            document.getElementById('btnFontDec').addEventListener('click', () => {{
                contentFontSize = Math.max(contentFontSize - 0.05, 0.85);
                document.getElementById('readerContent').style.setProperty('--content-font-size', `${{contentFontSize}}rem`);
            }});
            
            // Theme controls
            document.querySelectorAll('.btn-theme').forEach(btn => {{
                btn.addEventListener('click', () => {{
                    document.querySelectorAll('.btn-theme').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    
                    const themeVal = btn.dataset.themeVal;
                    document.body.setAttribute('data-theme', themeVal);
                }});
            }});
            
            // Mobile menu toggle
            document.getElementById('menuToggleBtn').addEventListener('click', () => {{
                document.getElementById('sidebar').classList.toggle('open');
            }});
            
            // Print action
            document.getElementById('btnPrint').addEventListener('click', () => {{
                window.print();
            }});
        }}
    </script>
</body>
</html>
"""

    # Save compiler output
    output_html_path = "index.html"
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"\nCompilation finished successfully! Generated: {output_html_path}")

if __name__ == "__main__":
    main()
