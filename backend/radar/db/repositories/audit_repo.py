"""AuditRepo — لا يعرض update/delete عمداً."""
from radar.db.audit_chain import append_audit, verify_audit_chain


class AuditRepo:
    def __init__(self, conn):
        self.conn = conn

    def append(self, **kwargs) -> str:
        return append_audit(self.conn, **kwargs)

    def verify(self) -> tuple[bool, str | None]:
        return verify_audit_chain(self.conn)
