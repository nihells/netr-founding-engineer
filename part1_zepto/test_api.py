import json
from datetime import datetime, timezone
from pathlib import Path

import httpx


BASE_URL = (
    "https://bff-gateway.zepto.com"
    "/search-federator-service/api/v1/search"
)

OUTPUT_DIR = (
    Path(__file__).resolve().parent
    / "direct_api_diagnostics"
)

PARAMS = {
    "query": "Protein bar",
    "mode": "AUTOSUGGEST",
    "pageNumber": 0,
}

HEADERS = {
    "accept": "application/json",
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Testing Zepto direct search endpoint...")
    print("Method: GET")
    print("Endpoint:", BASE_URL)

    try:
        with httpx.Client(
            timeout=30.0,
            follow_redirects=False,
        ) as client:

            response = client.get(
                BASE_URL,
                params=PARAMS,
                headers=HEADERS,
            )

        captured_at = datetime.now(timezone.utc)

        waf_action = response.headers.get(
            "x-amzn-waf-action"
        )

        diagnostic = {
            "captured_at": captured_at.isoformat(),
            "status_code": response.status_code,
            "content_type": response.headers.get(
                "content-type"
            ),
            "waf_action": waf_action,
            "server": response.headers.get("server"),
            "retry_after": response.headers.get(
                "retry-after"
            ),
            "response_bytes": len(response.content),
            "valid_product_response": False,
        }

        print("Status code:", response.status_code)
        print("Content type:", diagnostic["content_type"])
        print("WAF action:", waf_action)
        print("Response size:", len(response.content))

        if waf_action or response.status_code in (
            202, 401, 403, 429
        ):
            print(
                "Access restriction detected. "
                "Stopping without retries."
            )

        elif response.status_code == 200:
            try:
                data = response.json()

                if (
                    isinstance(data, dict)
                    and isinstance(data.get("layout"), list)
                    and data.get("currentPage") == 0
                    and data.get("isProductGridEnabled") is True
                ):
                    diagnostic["valid_product_response"] = True

                    diagnostic["current_page"] = data.get(
                        "currentPage"
                    )

                    diagnostic["page_product_count"] = data.get(
                        "pageProductCount"
                    )

                    diagnostic["total_product_count"] = data.get(
                        "totalProductCount"
                    )

                    print("Product response detected.")
                    print(
                        "Location and product records "
                        "still require verification."
                    )

                else:
                    print("Unexpected response structure.")

            except ValueError:
                print("Response is not valid JSON.")

        else:
            print("Request was unsuccessful.")

        filename = (
            captured_at.strftime("%Y%m%d_%H%M%S_%f")
            + "_diagnostic.json"
        )

        output_file = OUTPUT_DIR / filename

        output_file.write_text(
            json.dumps(diagnostic, indent=2),
            encoding="utf-8",
        )

        print("Diagnostic saved:", output_file)
        print("Existing collected data unchanged.")

    except httpx.RequestError as exc:
        print("Network error:", type(exc).__name__)


if __name__ == "__main__":
    main()