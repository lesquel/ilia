from app.shared.errors import ConflictError, NotFoundError, PermissionDeniedError, ValidationError


class PlanNotFoundError(NotFoundError):
    code = "plan_not_found"

    def __init__(self, plan_code: str) -> None:
        super().__init__("Plan not found", detail={"plan_code": plan_code})


class PlanDoesNotAllowLevelError(PermissionDeniedError):
    """Enrolling in a level the plan does not cover (PRD 11).

    Permission, not "not found": the course is right there in the catalog, and
    telling a teacher it does not exist would be a lie they can disprove by
    scrolling.
    """

    code = "plan_level_not_allowed"

    def __init__(self, level: str) -> None:
        super().__init__(
            "Your plan does not include courses at this level", detail={"level": level}
        )


class PlanDoesNotAllowCertificatesError(PermissionDeniedError):
    code = "plan_certificates_not_allowed"

    def __init__(self) -> None:
        super().__init__("Your plan does not include downloadable certificates")


class PlanDoesNotAllowPostingError(PermissionDeniedError):
    """Reading the forum is free; writing in it is not (PRD 11)."""

    code = "plan_posting_not_allowed"

    def __init__(self) -> None:
        super().__init__("Your plan lets you read the forum, but not post in it")


class PlanNotPurchasableError(ValidationError):
    code = "plan_not_purchasable"

    def __init__(self, plan_code: str) -> None:
        super().__init__(
            "That plan cannot be purchased through checkout",
            detail={"plan_code": plan_code},
        )


class CheckoutNotFoundError(NotFoundError):
    code = "checkout_not_found"

    def __init__(self) -> None:
        super().__init__("Checkout session not found")


class CheckoutAlreadyCompletedError(ConflictError):
    code = "checkout_already_completed"

    def __init__(self) -> None:
        super().__init__("This checkout session is already completed")


class AlreadyOnPlanError(ConflictError):
    code = "already_on_plan"

    def __init__(self, plan_code: str) -> None:
        super().__init__("You are already on this plan", detail={"plan_code": plan_code})


class InvoiceNotFoundError(NotFoundError):
    code = "invoice_not_found"

    def __init__(self) -> None:
        super().__init__("Invoice not found")
