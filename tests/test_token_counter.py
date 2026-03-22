from unittest.mock import MagicMock, patch
from agent_cost_check.token_counter import count_tokens


def test_returns_none_when_no_sample_input():
    assert count_tokens(None) is None


def test_calls_anthropic_token_counting_api(mocker):
    mock_client = MagicMock()
    mock_client.beta.messages.count_tokens.return_value = MagicMock(input_tokens=42)
    mocker.patch("agent_cost_check.token_counter._get_client", return_value=mock_client)

    result = count_tokens("hello world")

    assert result == 42
    mock_client.beta.messages.count_tokens.assert_called_once()


def test_passes_text_as_user_message(mocker):
    mock_client = MagicMock()
    mock_client.beta.messages.count_tokens.return_value = MagicMock(input_tokens=10)
    mocker.patch("agent_cost_check.token_counter._get_client", return_value=mock_client)

    count_tokens("some text")

    call_kwargs = mock_client.beta.messages.count_tokens.call_args
    messages = call_kwargs.kwargs.get("messages") or call_kwargs.args[0]
    assert any("some text" in str(m) for m in messages)
