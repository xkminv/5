from django import template
register = template.Library()
@register.filter()
def censor(value):
    if not isinstance(value, str): return value
    for word in ['редиска', 'дурак']:
        censored = word[0] + '*' * (len(word) - 1)
        value = value.replace(word.lower(), censored)
        value = value.replace(word.capitalize(), censored.capitalize())
    return value
