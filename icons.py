"""
Custom SVG icons for the application.
No OS default icons are used - all icons are rendered from SVG data.
"""
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt6.QtCore import QSize, Qt, QRectF
from PyQt6.QtSvg import QSvgRenderer

# SVG icon data
ICONS_SVG = {
    "app": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
        <rect x="4" y="8" width="56" height="48" rx="6" fill="#4a90d9" stroke="#2c5f8a" stroke-width="2"/>
        <rect x="10" y="14" width="44" height="8" rx="2" fill="#fff" opacity="0.9"/>
        <rect x="10" y="26" width="20" height="4" rx="1" fill="#fff" opacity="0.6"/>
        <rect x="10" y="34" width="44" height="4" rx="1" fill="#fff" opacity="0.4"/>
        <rect x="10" y="42" width="44" height="4" rx="1" fill="#fff" opacity="0.4"/>
        <rect x="10" y="50" width="30" height="4" rx="1" fill="#fff" opacity="0.4"/>
        <circle cx="48" cy="28" r="8" fill="#5cb85c" stroke="#fff" stroke-width="1.5"/>
        <path d="M44 28h8M48 24v8" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
    </svg>""",

    "add": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" fill="#5cb85c"/>
        <path d="M8 12h8M12 8v8" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",

    "delete": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" fill="#d9534f"/>
        <path d="M8 8l8 8M16 8l-8 8" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",

    "search": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="10" cy="10" r="7" fill="none" stroke="#4a90d9" stroke-width="2.5"/>
        <path d="M15 15l5 5" stroke="#4a90d9" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",

    "clear": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" fill="#f0ad4e"/>
        <path d="M8 12h8" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",

    "refresh": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path d="M4 12a8 8 0 0114-5.3V4" fill="none" stroke="#4a90d9" stroke-width="2.5" stroke-linecap="round"/>
        <path d="M20 12a8 8 0 01-14 5.3V20" fill="none" stroke="#4a90d9" stroke-width="2.5" stroke-linecap="round"/>
        <path d="M18 4l0 4-4 0" fill="none" stroke="#4a90d9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M6 20l0-4 4 0" fill="none" stroke="#4a90d9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",

    "student": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="12" cy="8" r="4" fill="#4a90d9"/>
        <path d="M4 20c0-4 4-7 8-7s8 3 8 7" fill="#4a90d9"/>
    </svg>""",

    "tree": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <rect x="8" y="2" width="8" height="5" rx="1.5" fill="#4a90d9" stroke="#2c5f8a" stroke-width="0.5"/>
        <rect x="2" y="12" width="8" height="5" rx="1.5" fill="#5cb85c" stroke="#3d8b3d" stroke-width="0.5"/>
        <rect x="14" y="12" width="8" height="5" rx="1.5" fill="#5cb85c" stroke="#3d8b3d" stroke-width="0.5"/>
        <path d="M8 7l-2 5M16 7l2 5" stroke="#666" stroke-width="1.5"/>
    </svg>""",

    "table": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <rect x="3" y="3" width="18" height="18" rx="2" fill="none" stroke="#4a90d9" stroke-width="2"/>
        <path d="M3 9h18M3 15h18M9 3v18" stroke="#4a90d9" stroke-width="1.5"/>
    </svg>""",

    "info": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" fill="#5bc0de"/>
        <path d="M12 7v0M12 11v6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",

    "edit": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" fill="#4a90d9"/>
        <path d="M8 16l1-4 7-7 3 3-7 7-4 1z" fill="#fff"/>
        <path d="M14 7l3 3" stroke="#4a90d9" stroke-width="1" stroke-linecap="round"/>
    </svg>""",

    "sample": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <rect x="3" y="3" width="18" height="18" rx="3" fill="#9b59b6"/>
        <path d="M7 8h10M7 12h10M7 16h6" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
    </svg>""",
}


def get_icon(name, size=24):
    """Create a QIcon from SVG data."""
    if name not in ICONS_SVG:
        # Return a simple colored square as fallback
        pixmap = QPixmap(size, size)
        pixmap.fill(QColor("#4a90d9"))
        return QIcon(pixmap)

    svg_data = ICONS_SVG[name].encode('utf-8')
    renderer = QSvgRenderer(svg_data)

    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()

    return QIcon(pixmap)


def get_app_icon():
    """Get the application icon in multiple sizes."""
    icon = QIcon()
    for s in [16, 24, 32, 48, 64]:
        svg_data = ICONS_SVG["app"].encode('utf-8')
        renderer = QSvgRenderer(svg_data)
        pixmap = QPixmap(s, s)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter, QRectF(0, 0, s, s))
        painter.end()
        icon.addPixmap(pixmap)
    return icon
