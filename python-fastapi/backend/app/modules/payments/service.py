"""Payment service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
import stripe
import os

from app.models.payment import Payment, Subscription, PaymentStatus, SubscriptionStatus
from app.lib.logger import get_logger
from app.lib.metrics import payments_total, payments_amount, subscriptions_active

logger = get_logger(__name__)

stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")


class PaymentService:
    """Payment processing service."""

    @staticmethod
    async def create_checkout_session(
        db: AsyncSession,
        user_id: str,
        price_id: str,
        success_url: str,
        cancel_url: str,
    ) -> dict:
        """Create a Stripe checkout session."""
        try:
            session = stripe.checkout.Session.create(
                customer_email=None,
                client_reference_id=user_id,
                payment_method_types=["card"],
                line_items=[{"price": price_id, "quantity": 1}],
                mode="payment",
                success_url=success_url,
                cancel_url=cancel_url,
            )

            logger.info(
                "checkout_session_created",
                user_id=user_id,
                session_id=session.id,
            )

            return {"session_id": session.id, "url": session.url}

        except stripe.error.StripeError as e:
            logger.error("stripe_error", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create checkout session",
            )

    @staticmethod
    async def create_subscription(
        db: AsyncSession,
        user_id: str,
        price_id: str,
    ) -> dict:
        """Create a subscription."""
        try:
            subscription = stripe.Subscription.create(
                customer=user_id,
                items=[{"price": price_id}],
            )

            # Save subscription to database
            db_subscription = Subscription(
                user_id=user_id,
                provider="stripe",
                provider_subscription_id=subscription.id,
                plan_id=price_id,
                status=SubscriptionStatus.ACTIVE,
                current_period_start=subscription.current_period_start,
                current_period_end=subscription.current_period_end,
            )
            db.add(db_subscription)
            await db.commit()

            subscriptions_active.inc()
            logger.info("subscription_created", user_id=user_id, subscription_id=subscription.id)

            return {"subscription_id": subscription.id}

        except stripe.error.StripeError as e:
            logger.error("stripe_error", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create subscription",
            )

    @staticmethod
    async def cancel_subscription(
        db: AsyncSession,
        user_id: str,
        subscription_id: str,
    ) -> dict:
        """Cancel a subscription."""
        result = await db.execute(
            select(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.provider_subscription_id == subscription_id,
            )
        )
        subscription = result.scalar_one_or_none()

        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subscription not found",
            )

        try:
            stripe.Subscription.delete(subscription_id)

            subscription.status = SubscriptionStatus.CANCELLED
            subscription.cancel_at_period_end = True
            await db.commit()

            subscriptions_active.dec()
            logger.info("subscription_cancelled", user_id=user_id, subscription_id=subscription_id)

            return {"message": "Subscription cancelled"}

        except stripe.error.StripeError as e:
            logger.error("stripe_error", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to cancel subscription",
            )

    @staticmethod
    async def get_subscriptions(db: AsyncSession, user_id: str) -> list:
        """Get user subscriptions."""
        result = await db.execute(
            select(Subscription).where(Subscription.user_id == user_id)
        )
        subscriptions = result.scalars().all()

        return [
            {
                "id": sub.id,
                "provider": sub.provider,
                "plan_id": sub.plan_id,
                "status": sub.status.value,
                "current_period_end": sub.current_period_end.isoformat(),
            }
            for sub in subscriptions
        ]

    @staticmethod
    async def get_payment_history(db: AsyncSession, user_id: str) -> list:
        """Get user payment history."""
        result = await db.execute(
            select(Payment).where(Payment.user_id == user_id).order_by(Payment.created_at.desc())
        )
        payments = result.scalars().all()

        return [
            {
                "id": payment.id,
                "amount": payment.amount,
                "currency": payment.currency,
                "status": payment.status.value,
                "created_at": payment.created_at.isoformat() if payment.created_at else None,
            }
            for payment in payments
        ]

