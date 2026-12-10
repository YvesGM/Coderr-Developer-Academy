"""Page-number pagination used by the Academy frontend."""
from rest_framework.pagination import PageNumberPagination


class OfferPagination(PageNumberPagination):
    """Default to the six results specified in config.js."""

    page_size = 6
    page_size_query_param = "page_size"
