import pandas as pd


def apply_role_scope(df, admin_scope):
    """Filter dataframe based on admin's role scope (grade and region)."""
    filtered = df.copy()

    if "grade" in admin_scope and admin_scope["grade"] is not None:
        filtered = filtered[filtered["grade"] == admin_scope["grade"]]

    if "region" in admin_scope and admin_scope["region"] is not None:
        filtered = filtered[filtered["region"] == admin_scope["region"]]

    return filtered


def get_admin_scope_summary(admin_scope):
    """Return a readable summary of admin's scope."""
    grade = admin_scope.get("grade", "All")
    region = admin_scope.get("region", "All")
    return f"Grade {grade}, {region} Region"
