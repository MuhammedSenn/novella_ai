from src.prompt import SYSTEM_PROMPT


class TestSystemPrompt:
    """Test cases for system prompt configuration."""

    def test_system_prompt_exists(self):
        """Test that SYSTEM_PROMPT is defined."""
        assert SYSTEM_PROMPT is not None
        assert isinstance(SYSTEM_PROMPT, str)

    def test_system_prompt_not_empty(self):
        """Test that SYSTEM_PROMPT is not empty."""
        assert len(SYSTEM_PROMPT) > 0

    def test_system_prompt_contains_identity(self):
        """Test that prompt contains identity section."""
        assert "identity" in SYSTEM_PROMPT.lower() or "persona" in SYSTEM_PROMPT.lower()

    def test_system_prompt_contains_book_features(self):
        """Test that prompt contains book-related features."""
        prompt_lower = SYSTEM_PROMPT.lower()
        # Should mention books, recommendations, or reading
        assert any(
            keyword in prompt_lower
            for keyword in ["book", "recommend", "reading", "literature"]
        )

    def test_system_prompt_contains_safety_rules(self):
        """Test that prompt contains safety/validation rules."""
        prompt_lower = SYSTEM_PROMPT.lower()
        assert (
            "validation" in prompt_lower
            or "safety" in prompt_lower
            or "input" in prompt_lower
        )

    def test_system_prompt_structured_format(self):
        """Test that prompt has clear structure with sections."""
        # Check for section markers
        assert "#" in SYSTEM_PROMPT  # Markdown headers

    def test_system_prompt_includes_language_rules(self):
        """Test that prompt specifies language handling."""
        prompt_lower = SYSTEM_PROMPT.lower()
        assert "language" in prompt_lower or "turkish" in prompt_lower

    def test_system_prompt_includes_spoiler_warning(self):
        """Test that prompt mentions spoiler protection."""
        prompt_lower = SYSTEM_PROMPT.lower()
        assert "spoiler" in prompt_lower

    def test_system_prompt_is_not_too_short(self):
        """Test that system prompt is sufficiently detailed."""
        # Should have at least 500 characters for meaningful instructions
        assert len(SYSTEM_PROMPT) > 500

    def test_system_prompt_multiline_format(self):
        """Test that system prompt is properly formatted with newlines."""
        assert "\n" in SYSTEM_PROMPT


class TestPromptContent:
    """Test content quality of system prompt."""

    def test_prompt_mentions_novella(self):
        """Test that prompt mentions Novella as the assistant name."""
        assert "Novella" in SYSTEM_PROMPT

    def test_prompt_has_clear_instructions(self):
        """Test that prompt has actionable instructions."""
        prompt_lower = SYSTEM_PROMPT.lower()
        # Should have imperative verbs
        assert any(
            verb in prompt_lower
            for verb in ["must", "should", "provide", "include", "ask"]
        )

    def test_prompt_addresses_multiple_scenarios(self):
        """Test that prompt handles different user scenarios."""
        prompt_lower = SYSTEM_PROMPT.lower()
        # Should address different user intents
        assert (
            "quiz" in prompt_lower
            or "decision" in prompt_lower
            or "undecided" in prompt_lower
        )
