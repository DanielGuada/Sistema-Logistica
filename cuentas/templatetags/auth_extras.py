from django import template

register = template.Library()

@register.filter(name='has_group')
def has_group(user, group_name: str) -> bool:
    """
    Uso en template: {% if user|has_group:"Cliente" %} ... {% endif %}
    """
    try:
        return user.is_authenticated and user.groups.filter(name=group_name).exists()
    except Exception:
        return False

@register.filter(name='in_any_group')
def in_any_group(user, groups_csv: str) -> bool:
    """
    Uso en template: {% if user|in_any_group:"Administrador,Staff" %} ... {% endif %}
    """
    try:
        if not user.is_authenticated:
            return False
        names = [n.strip() for n in groups_csv.split(',')]
        return user.groups.filter(name__in=names).exists() or user.is_staff or user.is_superuser
    except Exception:
        return False