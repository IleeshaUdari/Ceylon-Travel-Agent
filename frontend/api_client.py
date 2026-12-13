import os
from typing import Any, Dict, List, Optional, Tuple
import requests


class TravelAPIClient:
    """Thin HTTP client connecting the Streamlit frontend to the FastAPI Travel_API backend."""

    def __init__(self, base_url: Optional[str] = None, timeout: float = 30.0):
        self.base_url = (base_url or os.getenv("TRAVEL_API_URL", "http://127.0.0.1:8000")).rstrip("/")
        self.timeout = timeout

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
    ) -> Tuple[bool, Any, Optional[str]]:
        url = f"{self.base_url}{path}"
        try:
            resp = requests.request(
                method=method,
                url=url,
                params=params,
                json=json_body,
                timeout=self.timeout,
            )
            if 200 <= resp.status_code < 300:
                return True, resp.json(), None
            try:
                detail = resp.json().get("detail", resp.text)
            except Exception:
                detail = resp.text
            return False, None, f"HTTP {resp.status_code}: {detail}"
        except requests.RequestException as exc:
            return False, None, f"Connection error: {exc}"

    def health(self) -> Tuple[bool, Any, Optional[str]]:
        return self._request("GET", "/health")

    def get_destinations(self, **filters: Any) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        clean_params = {k: v for k, v in filters.items() if v is not None and v != ""}
        return self._request("GET", "/destinations", params=clean_params)

    def create_destination(self, payload: Dict[str, Any]) -> Tuple[bool, Any, Optional[str]]:
        return self._request("POST", "/destinations", json_body=payload)

    def update_destination(self, dest_id: int, payload: Dict[str, Any]) -> Tuple[bool, Any, Optional[str]]:
        return self._request("PUT", f"/destinations/{dest_id}", json_body=payload)

    def delete_destination(self, dest_id: int) -> Tuple[bool, Any, Optional[str]]:
        return self._request("DELETE", f"/destinations/{dest_id}")

    def get_travelers(self) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        return self._request("GET", "/travelers")

    def create_traveler(self, payload: Dict[str, Any]) -> Tuple[bool, Any, Optional[str]]:
        return self._request("POST", "/travelers", json_body=payload)

    def update_traveler(self, user_id: str, payload: Dict[str, Any]) -> Tuple[bool, Any, Optional[str]]:
        return self._request("PUT", f"/travelers/{user_id}", json_body=payload)

    def delete_traveler(self, user_id: str) -> Tuple[bool, Any, Optional[str]]:
        return self._request("DELETE", f"/travelers/{user_id}")

    def get_weather(self) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        return self._request("GET", "/weather")

    def get_trains(self) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        return self._request("GET", "/trains")

    def search_train(self, origin: str, destination: str) -> Tuple[bool, Any, Optional[str]]:
        return self._request(
            "GET",
            "/trains/search",
            params={"origin": origin, "destination": destination},
        )

    def plan_trip(
        self, user_id: str, question: str, thread_id: str, mode: str = "auto"
    ) -> Tuple[bool, Any, Optional[str]]:
        return self._request(
            "POST",
            "/agent/plan",
            json_body={
                "user_id": user_id,
                "question": question,
                "thread_id": thread_id,
                "mode": mode,
            },
        )

    def get_history(self, thread_id: str) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        return self._request("GET", f"/agent/history/{thread_id}")

    def clear_history(self, thread_id: str) -> Tuple[bool, Any, Optional[str]]:
        return self._request("DELETE", f"/agent/history/{thread_id}")
