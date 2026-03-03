import re
import math
from urllib.parse import urlparse

def get_entropy(string):
    prob = [float(string.count(c)) / len(string) for c in set(string)]
    return -sum(p * math.log2(p) for p in prob if p > 0)

def extract_features(url):
    parsed = urlparse(url)
    domain = parsed.netloc
    path = parsed.path
    full = url

    features = {}

    features['url_length'] = len(full)
    features['domain_length'] = len(domain)
    features['path_length'] = len(path)

    features['num_dots'] = full.count('.')
    features['num_hyphens'] = full.count('-')
    features['num_underscores'] = full.count('_')
    features['num_slashes'] = full.count('/')
    features['num_at'] = full.count('@')
    features['num_question'] = full.count('?')
    features['num_equals'] = full.count('=')
    features['num_ampersand'] = full.count('&')
    features['num_percent'] = full.count('%')
    features['num_digits'] = sum(c.isdigit() for c in full)

    features['url_entropy'] = get_entropy(full)
    features['domain_entropy'] = get_entropy(domain) if domain else 0

    suspicious_words = ['login', 'secure', 'verify', 'account', 'update',
                        'banking', 'confirm', 'password', 'ebayisapi', 'webscr',
                        'signin', 'free', 'prize', 'click', 'lucky']
    for word in suspicious_words:
        features[f'has_{word}'] = 1 if word in full.lower() else 0

    features['has_ip'] = 1 if re.match(r'\d+\.\d+\.\d+\.\d+', domain) else 0
    features['is_https'] = 1 if parsed.scheme == 'https' else 0
    features['num_subdomains'] = len(domain.split('.')) - 2 if domain else 0

    suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top']
    features['suspicious_tld'] = 1 if any(full.lower().endswith(t) for t in suspicious_tlds) else 0

    legit_domains = ['google', 'facebook', 'paypal', 'amazon', 'microsoft',
                     'apple', 'netflix', 'instagram', 'twitter', 'linkedin']
    features['typosquat_risk'] = 0
    for brand in legit_domains:
        if brand in domain.lower() and not domain.lower().endswith('.com'):
            features['typosquat_risk'] = 1
            break

    return features