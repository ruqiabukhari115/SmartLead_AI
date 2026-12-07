
from unittest.mock import patch, Mock

from groq import APIConnectionError

from python.ai_qualification import request_ai_with_retry


def test_retry_success_after_temporary_failure():

    successful_response = Mock()

    with patch(
        "python.ai_qualification.client.chat.completions.create",
        side_effect=[
            APIConnectionError(request=Mock()),
            successful_response
        ]
    ) as mock_request:

        with patch("python.ai_qualification.time.sleep") as mock_sleep:

            result = request_ai_with_retry(
                messages=[{"role": "user", "content": "Test"}]
            )

    assert result == successful_response
    assert mock_request.call_count == 2
    mock_sleep.assert_called_once_with(2)

    print("TEST 1 PASSED: Retry succeeded after temporary failure.")


def test_retry_stops_after_max_attempts():

    with patch(
        "python.ai_qualification.client.chat.completions.create",
        side_effect=APIConnectionError(request=Mock())
    ) as mock_request:

        with patch("python.ai_qualification.time.sleep") as mock_sleep:

            try:
                request_ai_with_retry(
                    messages=[{"role": "user", "content": "Test"}]
                )

            except APIConnectionError:
                pass

            else:
                raise AssertionError(
                    "Expected APIConnectionError was not raised."
                )

    assert mock_request.call_count == 3
    assert mock_sleep.call_count == 2

    print("TEST 2 PASSED: Retry stopped after three attempts.")


if __name__ == "__main__":
    test_retry_success_after_temporary_failure()
    test_retry_stops_after_max_attempts()

    print("\nAll AI retry tests passed.")
