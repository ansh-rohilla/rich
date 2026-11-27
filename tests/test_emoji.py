import pytest

from rich.emoji import Emoji, NoEmoji

from .render import render


def test_no_emoji():
    with pytest.raises(NoEmoji):
        Emoji("ambivalent_bunny")


def test_str_repr():
    assert str(Emoji("pile_of_poo")) == "💩"
    assert repr(Emoji("pile_of_poo")) == "<emoji 'pile_of_poo'>"


def test_replace():
    assert Emoji.replace("my code is :pile_of_poo:") == "my code is 💩"


def test_render():
    render_result = render(Emoji("pile_of_poo"))
    assert render_result == "💩"


def test_variant():
    print(repr(Emoji.replace(":warning:")))
    assert Emoji.replace(":warning:") == "⚠"
    assert Emoji.replace(":warning-text:") == "⚠" + "\ufe0e"
    assert Emoji.replace(":warning-emoji:") == "⚠" + "\ufe0f"
    assert Emoji.replace(":warning-foo:") == ":warning-foo:"


def test_variant_non_default():
    render_result = render(Emoji("warning", variant="emoji"))
    assert render_result == "⚠" + "\ufe0f"


def test_replace_skips_when_no_colon(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    from rich._emoji_replace import _emoji_replace
    from rich.markup import render as render_markup

    calls: list[str] = []

    def fail_if_called(repl, text: str) -> str:
        calls.append(text)
        return text

    assert (
        _emoji_replace(
            "plain text without colons",
            default_variant="emoji",
            _emoji_sub=fail_if_called,
        )
        == "plain text without colons"
    )
    assert calls == []

    assert (
        _emoji_replace(
            "has :colon",
            _emoji_sub=fail_if_called,
        )
        == "has :colon"
    )
    assert calls == ["has :colon"]

    monkeypatch.delitem(sys.modules, "rich._emoji_codes", raising=False)
    assert str(render_markup("[bold]hello[/bold] world")) == "hello world"
    assert Emoji.replace("hello world") == "hello world"
    assert "rich._emoji_codes" not in sys.modules
