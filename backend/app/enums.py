import enum


class Role(enum.StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    WAITER = "waiter"


class Channel(enum.StrEnum):
    HALL = "hall"
    TAKEAWAY = "takeaway"


class OrderStatus(enum.StrEnum):
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class PaymentMethod(enum.StrEnum):
    CASH = "cash"
    CARD = "card"


class FeedbackStatus(enum.StrEnum):
    NEW = "new"
    ANSWERED = "answered"


class DocumentKind(enum.StrEnum):
    SALES_REPORT = "sales_report"
    FORECAST_REPORT = "forecast_report"


class DocumentFormat(enum.StrEnum):
    XLSX = "xlsx"
    DOCX = "docx"


class RunStatus(enum.StrEnum):
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
