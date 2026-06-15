"""
SVG иконки погоды.
Встраиваем прямо в код, не нужны файлы.
"""

# Можно заменить на QSvgWidget при наличии PySide6.Svg
# Пока используем emoji как fallback

SVG_SUN = """
<<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
    <circle cx="32" cy="32" r="14" fill="#FFD700"/>
    <g stroke="#FFD700" stroke-width="3" stroke-linecap="round">
        <line x1="32" y1="4" x2="32" y2="12"/>
        <line x1="32" y1="52" x2="32" y2="60"/>
        <line x1="4" y1="32" x2="12" y2="32"/>
        <line x1="52" y1="32" x2="60" y2="32"/>
        <line x1="12.2" y1="12.2" x2="17.8" y2="17.8"/>
        <line x1="46.2" y1="46.2" x2="51.8" y2="51.8"/>
        <line x1="12.2" y1="51.8" x2="17.8" y2="46.2"/>
        <line x1="46.2" y1="17.8" x2="51.8" y2="12.2"/>
    </g>
</svg>
"""

SVG_CLOUD = """
<<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
    <path d="M16 40 Q16 28 28 28 Q32 16 44 20 Q56 16 56 32 Q64 32 64 44 Q64 56 52 56 L20 56 Q8 56 8 44 Q8 36 16 40" 
          fill="white" opacity="0.8"/>
</svg>
"""

# Использование: сохранить во временный файл и загрузить через QSvgWidget
# Или использовать QPainter для отрисовки напрямую