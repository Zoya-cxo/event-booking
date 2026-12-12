"""Filters for searching events."""

from datetime import datetime, time, timedelta, timezone as dt_timezone

import django_filters

from .models import Event


class EventFilter(django_filters.FilterSet):
    """Optional, combinable filters for GET /api/events/search.

    Text filters ignore case. Prices are in paise and both ends are
    inclusive. The date range is in whole UTC days, both ends inclusive.
    """

    name = django_filters.CharFilter(lookup_expr="icontains")
    venue = django_filters.CharFilter(lookup_expr="icontains")
    category = django_filters.CharFilter(lookup_expr="iexact")
    min_price = django_filters.NumberFilter(field_name="price_paise", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price_paise", lookup_expr="lte")
    date_from = django_filters.DateFilter(method="filter_date_from")
    date_to = django_filters.DateFilter(method="filter_date_to")

    class Meta:
        model = Event
        fields = []

    @staticmethod
    def _start_of_day(day):
        return datetime.combine(day, time.min, tzinfo=dt_timezone.utc)

    def filter_date_from(self, queryset, name, value):
        return queryset.filter(starts_at__gte=self._start_of_day(value))

    def filter_date_to(self, queryset, name, value):
        # Up to, but not including, the start of the next day.
        return queryset.filter(starts_at__lt=self._start_of_day(value) + timedelta(days=1))
