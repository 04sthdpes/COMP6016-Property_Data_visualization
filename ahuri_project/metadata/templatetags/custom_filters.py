from django import template
register = template.Library()

print("custom_filters LOADED")  # ← Add this line

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key, [])