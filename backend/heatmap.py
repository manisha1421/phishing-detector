SUSPICIOUS_PATTERNS = {
    'login': '#FF4444',
    'secure': '#FF6600',
    'verify': '#FF6600',
    'account': '#FF8800',
    'password': '#FF4444',
    'free': '#FFaa00',
    'prize': '#FF4444',
    'update': '#FF8800',
    'confirm': '#FF8800',
    'banking': '#FF4444',
    'signin': '#FF6600',
    '@': '#FF4444',
    '%': '#FF8800',
}

def generate_heatmap_data(url):
    colors = ['#00CC66'] * len(url)
    url_lower = url.lower()

    for pattern, color in SUSPICIOUS_PATTERNS.items():
        if len(pattern) > 1:
            idx = url_lower.find(pattern)
            while idx != -1:
                for j in range(idx, min(idx + len(pattern), len(url))):
                    colors[j] = color
                idx = url_lower.find(pattern, idx + 1)

    for i, ch in enumerate(url):
        if ch in '@%?=&':
            colors[i] = '#FF8800'

    if not url:
        return []

    segments = []
    current_color = colors[0]
    current_text = url[0]

    for i in range(1, len(url)):
        if colors[i] == current_color:
            current_text += url[i]
        else:
            segments.append({'text': current_text, 'color': current_color})
            current_color = colors[i]
            current_text = url[i]
    segments.append({'text': current_text, 'color': current_color})

    return segments


def get_risk_level(probability):
    if probability < 0.3:
        return 'LOW', '#00CC66'
    elif probability < 0.6:
        return 'MEDIUM', '#FFaa00'
    else:
        return 'HIGH', '#FF4444'