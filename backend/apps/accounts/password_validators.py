from django.core.exceptions import ValidationError


class PasswordComplexityValidator:
    def validate(self, password, user=None):
        checks = {
            "lowercase letter": any(character.islower() for character in password),
            "uppercase letter": any(character.isupper() for character in password),
            "number": any(character.isdigit() for character in password),
            "symbol": any(not character.isalnum() for character in password),
        }
        missing = [label for label, passed in checks.items() if not passed]
        if missing:
            raise ValidationError(
                "Password must include at least one lowercase letter, uppercase letter, number, and symbol.",
                code="password_complexity",
            )

    def get_help_text(self):
        return "Your password must include lowercase and uppercase letters, a number, and a symbol."
