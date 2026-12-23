from django.core.paginator import Paginator


def paginate_items(request, items, items_per_page=12):
    paginator = Paginator(items, items_per_page)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
