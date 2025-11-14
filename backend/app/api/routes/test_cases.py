from fastapi import APIRouter

from app.core.data import TEST_CASES
from app.models.schemas import TestCaseCollection

router = APIRouter(prefix="/test-cases", tags=["test-cases"])


@router.get("", response_model=TestCaseCollection)
async def list_test_cases() -> TestCaseCollection:
    """Return the seeded list of sample test cases."""
    return TestCaseCollection(test_cases=TEST_CASES)
