"""
Razorpay payment integration with backend signature verification.
"""

import os
import hmac
import hashlib

RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_xxxxxxxxxxxxx")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "xxxxxxxxxxxxxxxxxxxxxxxx")
PRICE_INR = int(os.environ.get("PRICE_INR", "49"))

# Razorpay SDK is optional — we use direct API calls to reduce dependency weight
try:
    import razorpay
    _client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
    HAS_RAZORPAY = True
except ImportError:
    _client = None
    HAS_RAZORPAY = False


class PaymentService:
    """Razorpay order creation and backend payment verification."""

    @property
    def key_id(self) -> str:
        return RAZORPAY_KEY_ID

    @property
    def price_inr(self) -> int:
        return PRICE_INR

    def create_order(self, amount_inr: int | None = None) -> dict:
        """
        Create a Razorpay order. Returns dict with 'id', 'amount', 'currency'.
        Amount is in paise (INR * 100).
        """
        amount = (amount_inr or PRICE_INR) * 100  # convert to paise

        if HAS_RAZORPAY and _client:
            order = _client.order.create({
                "amount": amount,
                "currency": "INR",
                "payment_capture": 1,  # auto-capture
            })
            return order

        # Mock mode for development without Razorpay SDK
        import uuid
        return {
            "id": f"order_mock_{uuid.uuid4().hex[:12]}",
            "amount": amount,
            "currency": "INR",
            "status": "created",
        }

    def verify_payment(
        self,
        razorpay_order_id: str,
        razorpay_payment_id: str,
        razorpay_signature: str,
    ) -> bool:
        """
        Verify payment signature on the BACKEND.
        This is the critical security step — never trust the frontend.
        """
        if HAS_RAZORPAY and _client:
            try:
                _client.utility.verify_payment_signature({
                    "razorpay_order_id": razorpay_order_id,
                    "razorpay_payment_id": razorpay_payment_id,
                    "razorpay_signature": razorpay_signature,
                })
                return True
            except razorpay.errors.SignatureVerificationError:
                return False

        # Manual HMAC verification (works without SDK)
        message = f"{razorpay_order_id}|{razorpay_payment_id}"
        expected = hmac.new(
            RAZORPAY_KEY_SECRET.encode("utf-8"),
            message.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, razorpay_signature)


payment_service = PaymentService()
