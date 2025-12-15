import time
import requests
from typing import Optional, Dict, Any

from .config import BASE_URL


class PulpoClient:
    """
    PulpoClient is a thin HTTP client wrapper around the Pulpo API.

    It manages:
    - Base URL configuration
    - Authentication via Bearer token
    - A persistent requests.Session for connection reuse

    The client exposes low-level HTTP helpers (get/post) and
    higher-level convenience methods for common inventory operations.
    """

    def __init__(self, token: Optional[str] = None):
        """
        Initialize the PulpoClient.

        Args:
            token: Optional bearer token used for authentication. If provided,
                   it is automatically added to the session headers.
        """
        self.base_url = BASE_URL
        self.token = token
        self.session = requests.Session()
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})

    def set_token(self, token: str):
        """
        Set or update the bearer token used for authentication.

        This updates the Authorization header on the underlying session.

        Args:
            token: Bearer token string.
        """
        self.token = token
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def post(self, path: str, json: Optional[Dict[str, Any]] = None) -> requests.Response:
        """
        Perform an HTTP POST request against the Pulpo API.

        Args:
            path: API path (appended to BASE_URL).
            json: Optional JSON payload to send in the request body.

        Returns:
            requests.Response: The HTTP response object.

        Raises:
            requests.HTTPError: If the response status code indicates an error.
        """
        url = f"{self.base_url}{path}"
        r = self.session.post(url, json=json)
        r.raise_for_status()
        return r

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        """
        Perform an HTTP GET request against the Pulpo API.

        Args:
            path: API path (appended to BASE_URL).
            params: Optional query string parameters.

        Returns:
            requests.Response: The HTTP response object.

        Raises:
            requests.HTTPError: If the response status code indicates an error.
        """
        url = f"{self.base_url}{path}"
        r = self.session.get(url, params=params)
        r.raise_for_status()
        return r

    # High-level helpers
    def auth(self, grant_type: str, username: str, password: str, scope: str) -> Dict[str, Any]:
        """
        Authenticate a user and obtain an access token.

        Args:
            grant_type: OAuth grant type (e.g. "password").
            username: User identifier.
            password: User password.
            scope: Optional authentication scope (default: "default").

        Returns:
            Parsed JSON response containing authentication data (e.g. token).
        """
        payload = {"grant_type": grant_type, "username": username, "password": password, "scope": scope}
        r = self.post("/auth", json=payload)
        return r.json()

    def add_stock(self, quantity: int, location_id: int, product_id: int, batch_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Add stock to a specific location.

        Args:
            quantity: Quantity of stock to add.
            location_id: Target location identifier.
            product_id: Product identifier.
            batch_id: Optional batch identifier.

        Returns:
            Parsed JSON response or a simple status dictionary if no content
            is returned by the API.
        """
        payload = {
            "quantity": quantity,
            "location_id": location_id,
            "product_id": product_id,
        }
        if batch_id is not None:
            payload["batch_id"] = batch_id
        r = self.post("/inventory/stocks/add", json=payload)
        return r.json() if r.content else {"status": "ok"}

    def correct_stock(self, stock_correction_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Correct stock quantities based on a correction request.

        Args:
            stock_correction_request: Dictionary describing the stock correction
                                      operation as expected by the API.

        Returns:
            Parsed JSON response from the API.
        """
        r = self.post("/inventory/stocks/correct", json=stock_correction_request)
        return r.json()

    def move_stock(self, origin_location_id: int, destination_location_id: int, quantity: int) -> Dict[str, Any]:
        """
        Move stock from one location to another.

        Args:
            origin_location_id: Source location identifier.
            destination_location_id: Destination location identifier.
            quantity: Quantity of stock to move.

        Returns:
            Parsed JSON response or a simple status dictionary if no content
            is returned by the API.
        """
        payload = {
            "origin_location_id": origin_location_id,
            "destination_location_id": destination_location_id,
            "quantity": quantity,
        }
        r = self.post("/inventory/stocks/move", json=payload)
        return r.json() if r.content else {"status": "ok"}

    def get_thresholds(self, product_id: Optional[int] = None, location_id: Optional[int] = None, limit: Optional[int] = None, offset: Optional[int] = None, search: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve stock threshold configurations.

        Args:
            product_id: Optional product filter.
            location_id: Optional location filter.
            limit: Optional pagination limit.
            offset: Optional pagination offset.
            search: Optional search string.

        Returns:
            Parsed JSON response containing threshold data.
        """
        params = {}
        if product_id is not None:
            params["product_id"] = product_id
        if location_id is not None:
            params["location_id"] = location_id
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        if search is not None:
            params["__search"] = search
        r = self.get("/inventory/stocks/thresholds", params=params)
        return r.json()

    def get_count(self, product_id: Optional[int] = None, location_id: Optional[int] = None, zone_id: Optional[int] = None, location_type_id: Optional[int] = None, stock_state_id: Optional[int] = None, batch_id: Optional[int] = None, limit: Optional[int] = None, offset: Optional[int] = None) -> Dict[str, Any]:
        """
        Retrieve stock counts with optional filtering.

        Args:
            product_id: Optional product filter.
            location_id: Optional location filter.
            zone_id: Optional zone filter.
            location_type_id: Optional location type filter.
            stock_state_id: Optional stock state filter.
            batch_id: Optional batch filter.
            limit: Optional pagination limit.
            offset: Optional pagination offset.

        Returns:
            Parsed JSON response containing stock count data.
        """
        params = {}
        if product_id is not None:
            params["product_id"] = product_id
        if location_id is not None:
            params["location_id"] = location_id
        if zone_id is not None:
            params["zone_id"] = zone_id
        if location_type_id is not None:
            params["location_type_id"] = location_type_id
        if stock_state_id is not None:
            params["stock_state_id"] = stock_state_id
        if batch_id is not None:
            params["batch_id"] = batch_id
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        r = self.get("/inventory/stocks/count", params=params)
        return r.json()
