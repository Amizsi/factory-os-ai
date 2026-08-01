"""
Password and account validators.
"""

import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class ComplexPasswordValidator:
    """Validate password complexity."""
    
    def __init__(self, min_length=8):
        self.min_length = min_length

    def validate(self, password, user=None):
        errors = []
        
        if len(password) < self.min_length:
            errors.append(f"رمز عبور باید حداقل {self.min_length} کاراکتر باشد")
        
        if not re.search(r'[A-Z]', password):
            errors.append("رمز عبور باید حداقل یک حرف بزرگ داشته باشد")
            
        if not re.search(r'[a-z]', password):
            errors.append("رمز عبور باید حداقل یک حرف کوچک داشته باشد")
            
        if not re.search(r'[0-9]', password):
            errors.append("رمز عبور باید حداقل یک عدد داشته باشد")
            
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("رمز عبور باید حداقل یک کاراکتر ویژه داشته باشد")
        
        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        return _(
            "رمز عبور باید حداقل ۸ کاراکتر، شامل حرف بزرگ، حرف کوچک، عدد و کاراکتر ویژه باشد"
        )


class HistoryPasswordValidator:
    """Prevent reuse of recent passwords."""
    
    def __init__(self, history_count=5):
        self.history_count = history_count

    def validate(self, password, user=None):
        if user and user.pk:
            from .models import PasswordHistory
            recent = PasswordHistory.objects.filter(
                user=user
            )[:self.history_count]
            
            for entry in recent:
                if user.check_password(password):
                    raise ValidationError(
                        f"شما نمی‌توانید از آخرین {self.history_count} رمز عبور استفاده کنید"
                    )

    def get_help_text(self):
        return _(f"شما نمی‌توانید از آخرین {self.history_count} رمز عبور استفاده کنید")
