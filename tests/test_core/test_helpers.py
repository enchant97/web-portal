from web_portal.core.helpers import is_safe_back_to


class TestIsSafeBackTo:
    def test_valid_same_site_paths(self):
        assert is_safe_back_to("/")
        assert is_safe_back_to("/dashboard")
        assert is_safe_back_to("/a/b?x=1#frag")

    def test_rejects_empty(self):
        assert not is_safe_back_to(None)
        assert not is_safe_back_to("")

    def test_rejects_absolute_urls(self):
        assert not is_safe_back_to("http://evil.test")
        assert not is_safe_back_to("https://evil.test/x")
        assert not is_safe_back_to("javascript:alert(1)")
        assert not is_safe_back_to("mailto:someone@evil.test")

    def test_rejects_scheme_relative(self):
        assert not is_safe_back_to("//evil.test")
        assert not is_safe_back_to("///evil.test")
        assert not is_safe_back_to(" //evil.test")

    def test_rejects_backslashes(self):
        assert not is_safe_back_to("/\\evil.test")
        assert not is_safe_back_to("\\/evil.test")
        assert not is_safe_back_to("\\\\evil.test")

    def test_rejects_control_characters(self):
        assert not is_safe_back_to("/\t/evil.test")
        assert not is_safe_back_to("/\n/evil.test")
