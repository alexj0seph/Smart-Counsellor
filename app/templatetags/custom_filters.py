from django import template

register = template.Library()


@register.filter
def split_to_list(value, separator=","):
    """
    Split a comma-separated string into a list that can be iterated
    over in templates.
    """
    if not value:
        return []

    if isinstance(value, (list, tuple)):
        return value

    return [
        item.strip()
        for item in str(value).split(separator)
        if str(item).strip()
    ]


@register.filter
def get_item(mapping, key):
    """
    Safely get an item from a dict-like object in templates.
    Returns an empty list if the key is missing to keep the
    'in' checks in templates simple.
    """
    try:
        return mapping.get(key, [])
    except AttributeError:
        return []

