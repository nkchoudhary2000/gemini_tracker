"""
Tests for dashboard models.
"""
from django.test import TestCase
from dashboard.models import APIKey, GeminiModel, ModelAccess, QuotaStatus


class APIKeyModelTest(TestCase):
    def test_create_api_key(self):
        """Test creating and encrypting an API key."""
        api_key = APIKey(name="Test Key")
        api_key.set_api_key("test-api-key-123")
        api_key.save()
        
        # Verify key is encrypted
        self.assertNotEqual(api_key.encrypted_key, "test-api-key-123")
        
        # Verify key can be decrypted
        decrypted = api_key.get_api_key()
        self.assertEqual(decrypted, "test-api-key-123")
    
    def test_masked_key(self):
        """Test masked key display."""
        api_key = APIKey(name="Test Key")
        api_key.set_api_key("AIzaSyABCDEFGHIJKLMN1234567890")
        api_key.save()
        
        masked = api_key.get_masked_key()
        self.assertTrue(masked.startswith("AIza"))
        self.assertTrue(masked.endswith("7890"))
        self.assertIn("...", masked)


class GeminiModelTest(TestCase):
    def test_create_model(self):
        """Test creating a Gemini model."""
        model = GeminiModel.objects.create(
            model_name="gemini-pro",
            display_name="Gemini Pro",
            supports_text=True,
            max_rpm=60
        )
        
        self.assertEqual(model.model_name, "gemini-pro")
        self.assertTrue(model.supports_text)
        self.assertEqual(model.max_rpm, 60)


class QuotaStatusTest(TestCase):
    def test_quota_percentage(self):
        """Test quota percentage calculations."""
        api_key = APIKey.objects.create(name="Test Key")
        model = GeminiModel.objects.create(
            model_name="gemini-pro",
            display_name="Gemini Pro"
        )
        
        quota = QuotaStatus.objects.create(
            api_key=api_key,
            model=model,
            current_rpm=30,
            limit_rpm=60,
            current_rpd=750,
            limit_rpd=1500
        )
        
        self.assertEqual(quota.get_rpm_percentage(), 50.0)
        self.assertEqual(quota.get_rpd_percentage(), 50.0)
