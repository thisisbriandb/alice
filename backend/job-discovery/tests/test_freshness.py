"""Un arrêt prolongé des collectes ne doit pas vider le stock d'offres."""

from sqlalchemy import update
from sqlalchemy.dialects import postgresql

from app.agents.discovery.freshness import still_listed
from app.models.job_posting import JobPosting


def test_offre_encore_listee_redevient_active():
    stmt = update(JobPosting).where(JobPosting.external_id.in_(["x"])).values(**still_listed())
    compiled = stmt.compile(dialect=postgresql.dialect())
    sql = str(compiled)
    assert "CASE WHEN (job_postings.status =" in sql
    assert "AS postingstatus" in sql
    values = {k: b.value for k, b in compiled.binds.items() if not k.startswith("external")}
    assert set(map(str, values.values())) >= {"PostingStatus.EXPIRED", "PostingStatus.ACTIVE"}
