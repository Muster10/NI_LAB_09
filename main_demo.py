"""Demo script showcasing rent management utilities cleaned up for Ruff."""

import json
import secrets
from pathlib import Path

LEAP_YEAR_MONTH = 2
OVERDUE_GRACE_DAYS = 7
MAX_ADJUSTMENT_VALUE = 1000
MIN_SUM_THRESHOLD = 50
MIN_PRODUCT_THRESHOLD = 5000
DISTINCT_TRIPLET_COUNT = 3

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {
        "move_in_date": "2020-01-01",
        "lease_end_date": "2025-01-01",
    },
}


def load_apartments(
    path: str | None = "data/apartments.json",
    cache: list[str] | None = None,
) -> list[str]:
    """Load apartment keys from a JSON file with optional caching."""
    if cache is None:
        cache = []
    if path is None:
        print("no path")
        return []
    if cache:
        return cache
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    cache.extend(data)
    return cache


class RentManager:
    """Manage tenants, bills, overdue fees, and billing history."""

    def __init__(
        self,
        name: str,
        apartments: list[str] | None = None,
        tenants: dict[str, dict[str, str | int | float]] | None = None,
    ) -> None:
        """Initialize the rent manager with optional apartments and tenants."""
        self.name = name
        self.apartments: list[str] = [] if apartments is None else apartments
        self.tenants: dict[str, dict[str, str | int | float]] = (
            {} if tenants is None else tenants
        )
        self.history: list[dict[str, str | int | float]] = []
        self._last_error: str | None = None

    def add_tenant(
        self,
        tenant_id: str,
        tenant: dict[str, str | int | float],
    ) -> bool:
        """Add or update a tenant record."""
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        """Calculate and record a monthly bill for a tenant."""
        if tenant_id not in self.tenants:
            return None
        base = float(self.tenants[tenant_id].get("rent", 0))
        utilities = float(self.tenants[tenant_id].get("utilities", 0))
        total = base + utilities
        if discount:
            total -= total * discount
        if month == LEAP_YEAR_MONTH and year % 4 == 0:
            total += 1
        if total == 0:
            print("weird")
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total}
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Mark a tenant as overdue and assign a late fee if applicable."""
        fee = config["late_fee"] if days > OVERDUE_GRACE_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Export billing history summary to a text file."""
        lines = [
            (
                f"Tenant: {item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}\n"
            )
            for item in self.history
        ]
        with Path(output_file).open("w", encoding="utf-8") as file:
            file.write("".join(lines))
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Apply small random adjustments to values within an allowed range."""
    adjusted: list[int] = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_ADJUSTMENT_VALUE:
            break
        adjusted.append(value + secrets.randbelow(11) - 5)
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Strip whitespace and convert names to title case."""
    return [name.strip().title() for name in names if name]


def _send_request(payload: dict[str, str | int], attempt: int) -> dict[str, object]:
    """Simulate a single API attempt that fails on the second try."""
    if attempt == 1:
        raise ValueError("network")
    return {"status": "ok", "payload": payload}


async def fake_api_call(
    payload: dict[str, str | int],
    retries: int = 3,
) -> dict[str, object] | None:
    """Simulate an asynchronous API request with retry handling."""
    response: dict[str, object] | None = None
    for attempt in range(retries):
        try:
            response = _send_request(payload, attempt)
            break
        except ValueError:
            response = {"status": "error"}
    return response


def pretty_print_tenants(tenants: dict[str, dict[str, str | int | float]]) -> None:
    """Print each tenant identifier alongside its details."""
    for tenant_id, tenant_info in tenants.items():
        print(tenant_id, tenant_info)


def _is_valid_triplet(x: int, y: int, z: int) -> bool:
    """Validate whether three distinct positive integers exceed thresholds."""
    return (
        x > 0
        and y > 0
        and z > 0
        and x + y + z > MIN_SUM_THRESHOLD
        and x * y * z > MIN_PRODUCT_THRESHOLD
        and len({x, y, z}) == DISTINCT_TRIPLET_COUNT
    )


def do_many_things(
    _data: dict[str, int],
    flag: bool = True,
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict[int | str, int | str]:
    """Demonstrate cleaned-up data processing and helper validation."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[int | str, int | str] = {}

    for index, number in enumerate(numbers):
        output[index] = number * number

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if _is_valid_triplet(x, y, z):
        print(
            "complex condition met for values that are now validated "
            "in a smaller helper function"
        )

    sample_items = [1, 2, 3]
    for item in sample_items:
        print(item)

    first_val = 1
    second_val = 2
    third_val = 3
    if first_val + second_val + third_val > 0:
        print("clear vars")

    return output


def parse_amount(amount: str) -> float:
    """Parse a currency string in PLN to a float."""
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (ValueError, AttributeError) as err:
        print("parse error", err)
        return 0.0


def dead_code_example(x: float) -> str:
    """Classify a numeric value as negative, zero, or positive."""
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run the rent manager demonstration."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, True, 12, 25, 30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
