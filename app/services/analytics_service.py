class AnalyticsService:

    CACHE_KEY = "analytics"

    def __init__(self, repository, cache=None):
        self._repository = repository
        self._cache = cache

    def get_analytics(self):
        if self._cache is not None:
            cached = self._cache.get(self.CACHE_KEY)

            if cached is not None:
                return cached

        results = self._repository.get()

        if results is not None and self._cache is not None:
            self._cache.set(self.CACHE_KEY, results)

        return results