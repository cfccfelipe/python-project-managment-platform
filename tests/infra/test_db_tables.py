# import pytest
# from sqlalchemy import text
# from sqlalchemy.orm import Session

# TABLES = [
#     "users.users",
#     "users.sessions",
#     "reference.tech_stack_reference",
#     "reference.feature_reference",
#     "reference.access_role_reference",
#     "reference.license_reference",
#     "reference.phase_reference",
#     "reference.decision_type_reference",
#     "reference.tag_reference",
#     "reference.filetype_reference",
#     "reference.storage_reference",
#     "reference.priority_reference",
#     "projects.projects",
#     "projects.project_feature",
#     "projects.project_tech_stack",
#     "projects.project_tag",
#     "projects.project_decision_log",
# ]

# @pytest.mark.parametrize("table", TABLES)
# def test_table_exists_and_accessible(db: Session, table: str):
#     """
#     Verify that each table exists and is accessible.
#     Uses EXISTS for performance instead of COUNT(*).
#     """
#     result = db.execute(text(f"SELECT EXISTS (SELECT 1 FROM {table})"))
#     exists = result.scalar()
#     assert exists is True, f"Table {table} is not accessible"
