class QueryParamValidationMixin:
    """
    Mixin to validate query parameters using a specified serializer.
    If invalid, a 400 response with errors is returned.
    """
    # Define the serializer class to use for validating query parameters
    query_serializer_class = None  # Must be set in the view

    def get_query_serializer(self):
        """
        Returns an instance of the query parameter serializer.
        """
        if self.query_serializer_class is None:
            raise NotImplementedError(
                f"{self.__class__.__name__} requires `query_serializer_class` to be set."
            )
        return self.query_serializer_class(data=self.request.query_params)

    def validate_query_params(self):
        """
        Validates the query parameters using the serializer.
        Raises ValidationError if invalid.
        """
        serializer = self.get_query_serializer()
        serializer.is_valid(raise_exception=True)
        self.validated_query_params = serializer.validated_data

    def initial(self, request, *args, **kwargs):
        """
        Overrides the initial method to include query parameter validation.
        """
        super().initial(request, *args, **kwargs)
        self.validate_query_params()
        request.validated_query_params = self.validated_query_params
